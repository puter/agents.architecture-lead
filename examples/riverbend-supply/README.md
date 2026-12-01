# Worked example — Riverbend Supply Co. (fictional)

A complete, fictional engagement showing what the Project Manager's client-facing documents should look like when the blueprints are filled in to the standard in `templates/writing-for-the-customer.md`.

| File | What it is |
|------|------------|
| `project-plan.docx` | **The deliverable** — full project plan in the Smart Data template, as approved (Baseline v1.0, 1 Dec 2026) |
| `progress-update-03-2027-01-15.docx` | **The deliverable** — progress update #3 in the Smart Data template, with two deviations and two client decisions |
| `project-plan.md`, `progress-update-03-2027-01-15.md` | The working sources the `.docx` files are built from (`scripts/build_docx.py`) |
| `time-recap-2027-W02.md` | Weekly time recap for the same week — per day, total hours and one note, ready to paste into a time-entry app |
| `library/` | The engagement's OKF v0.3 knowledge library as of update #3 — 19 concepts generated from `roadmap.yaml` by `scripts/okf_sync.py` plus 17 written by the librarian from the plan and update #3 (overview, stakeholders, margin definition, SAP, risks, a dependency, the progress report, a draft lesson). Start at `library/index.md`. |
| `roadmap.yaml` | The engagement's roadmap data, in its state as of update #3 |
| `roadmap-baseline.png` | Plan roadmap — `render_roadmap.py --mode plan-compact --width 6.5` |
| `strip-2027-01-15.png` | Status strip for update #3 — `render_roadmap.py --mode compact --as-of 2027-01-15` |

Things the example deliberately demonstrates:
- **Outcome → phase → milestone** tracing in the plan, with one list of outcomes — each something Riverbend can now do.
- An **enabling phase** (P1) described honestly as having nothing visible to the client.
- A **deviation** told as outcome impact first, with what's *not* affected stated explicitly (DEV-001), and one that's absorbed (DEV-002).
- A **technical problem translated into a business decision** — drop-ship orders that SAP can't tie to a branch become "how should a drop-ship count toward branch margin?" (update #3, decision 1). The raw technical detail lives only in the appendix.
- A **risk that materialised** (R-01 → DEV-001) and a risk whose rating moved because of a deviation (R-03).

Rebuild the Word files after editing a source: `python scripts/build_docx.py examples/riverbend-supply/project-plan.md --template templates/smartdata/Smartdata_Word_Template_v1.1.docx --profile templates/smartdata/template-profile.yaml -o examples/riverbend-supply/project-plan.docx`
