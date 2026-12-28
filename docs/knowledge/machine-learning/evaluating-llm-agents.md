---
tags:

- ai-agents
- llm
- testing
- benchmarking
- machine-learning

---

# Evaluating LLM Agents

Agent runs are noisy, slow and easy to read wrong. These rules come from benchmarking a
harness on the 34 Python exercises of Aider's
[polyglot benchmark](https://github.com/Aider-AI/polyglot-benchmark) with a 9B local
model.

## Know the noise before reading a result

A single full run of the same build lands at 21-23 passes out of 34, so about ±2 is
noise. Across 24 runs, identical builds differ by two or three passes. A "+1 pass"
improvement measured once means nothing.

## Decide the experiment before running it

Before any run longer than a few minutes, write down:

1. the question it answers;
1. runs or seeds per arm;
1. the smallest difference it can detect;
1. the stop rule (for example: two failures in a row on the lever being tested means
   stop and rethink).

If the design cannot answer the question (n=1, unpaired, different step caps), change
the design, not the report.

## Compare in pairs

Run both builds on the same exercises with the same settings. Report the paired score
delta with a confidence interval, plus how many runs flipped each way. Two totals side by
side are not a comparison. On a GPU that throttles, **interleave** the two arms per
exercise, or the second arm pays for the heat.

## Separate infrastructure failures from model failures

A run that dies in 0.2 seconds (broken sandbox, provider down) looks exactly like a model
scoring zero. Check wall time and stderr first, and report outages apart from
`max_steps`, `stalled` and `wrong_answer`.

## Read traces, don't just count passes

Of 50 failing runs, 35 misread the specification in the first few steps and never revised
the plan. That explained why many loop tweaks (nudges, stall detection, folding) had been
flat: the loop was not where the runs failed.

## Question the constraint

A whole session went into squeezing work into an 8k context window. 8,192 was only a
default: the same 8 GB GPU ran the model at 32k at the same speed. List every limit in
play (context, steps, time cap, sampling, tools) and check each one is forced before
optimizing inside it.

The same applies to sampling: a hardcoded `temperature: 0.2` caused runaway "thinking"
that filled the window. Leaving the model's own defaults halved overflow turns, though
the pass rate stayed flat at that sample size.

## Related Articles

- [Agent Harness Design for Small Models](agent-harness-design.md)
- [Achievement: a small local model finishes more exercises](../../achievements/tether-small-model-harness.md)
