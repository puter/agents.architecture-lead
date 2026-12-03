---
type: Assumption
title: A-01 — SAP is the only source of sales and cost — online orders already flow into SAP
description: SAP is the only source of sales and cost — online orders already flow into SAP.
tags: [assumption]
x-sd-engagement: riverbend-margin
x-sd-id: A-01
x-sd-state: holding
x-sd-outcomes:
- O1
sources:
- id: raid
  resource: "project://outputs/raid.yaml"
  title: RAID register
  last_modified: "2027-01-15T21:40:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**SAP is the only source of sales and cost — online orders already flow into SAP.**

- **If it's false:** Each extra source adds about 1–2 weeks to O1
- **Outcomes affected:** [O1](../outcomes/O1-single-automatically-refreshed-source-of-daily.md)
- **Revisit if:** Any order channel found that does not post to SAP
- **State:** holding
- **Source:** practical-planner, gate 1; IN-001
<!-- okf-sync:end -->
