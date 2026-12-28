---
tags:

- ai-agents
- llm
- architecture
- machine-learning
- advanced

---

# Agent Harness Design for Small Models

A harness is the code around a model that turns "answer this prompt" into "finish this
task". These notes come from building [tether](https://github.com/igormcsouza/tether), a
micro-harness meant to get real coding work out of a 9B local model. Small models make
the weak points of a design obvious.

## Split the probabilistic from the deterministic

The model decides **what to try**. Ordinary code decides **what is allowed, what is
remembered and when the work is finished**. Parsing the command, sandboxing it, storing
the output, choosing what to show next and ending the task are all code the model cannot
talk its way past.

## One action instead of many tools

Fifteen JSON tool schemas eat a small model's window, and it invents keys or picks the
wrong tool. tether exposes one:

```text
act(cmd: str, stdin: str | None)
```

`cmd` is an ordinary command line (`edit replace app.py`, `web search "..."`). Long
content goes in `stdin`, so nothing needs shell escaping. Common slips (a leading `$`,
`bash -c` wrappers, a lone `echo done`) are repaired in code, once, instead of costing a
model turn every time.

Help is **progressive**: the prompt carries one short line per tool, and full usage
appears only on `--help` or after a wrong call. A wrong call returns what to do next,
never a traceback.

## "Done" is not the model's call

Small models declare victory early, or finish the work and keep re-running tests until
they run out of steps. So:

- plain text never ends a session;
- with a verify command (`--verify "pytest -q"`), the harness runs it when the model
  calls `done`, and a failure goes back to the model;
- if the checks pass and the model stalls, the harness finishes the task itself;
- out of steps or stuck, it hands back to the user. It does not guess.

A verify gate alone barely moved the pass rate. It makes a result **trustworthy**, it
does not make a weak model stronger.

## Context is a budget

Keep everything in a database, show the model a **view** of it:

- cut a huge output in the middle, keeping the head (command, headers) and the tail
  (error, exit status);
- fold old outputs to one line **only when the window needs it**, with a way to get them
  back (`mem recall obs_3`, or full-text search over SQLite FTS5);
- show only the latest whole-file write of a file, which cut prompt tokens by 10-14%.

Both directions hurt. Cutting every output at 2,400 characters made the model re-read the
same test file ten times; raising the cap to a third of the window moved the mean score
from 0.64 to 0.80. Folding everything older than two turns made it forget and re-read.

## Never edit the start of the prompt

Model servers and hosted APIs cache the computed state of a conversation's prefix. Change
one character near the top and everything after it is computed again. So the system
prompt and tool description are built once, notes and nudges are appended to the step
they concern, and no tool is added mid-session.

## Stuck models need a new situation, not new wording

About fifteen variants of nudge messages made no measurable difference. What helps is
changing what the model sees or can do:

- skip a repeated command and say so;
- restart with a short summary (files as they are, last failure, what was tried) instead
  of replaying the failed history;
- to make a model stop, **remove its tools for one turn**.

## Plan for the model you have

The same three small tasks passed 0 of 3 times with 8-9k character briefs and 3 of 3
times as seven micro-tasks: one edit each, one check, under 2k characters. The model
wrote correct code both ways; it lost on everything around the code.

## Related Articles

- [Evaluating LLM Agents](evaluating-llm-agents.md): how to tell whether any of this
  helped.
- [tether's concept pages](https://igormcsouza.github.io/tether/concepts/): the research
  and measurements behind each choice.
