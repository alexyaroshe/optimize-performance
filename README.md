# Optimize Performance

Paste this into a Codex or Claude Code project chat.

```text
Read the skill at https://github.com/alexyaroshe/optimize-performance
Ask me whether to run it on this project or install it for later.
```

This model-independent [skill](skills/optimize-performance/SKILL.md) finds bottlenecks and benchmarks fixes.

In Google's Encoded Polyline Algorithm Format Python implementation, [two changes](benchmark/combined.patch) cut median encoding time by **32.8%**. All [1,200 outputs](benchmark/results.json) matched and all 18 [upstream tests](https://github.com/frederickjansen/polyline/blob/v2.0.5/tests/test_polyline.py) passed.

![Median time to encode 13 rivers in milliseconds. Upstream 1.606, round once 1.279, byte buffer 1.410, both changes 1.080.](benchmark/encoding-time.svg)

## For agents

If the user sends only the link, offer both options and wait. Honor an explicit choice.

1. **Optimize this project.** Follow [`SKILL.md`](https://raw.githubusercontent.com/alexyaroshe/optimize-performance/main/skills/optimize-performance/SKILL.md) in the current project without installing it. Run one full pass by default. Use Iterate for repeated passes within the user's budget.
2. **Install for later.** Copy the same file unchanged to the path below for the current tool. Never overwrite an existing skill. Verify the copy, show the command and stop.

| Tool | Personal skill path | Command |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/optimize-performance/SKILL.md` | `$optimize-performance` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/optimize-performance/SKILL.md` | `/optimize-performance` |
