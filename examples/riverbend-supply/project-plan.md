---
byline: "Prepared for: Riverbend Supply Co."
title: "Project Plan — Daily Margin Visibility"
subtitle: "The outcomes Riverbend will gain, when they arrive, what they cost, and how we will report progress against this plan."
footer_title: "Riverbend Supply — Project Plan, Baseline v1.0 (worked example)"
doc_control:
  Version: "Baseline v1.0"
  Status: "Approved 1 December 2026 by Dana Whitaker, CFO"
  Prepared by: "Jordan Ames, Engagement Lead, Example Consulting"
  Client sponsor: "Dana Whitaker, Chief Financial Officer"
  Distribution: "Dana Whitaker; Luis Ortega (Controller); Mark Ellison (VP Sales); Priya Raman (IT Manager); Example Consulting project team"
---

## 1. Executive Summary

<!-- source: IN-001 -->
**The problem.** Riverbend's branch managers and sales leaders see margin only after month-end close — about ten business days after the month ends. Pricing and discount decisions are being made on numbers up to six weeks old, and three people in Finance spend roughly four days every month building the margin report by hand from SAP exports.

**What changes for you.** Six outcomes, detailed in Section 2:
- Riverbend has a **single, automatically refreshed source** of daily sales and cost data for every branch.
- Riverbend's **margin figures are reconciled to SAP** and trusted by Finance as the source of truth.
- **Branch managers** begin each day with the previous day's sales and margin for their branch.
- **Finance** produces the monthly margin report in under a day.
- **Sales leaders** answer their own margin questions without waiting for a report.
- **Riverbend** operates and extends the solution independently.

**When you'll see it.** Daily sales and cost data starts arriving automatically from late January. Finance signs off that the numbers can be trusted by the end of February. Branch managers and sales leaders test their dashboards in mid-March, and the solution goes live for all 14 branches on **2 April 2027** — about 18 weeks from today.

**What we need from you.** Three things matter most: SAP read access for the project team by **28 December**; two short reconciliation reviews and a sign-off from the Controller in **late February**; and three branch managers for a testing week in **mid-March**. The roadmap in Section 4 shows the whole picture on one page.

---

## 2. Outcomes

What Riverbend will be able to do once we've delivered, how you'll know, and when.

| ID | Outcome — what you will be able to do | Who benefits | How you'll know | Delivered in | Available from |
|----|----------------------------------------|--------------|-----------------|--------------|----------------|
| O1 | Riverbend has a single, automatically refreshed source of daily sales and cost data for every branch — manual SAP exports stop | Finance; Riverbend IT | Each morning, the previous day's invoices are in place for all 14 branches, with history back to January 2025 | P2 | 22 Jan 2027 |
| O2 | Riverbend's margin figures are reconciled to SAP and trusted by Finance as the source of truth | Finance; leadership | Every month and branch since January 2025 matches SAP within 0.5%; the Controller signs off | P3 | 26 Feb 2027 |
| O3 | Branch managers begin each day with the previous day's sales and margin for their branch | 14 branch managers | Newest margin figures a manager can see: today up to 6 weeks old → the previous day's, by 7:00 a.m. | P4–P5 | 2 Apr 2027 (pilot testing from 19 Mar) |
| O4 | Finance produces the monthly margin report in under a day | Finance | Effort per month-end: today about 4 days × 3 people → under 1 day, 1 person, from April's close | P3–P5 | 2 Apr 2027 |
| O5 | Sales leaders answer their own margin questions — by customer, product or branch — without waiting for a report | Sales leadership | Ad-hoc margin report requests to Finance: today about 25 a month → fewer than 5, 60 days after go-live | P4–P5 | 2 Apr 2027 (pilot testing from 19 Mar) |
| O6 | Riverbend operates and extends the solution independently | Riverbend IT | Riverbend IT runs daily operations and makes a first change unaided within 30 days of handover | P5 | 2 Apr 2027 |

---

## 3. Scope

**In scope**
- Outcomes O1–O6 above, for all 14 branches.
- Sales and cost history back to 1 January 2025, so managers can compare against last year from day one.
- Secure setup of the environment in Riverbend's existing Microsoft subscription, with access limited so each branch manager sees only their own branch.
- Training for branch managers, sales leaders, Finance and Riverbend IT.

**Out of scope**
- Forecasting or planning future margin.
- Inventory, purchasing and supplier performance reporting.
- Changes to how SAP records sales or costs.
- Mobile-app versions of the dashboards (the dashboards will work in a phone browser, but no dedicated app).

**Deferred — candidates for a follow-on**
- **Inventory turns by branch** — Mark Ellison's top request after margin; best picked up once managers are using the margin dashboard daily, so it lands in a tool they already trust.
- **Customer-level profitability including freight** — depends on freight costs being recorded against orders, which they currently aren't.

---

## 4. Roadmap

![Roadmap — Baseline v1.0, approved 1 December 2026](roadmap-baseline.png)

**Read-across.** We spend the first three weeks setting up a secure environment and confirming the plan — nothing new is visible yet, but it makes everything after it safe and fast. From **late January**, yesterday's sales and cost data arrives automatically every morning. Through February we prove the numbers match SAP, ending with Finance's sign-off on **26 February**. In **March** we build the dashboards with a small group of branch managers and sales leaders, who test them from **19 March**. On **2 April** it goes live for every branch and Riverbend IT takes over day-to-day running.

| Milestone | What's true for you | Baseline date |
|-----------|---------------------|---------------|
| M1 | Environment secured; plan approved | 18 Dec 2026 |
| M2 | Daily data arriving for all 14 branches | 22 Jan 2027 |
| M3 | Finance signs off that margin matches SAP | 26 Feb 2027 |
| M4 | Managers and sales leaders testing their dashboards | 19 Mar 2027 |
| M5 | Live for all branches; Riverbend team running it | 2 Apr 2027 |

---

## 5. Phases

### P1 — Secure foundation
- **Outcome delivered:** none yet — this is enabling work. This phase sets up the environment securely in your Microsoft subscription and confirms the plan, so the following phases can move quickly without revisiting security or access.
- **Dates:** 1 – 18 December 2026
- **What we'll do:** set up the environment and access controls with Riverbend IT; confirm the margin definition with Finance; agree the dashboard audience and pilot group; finalise this plan.
- **What it depends on:** Riverbend IT creating project accounts by 4 December (DEP-01).
- **Deliverables:** D1 — Secured environment; D2 — Approved project plan.
- **Milestone:** M1 — Environment secured; plan approved.
- **How you'll know it's done:** Priya confirms access is set up as agreed; Dana approves this plan.
- **Your involvement:** Priya Raman, ~6 hours; Luis Ortega, one 1-hour session on the margin definition; Dana Whitaker, plan review.

### P2 — Daily data flowing
- **Outcome delivered:** **O1** — Riverbend has a single, automatically refreshed source of daily sales and cost data for every branch, with history back to January 2025. Manual SAP exports stop.
- **Dates:** 21 December 2026 – 22 January 2027
- **What we'll do:** connect to SAP with read-only access; bring in sales and cost history; set up the automatic overnight refresh; add checks that alert us if a night's data is incomplete.
- **What it depends on:** read-only access to SAP for the project team by 28 December (DEP-02). Without it, the daily data cannot start — this is the single most important date in the plan for Riverbend.
- **Deliverables:** D3 — Automated daily data feed with history.
- **Milestone:** M2 — Daily data arriving for all 14 branches.
- **How you'll know it's done:** for five consecutive business days, each morning's data shows the previous day's invoices for every branch.
- **Your involvement:** Priya Raman, ~4 hours (access and a walkthrough of SAP's structure).

### P3 — Trusted numbers
- **Outcome delivered:** **O2** — Riverbend's margin figures are reconciled to SAP, branch by branch and month by month, and Finance has signed off on them as the source of truth.
- **Dates:** 25 January – 26 February 2027
- **What we'll do:** calculate margin exactly as Finance defines it; reconcile every month since January 2025 against SAP's own reports; investigate and resolve every difference larger than 0.5%; document the definition so everyone uses the same one.
- **What it depends on:** two 2-hour reconciliation reviews with Luis Ortega (weeks of 15 and 22 February) and his sign-off (DEP-03).
- **Deliverables:** D4 — Reconciliation pack; D5 — Margin definition document.
- **Milestone:** M3 — Finance signs off that margin matches SAP.
- **How you'll know it's done:** every month and branch reconciles to SAP within 0.5%, and Luis signs the reconciliation pack.
- **Your involvement:** Luis Ortega, ~6 hours; a Finance analyst, ~8 hours.

### P4 — Dashboards and self-service
- **Outcomes advanced:** **O3** and **O5** are ready for the pilot group to test with real data — branch managers' daily view of sales and margin, and sales leaders' self-service analysis — ahead of go-live.
- **Dates:** 1 – 19 March 2027
- **What we'll do:** design both dashboards with three pilot branch managers and Mark Ellison; build them in Power BI; restrict each manager to their own branch; run a week of testing with the pilot group.
- **What it depends on:** three branch managers available for two 1-hour design sessions and the 15–19 March testing week (DEP-04).
- **Deliverables:** D6 — Branch performance dashboard; D7 — Sales margin self-service view.
- **Milestone:** M4 — Managers and sales leaders testing their dashboards.
- **How you'll know it's done:** the pilot group confirms the dashboards answer their top questions and the numbers match what they expect.
- **Your involvement:** three branch managers, ~5 hours each; Mark Ellison, ~4 hours.

### P5 — Go-live and handover
- **Outcomes delivered:** **O3** and **O5** for every branch and sales leader; **O4**, as Finance produces April's margin report from the trusted figures; and **O6**, with Riverbend IT operating the solution and making changes without us.
- **Dates:** 22 March – 2 April 2027
- **What we'll do:** roll out to all branch managers and sales leaders with short training sessions; train Riverbend IT on running, monitoring and changing the solution; hand over runbooks; provide two weeks of support after go-live.
- **What it depends on:** Priya plus one IT colleague, ~12 hours each for handover training (DEP-05).
- **Deliverables:** D8 — Trained users; D9 — Operations runbook and handover.
- **Milestone:** M5 — Live for all branches; Riverbend team running it.
- **How you'll know it's done:** all 14 branch managers can log in and see their branch; Riverbend IT has handled a full week of daily operation with Example Consulting only observing.
- **Your involvement:** all branch managers, a 45-minute session each; Priya and colleague as above.

---

## 6. Milestones and Deliverables

**Milestones**

| ID | What's true for you | Phase | Baseline date | Your sign-off? |
|----|---------------------|-------|---------------|----------------|
| M1 | Environment secured; plan approved | P1 | 18 Dec 2026 | Yes — Dana Whitaker |
| M2 | Daily data arriving for all 14 branches | P2 | 22 Jan 2027 | No |
| M3 | Finance signs off that margin matches SAP | P3 | 26 Feb 2027 | Yes — Luis Ortega |
| M4 | Managers and sales leaders testing their dashboards | P4 | 19 Mar 2027 | Yes — Mark Ellison |
| M5 | Live for all branches; Riverbend team running it | P5 | 2 Apr 2027 | Yes — Dana Whitaker |

**Deliverables**

| ID | Deliverable | What it lets you do | Phase | Accepted when… | Accepted by |
|----|-------------|---------------------|-------|----------------|-------------|
| D1 | Secured environment | Hold Riverbend's data safely, with access you control | P1 | Access matches the agreed design | Priya Raman |
| D2 | Approved project plan | Hold us to dates, scope and cost | P1 | Signed | Dana Whitaker |
| D3 | Automated daily data feed | Stop exporting from SAP by hand | P2 | Five clean consecutive mornings | Priya Raman |
| D4 | Reconciliation pack | Trust the numbers, and show auditors why | P3 | All months within 0.5% | Luis Ortega |
| D5 | Margin definition document | Make sure everyone means the same thing by "margin" | P3 | Finance agrees the wording | Luis Ortega |
| D6 | Branch performance dashboard | See yesterday's sales and margin for your branch every morning | P4 | Pilot managers confirm it meets their needs | Mark Ellison |
| D7 | Sales margin self-service view | Answer margin questions by customer, product or branch yourself | P4 | Sales leaders confirm it meets their needs | Mark Ellison |
| D8 | Trained users | Use the dashboards confidently from day one | P5 | All managers trained | Mark Ellison |
| D9 | Operations runbook and handover | Run and change the solution without Example Consulting | P5 | Riverbend IT completes a week of operation | Priya Raman |

---

## 7. Roles, Responsibilities, and What We Need From You

**Team**

| Riverbend | | Example Consulting | |
|---|---|---|---|
| Dana Whitaker | Sponsor; approves plan and go-live | Jordan Ames | Engagement lead and project manager |
| Luis Ortega | Owns the margin definition; signs off the numbers | Data architect | Overall design; reconciliation |
| Mark Ellison | Represents branch managers and sales leaders | Data engineer | Daily data feed |
| Priya Raman | Access, security and long-term ownership | BI developer | Dashboards and training |

**Decisions and sign-offs**

| Decision / sign-off | Example Consulting | Dana | Luis | Mark | Priya |
|---------------------|-----------|------|------|------|-------|
| Plan and any change requests | R | A | C | C | C |
| Margin definition | C | I | A | C | I |
| Numbers are trustworthy (M3) | R | I | A | I | I |
| Dashboards meet needs (M4) | R | I | C | A | I |
| Go-live (M5) | R | A | C | C | C |
| Ready to operate | R | I | I | I | A |

*R = does the work, A = makes the call, C = consulted, I = kept informed.*

**What we need from you**

| What | From | Needed by | What it unlocks |
|------|------|-----------|-----------------|
| Project accounts in your Microsoft environment | Priya | 4 Dec 2026 | Everything — P1 can't finish without it |
| Read-only SAP access for the project team | Priya | 28 Dec 2026 | The single source of daily data (O1), and everything after it |
| Two reconciliation reviews and sign-off | Luis | 15–26 Feb 2027 | Finance sign-off (M3) |
| Three pilot branch managers | Mark | Design sessions early March; testing 15–19 Mar | Dashboards that fit how managers work (M4) |
| Two IT staff for handover | Priya | 22 Mar – 2 Apr 2027 | Riverbend operating it independently (O6) |

---

## 8. Assumptions and Dependencies

*These dates hold if…*

| ID | Type | This plan assumes / depends on… | Needed by | If it doesn't hold… |
|----|------|----------------------------------|-----------|---------------------|
| A-01 | Assumption | SAP is the only source of sales and cost — online orders already flow into SAP | — | Each extra source adds ~1–2 weeks to O1 |
| A-02 | Assumption | Margin is calculated from SAP standard cost, as Finance confirmed in discovery | — | A different basis (e.g. actual landed cost) is a scope change |
| A-03 | Assumption | Overnight refresh is enough; no one needs figures during the day | — | Intraday figures are a different design and a change request |
| A-04 | Assumption | 14 branches; no new branches open during the project | — | Each new branch adds ~2 days |
| DEP-01 | Dependency | Project accounts from Riverbend IT | 4 Dec 2026 | Whole plan shifts day for day |
| DEP-02 | Dependency | Read-only SAP access | 28 Dec 2026 | The single source of daily data (O1) and Finance sign-off (M3) shift day for day |
| DEP-03 | Dependency | Controller reviews and sign-off | 15–26 Feb 2027 | Finance sign-off (M3) shifts to his next available week |
| DEP-04 | Dependency | Three pilot branch managers | Mar 2027 | Dashboards are designed without manager input — higher risk of poor adoption |
| DEP-05 | Dependency | Two IT staff for handover | 22 Mar 2027 | Riverbend can't run it alone at go-live; extended support needed |

---

## 9. Risks

| ID | Risk — what could stop or delay an outcome | Outcome at risk | Likelihood | Impact | What we're doing about it | Owner |
|----|---------------------------------------------|--------------------|------------|--------|---------------------------|-------|
| R-01 | SAP access takes longer than expected to approve over the holidays | O1, O2 | Medium | High | Access request submitted 2 Dec, before the holiday freeze; weekly check-in with Priya | Jordan Ames |
| R-02 | Historical cost data has errors that make some months hard to reconcile | O2 | Medium | Medium | Start reconciling the oldest months first, so problems surface early | Data architect |
| R-03 | Controller's availability is squeezed by month-end close | O2 | Low | Medium | Reviews booked now, away from close weeks | Jordan Ames |
| R-04 | Branch managers don't build the dashboard into their routine | O3 | Medium | High | Pilot managers co-design it; Mark sponsors adoption; usage tracked after go-live | Mark Ellison |

---

## 10. Investment

| Phase | Estimated effort | Confidence |
|-------|------------------|------------|
| P1 — Secure foundation | 80 – 100 hours | High |
| P2 — Daily data flowing | 200 – 240 hours | Medium |
| P3 — Trusted numbers | 220 – 270 hours | Medium — depends on data quality (R-02) |
| P4 — Dashboards and self-service | 160 – 200 hours | Medium |
| P5 — Go-live and handover | 100 – 130 hours | High |
| **Total** | **760 – 940 hours** | **Medium** |

- **Commercial basis:** time and materials at the rates in the SOW, not to exceed 940 hours without an approved change request.
- **Ongoing running cost** (separate from project effort, billed through Riverbend's Microsoft agreement): estimated at $1,800 – $2,400 per month *(illustrative)*; detailed in the estimate.

---

## 11. How We'll Keep You Informed, and How Changes Are Handled

- **Progress updates** every other Friday, by email to the distribution list. Each opens with a one-glance picture of where we are on the roadmap above, then says what you can do now, what's coming next, anything that has changed from this plan, and what we need from you.
- **Status call** every other Monday, 30 minutes — Dana, Priya, Jordan; others as needed.
- **Steering review** at M3 and before go-live — Dana, Luis, Mark, Priya, Jordan.
- **Escalation:** Jordan Ames first; Example Consulting practice lead if unresolved within two business days.

**When reality departs from this plan**
- Any change to an outcome's date, to what you're getting, or to the budget is recorded as a **deviation** and shown in the next progress update — on the roadmap and described as what changes for you.
- If we can absorb it — no change to a date you'd notice, to what you get, or to the budget beyond the range above — we report it and keep this plan as it is.
- If we can't, we raise a **change request** for Dana's decision. Once approved, this plan is re-baselined (v1.1 for date changes, v2.0 for scope changes) and the change is logged below.

**Baseline history**

| Version | Date | Change request | What changed for you | Approved by |
|---------|------|----------------|----------------------|-------------|
| Baseline v1.0 | 1 Dec 2026 | — | Initial approved plan | Dana Whitaker |

---

## 12. Approval

Approving this plan sets **Baseline v1.0**: the outcomes above, on these dates, for this investment. We'll report progress against it every two weeks, and raise any change to dates, scope or budget as a change request for your decision.

| | Name | Signature | Date |
|---|---|---|---|
| Client sponsor | Dana Whitaker, CFO, Riverbend Supply Co. | *approved* | 1 Dec 2026 |
| Engagement lead | Jordan Ames, Example Consulting | *approved* | 1 Dec 2026 |

> [!NOTE] WORKED EXAMPLE — FICTIONAL CLIENT
> Riverbend Supply Co., its people and all figures are invented. This document shows what a finished project plan built from the architecture-lead plugin's project-plan blueprint looks like in the Word template.
