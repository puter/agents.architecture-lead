---
byline: "Prepared for: Riverbend Supply Co.  ·  Prepared by: Jordan Ames, Example Consulting  ·  Issued 15 January 2027"
title: "Progress Update #3 — Daily Margin Visibility"
subtitle: "Reporting period 19 December 2026 – 15 January 2027 (covers the holidays; the 1 January update was skipped as agreed). Reported against Baseline v1.0, approved 1 December 2026."
footer_title: "Riverbend Supply — Progress Update #3 (worked example)"
---

## 1. At a Glance

![](strip-2027-01-15.png)

**Overall: 🟡 At risk.** Go-live on **2 April is on track**. Two earlier steps are running one week behind because SAP access arrived late: daily data for every branch (now **29 January**) and Finance's sign-off on the numbers (now **5 March**).

- **You can now…** nothing your teams use day to day yet. Behind the scenes, yesterday's sales and cost data now arrives automatically every morning for **11 of your 14 branches**, with history back to January 2025.
- **Coming next:** the same for the last three branches by **29 January** — then we start proving the numbers match SAP.
- **Changed since the plan:** daily data and Finance sign-off each move one week (DEV-001); the dashboard build starts a week later but testing still begins 19 March (DEV-002).
- **We need from you:** two decisions by **22 January** — how to credit drop-shipped orders to a branch, and whether Luis can review the numbers during February close or the following week. Details in Section 5.

| | Status | In a sentence |
|---|---|---|
| Schedule | 🟡 | Two milestones a week late; go-live and dashboard testing dates hold. |
| What you're getting | 🟢 | Everything in the plan is still coming — but see the drop-ship decision, which keeps it that way. |
| Budget | 🟢 | 318 hours spent, within the 300–360 planned by now; total still expected within 760–940. |

---

## 2. Outcomes — Where You Stand

| ID | Outcome | Planned | Now expected | Status | What it means for you right now |
|----|---------|---------|--------------|--------|---------------------------------|
| O1 | A single, automatically refreshed source of daily sales and cost data for every branch | 22 Jan | 29 Jan | 🟡 Later than planned | In place for 11 of 14 branches — no manual SAP exports needed for those branches. The last three follow by 29 January. |
| O2 | Margin figures reconciled to SAP and trusted by Finance as the source of truth | 26 Feb | 5 Mar | 🟡 Later than planned | Reconciliation starts 1 February. Early spot checks on December match SAP to the dollar for the 11 live branches. |
| O3 | Branch managers begin each day with the previous day's sales and margin for their branch | 2 Apr | 2 Apr | 🔵 In progress | Design sessions with the three pilot managers are booked for 27 January and 3 February. |
| O4 | Finance produces the monthly margin report in under a day | 2 Apr | 2 Apr | ⚪ Not started | Builds on O2; April's month-end will be the first produced this way. |
| O5 | Sales leaders answer their own margin questions without waiting for a report | 2 Apr | 2 Apr | 🔵 In progress | Mark's top ten questions are collected and will shape the self-service view. |
| O6 | Riverbend operates and extends the solution independently | 2 Apr | 2 Apr | ⚪ Not started | Handover training is scheduled from 22 March. |

---

## 3. What Has Changed From the Plan

> [!WARNING] DEV-001 — Daily data and Finance sign-off each arrive one week later; go-live unaffected  ·  NEW (flagged by email 8 Jan)
> - **What changes for you:** the single source of daily data for every branch (O1) moves from 22 to **29 January**. Finance's sign-off that the numbers can be trusted (M3) moves from 26 February to **5 March**. **Go-live on 2 April does not move.**
> - **Why:** the project team's read-only access to SAP arrived on 6 January rather than the 28 December we planned for. The request was submitted on 2 December but its approval was held over the holiday change freeze. We couldn't start bringing in data without it, so everything that depends on that data shifted by the same week.
> - **What we're doing:** recovering the week before go-live. We've moved dashboard design earlier, running it alongside the reconciliation work using sample data, so the dashboards are ready for testing on the original date. We'll confirm on 5 February whether the recovery is holding.
> - **Affects:** O1, O2 · P2, P3 · M2, M3

> [!WARNING] DEV-002 — Dashboard build starts one week later; testing date unaffected  ·  NEW
> - **What changes for you:** nothing you'll notice. Building the dashboards starts on 8 March instead of 1 March, but managers and sales leaders still begin testing on **19 March** (M4).
> - **Why:** knock-on from DEV-001.
> - **What we're doing:** absorbed — design moves earlier (see above), so the build itself is shorter.
> - **Affects:** P4

| ID | What changes for you | Affects | Planned → Now | Response | Status |
|----|----------------------|---------|---------------|----------|--------|
| DEV-001 | Single source of daily data and Finance sign-off a week later; go-live holds | O1, O2, M2, M3 | M2 22 Jan → 29 Jan; M3 26 Feb → 5 Mar | Recovering | New |
| DEV-002 | Dashboard build starts later; testing date holds | P4 | Build start 1 Mar → 8 Mar | Absorbed | New |

---

## 4. Milestones

| ID | What's true for you | Planned | Expected / Actual | Variance | Status | Change |
|----|---------------------|---------|-------------------|----------|--------|--------|
| M1 | Environment secured; plan approved | 18 Dec 2026 | 18 Dec 2026 (actual) | — | ✅ Complete | — |
| M2 | Daily data arriving for all 14 branches | 22 Jan 2027 | 29 Jan 2027 | +7 days | 🟡 Later than planned | DEV-001 |
| M3 | Finance signs off that margin matches SAP | 26 Feb 2027 | 5 Mar 2027 | +7 days | 🟡 Later than planned | DEV-001 |
| M4 | Managers and sales leaders testing their dashboards | 19 Mar 2027 | 19 Mar 2027 | — | ⚪ Not started | — |
| M5 | Live for all branches; Riverbend team running it | 2 Apr 2027 | 2 Apr 2027 | — | ⚪ Not started | — |

---

## 5. Decisions and Actions We Need From You

| # | Decision / action | Why it matters | Needed by | Who |
|---|-------------------|----------------|-----------|-----|
| 1 | **How should a drop-shipped order count toward branch margin?** Options: (a) the branch that took the order, or (b) the branch nearest the customer. | About 6% of sales are drop-shipped straight from suppliers. SAP records what they cost, but not which branch they belong to — so until we have a rule, branch managers' margin would leave those sales out. Either rule is straightforward to apply; this is a business choice about how branches are measured. Without a decision, branch managers' daily view (O3) would launch with drop-ships shown separately as "unassigned." | 22 Jan | Mark Ellison, with Dana Whitaker |
| 2 | **Can Luis review the reconciliation during the week of 1 March?** | Finance sign-off (M3) now falls on 5 March — the same week as February month-end close. If that week won't work, sign-off moves to 12 March. Go-live still holds either way, but with only three weeks' margin instead of four. | 22 Jan | Luis Ortega |

- **Change request awaiting your decision — CR-01, midday refresh for sales leaders** (sent with this update; decision by **29 January**). Mark asked for the morning's sales and margin by early afternoon. We recommend adding it three weeks after go-live, which moves no date in the plan and adds 40–64 hours.

---

## 6. This Period and Next

**This period**
- **O1 Single source of daily data** — SAP access arrived 6 January. Since then, yesterday's sales and cost data has arrived automatically each morning for 11 branches, with every day since January 2025 loaded. The remaining three branches (Dayton North, Springfield and Xenia) were added to SAP after an acquisition and keep their records separately, so they need a second connection; that's in progress.
- **O2 Trusted margin figures** — early spot check: December sales for the 11 live branches match SAP's own sales report to the dollar.
- **O3 / O5 Branch managers' daily view and sales self-service** — pilot managers confirmed (Kim Tran, Hamilton; Rob Feld, Middletown; Ana Diaz, Fairborn). Mark's top ten sales questions collected.
- **Delivered / accepted:** D1 (secured environment) accepted by Priya on 18 Dec; D2 (project plan) approved 1 Dec.

**Next period (to 29 January)**
- Daily data live for all 14 branches (M2, 29 Jan).
- Reconciliation starts with the oldest months, so any history problems surface early.
- First dashboard design session with the pilot managers — **27 January, 10:00, Hamilton branch**.
- Drop-ship rule applied, once decided.

---

## 7. Risks to Watch

| ID | What could affect an outcome | Outcome | Change this period | Rating | What we're doing | Owner |
|----|-------------------------------|------------|--------------------|--------|------------------|-------|
| R-01 | SAP access delayed over holidays | O1, O2 | **Happened** — now tracked as DEV-001; risk closed | — | See DEV-001 | Jordan Ames |
| R-03 | Controller's availability squeezed by month-end close | O2 | **Raised** — M3 now falls in February close week | Low → High | Decision 2 above | Jordan Ames |
| R-05 | Some sales can't be credited to a branch | O3 | **New** — drop-ships, ~6% of sales | Medium | Decision 1 above | Mark Ellison |

---

## 8. Budget

- **Spent to date:** 318 hours, against 300–360 planned by this point.
- **Expected total:** 760–940 hours — unchanged. Recovering DEV-001 means doing some work in a different order, not doing more work.
- **No budget deviations.**

---

## Appendix

**Detail for Riverbend IT** *(requested by Priya)*
- The three remaining branches sit in a separate SAP company code (2000) and need their own extract configuration; the first 11 are in company code 1000.
- Drop-ship billing documents carry no plant on the item line, which is why branch can't be derived from the record itself.
- The daily refresh completes by 5:30 a.m. on average (latest so far: 6:10 a.m.), leaving comfortable room before the 7:00 a.m. target.

**Deviation history**

| ID | Raised | Summary | Outcome |
|----|--------|---------|---------|
| DEV-001 | 8 Jan 2027 | SAP access late; O1 and M3 one week later | Open — recovering |
| DEV-002 | 15 Jan 2027 | Dashboard build starts one week later | Open — absorbed |

**Baseline history**

| Version | Date | Change request | What changed for you | Approved by |
|---------|------|----------------|----------------------|-------------|
| Baseline v1.0 | 1 Dec 2026 | — | Initial approved plan | Dana Whitaker |

> [!NOTE] WORKED EXAMPLE — FICTIONAL CLIENT
> Riverbend Supply Co., its people and all figures are invented. This update reports against the worked-example project plan and shows what a finished progress update built from the architecture-lead plugin's progress-update blueprint looks like in the Word template.
