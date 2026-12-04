---
type: Input
title: IN-004 — drop-ships.txt
description: "Email received 2027-01-12: Kim Tran's email: drop-shipped orders have no branch in SAP."
tags: [input, email]
x-sd-engagement: riverbend-margin
x-sd-id: IN-004
x-sd-state: absorbed
sources:
- id: intake
  resource: "project://outputs/intake/ledger.yaml"
  title: Intake ledger
  last_modified: "2027-01-15T21:40:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
- **What it was:** Kim Tran's email: drop-shipped orders have no branch in SAP (email, received 2027-01-12, originally `drop-ships.txt`)
- **Where it is now:** `sources/IN-004-drop-ships-no-branch.txt`
- **State:** absorbed
- **What it fed:**
  - risk: Drop-shipped orders carry no branch in SAP (~5–6% of sales) → [R-05](../risks/R-05-sales-cant-be-credited-to-branch.md)
  - question: Which branch does a drop-ship count toward? → [I-01](../issues/I-01-no-rule-yet-for-which-branch.md)
<!-- okf-sync:end -->
