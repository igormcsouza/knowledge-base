---
tags:

- achievements
- ai-agents
- llm
- python
- open-source

---

# tether: a 9B Local Model Went from 51.5% to 66.2% on Real Coding Exercises

Built and published a micro-harness that lets a small local model finish more work.

- **Project:** [tether](https://github.com/igormcsouza/tether), open source, on PyPI
- **Date:** 2026-10-16 to 2026-12-04 (v0.1.0 to v0.4.0)
- **Role:** author

## Context

General coding harnesses load thousands of tokens of instructions and tool schemas, which
chokes a 9B model running on an 8 GB GPU.

## Problem

Orchestrating the small model in Python had turned into a growing pile of special cases.

## What I Did

Built a harness with one action, fold-on-demand context in SQLite, a kernel sandbox and
verification gates, and measured every change against the 34 Python exercises of Aider's
polyglot benchmark, run twice.

## Result

| Version | Passes | Mean score |
|---|---|---|
| baseline | 35 of 68 (51.5%) | 0.718 |
| v0.2.18 | 45 of 68 (66.2%) | 0.830 |

The later run also used a larger default context (32k instead of 8k), so the gain belongs
to the harness changes and the window together.

## Takeaways

- Most single changes were inside the benchmark's noise. Measuring is what showed it.
- Interview version: "I built an agent harness for a 9B model and took it from half to
  two thirds of a coding benchmark, with paired runs to separate gains from noise."

## Related Articles

- [Agent Harness Design for Small Models](../knowledge/machine-learning/agent-harness-design.md)
- [Evaluating LLM Agents](../knowledge/machine-learning/evaluating-llm-agents.md)
