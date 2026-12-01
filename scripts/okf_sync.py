#!/usr/bin/env python3
"""
Keep an engagement's OKF v0.3 library in step with its roadmap, and maintain
the bundle's index and log files. Used by the librarian (library-sync skill).

    # create/update outcome, phase, milestone, deviation and plan-baseline concepts
    python okf_sync.py roadmap  <project>/outputs/plan/roadmap.yaml <project>/library \
        --producer claude-code/claude-opus-5-5 [--now 2027-01-15T21:05:00Z]

    # regenerate every directory's index.md from concept frontmatter
    python okf_sync.py index    <project>/library

    # add entries to log.md under today's date (newest first)
    python okf_sync.py log      <project>/library --entry "**Update**: ..." [--entry ...]

    # quick conformance check (OKF §11.1 plus the field shapes the librarian relies on)
    python okf_sync.py check    <project>/library

What `roadmap` guarantees (OKF §4, §5, okf-generate rule 6):
  * One concept per outcome (O#), phase (P#), milestone (M#) and deviation (DEV-###),
    plus plan/baseline.md, under the paths in templates/library-types.md.
  * The generator owns only: type, title, description, tags, the x-sd-* state keys,
    the `roadmap` sources entry, generated, stale_after, status/superseded_by when it
    deprecates — and the body text between <!-- okf-sync:begin --> and <!-- okf-sync:end -->.
    Every other key (including `verified` history) and every line outside the markers
    is kept exactly. Text that a person or the librarian adds below the block survives.
  * A file is rewritten only when its owned content changes; then generated.at = now.
    Unchanged concepts are not touched (small diffs, honest timestamps).
  * An item that disappears from the roadmap is not deleted: its concept becomes
    status: deprecated (with superseded_by when a same-ID replacement exists).
  * It never writes `verified`.

Requires: Python 3.9+, PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

BEGIN, END = "<!-- okf-sync:begin -->", "<!-- okf-sync:end -->"
OWNED = {"type", "title", "description", "tags", "generated", "stale_after",
         "x-sd-id", "x-sd-state", "x-sd-engagement", "x-sd-baseline", "x-sd-expected",
         "x-sd-actual", "x-sd-percent-complete", "x-sd-phase", "x-sd-milestone"}


# ------------------------------------------------------------------- yaml ---
class _Loader(yaml.SafeLoader):
    """Keep timestamps as the text the author wrote (as the OKF reference tools do)."""


_Loader.yaml_implicit_resolvers = {
    ch: [(t, rx) for t, rx in rs if t != "tag:yaml.org,2002:timestamp"]
    for ch, rs in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


class _Dumper(yaml.SafeDumper):
    pass


def _str_rep(dumper, value):
    # Quote timestamps, actors and anything that could be misread (OKF §4).
    needs = bool(re.match(r"^\d{4}-\d{2}-\d{2}", value) or ":" in value or "/" in value
                 or value.lower() in ("yes", "no", "true", "false", "null", "on", "off")
                 or re.match(r"^[\d.]+$", value))
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style='"' if needs else None)


_Dumper.add_representer(str, _str_rep)


def dump_frontmatter(meta: dict, keep_raw: dict | None = None) -> str:
    """Serialize frontmatter. Keys in keep_raw are written back exactly as they were (OKF §4:
    do not re-serialize values you did not change)."""
    lines = []
    for k, v in meta.items():
        if keep_raw and k in keep_raw:
            lines.append(keep_raw[k])
        elif k == "generated" and isinstance(v, dict):
            inner = ", ".join(f"{ik}: {yaml.dump(iv, Dumper=_Dumper, default_flow_style=True).strip().removesuffix('...').strip()}"
                              for ik, iv in v.items())
            lines.append(f"{k}: {{ {inner} }}")
        elif k == "tags" and isinstance(v, list):
            lines.append(f"tags: [{', '.join(str(t) for t in v)}]")
        else:
            lines.append(yaml.dump({k: v}, Dumper=_Dumper, sort_keys=False, allow_unicode=True,
                                   default_flow_style=False, width=10_000).rstrip())
    return "---\n" + "\n".join(lines) + "\n---\n"


def raw_chunks(path: Path) -> dict:
    """Top-level frontmatter key -> its exact original text (key line + continuation lines)."""
    if not path.exists():
        return {}
    m = re.match(r"\A---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not m:
        return {}
    chunks, key = {}, None
    for line in m.group(1).split("\n"):
        km = re.match(r"^([^\s#\-][^:]*):(\s|$)", line)  # a top-level key (not a list item)
        if km:
            key = km.group(1).strip().strip('"\'')
            chunks[key] = [line]
        elif key is not None:
            chunks[key].append(line)
    return {k: "\n".join(v) for k, v in chunks.items()}


def read_concept(path: Path):
    if not path.exists():
        return None, ""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A---\n(.*?)\n---\n?(.*)\Z", text, re.S)
    if not m:
        return None, text
    return (yaml.load(m.group(1), Loader=_Loader) or {}), m.group(2)


def d(v):
    if v in (None, ""):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def slug(s: str, words: int = 6) -> str:
    """Stable lowercase file-name slug: the first few words, never cut mid-word."""
    parts = [w for w in re.sub(r"[^a-z0-9]+", " ", s.lower()).split() if w not in ("a", "an", "the")]
    return "-".join(parts[:words]) or "item"


def fmt(x):
    return f"{x.day} {x:%b %Y}" if x else "—"


def rel(src: str, dst: str) -> str:
    """Relative link from bundle path src to bundle path dst (both 'a/b.md')."""
    s, t = Path(src).parent.parts, Path(dst).parts
    i = 0
    while i < len(s) and i < len(t) - 1 and s[i] == t[i]:
        i += 1
    return "/".join([".."] * (len(s) - i) + list(t[i:]))


# ----------------------------------------------------------------- roadmap ---
def build(data: dict, roadmap_rel: str, as_of: dt.date):
    """Return {bundle_path: (owned_meta, managed_body)} for everything the roadmap defines."""
    eng = data.get("engagement_id") or slug(data.get("engagement", "engagement"))
    rep = data.get("reporting") or {}
    nxt = d(rep.get("next_report"))
    stale = (nxt + dt.timedelta(days=3)).isoformat() if nxt else None
    tol = int(data.get("tolerance_days", 0))
    base = data.get("baseline") or {}
    approved = d(base.get("approved"))
    draft = approved is None
    devs = data.get("deviations") or []
    dev_by = {}
    for x in devs:
        for a in x.get("affects") or []:
            dev_by.setdefault(a, []).append(x)

    def span(item, key):
        s = item.get(key) or {}
        return d(s.get("start")), d(s.get("end"))

    paths = {}
    for o in data.get("outcomes") or []:
        paths[o["id"]] = f"outcomes/{o['id']}-{slug(o['name'])}.md"
    for p in data.get("phases") or []:
        paths[p["id"]] = f"plan/phases/{p['id']}-{slug(p['name'])}.md"
    for m in data.get("milestones") or []:
        paths[m["id"]] = f"plan/milestones/{m['id']}-{slug(m['name'])}.md"
    for x in devs:
        paths[x["id"]] = f"changes/{x['id']}-{slug(x.get('summary', x['id']))}.md"
    paths["baseline"] = "plan/baseline.md"

    def link(src, iid):
        return f"[{iid}]({rel(src, paths[iid])})" if iid in paths else iid

    ms = {m["id"]: m for m in data.get("milestones") or []}
    phases = {p["id"]: p for p in data.get("phases") or []}
    out = {}
    common = {"x-sd-engagement": eng}
    src = {"id": "roadmap", "resource": f"project://{roadmap_rel}", "title": "Engagement roadmap data"}

    def ms_state(m):
        b, a = d(m.get("baseline")), d(m.get("actual"))
        cur = a or d(m.get("forecast")) or b
        if a:
            return "delivered"
        if cur and cur < as_of:
            return "late"
        if b and cur and (cur - b).days > tol:
            return "at-risk"
        return "planned"

    # outcomes
    for o in data.get("outcomes") or []:
        pth = paths[o["id"]]
        m = ms.get(o.get("milestone"))
        st = ms_state(m) if m else "planned"
        ph = phases.get(o.get("phase"))
        if st == "planned" and ph and (ph.get("percent_complete") or 0) > 0:
            st = "in-progress"
        exp = (d(m.get("actual")) or d(m.get("forecast")) or d(m.get("baseline"))) if m else None
        meta = {**common, "type": "Outcome", "title": f"{o['id']} — {o['name']}",
                "description": o["name"] + ("" if o["name"].endswith(".") else "."),
                "tags": ["outcome", (o.get("phase") or "").lower()],
                "x-sd-id": o["id"], "x-sd-state": st,
                "x-sd-baseline": d(m.get("baseline")).isoformat() if m and m.get("baseline") else None,
                "x-sd-expected": exp.isoformat() if exp else None,
                "x-sd-phase": o.get("phase"), "x-sd-milestone": o.get("milestone")}
        rows = [f"**{o['name']}.**", "",
                f"- **State:** {st}",
                f"- **Delivered in:** {link(pth, o['phase'])}" if o.get("phase") else None,
                f"- **Becomes true at:** {link(pth, o['milestone'])} — planned {fmt(d(m.get('baseline')))}, now expected {fmt(exp)}" if m else None]
        ds = dev_by.get(o["id"], []) + (dev_by.get(o.get("milestone"), []) if o.get("milestone") else [])
        seen = []
        for x in ds:
            if x["id"] not in seen:
                seen.append(x["id"])
        if seen:
            rows.append("- **Deviations:** " + ", ".join(link(pth, i) for i in seen))
        out[pth] = (meta, [r for r in rows if r is not None], stale, draft)

    # phases
    for p in data.get("phases") or []:
        pth = paths[p["id"]]
        bs, be = span(p, "baseline")
        fs, fe = span(p, "forecast")
        as_, ae = span(p, "actual")
        cs, ce = as_ or fs or bs, ae or fe or be
        pct = p.get("percent_complete") or 0
        st = "delivered" if ae or pct >= 100 else ("late" if ce and ce < as_of else ("in-progress" if pct > 0 or (as_ and not ae) else "planned"))
        if st != "delivered" and be and ce and (ce - be).days > tol:
            st = "at-risk" if st != "late" else st
        outs = [o["id"] for o in data.get("outcomes") or [] if o.get("phase") == p["id"]]
        pms = [m["id"] for m in data.get("milestones") or [] if m.get("phase") == p["id"]]
        meta = {**common, "type": "Phase", "title": f"{p['id']} — {p['name']}",
                "description": f"Phase {p['id']} of the engagement: {p['name']}, planned {fmt(bs)} – {fmt(be)}.",
                "tags": ["phase"], "x-sd-id": p["id"], "x-sd-state": st, "x-sd-percent-complete": pct,
                "x-sd-baseline": {"start": bs.isoformat() if bs else None, "end": be.isoformat() if be else None},
                "x-sd-expected": {"start": cs.isoformat() if cs else None, "end": ce.isoformat() if ce else None}}
        rows = [f"- **State:** {st}, {pct}% complete",
                f"- **Planned:** {fmt(bs)} – {fmt(be)}",
                f"- **Now expected:** {fmt(cs)} – {fmt(ce)}" + (" (actual)" if ae else ""),
                "- **Outcomes delivered:** " + (", ".join(link(pth, i) for i in outs) if outs else "none — enabling work"),
                "- **Milestones:** " + (", ".join(link(pth, i) for i in pms) if pms else "—")]
        if dev_by.get(p["id"]):
            rows.append("- **Deviations:** " + ", ".join(link(pth, x["id"]) for x in dev_by[p["id"]]))
        out[pth] = (meta, rows, stale, draft)

    # milestones
    for m in data.get("milestones") or []:
        pth = paths[m["id"]]
        b, a, f = d(m.get("baseline")), d(m.get("actual")), d(m.get("forecast"))
        st = ms_state(m)
        meta = {**common, "type": "Milestone", "title": f"{m['id']} — {m['name']}",
                "description": m["name"] + ("" if m["name"].endswith(".") else "."),
                "tags": ["milestone"], "x-sd-id": m["id"], "x-sd-state": st,
                "x-sd-baseline": b.isoformat() if b else None,
                "x-sd-expected": (f or b).isoformat() if (f or b) else None,
                "x-sd-actual": a.isoformat() if a else None, "x-sd-phase": m.get("phase")}
        rows = [f"- **State:** {st}",
                f"- **Phase:** {link(pth, m['phase'])}" if m.get("phase") else None,
                f"- **Planned:** {fmt(b)} · **Expected:** {fmt(f or b)} · **Actual:** {fmt(a)}",
                f"- **Client sign-off:** {'yes' if m.get('client_signoff') else 'no'}"]
        if dev_by.get(m["id"]):
            rows.append("- **Deviations:** " + ", ".join(link(pth, x["id"]) for x in dev_by[m["id"]]))
        out[pth] = (meta, [r for r in rows if r], stale, draft)

    # deviations
    for x in devs:
        pth = paths[x["id"]]
        state = (x.get("status") or "open").lower()
        state = "open" if state == "new" else state
        meta = {**common, "type": "Deviation", "title": f"{x['id']} — {x.get('summary', '')}".strip(" —"),
                "description": x.get("summary", x["id"]) + ("" if str(x.get("summary", "")).endswith(".") else "."),
                "tags": ["deviation", str(x.get("type", "schedule"))], "x-sd-id": x["id"], "x-sd-state": state}
        rows = [f"- **What changes for the client:** {x.get('summary', '—')}",
                f"- **Planned → now:** {x['baseline_to_forecast']}" if x.get("baseline_to_forecast") else None,
                f"- **Why:** {x['cause']}" if x.get("cause") else None,
                f"- **Impact:** {x['impact']}" if x.get("impact") else None,
                f"- **Response:** {x.get('response', '—')}" + (f" — {x['response_detail']}" if x.get("response_detail") else ""),
                f"- **Raised:** {fmt(d(x.get('raised')))} · **State:** {state}",
                "- **Affects:** " + ", ".join(link(pth, a) for a in x.get("affects") or [])]
        out[pth] = (meta, [r for r in rows if r], stale if state != "closed" else None, draft)

    # plan baseline
    pth = paths["baseline"]
    rb = data.get("rebaselines") or []
    meta = {**common, "type": "Plan Baseline",
            "title": f"Plan baseline v{base.get('version', '1.0')}",
            "description": f"The engagement's current approved plan baseline, version {base.get('version', '1.0')}." if approved
            else "The engagement's draft plan; not yet approved as a baseline.",
            "tags": ["plan"], "x-sd-id": f"baseline-v{base.get('version', '1.0')}",
            "x-sd-state": "approved" if approved else "draft"}
    rows = [f"- **Version:** {base.get('version', '1.0')} · **Approved:** {fmt(approved) if approved else 'not yet'}",
            f"- **Tolerance:** slips of {tol} days or less are not deviations",
            f"- **Progress reporting:** every {rep.get('cadence_days', '—')} days; next {fmt(nxt)}" if rep else None,
            "- **Phases:** " + ", ".join(link(pth, p["id"]) for p in data.get("phases") or []),
            "- **Outcomes:** " + ", ".join(link(pth, o["id"]) for o in data.get("outcomes") or [])]
    if rb:
        rows.append("- **Re-baselines:** " + "; ".join(f"v{r.get('version')} {r.get('date')} ({r.get('cr')}): {r.get('summary')}" for r in rb))
    out[pth] = (meta, [r for r in rows if r], None, draft)
    return out


def sync_roadmap(roadmap: Path, bundle: Path, producer: str, now: dt.datetime, roadmap_rel: str | None,
                 source_modified: str | None = None):
    data = yaml.safe_load(roadmap.read_text())
    as_of = now.date()
    roadmap_rel = roadmap_rel or "outputs/plan/roadmap.yaml"
    mtime = (dt.datetime.fromisoformat(source_modified.replace("Z", "+00:00")) if source_modified
             else dt.datetime.fromtimestamp(roadmap.stat().st_mtime, dt.timezone.utc)).astimezone(dt.timezone.utc).replace(microsecond=0)
    plan = build(data, roadmap_rel, as_of)
    now_s = now.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    created, updated, deprecated = [], [], []

    for rp, (owned, rows, stale, draft) in plan.items():
        path = bundle / rp
        meta, body = read_concept(path)
        new_meta = dict(meta or {})
        for k in list(new_meta):
            if k in OWNED and k not in owned and k not in ("generated", "stale_after"):
                new_meta.pop(k)  # an owned key the roadmap no longer sets
        for k, v in owned.items():
            if v is None:
                new_meta.pop(k, None)
            else:
                new_meta[k] = v
        # sources: own the `roadmap` entry, keep the rest
        srcs = [s for s in (new_meta.get("sources") or []) if not (isinstance(s, dict) and s.get("id") == "roadmap")]
        srcs.insert(0, {"id": "roadmap", "resource": f"project://{roadmap_rel}", "title": "Engagement roadmap data",
                        "last_modified": mtime.isoformat().replace("+00:00", "Z")})
        new_meta["sources"] = srcs
        if draft:
            new_meta["status"] = "draft"
        elif new_meta.get("status") == "draft":
            new_meta.pop("status")
        if stale:
            new_meta["stale_after"] = stale
        else:
            new_meta.pop("stale_after", None)
        block = BEGIN + "\n" + "\n".join(rows) + "\n" + END
        if body and BEGIN in body and END in body:
            new_body = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _: block, body, flags=re.S)
        elif body.strip():
            new_body = "\n" + block + "\n\n" + body.lstrip("\n")
        else:
            new_body = "\n" + block + "\n"

        def meaning(m, b):
            mm = {k: v for k, v in (m or {}).items() if k not in ("generated", "sources", "stale_after")}
            return yaml.dump(mm, sort_keys=True), b

        if meta is not None and meaning(meta, body) == meaning(new_meta, new_body):
            continue  # nothing meaningful changed: leave the file and its timestamps alone
        # place generated after sources (conventional order), keep everything else in order
        new_meta.pop("generated", None)
        new_meta["generated"] = {"by": producer, "at": now_s}
        order = ["type", "title", "description", "tags"]
        ordered = {k: new_meta[k] for k in order if k in new_meta}
        ordered.update({k: v for k, v in new_meta.items() if k not in ordered})
        raw = raw_chunks(path)
        keep = {k: t for k, t in raw.items()
                if k not in OWNED and k not in ("sources", "status", "superseded_by")
                and meta is not None and k in meta and meta[k] == ordered.get(k)}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump_frontmatter(ordered, keep) + new_body, encoding="utf-8")
        (created if meta is None else updated).append(rp)

    # deprecate managed concepts that the roadmap no longer defines
    by_id = {}
    for rp, (owned, *_r) in plan.items():
        by_id[owned["x-sd-id"]] = rp
    for sub in ("outcomes", "plan/phases", "plan/milestones", "changes"):
        for f in sorted((bundle / sub).glob("*.md")) if (bundle / sub).exists() else []:
            r = f.relative_to(bundle).as_posix()
            if r in plan or f.name in ("index.md", "log.md"):
                continue
            meta, body = read_concept(f)
            if not meta or meta.get("type") not in ("Outcome", "Phase", "Milestone", "Deviation") \
                    or meta.get("status") == "deprecated" or BEGIN not in body:
                continue
            meta["status"] = "deprecated"
            meta.pop("stale_after", None)  # retired knowledge is not due for review
            rep_path = by_id.get(meta.get("x-sd-id"))
            if rep_path:
                meta["superseded_by"] = "/" + rep_path
            meta["generated"] = {"by": producer, "at": now_s}
            keep = {k: t for k, t in raw_chunks(f).items() if k not in ("status", "superseded_by", "generated", "stale_after")}
            note = f"\n> No longer in the roadmap as of {fmt(as_of)}" + (f"; replaced by [{meta.get('x-sd-id')}]({rel(r, rep_path)})." if rep_path else ".") + "\n"
            f.write_text(dump_frontmatter(meta, keep) + note + body, encoding="utf-8")
            deprecated.append(r)
    return created, updated, deprecated


# ------------------------------------------------------------------- index ---
def build_indexes(bundle: Path, data: dict | None = None):
    written = []
    dirs = sorted({p.parent for p in bundle.rglob("*.md") if not any(x.startswith(".") for x in p.relative_to(bundle).parts)} | {bundle})
    for dpath in dirs:
        concepts, subdirs = [], []
        for f in sorted(dpath.glob("*.md")):
            if f.name in ("index.md", "log.md"):
                continue
            meta, _ = read_concept(f)
            if meta and meta.get("type"):
                concepts.append((meta.get("type"), meta.get("title") or f.stem, f.name, meta.get("description") or "", meta.get("status")))
        for sd in sorted(p for p in dpath.iterdir() if p.is_dir() and not p.name.startswith(".")):
            if any(sd.rglob("*.md")):
                desc = SUBDIR_DESC.get(sd.relative_to(bundle).as_posix(), "")
                subdirs.append((sd.name, desc))
        lines = []
        if subdirs:
            lines += ["# Sections", ""] + [f"* [{n.replace('-', ' ').title()}]({n}/) - {desc}".rstrip(" -") for n, desc in subdirs] + [""]
        by_type = {}
        for c in concepts:
            by_type.setdefault(c[0], []).append(c)
        for t, cs in by_type.items():
            lines += [f"# {t}", ""]
            for _, title, fn, desc, status in cs:
                tag = " (deprecated)" if status == "deprecated" else (" (draft)" if status == "draft" else "")
                lines.append(f"* [{title}]({fn}) - {desc}{tag}".rstrip(" -"))
            lines.append("")
        idx = dpath / "index.md"
        head = ""
        if dpath == bundle:
            meta, _ = read_concept(idx)
            meta = meta or {}
            meta.setdefault("okf_version", "0.3")
            if data:
                meta.setdefault("title", f"{data.get('engagement', 'Engagement')} — engagement library")
                meta.setdefault("description", f"What the {data.get('engagement', 'engagement')} engagement is delivering, decided, changed and built; read it before answering questions about this engagement.")
                if data.get("engagement_id"):
                    meta.setdefault("x-sd-engagement", data["engagement_id"])
            ordered = {k: meta[k] for k in (["okf_version", "title", "description"] + [k for k in meta if k not in ("okf_version", "title", "description")]) if k in meta}
            head = dump_frontmatter(ordered, raw_chunks(idx)) + "\n"  # existing root frontmatter kept verbatim (OKF §8.1)
        text = head + "\n".join(lines).rstrip() + "\n"
        if not idx.exists() or idx.read_text(encoding="utf-8") != text:
            idx.write_text(text, encoding="utf-8")
            written.append(idx.relative_to(bundle).as_posix())
    return written


SUBDIR_DESC = {
    "engagement": "the engagement on one page, and who decides what",
    "engagement/stakeholders": "people with a role on the engagement",
    "outcomes": "what the business will be able to do, and where each stands",
    "plan": "the approved baseline, phases and milestones",
    "plan/phases": "phases of the plan, with dates and state",
    "plan/milestones": "milestones, planned versus expected",
    "decisions": "the decision brief, ADRs and options considered",
    "decisions/options": "alternatives considered, and why they were set aside",
    "changes": "deviations from the baseline and change requests",
    "risks": "risks to outcomes, and their state",
    "assumptions": "assumptions and dependencies the plan rests on",
    "architecture": "systems, platforms and data assets as built",
    "architecture/systems": "source systems and platforms",
    "architecture/data": "datasets, tables, pipelines, models and reports",
    "definitions": "business terms as this client uses them",
    "reports": "progress updates issued to the client",
    "lessons": "what we would do differently",
    "references": "external material",
}


# --------------------------------------------------------------------- log ---
def add_log(bundle: Path, entries: list[str], today: dt.date):
    log = bundle / "log.md"
    text = log.read_text(encoding="utf-8") if log.exists() else "# Library Update Log\n"
    head = f"## {today.isoformat()}"
    bullets = "".join(f"* {e}\n" for e in entries)
    if head in text:
        text = text.replace(head + "\n", head + "\n" + bullets, 1)
    else:
        m = re.search(r"^## \d{4}-\d{2}-\d{2}", text, re.M)
        block = f"{head}\n{bullets}\n"
        text = text[:m.start()] + block + text[m.start():] if m else text.rstrip() + "\n\n" + block
    log.write_text(text, encoding="utf-8")


# ------------------------------------------------------------------- check ---
TS = re.compile(r"^\d{4}-\d{2}-\d{2}([Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2}))?$")
ACTOR = re.compile(r"^([^\s/:]+/\S+|[A-Za-z][A-Za-z0-9+.-]*:\S+)$")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(\s*<?([^)\s>]+)>?\)")


def check(bundle: Path) -> int:
    errors, warnings, n = [], [], 0
    for f in sorted(bundle.rglob("*.md")):
        r = f.relative_to(bundle).as_posix()
        if any(p.startswith(".") for p in f.relative_to(bundle).parts):
            continue
        n += 1
        text = f.read_text(encoding="utf-8")
        has_fm = text.startswith("---\n")
        if f.name == "log.md":
            if has_fm:
                errors.append(f"{r}: log.md has no frontmatter (§9)")
            dates = [l[3:].strip() for l in text.splitlines() if l.startswith("## ")]
            for x in dates:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
                    errors.append(f"{r}: date heading {x!r} is not YYYY-MM-DD (§9)")
            if dates != sorted(dates, reverse=True):
                warnings.append(f"{r}: newest date first (§9)")
            continue
        if f.name == "index.md" and f.parent != bundle:
            if has_fm:
                errors.append(f"{r}: index.md below the root has no frontmatter (§8)")
            continue
        try:
            meta, body = read_concept(f)
        except yaml.YAMLError as e:
            errors.append(f"{r}: frontmatter does not parse ({str(e).splitlines()[0]}) (§4)")
            continue
        if f.name == "index.md":
            if not meta or meta.get("okf_version") != "0.3":
                warnings.append(f"{r}: root index.md should declare okf_version: \"0.3\" (§8.1)")
            continue
        if not meta or not str(meta.get("type") or "").strip():
            warnings.append(f"{r}: not a concept (no type) (§3.2)")
            continue
        g = meta.get("generated")
        if g is not None and (not isinstance(g, dict) or not g.get("by") or not ACTOR.match(str(g.get("by")))):
            warnings.append(f"{r}: generated.by must be an actor (§5.2, §7)")
        for key in ("stale_after",):
            if meta.get(key) and not TS.match(str(meta[key])):
                warnings.append(f"{r}: {key} is not RFC 3339 (§5)")
        if isinstance(g, dict) and g.get("at") and not TS.match(str(g["at"])):
            warnings.append(f"{r}: generated.at is not RFC 3339 (§5)")
        if meta.get("status") not in (None, "draft", "stable", "deprecated"):
            warnings.append(f"{r}: unknown status (§5.4)")
        if meta.get("superseded_by") and meta.get("status") != "deprecated":
            warnings.append(f"{r}: superseded_by only with status: deprecated (§5.4)")
        if isinstance(meta.get("tags"), str):
            warnings.append(f"{r}: tags must be a list (§4.1)")
        ids = {s.get("id") for s in meta.get("sources") or [] if isinstance(s, dict)}
        for s in meta.get("sources") or []:
            if not isinstance(s, dict) or not s.get("resource"):
                warnings.append(f"{r}: a sources entry needs resource (§5.1)")
        for lab in re.findall(r"\[\^([^\]\s]+)\]", body):
            if lab not in ids:
                warnings.append(f"{r}: footnote [^{lab}] has no matching sources id (§5.1)")
        for t in LINK.findall(body):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t) or t.startswith("#"):
                continue
            clean = t.split("#")[0]
            base = bundle if clean.startswith("/") else f.parent
            target = (base / clean.lstrip("/")).resolve()
            if not target.exists():
                warnings.append(f"{r}: link {t!r} not in bundle (§6.1, tolerated)")
        if meta.get("verified"):
            warnings.append(f"{r}: has verified events — confirm each was a real confirmation (§5.3)")
    for e in errors:
        print("error  ", e)
    for w in warnings:
        print("warning", w)
    print(f"{n} files checked: {len(errors)} errors, {len(warnings)} warnings. "
          f"{'Conformant (OKF v0.3 §11.1).' if not errors else 'NOT conformant.'}")
    return 1 if errors else 0


def label(path: str) -> str:
    m = re.match(r"^(DEV-\d+|CR-\d+|[OPM]\d+|baseline)", Path(path).stem)
    return m.group(1) if m else Path(path).stem


# -------------------------------------------------------------------- main ---
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("roadmap"); r.add_argument("roadmap", type=Path); r.add_argument("bundle", type=Path)
    r.add_argument("--producer", required=True, help='your actor, "<agent product>/<model>"')
    r.add_argument("--now", help="RFC 3339 UTC time (default: now)")
    r.add_argument("--roadmap-path", help="roadmap path relative to the project root (default outputs/plan/roadmap.yaml)")
    r.add_argument("--source-modified", help="override the roadmap's last_modified (RFC 3339); default: file mtime")
    r.add_argument("--no-index", action="store_true"); r.add_argument("--no-log", action="store_true")
    i = sub.add_parser("index"); i.add_argument("bundle", type=Path); i.add_argument("--roadmap", type=Path)
    lg = sub.add_parser("log"); lg.add_argument("bundle", type=Path); lg.add_argument("--entry", action="append", required=True)
    lg.add_argument("--date", type=dt.date.fromisoformat)
    c = sub.add_parser("check"); c.add_argument("bundle", type=Path)
    a = ap.parse_args()

    if a.cmd == "roadmap":
        now = (dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
        a.bundle.mkdir(parents=True, exist_ok=True)
        cr, up, dep = sync_roadmap(a.roadmap, a.bundle, a.producer, now, a.roadmap_path, a.source_modified)
        data = yaml.safe_load(a.roadmap.read_text())
        idx = [] if a.no_index else build_indexes(a.bundle, data)
        if not a.no_log and (cr or up or dep):
            entries = []
            if cr:
                entries.append(f"**Creation**: {len(cr)} plan concepts from the roadmap: " + ", ".join(f"[{label(p)}]({p})" for p in cr))
            if up:
                entries.append("**Update**: from the roadmap: " + ", ".join(f"[{label(p)}]({p})" for p in up))
            if dep:
                entries.append("**Deprecation**: no longer in the roadmap: " + ", ".join(f"[{Path(p).stem}]({p})" for p in dep))
            add_log(a.bundle, entries, now.date())
        print(f"created {len(cr)}, updated {len(up)}, deprecated {len(dep)}, index files written {len(idx)}")
        for p in cr: print("  + " + p)
        for p in up: print("  ~ " + p)
        for p in dep: print("  - " + p)
        return 0
    if a.cmd == "index":
        data = yaml.safe_load(a.roadmap.read_text()) if a.roadmap else None
        w = build_indexes(a.bundle, data)
        print(f"index files written: {len(w)}")
        return 0
    if a.cmd == "log":
        add_log(a.bundle, a.entry, a.date or dt.date.today())
        print("log updated")
        return 0
    if a.cmd == "check":
        return check(a.bundle)
    return 2


if __name__ == "__main__":
    sys.exit(main())
