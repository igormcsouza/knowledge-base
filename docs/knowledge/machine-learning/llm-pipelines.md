---
tags:

- machine-learning
- llm
- langgraph
- pipelines
- intermediate

---

# LLM Pipelines: Gates, Retries and LangGraph Traps

Lessons from a multi-stage content pipeline where each stage calls a model or a paid API
and some stages wait for a person.

## Check mechanically, ask a person rarely

A first version put a human approval after every stage. The output was still poor, and the
reviewer ended up approving everything: a gate per stage gives no quality signal.

- Let code judge whatever can be judged (length, structure, forbidden filler, whether the
  title's question is answered).
- Keep people at the few gates where their answer adds information.

## Paid calls

- **Turn off SDK retries.** The OpenAI Python SDK retries connection errors and 5xx on its
  own, which can repeat a billable request. Set `max_retries=0` and let the application
  own the at-most-once rule.
- A connection failure means **outcome unknown**, not "failed". Record it as such.
- Whatever a retried node must remember about a human answer goes in its own state field.
  A shared `decision` field gets overwritten by the retry itself.

```python
client = OpenAI(max_retries=0)
```

## Human answers can arrive twice

A redelivered "approve" job can answer the *next* gate that also offers "approve".
Idempotency needs the id of the question being answered, not only the answer.

## Blocking and rejecting are different

A blocked run waits for a retry. If the problem is the user's input (a timestamp past the
end of the video), retrying re-reads the same input forever. Block only for what a retry
can fix; reject the request with a reason for everything else.

## LangGraph

- `Command(goto=...)` **adds** a destination. The node's normal edges still fire. To skip
  the normal path, make it a conditional edge.
- `PostgresSaver.setup()` uses `CREATE INDEX CONCURRENTLY`, which cannot run inside a
  transaction, so it cannot be an Alembic step. One option is a migration with a pinned
  copy of the library's DDL plus a test that fails when the library changes it.

## Test the whole path once

Every stage had passing tests with its own fake data. The first test that ran all real
handlers together found that one stage wrote a table the next stage did not read. Keep one
graph test where only the outside world is faked.

## Summary

- Few human gates, many mechanical checks.
- No automatic retries around money.
- Tie each human answer to its question.
- One end-to-end test through the real graph.

## Related Articles

- [Evaluating LLM Agents](evaluating-llm-agents.md)
- [Agent Harness Design for Small Models](agent-harness-design.md)
- [Idempotency](../databases/idempotency.md)
