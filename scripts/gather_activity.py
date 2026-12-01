#!/usr/bin/env python3
"""
Gather a week's work evidence and turn it into time-stamped work sessions —
the raw material for the Project Manager's weekly time recap.

    python gather_activity.py --start 2027-01-11 --end 2027-01-15 \
        --repo ~/source/riverbend.fabric --repo ~/source/agents.architecture-lead \
        --outputs ~/Documents/Projects/Riverbend/outputs \
        --transcripts "~/.claude/projects/*riverbend*/*.jsonl" \
        --chats chats.json \
        --tz America/New_York -o outputs/time/activity-2027-W02.json --markdown

Evidence sources (all optional; use whatever exists):
  --repo DIR          git commits by you (all branches) — time, message, files, +/- lines
  --outputs DIR       files created/modified in the window (documents, diagrams, notes),
                      by modification time; .git and caches skipped
  --transcripts GLOB  Claude Code / Cowork session transcripts (.jsonl). Every line with a
                      timestamp is an activity point; the first user message names the session.
  --chats FILE        JSON list exported by the agent from the past-chats tools:
                      [{"title":..., "updated_at":..., "created_at":..., "url":..., "summary":...}]
                      Chat timestamps are coarse (created/updated only), so they count as
                      evidence of *what* was worked on, and as weak timing evidence.

Hour estimate (a first pass the agent then reviews — never submitted as-is):
  Confidence: high only with session transcripts (they record the whole working
  session); medium with several distinct activity times over an hour or more; low
  otherwise. Sessions that are only commits with >200 changed lines are flagged
  likely_undercounted: the work happened before the commit and isn't visible.
  Events on the same day closer together than --gap minutes (default 45) form one
  session. Session time = last event − first event + --lead minutes (default 20, the
  thinking/reading before the first recorded action). A session with a single event
  counts --single minutes (default 30). Day total is rounded to the nearest 0.25 h.

Output: JSON (days → sessions → events, plus totals) and, with --markdown, a readable
activity log next to it.

Requires: Python 3.9+ (zoneinfo). git on PATH for --repo.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache", ".DS_Store"}


def parse_ts(v: str, tz: ZoneInfo) -> dt.datetime | None:
    if not v:
        return None
    try:
        t = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=tz)
    return t.astimezone(tz)


# ------------------------------------------------------------------ sources ---
def git_events(repo: Path, start: dt.datetime, end: dt.datetime, authors: list[str], tz) -> list[dict]:
    if not (repo / ".git").exists():
        print(f"skip (not a git repo): {repo}", file=sys.stderr)
        return []
    if not authors:
        try:
            authors = [subprocess.run(["git", "-C", str(repo), "config", "user.email"],
                                      capture_output=True, text=True).stdout.strip()]
        except Exception:
            authors = []
    cmd = ["git", "-C", str(repo), "log", "--all", "--no-merges",
           f"--since={start.isoformat()}", f"--until={end.isoformat()}",
           "--pretty=format:@@%H|%aI|%ae|%s", "--numstat"]
    for a in authors:
        if a:
            cmd.append(f"--author={a}")
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    events, cur = [], None
    for line in out.splitlines():
        if line.startswith("@@"):
            h, when, email, subj = line[2:].split("|", 3)
            cur = {"ts": parse_ts(when, tz), "source": "git", "repo": repo.resolve().name,
                   "label": subj, "ref": h[:8], "files": [], "added": 0, "deleted": 0}
            events.append(cur)
        elif line.strip() and cur is not None:
            parts = line.split("\t")
            if len(parts) == 3:
                a, d, f = parts
                cur["files"].append(f)
                cur["added"] += int(a) if a.isdigit() else 0
                cur["deleted"] += int(d) if d.isdigit() else 0
    for e in events:
        e["detail"] = f"{len(e['files'])} files, +{e['added']}/-{e['deleted']}"
        e["files"] = e["files"][:12]
    return events


def file_events(root: Path, start: dt.datetime, end: dt.datetime, tz) -> list[dict]:
    events = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if fn.startswith(".") or fn.startswith("~$"):
                continue
            p = Path(dirpath) / fn
            try:
                m = dt.datetime.fromtimestamp(p.stat().st_mtime, tz)
            except OSError:
                continue
            if start <= m <= end:
                events.append({"ts": m, "source": "file", "label": str(p.relative_to(root)),
                               "folder": root.name, "detail": "modified"})
    return events


def transcript_events(pattern: str, start, end, tz) -> list[dict]:
    events = []
    for f in glob.glob(os.path.expanduser(pattern)):
        title, points = None, []
        try:
            with open(f, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    ts = parse_ts(rec.get("timestamp") or rec.get("created_at") or "", tz)
                    if ts is None or not (start <= ts <= end):
                        continue
                    role = rec.get("type") or (rec.get("message") or {}).get("role")
                    if title is None and role == "user":
                        msg = (rec.get("message") or {}).get("content")
                        if isinstance(msg, list):
                            msg = " ".join(c.get("text", "") for c in msg if isinstance(c, dict))
                        if isinstance(msg, str) and msg.strip() and not msg.lstrip().startswith("<"):
                            title = " ".join(msg.split())[:120]
                    points.append((ts, role))
        except OSError:
            continue
        for ts, role in points:
            events.append({"ts": ts, "source": "session", "label": title or Path(f).stem,
                           "session_file": Path(f).name, "detail": role or ""})
    return events


def chat_events(path: Path, start, end, tz) -> list[dict]:
    events = []
    for c in json.loads(path.read_text()):
        for key in ("created_at", "updated_at"):
            ts = parse_ts(c.get(key, ""), tz)
            if ts and start <= ts <= end:
                events.append({"ts": ts, "source": "chat", "label": c.get("title") or "(untitled chat)",
                               "url": c.get("url"), "detail": key, "summary": c.get("summary", "")[:300]})
    return events


# ---------------------------------------------------------------- sessions ---
def sessionize(events, gap_min, lead_min, single_min):
    days: dict[str, list] = {}
    for e in sorted(events, key=lambda e: e["ts"]):
        days.setdefault(e["ts"].date().isoformat(), []).append(e)
    out = []
    for day, evs in sorted(days.items()):
        sessions, cur = [], [evs[0]]
        for e in evs[1:]:
            if (e["ts"] - cur[-1]["ts"]).total_seconds() / 60 <= gap_min:
                cur.append(e)
            else:
                sessions.append(cur); cur = [e]
        sessions.append(cur)
        srows, total = [], 0.0
        for s in sessions:
            span = (s[-1]["ts"] - s[0]["ts"]).total_seconds() / 60
            minutes = max(single_min, span + lead_min)
            total += minutes
            churn = sum(e.get("added", 0) + e.get("deleted", 0) for e in s if e["source"] == "git")
            git_only = all(e["source"] == "git" for e in s)
            srows.append({
                "likely_undercounted": bool(git_only and churn > 200),
                "git_churn": churn,
                "start": s[0]["ts"].strftime("%H:%M"), "end": s[-1]["ts"].strftime("%H:%M"),
                "minutes": round(minutes), "sources": sorted({e["source"] for e in s}),
                "events": [{k: (v.isoformat() if isinstance(v, dt.datetime) else v) for k, v in e.items()}
                           for e in _dedupe(s)],
            })
        has_session = any("session" in r["sources"] for r in srows)
        distinct_times = len({e["ts"].replace(second=0, microsecond=0) for e in evs})
        spread = (evs[-1]["ts"] - evs[0]["ts"]).total_seconds() / 3600
        conf = ("high" if has_session else
                "medium" if distinct_times >= 3 and spread >= 1 else "low")
        if any(r["likely_undercounted"] for r in srows) and conf == "high":
            conf = "medium"
        out.append({"date": day, "weekday": dt.date.fromisoformat(day).strftime("%a"),
                    "estimated_hours": round(total / 60 * 4) / 4, "confidence": conf,
                    "first": evs[0]["ts"].strftime("%H:%M"), "last": evs[-1]["ts"].strftime("%H:%M"),
                    "sessions": srows})
    return out


def _dedupe(evs):
    """Collapse runs of transcript points from the same session into one event per session."""
    seen, out = {}, []
    for e in evs:
        if e["source"] == "session":
            k = e.get("session_file")
            if k in seen:
                seen[k]["points"] += 1; seen[k]["last_ts"] = e["ts"]
                continue
            e = dict(e); e["points"] = 1; e["last_ts"] = e["ts"]; seen[k] = e
        out.append(e)
    return out


def to_markdown(result) -> str:
    L = [f"# Activity log — {result['start']} to {result['end']}", "",
         f"Sources: {', '.join(result['sources']) or 'none'} · timezone {result['tz']} · "
         f"session gap {result['params']['gap_min']} min, lead-in {result['params']['lead_min']} min, "
         f"single-event {result['params']['single_min']} min", "",
         "| Day | First–last | Sessions | Est. hours | Confidence |", "|---|---|---|---|---|"]
    for d in result["days"]:
        L.append(f"| {d['weekday']} {d['date']} | {d['first']}–{d['last']} | {len(d['sessions'])} | "
                 f"{d['estimated_hours']:.2f} | {d['confidence']} |")
    L.append(f"| **Total** | | | **{result['total_hours']:.2f}** | |")
    for d in result["days"]:
        L += ["", f"## {d['weekday']} {d['date']} — {d['estimated_hours']:.2f} h ({d['confidence']})"]
        for s in d["sessions"]:
            flag = " ⚠ likely undercounted — commit-only session with large changes; work happened before the commit" if s.get("likely_undercounted") else ""
            L.append(f"- **{s['start']}–{s['end']}** ({s['minutes']} min; {', '.join(s['sources'])}){flag}")
            for e in s["events"]:
                if e["source"] == "git":
                    L.append(f"  - commit `{e['ref']}` [{e['repo']}] {e['label']} — {e['detail']}")
                elif e["source"] == "file":
                    L.append(f"  - file [{e['folder']}] {e['label']}")
                elif e["source"] == "session":
                    L.append(f"  - session: {e['label']} ({e['points']} turns)")
                elif e["source"] == "chat":
                    L.append(f"  - chat ({e['detail']}): {e['label']}")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", required=True, type=dt.date.fromisoformat)
    ap.add_argument("--end", required=True, type=dt.date.fromisoformat, help="inclusive")
    ap.add_argument("--repo", action="append", default=[], type=lambda p: Path(os.path.expanduser(p)))
    ap.add_argument("--author", action="append", default=[], help="git author email/name (default: repo's user.email)")
    ap.add_argument("--outputs", action="append", default=[], type=lambda p: Path(os.path.expanduser(p)))
    ap.add_argument("--transcripts", action="append", default=[])
    ap.add_argument("--chats", type=Path)
    ap.add_argument("--tz", default="America/New_York")
    ap.add_argument("--gap", type=int, default=45, dest="gap_min")
    ap.add_argument("--lead", type=int, default=20, dest="lead_min")
    ap.add_argument("--single", type=int, default=30, dest="single_min")
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--markdown", action="store_true", help="also write <out>.md")
    a = ap.parse_args()

    tz = ZoneInfo(a.tz)
    start = dt.datetime.combine(a.start, dt.time.min, tz)
    end = dt.datetime.combine(a.end, dt.time.max, tz)
    events, sources = [], []
    for r in a.repo:
        ev = git_events(r, start, end, a.author, tz); events += ev; sources.append(f"git:{r.name}({len(ev)})")
    for o in a.outputs:
        ev = file_events(o, start, end, tz); events += ev; sources.append(f"files:{o.name}({len(ev)})")
    for t in a.transcripts:
        ev = transcript_events(t, start, end, tz); events += ev; sources.append(f"transcripts({len(ev)} points)")
    if a.chats:
        ev = chat_events(a.chats, start, end, tz); events += ev; sources.append(f"chats({len(ev)})")
    events = [e for e in events if e.get("ts")]

    days = sessionize(events, a.gap_min, a.lead_min, a.single_min) if events else []
    result = {"start": a.start.isoformat(), "end": a.end.isoformat(), "tz": a.tz, "sources": sources,
              "params": {"gap_min": a.gap_min, "lead_min": a.lead_min, "single_min": a.single_min},
              "total_hours": sum(d["estimated_hours"] for d in days), "days": days}
    text = json.dumps(result, indent=2, default=str)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text)
        print(f"Wrote {a.out}")
        if a.markdown:
            md = a.out.with_suffix(".md"); md.write_text(to_markdown(result)); print(f"Wrote {md}")
    else:
        print(to_markdown(result) if a.markdown else text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
