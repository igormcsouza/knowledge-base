---
tags:

- achievements
- android
- adb
- performance

---

# Rescued a 1 GB Android TV: Swapping Down from 47% of a Core to 3%

Made an unusable TV smooth again without buying hardware.

- **Project:** home TV
- **Date:** 2026-12-25
- **Role:** diagnosis and fix

## Context

An Android 11 TV with about 1 GB of RAM.

## Problem

Constant loading and freezing that looked like a network problem.

## What I Did

Ruled out the network, found the kernel swapper eating CPU, disabled unused apps
reversibly over ADB and wrote a small replacement home screen (about 12 MB of memory).

## Result

Swapping (`kswapd0`) fell from about 47% of a core to about 3% while playing.

## Takeaways

- Measure before blaming the obvious suspect.
- See the [troubleshooting entry](../troubleshooting/android-tv-memory-starvation.md).
