---
tags:

- achievements
- python
- asyncio
- machine-learning
- performance

---

# Parallel Model Calls with asyncio: Latency from 25 s to 2 s

Turned sequential ML model calls into concurrent ones.

- **Project:** Python backends for ML products, at Dell Lead
- **Date:** 2020-04 to 2021-12
- **Role:** Python engineer, with the team architect

## Context

A backend that called several machine learning models to answer one request.

## Problem

The synchronous calls added up to about 25 seconds.

## What I Did

Parallelized the model calls with `asyncio`.

## Result

Latency fell from 25 s to 2 s.

## Takeaways

- Independent I/O-bound calls should not wait for each other.
- See [asyncio and Concurrency](../knowledge/python/asyncio-concurrency.md).
