---
type: Dependency
title: DEP-02 — Read-only SAP access
description: "Riverbend IT provides: Read-only SAP access."
tags: [dependency]
x-sd-engagement: riverbend-margin
x-sd-id: DEP-02
x-sd-state: met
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
- M2
- M3
x-sd-owner: Riverbend IT
x-sd-need-by: "2026-12-28"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Riverbend IT provides: Read-only SAP access.**

- **Unlocks:** [O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md), [M2](../plan/milestones/M2-daily-data-arriving-for-all-14.md), [M3](../plan/milestones/M3-finance-signs-off-that-margin-matches.md)
- **Needed by:** 28 Dec 2026 · **Met:** 6 Jan 2027 · **State:** met
- **If late:** The single source of daily data (O1) and Finance sign-off (M3) shift day for day
- **Caused:** [DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md)
- **Source:** plan; met per IN-003
<!-- okf-sync:end -->

Needed by 28 December 2026 for the single source of daily data ([O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md)) and everything after it.[^plan] Met on 6 January 2027, six business days late, which caused [DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md).[^pu03]

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
