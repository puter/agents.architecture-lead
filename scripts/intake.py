#!/usr/bin/env python3
"""
Intake: give every input an IN-### ID when it lands, keep originals in a
permanent store, record where each extracted item went, and compute whether an
input is fully absorbed. Ledger schema: templates/intake-ledger-template.yaml.

    # register everything in <project>/inbox/ (or the given files) with ID, checksum, received date
    python intake.py register <project> [FILE ...] [--received 2027-01-13] [--in-place] [--kind email]

    # record an extracted item and where it goes (state proposed until the user confirms)
    python intake.py route    <project> IN-007 --text "..." --kind risk --to outputs/raid.yaml \
        [--as R-06] [--ref "§2"] [--state proposed|routed|rejected] [--reason "..."]

    # after the user confirms triage: proposed items become routed
    python intake.py confirm  <project> IN-007

    # move the original into the permanent store: sources/IN-007-<name>
    python intake.py store    <project> IN-007

    # absorbed or not, and why; untracked inbox files; missing originals
    python intake.py check    <project> [--strict]

    # where is IN-007 now?
    python intake.py resolve  <project> IN-007

    # evidence for the one-time relevance sweep: every file outside archive/ with checksum,
    # duplicates, version markers, IN ID and who cites it
    python intake.py inventory <project> [-o outputs/workspace-inventory.md]

Options: --ledger PATH (default <project>/outputs/intake/ledger.yaml).

Requires: Python 3.9+, PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import shutil
import sys
from pathlib import Path

import yaml

SKIP_DIRS = {".git", "archive", "library", "node_modules", "__pycache__", ".claude"}
TEXT_EXT = {".md", ".txt", ".yaml", ".yml", ".csv", ".json", ".html", ".eml"}
VERSION_RX = re.compile(r"(?i)(?:[_\-\s.](v\d+(?:\.\d+)*)|[_\-\s.](draft|final|old|copy|rev\s?\d+)|(\d{4}-\d{2}-\d{2}))")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ledger_path(root: Path, explicit: Path | None) -> Path:
    return explicit or root / "outputs" / "intake" / "ledger.yaml"


def load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text()) if path.exists() else None
    data = data or {}
    data["inputs"] = data.get("inputs") or []
    return data


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# Intake ledger. Schema: templates/intake-ledger-template.yaml. Written by scripts/intake.py.\n"
                    + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10_000))


def get(data: dict, iid: str) -> dict:
    for it in data["inputs"]:
        if it.get("id") == iid:
            return it
    sys.exit(f"{iid} is not in the ledger")


def next_id(data: dict) -> str:
    nums = [int(m.group(1)) for it in data["inputs"] if (m := re.fullmatch(r"IN-(\d+)", str(it.get("id"))))]
    return f"IN-{(max(nums) + 1 if nums else 1):03d}"


def safe_name(name: str) -> str:
    stem, ext = Path(name).stem, Path(name).suffix.lower()
    s = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")[:60] or "input"
    return s + ext


def rel(root: Path, p: Path) -> str:
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(p)


# --------------------------------------------------------------- commands ---
def cmd_register(root: Path, lp: Path, files: list[Path], received: str | None, in_place: bool, kind: str | None) -> int:
    data = load(lp)
    if not files:
        inbox = root / "inbox"
        files = sorted(p for p in inbox.rglob("*") if p.is_file() and not p.name.startswith(".")) if inbox.exists() else []
    by_hash = {it.get("sha256"): it["id"] for it in data["inputs"] if it.get("sha256")}
    by_loc = {it.get("location"): it["id"] for it in data["inputs"]}
    n = 0
    for f in files:
        if not f.is_file():
            print(f"skip (not a file): {f}", file=sys.stderr)
            continue
        loc = rel(root, f)
        if loc in by_loc:
            print(f"already registered: {loc} = {by_loc[loc]}")
            continue
        h = sha(f)
        iid = next_id(data)
        recv = received or dt.date.fromtimestamp(f.stat().st_mtime).isoformat()
        entry = {"id": iid, "original_name": f.name, "received": recv, "sha256": h, "size": f.stat().st_size,
                 "kind": kind or "other", "summary": "", "location": loc,
                 "state": "registered", "items": []}
        if h in by_hash:
            entry["state"] = "duplicate"
            entry["duplicate_of"] = by_hash[h]
        else:
            by_hash[h] = iid
        if in_place:
            entry["backfilled"] = True
        data["inputs"].append(entry)
        by_loc[loc] = iid
        n += 1
        print(f"{iid}  {loc}" + (f"  (duplicate of {entry['duplicate_of']})" if entry.get("duplicate_of") else ""))
    save(lp, data)
    print(f"registered {n}")
    return 0


def cmd_route(root: Path, lp: Path, iid: str, text: str, kind: str, to: str | None, as_: str | None,
              ref: str | None, state: str, reason: str | None) -> int:
    data = load(lp)
    it = get(data, iid)
    if state == "rejected" and not reason:
        sys.exit("a rejected item needs --reason")
    if state != "rejected" and not to:
        sys.exit("a routed or proposed item needs --to <destination file>")
    item = {"text": text, "kind": kind}
    for k, v in (("ref", ref), ("to", to), ("as", as_)):
        if v:
            item[k] = v
    item["state"] = state
    if reason:
        item["reason"] = reason
    it.setdefault("items", []).append(item)
    save(lp, data)
    print(f"{iid}: {state} {kind} → {to or '(rejected)'}")
    return 0


def cmd_confirm(root: Path, lp: Path, iid: str) -> int:
    data = load(lp)
    it = get(data, iid)
    n = 0
    for item in it.get("items") or []:
        if item.get("state") == "proposed":
            item["state"] = "routed"; n += 1
    if it.get("state") == "registered":
        it["state"] = "triaged"
    save(lp, data)
    print(f"{iid}: {n} item(s) confirmed; state {it['state']}")
    return 0


def cmd_store(root: Path, lp: Path, iid: str) -> int:
    data = load(lp)
    it = get(data, iid)
    src = root / it["location"]
    if it["location"].startswith("sources/"):
        print(f"{iid} is already in the store: {it['location']}")
        return 0
    if not src.exists():
        sys.exit(f"{iid}: {it['location']} not found")
    if any(x.get("state") == "proposed" for x in it.get("items") or []):
        sys.exit(f"{iid}: triage not confirmed yet (proposed items); run `confirm` after the user agrees")
    dst = root / "sources" / f"{iid}-{safe_name(it['original_name'])}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    it["location"] = rel(root, dst)
    if it.get("state") == "registered":
        it["state"] = "triaged"
    save(lp, data)
    print(f"{iid}: moved to {it['location']}")
    return 0


def absorption(root: Path, it: dict, cache: dict) -> tuple[bool, list[str]]:
    why = []
    if it.get("state") in ("duplicate", "superseded"):
        return True, [f"{it['state']}" + (f" of {it.get('duplicate_of') or it.get('superseded_by')}" if (it.get('duplicate_of') or it.get('superseded_by')) else "")]
    if it.get("state") == "registered":
        return False, ["not triaged yet"]
    items = it.get("items") or []
    if not items and not it.get("no_items_reason"):
        why.append("triaged but no items recorded (add items, or no_items_reason)")
    for x in items:
        st = x.get("state")
        if st == "proposed":
            why.append(f"proposed, not confirmed: {x.get('text', '')[:50]}")
        elif st == "rejected":
            if not x.get("reason"):
                why.append(f"rejected without a reason: {x.get('text', '')[:50]}")
        elif st == "routed":
            to = x.get("to")
            p = root / to if to else None
            if not p or not p.exists():
                why.append(f"destination missing: {to}")
                continue
            if p not in cache:
                try:
                    cache[p] = p.read_text(errors="ignore")
                except Exception:
                    cache[p] = ""
            if it["id"] not in cache[p]:
                why.append(f"{to} no longer cites {it['id']}")
            if x.get("kind") == "question" and x.get("open", False):
                why.append(f"open question: {x.get('text', '')[:50]}")
        else:
            why.append(f"item with unknown state {st!r}")
    # an open RAID question sourced from this input keeps it open
    raid = root / "outputs" / "raid.yaml"
    if raid.exists():
        r = yaml.safe_load(raid.read_text()) or {}
        for iss in r.get("issues") or []:
            if str(iss.get("state", "open")) == "open" and iss.get("kind") == "question" and it["id"] in str(iss.get("source", "")):
                why.append(f"open question {iss.get('id')} depends on it")
    return not why, why


def cmd_check(root: Path, lp: Path, strict: bool) -> int:
    data = load(lp)
    cache: dict = {}
    problems = 0
    print("| ID | Input | Location | State | Absorbed | Why not |")
    print("|----|-------|----------|-------|----------|---------|")
    for it in data["inputs"]:
        ok, why = absorption(root, it, cache)
        exists = (root / it.get("location", "")).exists()
        if not exists:
            why = [f"original missing at {it.get('location')}"] + why
            problems += 1
        print(f"| {it['id']} | {it.get('original_name', '')} | {it.get('location', '')} | {it.get('state', '')} | "
              f"{'yes' if ok and exists else 'no'} | {'; '.join(why) if not ok or not exists else '—'} |")
    known = {it.get("location") for it in data["inputs"]}
    inbox = root / "inbox"
    untracked = [rel(root, p) for p in sorted(inbox.rglob("*")) if p.is_file() and not p.name.startswith(".")
                 and rel(root, p) not in known] if inbox.exists() else []
    waiting = [it["id"] for it in data["inputs"] if it.get("location", "").startswith("inbox/")]
    print()
    print(f"Not registered: {', '.join(untracked) or 'none'}")
    print(f"Registered but still in inbox/ (untriaged): {', '.join(waiting) or 'none'}")
    problems += len(untracked)
    return 2 if strict and problems else 0


def cmd_resolve(root: Path, lp: Path, iid: str) -> int:
    it = get(load(lp), iid)
    loc = it.get("location")
    print(loc + ("" if (root / loc).exists() else "   (MISSING)"))
    if it.get("duplicate_of"):
        print(f"duplicate of {it['duplicate_of']}")
    return 0


def cmd_inventory(root: Path, lp: Path, out: Path | None) -> int:
    data = load(lp)
    by_loc = {it.get("location"): it["id"] for it in data["inputs"]}
    files = []
    for p in sorted(root.rglob("*")):
        parts = p.relative_to(root).parts
        if not p.is_file() or any(x in SKIP_DIRS or x.startswith(".") for x in parts):
            continue
        if p.name.endswith(".provenance.yaml") or rel(root, p) == rel(root, lp):
            continue
        files.append(p)
    hashes, groups = {}, {}
    for p in files:
        h = sha(p)
        hashes[p] = h
        groups.setdefault(h, []).append(p)
    # citations: which text outputs mention a file's name, stem or IN id
    corpus = {}
    for base in ("outputs", "library"):
        d = root / base
        if d.exists():
            for q in d.rglob("*"):
                if q.is_file() and q.suffix.lower() in TEXT_EXT and not q.name.endswith(".provenance.yaml") \
                        and q.resolve() != lp.resolve():  # the ledger names every file; that's not a citation
                    corpus[q] = q.read_text(errors="ignore")
    stems = {}
    for p in files:
        key = VERSION_RX.sub("", p.stem).lower()
        stems.setdefault((p.parent, key), []).append(p)
    L = [f"# Workspace inventory — {root.name}", "",
         f"*Evidence for the relevance sweep, generated {dt.date.today().isoformat()} by `scripts/intake.py inventory`. "
         "Verdicts (live / superseded / absorbed / unclear) are the sweep's job, not this table's.*", "",
         "| File | IN | Modified | Size | Same content as | Other versions | Cited by |",
         "|------|----|----------|------|-----------------|----------------|----------|"]
    for p in files:
        r = rel(root, p)
        iid = by_loc.get(r, "")
        dupes = [rel(root, q) for q in groups[hashes[p]] if q != p]
        key = VERSION_RX.sub("", p.stem).lower()
        versions = [rel(root, q) for q in stems.get((p.parent, key), []) if q != p]
        needles = [p.name, iid] if iid else [p.name]
        cited = sorted({rel(root, q) for q, t in corpus.items() if q != p and any(n and n in t for n in needles)})
        L.append(f"| {r} | {iid or '—'} | {dt.date.fromtimestamp(p.stat().st_mtime).isoformat()} | {p.stat().st_size} | "
                 f"{', '.join(dupes) or '—'} | {', '.join(versions) or '—'} | {', '.join(cited[:4]) + (' …' if len(cited) > 4 else '') or '—'} |")
    text = "\n".join(L) + "\n"
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
        print(f"Wrote {out} ({len(files)} files)")
    else:
        print(text)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", type=Path)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("register"); r.add_argument("root", type=Path); r.add_argument("files", nargs="*", type=Path)
    r.add_argument("--received"); r.add_argument("--in-place", action="store_true"); r.add_argument("--kind")
    ro = sub.add_parser("route"); ro.add_argument("root", type=Path); ro.add_argument("id")
    ro.add_argument("--text", required=True); ro.add_argument("--kind", required=True); ro.add_argument("--to")
    ro.add_argument("--as", dest="as_"); ro.add_argument("--ref")
    ro.add_argument("--state", default="proposed", choices=["proposed", "routed", "rejected"]); ro.add_argument("--reason")
    c = sub.add_parser("confirm"); c.add_argument("root", type=Path); c.add_argument("id")
    s = sub.add_parser("store"); s.add_argument("root", type=Path); s.add_argument("id")
    k = sub.add_parser("check"); k.add_argument("root", type=Path); k.add_argument("--strict", action="store_true")
    rs = sub.add_parser("resolve"); rs.add_argument("root", type=Path); rs.add_argument("id")
    iv = sub.add_parser("inventory"); iv.add_argument("root", type=Path); iv.add_argument("-o", "--out", type=Path)
    a = ap.parse_args()
    lp = ledger_path(a.root, a.ledger)
    if a.cmd == "register":
        return cmd_register(a.root, lp, a.files, a.received, a.in_place, a.kind)
    if a.cmd == "route":
        return cmd_route(a.root, lp, a.id, a.text, a.kind, a.to, a.as_, a.ref, a.state, a.reason)
    if a.cmd == "confirm":
        return cmd_confirm(a.root, lp, a.id)
    if a.cmd == "store":
        return cmd_store(a.root, lp, a.id)
    if a.cmd == "check":
        return cmd_check(a.root, lp, a.strict)
    if a.cmd == "resolve":
        return cmd_resolve(a.root, lp, a.id)
    if a.cmd == "inventory":
        return cmd_inventory(a.root, lp, a.out)
    return 1


if __name__ == "__main__":
    sys.exit(main())
