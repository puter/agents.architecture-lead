---
type: Risk
title: R-05 — Some sales can't be credited to a branch
description: Some sales can't be credited to a branch.
tags: [risk]
x-sd-engagement: riverbend-margin
x-sd-id: R-05
x-sd-state: open
stale_after: "2027-02-01"
sources:
- id: raid
  resource: "project://outputs/raid.yaml"
  title: RAID register
  last_modified: "2027-01-15T21:40:00Z"
- id: pu03
  resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
  title: 'Progress Update #3'
  last_modified: "2027-01-15T20:58:00Z"
x-sd-outcomes:
- O3
x-sd-owner: Mark Ellison
x-sd-rating: medium likelihood, medium impact
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
**Some sales can't be credited to a branch.**

- **Outcomes at risk:** [O3](../outcomes/O3-branch-managers-begin-each-day-with.md)
- **Rating:** likelihood medium, impact medium
- **What we're doing:** Decision 1: Riverbend chooses the drop-ship attribution rule
- **Owner:** Mark Ellison · **State:** open
- **History:** 2027-01-12 raised (Medium): drop-ships, about 6% of sales
- **Source:** IN-004; status-2027-01-15
<!-- okf-sync:end -->

**Outcome at risk:** [O3](../outcomes/O3-branch-managers-begin-each-day-with.md)

New in Progress Update #3: drop-shipped orders (about 6% of sales) carry no branch in SAP. Riverbend is to decide the attribution rule by 22 January; otherwise drop-ships launch as 'unassigned'. See [Gross margin (Riverbend)](../definitions/gross-margin.md).[^pu03]

[^pu03]: Progress Update #3
