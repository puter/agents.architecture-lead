---
type: Assumption
title: A-03 — Overnight refresh is enough; no one needs figures during the day
description: Overnight refresh is enough; no one needs figures during the day.
tags: [assumption]
x-sd-engagement: riverbend-margin
x-sd-id: A-03
x-sd-state: invalidated
x-sd-outcomes:
- O3
- O5
sources:
- id: raid
  resource: "project://outputs/raid.yaml"
  title: RAID register
  last_modified: "2027-01-15T21:40:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Overnight refresh is enough; no one needs figures during the day.**

- **If it's false:** Intraday figures are a different design and a change request
- **Outcomes affected:** [O3](../outcomes/O3-branch-managers-begin-each-day-with.md), [O5](../outcomes/O5-sales-leaders-answer-their-own-margin.md)
- **Revisit if:** Anyone asks for figures during the trading day
- **State:** invalidated → handled by [CR-01](../changes/CR-01-midday-refresh-for-sales-leaders.md)
- **Source:** practical-planner, gate 2
<!-- okf-sync:end -->
