---
type: Definition
title: Gross margin (Riverbend)
description: "How Riverbend defines margin for this engagement: sales less SAP standard cost, reconciled to SAP within 0.5%."
tags: [definition, finance, margin]
x-sd-engagement: riverbend-margin
status: draft
sources:
  - id: plan
    resource: "project://outputs/plan/project-plan.md"
    title: Project Plan, Baseline v1.0
    last_modified: "2026-12-01T17:00:00Z"
  - id: pu03
    resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
    title: "Progress Update #3"
    last_modified: "2027-01-15T20:58:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

**Margin** for this engagement is calculated from SAP standard cost, as Finance confirmed in discovery; a different basis, such as actual landed cost, would be a scope change ([A-02](../assumptions/A-02-margin-from-sap-standard-cost.md)).[^plan]

The figures are trusted when every month and branch since January 2025 matches SAP within 0.5% and the [Controller](../engagement/stakeholders/luis-ortega.md) signs off ([O2](../outcomes/O2-margin-figures-reconciled-to-sap-and.md)).[^plan]

**Open question — drop-shipped orders.** About 6% of sales are drop-shipped from suppliers; SAP records their cost but not which branch they belong to. Riverbend must decide whether a drop-ship counts toward the branch that took the order or the branch nearest the customer ([R-05](../risks/R-05-sales-cant-be-credited-to-branch.md)). Until then, branch margin shows drop-ships separately as "unassigned".[^pu03]

Draft until Finance agrees the margin definition document (D5).

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
