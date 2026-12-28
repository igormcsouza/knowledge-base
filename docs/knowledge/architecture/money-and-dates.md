---
tags:

- architecture
- backend
- money
- dates
- validation

---

# Money and Dates in Backends

Rules that came out of real bugs in a personal finance app.

## Money

**Add integers, not floats.** Sum cents and convert once at the end.

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> sum(round(v * 100) for v in (0.1, 0.2)) / 100
0.3
```

- Reject more than two decimal places, `NaN` and infinity at the input boundary.
- Prefer integer cents for new fields, with strict typing so `"10"` or `10.5` are refused.
- **One definition of a total.** Web, mobile and an assistant integration showed different
  numbers for the same month until the definition lived in one place, checked against a
  shared fixture file by both backend and client.

## "Today" belongs to the user

Servers usually run in UTC. An expense recorded at 23:30 local time on the last day of the
month lands in the next month.

```python
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

def today(tz: str = "America/Sao_Paulo"):
    return datetime.now(timezone.utc).astimezone(ZoneInfo(tz)).date()
```

- Get "today" and "this month" from one function.
- Keep audit timestamps in UTC.
- Add `tzdata` as a dependency so a slim image does not rely on system zone files.
- Validate the zone name at startup.

## Strict on input, lenient on stored rows

A year typed as `0026` was accepted, and a loop from that month to today walked thousands
of months.

```python
from datetime import date

def check_day(value: str) -> str:
    # round trip: fromisoformat also accepts compact and ISO week forms
    if date.fromisoformat(value).isoformat() != value:
        raise ValueError("must be YYYY-MM-DD")
    if not 2000 <= int(value[:4]) <= 2100:
        raise ValueError("year out of range")
    return value
```

Apply the range to **input models only**. Rows already stored with bad dates must still
load, so the user can fix them. Bound any loop that walks months.

## A failed load is not zero

When a refresh fails, keep the numbers already on screen and show an error. With no earlier
data, show the error, never an amount of 0: people read it as a real balance.

## Related Articles

- [Idempotency](../databases/idempotency.md)
- [Pydantic Advanced](../web-development/pydantic-advanced-validators-aliases.md)
