---
name: optimize-performance
description: Profile a software workload, test isolated improvements, and verify the combined result against a reproducible baseline. Use for performance audits, focused speedups, or repeated optimization of latency, throughput, memory, I/O, or build time. Stop before implementation for audit requests.
---

# Optimize performance

Improve the user's workload without changing required behavior. Keep only changes that produce a repeatable, useful gain within the project's correctness, quality, security and resource limits.

## Choose the scope

Follow the user's scope, project instructions, current objectives and holds. Check the existing benchmark, handoff and working tree. Use the tools already available in this project. No particular model, agent framework or profiler is required.

- **Audit** measures the baseline and ranks opportunities. Leave application code unchanged.
- **Focus** runs one pass on the requested operation. If no scope is specified, start here with the most important measured bottleneck.
- **Iterate** repeats focused passes within the agreed scope and budget. For a whole project, start with the most important user journeys and expensive operations.

Before editing, state the workload, primary metric, direction of improvement, acceptable tradeoffs, correctness checks and stopping condition. Use the project's thresholds when available. Otherwise choose a practical threshold before comparing results. Size a small trial before scaling. If a missing decision changes what can be measured or modified, resolve it first.

## Measure before editing

1. Pin the input state. Record the revision, relevant uncommitted changes, dataset, commands, build, environment, hardware, concurrency and cache state. Preserve the user's checkout. Reproduce intended local changes in isolation without resetting, dropping or stashing them. If that is impossible, label the narrower scope before proceeding.
2. Run the unchanged operation from its real entry point. Capture reference outputs and applicable tests. Warm up consistently. Separate cold and warm runs. Retain at least three samples per version, their median and spread. Tail percentiles need enough independent observations.
3. Profile separately from timing. Capture a flame graph, call profile or equivalent trace. Distinguish CPU work from waiting, contention, allocation, disk and network costs. Measure relevant secondary effects such as memory, energy or bytes sent.
4. If execution is unavailable, give the exact commands and hypotheses still to test. Never present an estimate as a measured speedup.

## Test one explanation at a time

Look for work that can disappear. Check algorithms, repeated queries, unnecessary copies, cache invalidation, batching, incremental updates and concurrency. Treat ambitious targets as hypotheses. Removing a step that occupies 20% of a serial operation can save at most 20% overall.

Rank opportunities by measured impact, risk and cost. Record the prediction and the observation that would refute it. For each candidate, isolate one change and check its output against the original. Never weaken tests, shrink the workload or move required work outside the timer.

When useful, give independent workers separate worktrees based on the same exact revision, inputs, limits, checks and stopping rule. Use isolated copies if worktrees are unavailable. A single worker can evaluate the same candidates sequentially. Keep one owner per writable directory. Return each change, location and test evidence. For significant changes seek an independent review of correctness, especially edge cases, races, stale state and precision. Disclose unavailable checks.

## Decide what to keep

1. Time one version at a time with competing builds and tests idle. Match conditions and alternate the order of baseline and candidate runs to expose drift. Retain slow runs. If the host is busy, report the interference and repeat under comparable conditions before accepting a marginal gain.
2. Compare the component and the complete requested operation. Check that gains exceed noise, hold on repeat measurement and satisfy the preselected threshold. Investigate regressions. Reject ambiguous gains and unacceptable tradeoffs. Increase repetitions only if more data could change the decision.
3. Combine compatible winners in a separate worktree or copy. Test the full applicable suite and relevant failure cases. Reprofile and measure the combined result directly against the original. Never multiply individual speedups.
4. In iterate mode, start the next pass from the verified combined state. Keep the original baseline for the final comparison. Record the changes, evidence paths, remaining checks, holds and budget for resumption. Stop at the goal, the budget limit, or when no worthwhile measurable opportunity remains.

Stay within authorized locations. Do not commit, push, merge into the original checkout, deploy, change production data or infrastructure, or incur new external charges without explicit permission.

## Report the decision

Lead with whether the target was met. Show before and after values, units, spread, absolute and percentage changes, and relevant costs. For latency, divide baseline by candidate for speedup. For throughput, reverse the ratio. Distinguish measured results from estimates and component gains from user-visible gains.

Include the retained and rejected changes, remaining bottlenecks, test and review results, missing evidence, reproduction commands and paths to the raw samples, profiles and verified changes.
