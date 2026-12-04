---
type: Input
title: IN-005 — midday numbers for sales.txt
description: "Email received 2027-01-13: Mark Ellison's request for midday sales figures."
tags: [input, email]
x-sd-engagement: riverbend-margin
x-sd-id: IN-005
x-sd-state: absorbed
sources:
- id: intake
  resource: "project://outputs/intake/ledger.yaml"
  title: Intake ledger
  last_modified: "2027-01-15T21:40:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
- **What it was:** Mark Ellison's request for midday sales figures (email, received 2027-01-13, originally `midday numbers for sales.txt`)
- **Where it is now:** `sources/IN-005-midday-numbers-for-sales.txt`
- **State:** absorbed
- **What it fed:**
  - requirement: Sales leaders want the morning's figures by early afternoon → [CR-01](../changes/CR-01-midday-refresh-for-sales-leaders.md)
  - assumption: Overnight refresh no longer enough → [A-03](../assumptions/A-03-overnight-refresh-is-enough-no-one.md)
<!-- okf-sync:end -->
