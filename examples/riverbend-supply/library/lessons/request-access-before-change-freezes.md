---
type: Lesson Learned
title: Request system access well before holiday change freezes
description: "SAP access requested on 2 December was held over the client's holiday change freeze and arrived nine days late, costing a week on two milestones."
tags: [lesson, access, scheduling]
x-sd-engagement: riverbend-margin
status: draft
sources:
  - id: pu03
    resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
    title: "Progress Update #3"
    last_modified: "2027-01-15T20:58:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

**What happened.** The read-only SAP access request went in on 2 December, ahead of its 28 December need-by date, but its approval was held over the holiday change freeze; access arrived on 6 January.[^pu03] The single source of daily data and Finance sign-off each moved one week ([DEV-001](../changes/DEV-001-single-source-of-daily-data-o1.md)); go-live was protected by moving dashboard design earlier.

**For next time.** Ask the client for its change-freeze calendar in discovery, and treat any access request that would need approval during a freeze as due before the freeze starts — then track it as a dependency with that earlier date.

Draft: a lesson drawn by the librarian from one deviation; confirm or refine it at the engagement retrospective.

[^pu03]: Progress Update #3
