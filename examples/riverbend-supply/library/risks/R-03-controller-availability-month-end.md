---
type: Risk
title: R-03 — Controller's availability is squeezed by month-end close
description: Controller's availability is squeezed by month-end close.
tags: [risk]
x-sd-engagement: riverbend-margin
x-sd-id: R-03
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
- id: pu03
  resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
  title: 'Progress Update #3'
  last_modified: "2027-01-15T20:58:00Z"
x-sd-outcomes:
- O2
x-sd-owner: Jordan Ames
x-sd-rating: high likelihood, medium impact
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Controller's availability is squeezed by month-end close.**

- **Outcomes at risk:** [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)
- **Rating:** likelihood high, impact medium
- **What we're doing:** Ask Luis now whether he can review in the week of 1 March (Decision 2)
- **Owner:** Jordan Ames · **State:** open
- **History:** 2026-12-01 raised (L/M); 2027-01-08 rating (Low → High): M3 now falls in February close week
- **Source:** plan
<!-- okf-sync:end -->

**Outcome at risk:** [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)

Raised from low to high in Progress Update #3: Finance sign-off (M3) now falls on 5 March, in February close week. A decision is requested of Luis Ortega by 22 January; if that week fails, sign-off moves to 12 March.[^pu03]

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
