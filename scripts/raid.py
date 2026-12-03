#!/usr/bin/env python3
"""
The engagement's RAID register (outputs/raid.yaml): check it, generate the
tables other documents use, render the internal RAID log, and hand out IDs.
Schema and rules: templates/raid-template.yaml.

    # validate (exit 2 on any failure); --roadmap also checks DEV/CR/outcome references
    python raid.py check  outputs/raid.yaml [--roadmap outputs/plan/roadmap.yaml] [--as-of 2027-01-15]

    # print a generated Markdown table to paste into a document
    python raid.py table  outputs/raid.yaml <kind> [--since 2027-01-01] [--as-of ...]
        kinds:  plan-assumptions   project plan section 8 (assumptions + dependencies)
                plan-risks         project plan section 9
                brief              decision brief section 4 (open risks, questions, assumptions)
                update-risks       progress update section 7 (changes since --since)
                asks               progress update section 5 (open asks on issues/dependencies)
                assumptions        Gate 1 findings: tracked assumptions with if-false and revisit trigger
                questions          Gate 1 findings: blocking open questions

    # write the internal RAID log (all four lists, open items first)
    python raid.py render outputs/raid.yaml -o outputs/raid/raid-log.md [--as-of ...]

    # next unused ID for a prefix (A, R, I, DEP)
    python raid.py next   outputs/raid.yaml R

render_roadmap.py --check --raid <file> and --raid-table <kind> call the same code.

Requires: Python 3.9+, PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

LISTS = {"assumptions": "A", "risks": "R", "issues": "I", "dependencies": "DEP"}
ID_RX = {"A": r"A-\d{2,}", "R": r"R-\d{2,}", "I": r"I-\d{2,}", "DEP": r"DEP-\d{2,}"}
LEVEL = {"L": "Low", "M": "Medium", "H": "High"}


def load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text()) if path.exists() else None
    data = data or {}
    for k in LISTS:
        data[k] = data.get(k) or []
    return data


def d(v):
    if v in (None, "", "null"):
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def fmt(x) -> str:
    x = d(x)
    return f"{x.day} {x:%b %Y}" if x else "—"


def ids(v) -> str:
    v = v or []
    return ", ".join(v) if isinstance(v, list) else str(v)


def lvl(v) -> str:
    return LEVEL.get(str(v or "").upper()[:1], str(v or "—"))


def state(item, default="open") -> str:
    return str(item.get("state") or default).lower()


# ------------------------------------------------------------------ check ---
def check(data: dict, roadmap: dict | None = None, as_of: dt.date | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    as_of = as_of or dt.date.today()
    errors, warnings = [], []
    seen = set()
    for key, prefix in LISTS.items():
        for it in data[key]:
            iid = str(it.get("id") or "")
            if not re.fullmatch(ID_RX[prefix], iid):
                errors.append(f"{key}: ID {iid!r} should look like {prefix}-01")
            if iid in seen:
                errors.append(f"{iid}: duplicate ID (IDs are permanent and never reused)")
            seen.add(iid)

    for a in data["assumptions"]:
        st = state(a)
        if st not in ("open", "holding", "invalidated"):
            errors.append(f"{a.get('id')}: unknown state {st!r} (open | holding | invalidated)")
        if st == "invalidated" and not re.match(r"^(DEV-\d+|CR-\d+)$", str(a.get("resolved_by") or "")):
            errors.append(f"{a.get('id')}: invalidated with no resolved_by DEV-### or CR-##")
        if st != "invalidated" and not a.get("if_false"):
            warnings.append(f"{a.get('id')}: no if_false (what moves if this is wrong)")
        if st == "open" and not a.get("revisit_trigger"):
            warnings.append(f"{a.get('id')}: no revisit_trigger")

    for r in data["risks"]:
        st = state(r)
        if st not in ("open", "closed", "happened"):
            errors.append(f"{r.get('id')}: unknown state {st!r} (open | closed | happened)")
        if st == "open":
            if not r.get("owner"):
                errors.append(f"{r.get('id')}: open risk has no owner")
            if not r.get("mitigation"):
                errors.append(f"{r.get('id')}: open risk has no mitigation")
        if st == "happened" and not re.match(r"^(DEV-\d+|I-\d+)$", str(r.get("became") or "")):
            errors.append(f"{r.get('id')}: happened, but became: names no DEV-### or I-##")

    for i in data["issues"]:
        st = state(i)
        if st not in ("open", "resolved"):
            errors.append(f"{i.get('id')}: unknown state {st!r} (open | resolved)")
        if st == "open" and not i.get("unblock"):
            errors.append(f"{i.get('id')}: open issue has no unblock condition")
        if st == "open" and not i.get("owner"):
            warnings.append(f"{i.get('id')}: open issue has no owner")
        nb = d(i.get("need_by"))
        if st == "open" and nb and nb < as_of:
            warnings.append(f"{i.get('id')}: open past its need-by date ({fmt(nb)})")

    for p in data["dependencies"]:
        st = state(p, "pending")
        if st not in ("pending", "met", "late"):
            errors.append(f"{p.get('id')}: unknown state {st!r} (pending | met | late)")
        nb, act = d(p.get("need_by")), d(p.get("actual"))
        late = (nb and act and act > nb) or (nb and not act and nb < as_of) or st == "late"
        if late and not re.match(r"^DEV-\d+$", str(p.get("dev") or "")):
            when = f"met {fmt(act)}" if act else "not met"
            errors.append(f"{p.get('id')}: needed by {fmt(nb)}, {when}, with no dev: DEV-###")
        if st == "met" and not act:
            warnings.append(f"{p.get('id')}: met, but no actual date")

    if roadmap:
        devs = {x.get("id") for x in roadmap.get("deviations") or []}
        crs = {x.get("id") for x in roadmap.get("change_requests") or []}
        known = ({o.get("id") for o in roadmap.get("outcomes") or []}
                 | {p.get("id") for p in roadmap.get("phases") or []}
                 | {m.get("id") for m in roadmap.get("milestones") or []})
        for key in LISTS:
            for it in data[key]:
                for fld in ("became", "resolved_by", "dev"):
                    ref = str(it.get(fld) or "")
                    if ref.startswith("DEV-") and ref not in devs:
                        errors.append(f"{it.get('id')}: {fld} {ref} is not in roadmap.yaml deviations")
                    if ref.startswith("CR-") and ref not in crs:
                        errors.append(f"{it.get('id')}: {fld} {ref} is not in roadmap.yaml change_requests")
                    if ref.startswith("I-") and ref not in seen:
                        errors.append(f"{it.get('id')}: {fld} {ref} is not in the register")
                for fld in ("outcomes", "unlocks"):
                    for ref in it.get(fld) or []:
                        if known and ref not in known:
                            warnings.append(f"{it.get('id')}: {fld} names {ref}, which the roadmap doesn't define")
    return errors, warnings


# ----------------------------------------------------------------- tables ---
def _row(cells) -> str:
    return "| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in cells) + " |"


def _table(head, rows) -> str:
    out = [_row(head), "|" + "|".join("-" * (len(h) + 2) for h in head) + "|"]
    out += [_row(r) for r in rows]
    if not rows:
        out.append(_row(["—"] + ["" for _ in head[1:]]))
    return "\n".join(out)


def table(data: dict, kind: str, since: dt.date | None = None, as_of: dt.date | None = None) -> str:
    as_of = as_of or dt.date.today()
    A, R, I, P = data["assumptions"], data["risks"], data["issues"], data["dependencies"]

    if kind == "plan-assumptions":
        rows = [[a["id"], "Assumption", a.get("statement", ""), "—", a.get("if_false", "")]
                for a in A if state(a) != "invalidated"]
        rows += [[p["id"], "Dependency", f"{p.get('what', '')} ({p.get('provider', '')})".replace(" ()", ""),
                  fmt(p.get("need_by")), p.get("if_late", "")] for p in P]
        return _table(["ID", "Type", "This plan assumes / depends on…", "Needed by", "If it doesn't hold…"], rows)

    if kind == "plan-risks":
        rows = [[r["id"], r.get("statement", ""), ids(r.get("outcomes")), lvl(r.get("likelihood")),
                 lvl(r.get("impact")), r.get("mitigation", ""), r.get("owner", "")]
                for r in R if state(r) == "open"]
        return _table(["ID", "Risk — what could stop or delay an outcome", "Outcome at risk", "Likelihood",
                       "Impact", "What we're doing about it", "Owner"], rows)

    if kind == "brief":
        rank = {"H": 0, "M": 1, "L": 2}
        rows = []
        for i in I:
            if state(i) == "open":
                rows.append((rank.get(str(i.get("severity", "M"))[:1], 1) - 10,  # blocking items first
                             [i["id"], ("Open question: " if i.get("kind") == "question" else "Issue: ") + i.get("statement", ""),
                              lvl(i.get("severity", "M")), "Yes", f"Needs: {i.get('unblock', '')}"]))
        for r in R:
            if state(r) == "open":
                sev = max((str(r.get("likelihood", "M"))[:1], str(r.get("impact", "M"))[:1]), key=lambda x: -rank.get(x, 1))
                rows.append((rank.get(sev, 1), [r["id"], "Risk: " + r.get("statement", ""), lvl(sev), "No", r.get("mitigation", "")]))
        for a in A:
            if state(a) == "open":
                rows.append((3, [a["id"], "Assumption: " + a.get("statement", ""), "—", "No",
                                 f"If wrong: {a.get('if_false', '')}. Revisit if: {a.get('revisit_trigger', '')}"]))
        return _table(["ID", "Risk / question / assumption", "Severity", "Blocking?", "Mitigation / notes"],
                      [r for _, r in sorted(rows, key=lambda t: t[0])])

    if kind == "update-risks":
        rows = []
        for r in R:
            hist = [h for h in r.get("history") or [] if not since or (d(h.get("date")) and d(h["date"]) > since)]
            if not hist:
                continue
            last = hist[-1]
            change = {"raised": "**New**", "happened": "**Happened**", "closed": "**Closed**",
                      "rating": "**Rating changed**"}.get(str(last.get("change")), f"**{last.get('change')}**")
            note = "; ".join(str(h.get("note")) for h in hist if h.get("note"))
            if r.get("became") and state(r) == "happened":
                note = note or f"now tracked as {r['became']}"
            rating = "—" if state(r) != "open" else (last.get("rating") or
                                                     f"{lvl(r.get('likelihood'))}/{lvl(r.get('impact'))}")
            rows.append([r["id"], r.get("statement", ""), ids(r.get("outcomes")),
                         change + (f" — {note}" if note else ""), rating,
                         f"See {r['became']}" if state(r) == "happened" and r.get("became") else r.get("mitigation", ""),
                         r.get("owner", "")])
        return _table(["ID", "What could affect an outcome", "Outcome", "Change this period", "Rating",
                       "What we're doing", "Owner"], rows)

    if kind == "asks":
        rows = []
        n = 0
        for it in list(I) + list(P):
            ask = it.get("ask")
            st = state(it, "pending" if it["id"].startswith("DEP") else "open")
            if not ask or st not in ("open", "pending", "late"):
                continue
            n += 1
            rows.append([n, f"**{ask.get('text', '')}** ({it['id']})", ask.get("why", ""),
                         fmt(ask.get("need_by") or it.get("need_by")), ask.get("who", it.get("owner", ""))])
        return _table(["#", "Decision / action", "Why it matters", "Needed by", "Who"], rows)

    if kind == "assumptions":
        lines = [f"{n}. **{a['id']}** — {a.get('statement', '')}. *If false:* {a.get('if_false', '—')}. "
                 f"*Revisit if:* {a.get('revisit_trigger', '—')}."
                 for n, a in enumerate([a for a in A if state(a) != "invalidated"], 1)]
        return "\n".join(lines) or "None."

    if kind == "questions":
        lines = [f"{n}. **{i['id']}** — {i.get('statement', '')} *Needed to proceed:* {i.get('unblock', '—')}"
                 for n, i in enumerate([i for i in I if state(i) == "open" and i.get("kind") == "question"], 1)]
        return "\n".join(lines) or "None."

    raise SystemExit(f"unknown table kind {kind!r}")


# ----------------------------------------------------------------- render ---
def render(data: dict, as_of: dt.date) -> str:
    errors, warnings = check(data, None, as_of)
    open_n = {k: sum(1 for it in data[k] if state(it, "pending" if k == "dependencies" else "open")
                     in ("open", "pending", "late")) for k in LISTS}
    L = [f"# RAID log — {data.get('engagement_id', 'engagement')}", "",
         f"*Internal. Generated from `outputs/raid.yaml` on {fmt(as_of)} by `scripts/raid.py render`; "
         f"edit the YAML, not this file. Last register change: {fmt(data.get('updated'))}.*", "",
         f"Open: {open_n['risks']} risks · {open_n['assumptions']} assumptions · "
         f"{open_n['issues']} issue{'' if open_n['issues'] == 1 else 's'} · {open_n['dependencies']} dependencies pending.", ""]
    if errors or warnings:
        L += ["> [!WARNING] Register check", ""] + [f"> - {e}" for e in errors] + [f"> - (warning) {w}" for w in warnings] + [""]

    L += ["## Issues", ""]
    L.append(_table(["ID", "Issue", "Kind", "Severity", "Owner", "Unblocks when", "Need by", "Links", "State"],
                    [[i["id"], i.get("statement", ""), i.get("kind", "blocker"), lvl(i.get("severity", "M")),
                      i.get("owner", ""), i.get("unblock", ""), fmt(i.get("need_by")),
                      ids([x for x in (i.get("from_risk"), i.get("dev")) if x]) or "—",
                      state(i) + (f" {fmt(i.get('resolved'))}" if i.get("resolved") else "")]
                     for i in sorted(data["issues"], key=lambda x: state(x) != "open")]))
    L += ["", "## Risks", ""]
    L.append(_table(["ID", "Risk", "Outcomes", "L", "I", "Mitigation", "Owner", "State"],
                    [[r["id"], r.get("statement", ""), ids(r.get("outcomes")), str(r.get("likelihood", "")),
                      str(r.get("impact", "")), r.get("mitigation", ""), r.get("owner", ""),
                      state(r) + (f" → {r['became']}" if r.get("became") else "")]
                     for r in sorted(data["risks"], key=lambda x: state(x) != "open")]))
    L += ["", "## Assumptions", ""]
    L.append(_table(["ID", "Assumption", "If false", "Outcomes", "Revisit if", "Source", "State"],
                    [[a["id"], a.get("statement", ""), a.get("if_false", ""), ids(a.get("outcomes")),
                      a.get("revisit_trigger", ""), a.get("source", ""),
                      state(a) + (f" → {a['resolved_by']}" if a.get("resolved_by") else "")]
                     for a in sorted(data["assumptions"], key=lambda x: state(x) == "invalidated")]))
    L += ["", "## Dependencies", ""]
    L.append(_table(["ID", "Who provides what", "Unlocks", "Need by", "Actual", "State"],
                    [[p["id"], f"{p.get('provider', '')}: {p.get('what', '')}", ids(p.get("unlocks")),
                      fmt(p.get("need_by")), fmt(p.get("actual")),
                      state(p, "pending") + (f" → {p['dev']}" if p.get("dev") else "")]
                     for p in data["dependencies"]]))
    hist = []
    for r in data["risks"]:
        for h in r.get("history") or []:
            hist.append((str(h.get("date")), f"{r['id']} {h.get('change')}"
                         + (f" ({h['rating']})" if h.get("rating") else "") + (f": {h['note']}" if h.get("note") else "")))
    if hist:
        L += ["", "## Risk history", ""] + [f"- {dte} — {t}" for dte, t in sorted(hist, reverse=True)]
    return "\n".join(L) + "\n"


def next_id(data: dict, prefix: str) -> str:
    prefix = prefix.upper().rstrip("-")
    key = {v: k for k, v in LISTS.items()}.get(prefix)
    if not key:
        raise SystemExit(f"prefix must be one of {', '.join(LISTS.values())}")
    nums = [int(m.group(1)) for it in data[key] if (m := re.fullmatch(rf"{prefix}-(\d+)", str(it.get("id"))))]
    return f"{prefix}-{(max(nums) + 1 if nums else 1):02d}"


# ------------------------------------------------------------------- main ---
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("raid", type=Path)
    c.add_argument("--roadmap", type=Path); c.add_argument("--as-of", type=dt.date.fromisoformat)
    t = sub.add_parser("table"); t.add_argument("raid", type=Path); t.add_argument("kind")
    t.add_argument("--since", type=dt.date.fromisoformat); t.add_argument("--as-of", type=dt.date.fromisoformat)
    r = sub.add_parser("render"); r.add_argument("raid", type=Path); r.add_argument("-o", "--out", type=Path)
    r.add_argument("--as-of", type=dt.date.fromisoformat)
    n = sub.add_parser("next"); n.add_argument("raid", type=Path); n.add_argument("prefix")
    a = ap.parse_args()

    data = load(a.raid)
    if a.cmd == "check":
        rm = yaml.safe_load(a.roadmap.read_text()) if a.roadmap and a.roadmap.exists() else None
        errors, warnings = check(data, rm, a.as_of)
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        for w in warnings:
            print(f"warning: {w}", file=sys.stderr)
        print(f"{a.raid}: {len(errors)} errors, {len(warnings)} warnings")
        return 2 if errors else 0
    if a.cmd == "table":
        print(table(data, a.kind, a.since, a.as_of))
        return 0
    if a.cmd == "render":
        text = render(data, a.as_of or dt.date.today())
        if a.out:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(text)
            print(f"Wrote {a.out}")
        else:
            print(text)
        return 0
    if a.cmd == "next":
        print(next_id(data, a.prefix))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
