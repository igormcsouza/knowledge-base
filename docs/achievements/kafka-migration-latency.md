---
tags:

- achievements
- kafka
- microservices
- event-driven
- performance

---

# Replaced SSH Polling with Kafka: Round Trip from ~10 s to ~2 s

Migrated a network operations system to event-driven microservices.

- **Project:** network field operations platform, at DataArt
- **Date:** 2022 onwards
- **Role:** Python engineer

## Context

A Python system that manages and monitors routers over Telnet and SSH.

## Problem

Work was driven by SSH polling, with a round trip of about 10 seconds.

## What I Did

Migrated the domain to a microservices architecture with Kafka as the event backbone,
replacing polling with asynchronous messaging.

## Result

Round-trip latency fell from about 10 s to about 2 s, despite more components downstream.

## Takeaways

- More hops can still be faster when nobody is waiting on a poll.
