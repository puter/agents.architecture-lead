---
type: Deviation
title: DEV-001 — The single source of daily data (O1) and Finance sign-off (M3) each arrive one week later; go-live unaffected
description: The single source of daily data (O1) and Finance sign-off (M3) each arrive one week later; go-live unaffected.
tags: [deviation, schedule]
x-sd-engagement: riverbend-margin
x-sd-id: DEV-001
x-sd-state: open
sources:
- id: roadmap
  resource: "project://outputs/plan/roadmap.yaml"
  title: Engagement roadmap data
  last_modified: "2027-01-15T21:40:00Z"
stale_after: "2027-02-01"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
- **What changes for the client:** The single source of daily data (O1) and Finance sign-off (M3) each arrive one week later; go-live unaffected
- **Planned → now:** M2 22 Jan → 29 Jan; M3 26 Feb → 5 Mar
- **Why:** SAP read access (DEP-02) arrived 6 Jan against a 28 Dec need-by date
- **Response:** recovering — Dashboard design starts in parallel on sample data so testing (M4) and go-live (M5) hold
- **Raised:** 8 Jan 2027 · **State:** open
- **Affects:** [O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md), [P2](../plan/phases/P2-daily-data-flowing.md), [M2](../plan/milestones/M2-daily-data-arriving-for-all-14.md), [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md), [P3](../plan/phases/P3-trusted-numbers.md), [M3](../plan/milestones/M3-finance-signs-off-that-margin-matches.md)
<!-- okf-sync:end -->
