---
tags:

- aws
- dynamodb
- databases
- serverless
- nosql

---

# DynamoDB Patterns

DynamoDB has no joins and no ad-hoc queries, so the design starts from the reads and
writes the app makes. These are patterns that held up in serverless apps.

## Model keys around access patterns

Two shapes that work:

- **One table per kind**, a single string `id`. A row that must be unique per something
  encodes it in the id (`{expense_id}#{YYYY-MM}`), so writing twice overwrites instead
  of duplicating.
- **Single table** with `PK`/`SK`, where the key also enforces isolation:

| Item | PK | SK |
|---|---|---|
| book | `USER#<sub>` | `BOOK#<bookId>` |
| chunk | `BOOK#<bookId>` | `CHUNK#000007` |

Zero-pad numbers inside sort keys, or `10` sorts before `2`.

For recurring items, keep the base row as a template and store what differs in one month
as an **override row**. Editing one month then cannot destroy the history of the others.

## Conditional writes for races

Two parallel first requests can both see "no workspace yet". Let the database pick the
winner:

```python
from botocore.exceptions import ClientError

try:
    table.put_item(Item=item, ConditionExpression="attribute_not_exists(id)")
except ClientError as error:
    if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
        raise
    # someone else won: clean up anything created for this request
```

A **failed** conditional write still consumes write capacity, so don't use one as a cheap
"create if missing" on a hot read path.

The same tool makes a quota with no read-then-write race:

```python
table.update_item(
    Key=key,
    UpdateExpression="ADD #c :one",
    ConditionExpression="attribute_not_exists(#c) OR #c < :limit",
    ExpressionAttributeNames={"#c": "count"},
    ExpressionAttributeValues={":one": 1, ":limit": 50},
)
```

## Fan-in with an atomic counter

N workers process N chunks, and exactly one must start the next step:

1. Flip the chunk to `DONE` with a condition that it is not already finished. A duplicate
   delivery fails here and stops.
1. `ADD chunksDone :one` on the parent with `ReturnValues="ALL_NEW"`.
1. The worker that reads back `chunksDone == chunksTotal` publishes the next message.

Count permanent failures too, or one bad chunk wedges the whole job. Steps 1 and 2 are
separate writes: a crash between them leaves the counter short, so use a transaction or a
reconciliation job if that matters.

## Reads

- A **global secondary index** is eventually consistent and cannot be read otherwise. Use
  it for pure reads. A read that **decides a write** should be a consistent read of the
  base table, or a stale result can bring deleted rows back.
- Fetch several periods in one request that reads each table once, instead of one API
  call per period.

## Expiry with TTL

A TTL attribute removes short-lived rows (tokens, invites, notifications) with no cleanup
job. Deletion happens **late**, so code that depends on expiry must still check the time
itself.

## Related Articles

- [Idempotency](idempotency.md)
- [Locking, Deadlocks, and Concurrency](locking-deadlocks-concurrency.md)
- [AWS Lambda](../devops-tools/aws/lambda.md)
- [Amazon SQS](../devops-tools/aws/sqs.md)
