"""Compare four versions of polyline.encode against the same in-memory inputs."""

import cProfile
import gc
import hashlib
import importlib.util
import json
import math
import os
import platform
import random
import statistics
import subprocess
import tempfile
import time
import tracemalloc
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSIONS = ("baseline", "round-once", "buffer", "combined")
REVISION = "5c5b063cdf0df884a3bb05d8cab492ae53c72e04"
SOURCE_HASH = "bebc562bf4f420deb05ebd5e3ac7942c0b3abf38e86703d876d646824560da20"
RIVER_HASH = "55aa4497405afc07cdc931b7fbe062c4d6693ba2a550c0d24899953f5d507c8d"
ROUNDS = 12


def verified_bytes(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected contents in {path.name}")
    return data


def load_versions(root):
    source = verified_bytes(HERE / "upstream/polyline.py", SOURCE_HASH)
    encoders, hashes = {}, {}
    for name in VERSIONS:
        folder = root / name
        target = folder / "src/polyline/polyline.py"
        target.parent.mkdir(parents=True)
        target.write_bytes(source)
        if name != "baseline":
            subprocess.run(
                ["git", "apply", "--no-index", str(HERE / (name + ".patch"))],
                cwd=folder, check=True,
                env={**os.environ, "GIT_CEILING_DIRECTORIES": str(root)},
            )
        hashes[name] = hashlib.sha256(target.read_bytes()).hexdigest()
        spec = importlib.util.spec_from_file_location(name, target)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        encoders[name] = module.encode
    if len(set(hashes.values())) != len(VERSIONS):
        raise ValueError("A patch was skipped or two versions were identical")
    return encoders, hashes


def check_outputs(encoders, rivers, dense, short):
    generator = random.Random(20261226)
    paths = [[], [(0, 0)], [(0.0, -0.0)] * 7, short, dense, *rivers]
    paths.extend([
        [(90.0, -180.0), (-90.0, 180.0)],
        [(0.000005, -0.000005), (math.nextafter(0.000005, 0), -0.000015)],
    ])
    for _ in range(100):
        paths.append([(generator.uniform(-90, 90), generator.uniform(-180, 180))
                      for _ in range(generator.randrange(1, 65))])
    comparisons = 0
    for index, path in enumerate(paths):
        for precision in (0, 4, 5, 6, 8):
            for geojson in (False, True):
                expected = encoders["baseline"](path, precision, geojson)
                for name in VERSIONS[1:]:
                    result = encoders[name](path, precision, geojson)
                    if type(result) is not str or result != expected:
                        raise ValueError((name, index, precision, geojson))
                comparisons += 1
    return comparisons


def check_invalid_inputs(encoders):
    cases = [[(math.inf, 0)], [(0, math.nan)], [(1,)], [(0, 0), (None, 2)]]
    for path in cases:
        errors = {}
        for name, encode in encoders.items():
            try:
                encode(path)
            except (ValueError, OverflowError, TypeError, IndexError) as error:
                errors[name] = (type(error).__name__, str(error))
        if len(errors) != len(encoders) or len(set(errors.values())) != 1:
            raise ValueError((path, errors))
    return len(cases)


def measure(workload, repeats, encoders):
    samples = {name: {"cpu_ms": [], "wall_ms": []} for name in VERSIONS}
    for encode in encoders.values():
        for _ in range(3):
            workload(encode)
    for step in range(ROUNDS):
        # Rotate first position and reverse the second block to balance drift.
        order = VERSIONS[step % 4:] + VERSIONS[:step % 4]
        if (step // 4) % 2:
            order = order[::-1]
        for name in order:
            encode = encoders[name]
            start_cpu = time.process_time_ns()
            start_wall = time.perf_counter_ns()
            for _ in range(repeats):
                workload(encode)
            wall = time.perf_counter_ns() - start_wall
            cpu = time.process_time_ns() - start_cpu
            for key, duration in (("cpu_ms", cpu), ("wall_ms", wall)):
                samples[name][key].append(round(duration / repeats / 1e6, 7))
    for result in samples.values():
        for key in ("cpu_ms", "wall_ms"):
            result["median_" + key] = statistics.median(result[key])
            result["range_" + key] = [min(result[key]), max(result[key])]
    return {"batches_per_sample": repeats, "samples": samples}


def evaluate(results, candidate):
    # Negative time savings indicate a regression.
    savings = {}
    passed = True
    for workload in ("rivers", "short", "dense"):
        samples = results[workload]["samples"]
        savings[workload] = {}
        for key in ("median_cpu_ms", "median_wall_ms"):
            change = 1 - samples[candidate][key] / samples["baseline"][key]
            savings[workload][key] = round(change * 100, 2)
            minimum = 0.10 if workload == "rivers" else -0.05
            if change + 1e-12 < minimum:
                passed = False
    return {"timing_criteria_met": passed, "time_saved_percent": savings}


def profile(workload, encode):
    gc.collect()
    tracemalloc.start()
    try:
        workload(encode)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    profiler = cProfile.Profile()
    profiler.runcall(workload, encode)
    calls = {}
    for entry in profiler.getstats():
        code = entry.code
        if hasattr(code, "co_filename") and Path(code.co_filename).name == "polyline.py":
            calls[code.co_name] = {
                "calls": entry.callcount,
                "self_ms": round(entry.inlinetime * 1000, 4),
                "inclusive_ms": round(entry.totaltime * 1000, 4),
            }
    return {"peak_traced_bytes": peak, "functions": calls}


def main():
    features = json.loads(verified_bytes(HERE / "rivers.geojson", RIVER_HASH))["features"]
    rivers = [feature["geometry"]["coordinates"] for feature in features]
    short = [(38.5, -120.2), (40.7, -120.95), (43.252, -126.453)]
    dense = [(40 + i / 100000, -8 + (i % 10) / 100000) for i in range(1000)]

    def encode_rivers(encode):
        return [encode(line, geojson=True) for line in rivers]

    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        encoders, hashes = load_versions(Path(folder))
        count = check_outputs(encoders, rivers, dense, short)
        results = {
            "revision": REVISION,
            "source_sha256": hashes,
            "fixture_sha256": RIVER_HASH,
            "runtime": [platform.python_implementation(), platform.python_version(),
                        platform.system(), platform.mac_ver()[0] or platform.release(),
                        platform.machine(), os.cpu_count()],
            "nice": os.getpriority(os.PRIO_PROCESS, 0) if hasattr(os, "getpriority") else None,
            "exact_output_cases_per_candidate": count,
            "matched_exceptions_per_candidate": check_invalid_inputs(encoders),
            "units": "milliseconds per batch (13 calls for rivers, 1 for short or dense)",
            "paths": len(rivers),
            "vertices": sum(map(len, rivers)),
            "encoded_bytes": sum(map(len, encode_rivers(encoders["baseline"]))),
            "rivers": measure(encode_rivers, 6, encoders),
            "short": measure(lambda encode: encode(short), 1600, encoders),
            "dense": measure(lambda encode: encode(dense, precision=6), 8, encoders),
            "profiles": {name: profile(encode_rivers, encode)
                         for name, encode in encoders.items()},
        }
        results["comparison"] = {name: evaluate(results, name) for name in VERSIONS[1:]}
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
