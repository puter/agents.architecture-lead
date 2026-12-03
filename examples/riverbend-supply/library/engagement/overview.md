---
type: Engagement
title: Riverbend Supply — Daily Margin Visibility
description: "Riverbend Supply engagement to give branch managers, Finance and sales leaders daily, trusted margin figures from SAP, live 2 April 2027."
tags: [engagement]
x-sd-engagement: riverbend-margin
x-sd-state: in-progress
stale_after: "2027-02-01"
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

# Problem

Riverbend's branch managers and sales leaders see margin only after month-end close, about ten business days after the month ends; pricing and discount decisions are made on numbers up to six weeks old, and Finance spends about four days a month building the margin report by hand from SAP exports.[^plan]

# What the engagement delivers

Six outcomes, from a single automatically refreshed source of daily sales and cost data ([O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md)) through Riverbend operating the solution itself ([O6](../outcomes/O6-riverbend-operates-and-extends-solution-independently.md)), across five phases from 1 December 2026 to go-live on 2 April 2027. See the [plan baseline](../plan/baseline.md).[^plan]

In scope: all 14 branches, sales and cost history from January 2025, a secured environment in Riverbend's own Microsoft subscription, and training. Out of scope: forecasting, inventory and purchasing reporting, changes to how SAP records data, and dedicated mobile apps.[^plan]

# Current state

As of Progress Update #3 (15 January 2027): go-live on 2 April holds; the single source of daily data and Finance sign-off on the numbers each run one week late because SAP access arrived late ([DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md)). Two client decisions are open: drop-ship branch attribution ([R-05](../risks/R-05-sales-cant-be-credited-to-branch.md)) and the Controller's review week ([R-03](../risks/R-03-controller-availability-month-end.md)).[^pu03]

# People

[Dana Whitaker](stakeholders/dana-whitaker.md) (sponsor), [Luis Ortega](stakeholders/luis-ortega.md) (margin definition and sign-off), [Mark Ellison](stakeholders/mark-ellison.md) (branch managers and sales leaders), [Priya Raman](stakeholders/priya-raman.md) (access and long-term ownership).

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
