---
tags:

- achievements
- python
- pdf
- text-extraction

---

# Read-Aloud Cleanup: 127 Split Words and 26 Leaked Headers Down to Zero

Fixed PDF extraction defects that could be heard in the audio.

- **Project:** Bookloud, an app that reads PDFs aloud
- **Date:** 2026-12
- **Role:** developer

## Context

The app extracts text from uploaded PDFs and turns it into speech.

## Problem

Page headers and watermarks landed in the middle of sentences, words were split at
Unicode hyphens and code blocks were out of place.

## What I Did

Rejoined split words while keeping real compounds, dropped running headers, footers and
rotated text, and fixed the reading order for single-column pages. No new dependency.

## Result

Compared before and after on six real PDFs: in two book chapters, 127 split words and 26
leaked headers went to zero.

## Takeaways

- Listening to the output finds defects that text-level tests miss.
- Compare before and after on real documents, not only on fixtures.
