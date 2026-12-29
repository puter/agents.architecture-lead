---
type: Risk
title: R-02 — Historical cost data has errors that make some months hard to reconcile
description: Historical cost data has errors that make some months hard to reconcile.
tags: [risk]
x-sd-engagement: riverbend-margin
x-sd-id: R-02
x-sd-state: open
stale_after: "2027-02-01"
sources:
- id: raid
  resource: "project://outputs/raid.yaml"
  title: RAID register
  last_modified: "2027-01-15T21:40:00Z"
- id: plan
  resource: "project://outputs/plan/project-plan.md"
  title: Project Plan, Baseline v1.0
  last_modified: "2026-12-01T17:00:00Z"
x-sd-outcomes:
- O2
x-sd-owner: Data architect
x-sd-rating: medium likelihood, medium impact
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Historical cost data has errors that make some months hard to reconcile.**

- **Outcomes at risk:** [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)
- **Rating:** likelihood medium, impact medium
- **What we're doing:** Start reconciling the oldest months first, so problems surface early
- **Owner:** Data architect · **State:** open
- **History:** 2026-12-01 raised (M/M)
- **Source:** plan
<!-- okf-sync:end -->

**Outcome at risk:** [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)

Medium likelihood, medium impact. Mitigation: reconcile the oldest months first, so problems surface early. Owner: the Example Consulting data architect.[^plan]

[^plan]: Project Plan, Baseline v1.0
