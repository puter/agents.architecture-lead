---
type: Assumption
title: A-02 — Margin is calculated from SAP standard cost, as Finance confirmed in discovery
description: Margin is calculated from SAP standard cost, as Finance confirmed in discovery.
tags: [assumption]
x-sd-engagement: riverbend-margin
x-sd-id: A-02
x-sd-state: open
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
stale_after: "2027-02-01"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Margin is calculated from SAP standard cost, as Finance confirmed in discovery.**

- **If it's false:** A different basis (for example actual landed cost) is a scope change
- **Outcomes affected:** [O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)
- **Revisit if:** Finance asks for landed or actual cost in reconciliation reviews
- **State:** open
- **Source:** practical-planner, gate 1; IN-001
<!-- okf-sync:end -->

The plan's dates and cost assume margin is calculated from SAP standard cost.[^plan] A different basis, such as actual landed cost, is a scope change and a change request. See [Gross margin (Riverbend)](../definitions/gross-margin.md).

[^plan]: Project Plan, Baseline v1.0
