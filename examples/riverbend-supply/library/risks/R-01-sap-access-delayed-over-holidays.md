---
type: Risk
title: R-01 — SAP access takes longer than expected to approve over the holidays
description: SAP access takes longer than expected to approve over the holidays.
tags: [risk]
x-sd-engagement: riverbend-margin
x-sd-id: R-01
x-sd-state: happened
sources:
- id: raid
  resource: "project://outputs/raid.yaml"
  title: RAID register
  last_modified: "2027-01-15T21:40:00Z"
- id: plan
  resource: "project://outputs/plan/project-plan.md"
  title: Project Plan, Baseline v1.0
  last_modified: "2026-12-01T17:00:00Z"
- id: pu03
  resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
  title: 'Progress Update #3'
  last_modified: "2027-01-15T20:58:00Z"
x-sd-outcomes:
- O1
- O2
x-sd-owner: Jordan Ames
x-sd-rating: medium likelihood, high impact
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**SAP access takes longer than expected to approve over the holidays.**

- **Outcomes at risk:** [O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md), [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)
- **Rating:** likelihood medium, impact high
- **What we're doing:** Access request submitted 2 Dec, before the holiday freeze; weekly check-in with Priya
- **Owner:** Jordan Ames · **State:** happened → [DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md)
- **History:** 2026-12-01 raised (M/H); 2027-01-08 happened: now tracked as DEV-001; risk closed
- **Source:** plan; freeze dates from IN-002
<!-- okf-sync:end -->

**Outcome at risk:** [O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md), [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)

Happened: access arrived on 6 January against a 28 December need-by date, and is now tracked as [DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md). Closed as a risk.[^pu03]

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
