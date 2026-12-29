---
byline: "Prepared for: Riverbend Supply Co.  ·  Prepared by: Jordan Ames, Example Consulting  ·  Issued 15 January 2027"
title: "Change Request CR-01 — Midday Refresh for Sales Leaders"
subtitle: "Mark Ellison asked for sales and margin figures refreshed at midday on trading days. This request sets out the options; we need a decision by 29 January."
footer_title: "Riverbend Supply — Change Request CR-01 (worked example)"
doc_control:
  Change request: "CR-01"
  Status: "Submitted for decision"
  Raised: "15 January 2027"
  Decision needed by: "29 January 2027"
  Reported against: "Baseline v1.0, approved 1 December 2026"
  Related: "Assumption A-03 (overnight refresh is enough); outcome O5"
---

## 1. The Decision We Need

**Do you want sales leaders to see sales and margin refreshed at midday, and if so, before go-live (go-live moves one week) or straight after it (no date moves)?** We need your answer by **29 January** so dashboard testing can be planned around it; without a decision we continue with the overnight refresh in the approved plan.

## 2. What Changes for You

> [!WARNING] If you approve the recommended option (B), no date in the plan moves
> - **Sales leaders** (O5) can see the morning's sales and margin by 1:00 p.m. on trading days, from **23 April**, three weeks after go-live. Until then they work from the previous day's figures, as planned.
> - **Go-live on 2 April, dashboard testing on 19 March and Finance's sign-off are unchanged.**
> - The project grows by **40–64 hours** (within a new total of 800–1,004 hours), and platform running cost rises by an estimated $150–$250 a month *(illustrative)*.

If you choose option A instead, the midday refresh is live at go-live, but testing moves from 19 to **26 March** and go-live from 2 to **9 April**.

**Not affected under any option:** the single source of daily data (O1), Finance's trusted margin figures (O2), branch managers' daily view (O3), Finance's monthly report (O4), and Riverbend running the solution independently (O6).

## 3. Why

<!-- source: IN-005 (Mark Ellison's request, 13 Jan); RAID A-03 -->
On 13 January Mark Ellison asked whether sales leaders could see the morning's sales before afternoon pricing calls with key accounts. The approved plan assumed an overnight refresh was enough and that no one needed figures during the day (assumption **A-03**, Section 8 of the plan). That assumption no longer holds, so the plan said it would come back to you as a change request.

A midday refresh needs a second daily load from SAP and a check that the morning's figures are complete before sales leaders see them. It doesn't change how figures are reconciled or what branch managers see.

## 4. Options

| Option | What you get | Dates | Effort and cost | Best if… |
|--------|--------------|-------|-----------------|----------|
| A — Midday refresh at go-live | Sales leaders see the morning's figures from day one | Testing 19 → 26 Mar; go-live 2 → 9 Apr | +40–64 hours; +$150–$250 a month running cost | A week's later go-live matters less than having midday figures from the start |
| **B — Midday refresh three weeks after go-live (recommended)** | The same, from 23 April | No date in the plan moves | +40–64 hours; +$150–$250 a month from April | You want go-live to hold and can wait three weeks for midday figures |
| Don't approve | Overnight refresh only, as planned | No change | No change | Previous-day figures are enough for pricing calls |

**We recommend option B.** It keeps every date you approved, and it adds the midday refresh once the overnight one has run cleanly for three weeks, which is the safer order.

## 5. Impact

**Scope.** Adds a midday refresh of sales and margin for sales leaders' views (part of O5) on trading days. Branch managers' views stay daily. Reconciliation rules are unchanged.

**Effort** (delta against the approved estimate; medium confidence):

| Role | Extra hours |
|------|-------------|
| Data engineer | 24 – 40 |
| BI developer | 8 – 12 |
| Project management and testing | 8 – 12 |
| **Total** | **40 – 64** (new project total 800 – 1,004, against 760 – 940) |

**Schedule** if option A is chosen (option B moves no date; the midday refresh lands 23 April, after go-live):

| ID | What's true for you | Baseline | Now expected | If approved | Change vs baseline |
|----|---------------------|----------|--------------|-------------|--------------------|
| P4 | Dashboards & self-service | 1 Mar 2027 – 19 Mar 2027 | 8 Mar 2027 – 19 Mar 2027 | 8 Mar 2027 – 26 Mar 2027 | end +7 days |
| P5 | Go-live & handover | 22 Mar 2027 – 2 Apr 2027 | 22 Mar 2027 – 2 Apr 2027 | 29 Mar 2027 – 9 Apr 2027 | end +7 days |
| M4 | Managers and sales leaders testing their dashboards | 19 Mar 2027 | 19 Mar 2027 | 26 Mar 2027 | +7 days |
| M5 | Live for all branches; Riverbend team running it | 2 Apr 2027 | 2 Apr 2027 | 9 Apr 2027 | +7 days |

Not affected: M1, M2, M3.

![Roadmap if option A is approved, against the approved baseline](cr-01-roadmap.png)

**Cost.** Time and materials at the rates in the SOW. Approving either A or B raises the not-to-exceed from 940 to 1,004 hours.

**Risks.** Adds one: on days SAP's morning posting runs late, the midday figures could be incomplete. We'd show sales leaders the time the figures were last complete, so they never mistake a partial morning for a full one.

## 6. Sign-off

Approving option A re-baselines the plan to **v1.1** with the dates above. Approving option B re-baselines it to **v1.1** with the added work and hours and no date changes. Either way, we'll report progress against the new baseline, with v1.0 still visible.

| Name | Role | Decision (approve option A / approve option B / reject / defer) | Date |
|------|------|------------------------------------------------------------------|------|
| Dana Whitaker | Chief Financial Officer, client sponsor | | |
| Jordan Ames | Engagement Lead, Example Consulting | | |

> [!NOTE] WORKED EXAMPLE — FICTIONAL CLIENT
> Riverbend Supply Co., its people and all figures are invented. This change request shows what a finished CR built from the architecture-lead plugin's change-request blueprint looks like in the Word template.
