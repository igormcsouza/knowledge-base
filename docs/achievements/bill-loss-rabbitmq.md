---
tags:

- achievements
- rabbitmq
- kubernetes
- python
- debugging

---

# Cut Bill Loss from ~20% to ~1% Between a Microservice and a Monolith

Traced lost bills across two systems and fixed the cause.

- **Project:** bill retrieval microservice, at Liber Capital
- **Date:** 2021-12 to 2022-05
- **Role:** service owner

## Context

A Kubernetes microservice retrieved bills from Brazil's national bill service and passed
them to a legacy Django monolith.

## Problem

About 20% of bills were lost on the way, and recovering them by hand was routine work.

## What I Did

Debugged inside the Kubernetes containers, inspected the RabbitMQ message flow and
audited a Ruby connector. Also built a shared messaging package that other Python
services adopted.

## Result

The loss rate fell from roughly 20% to about 1%, so manual recovery became an exception.

## Takeaways

- When data goes missing between services, follow one message through every hop.
