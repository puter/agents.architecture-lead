#!/usr/bin/env python3
"""
Render the engagement roadmap from outputs/plan/roadmap.yaml.

Two views:
  --mode plan     Baseline roadmap for the project plan (Section 4).
  --mode status   Full-page "where we are" roadmap: one row per phase, today
                  line, % complete, baseline ghost bars, milestone shifts,
                  DEV-### callouts. Use as an appendix or for detailed reviews.
  --mode plan-compact  Document-width baseline roadmap for the project plan, in the
                  same visual language as the status strip (use this in Word docs).
  --mode compact  Half-page status strip for the top of a progress update:
                  milestones / current / baseline lanes, today line, one-line
                  deviation footer. Sized to the template's text width
                  (--width, default 7.0in).

Also:
  --milestone-table   Print the progress update's Section 4 milestone table
                      (Markdown) to stdout.
  --check             Validate only. Exit 2 if any of:
                        * a baseline-vs-forecast slip beyond tolerance has no DEV-### entry;
                        * a deviation with response cr_raised names no CR in change_requests;
                        * a rebaselines entry names a CR that isn't approved;
                        * a change request is malformed (bad status, approved without
                          decided_on/decided_by, unknown DEV/phase/milestone);
                        * the RAID register fails `raid.py check` (see --raid).
  --raid PATH         RAID register to check with --check / read with --raid-table.
                      Default: raid.yaml next to the roadmap, or one folder up
                      (outputs/raid.yaml for outputs/plan/roadmap.yaml).
  --raid-table KIND   Print a table generated from the RAID register (kinds as in
                      `raid.py table`: plan-assumptions, plan-risks, brief,
                      update-risks, asks, ...). --since limits update-risks.
  --cr-table CR-##    Print the change request's schedule impact: baseline →
                      proposed date for every phase and milestone it moves.
  --mode cr --cr CR-##  Status strip drawn with the CR's proposed dates as the
                      forecast, against the baseline (for the change request).

Usage:
  python render_roadmap.py outputs/plan/roadmap.yaml --mode plan \
      -o outputs/plan/roadmap-baseline.png
  python render_roadmap.py outputs/plan/roadmap.yaml --mode status \
      --as-of 2027-01-15 -o outputs/status/roadmap-2027-01-15.png
  python render_roadmap.py outputs/plan/roadmap.yaml --as-of 2027-01-15 \
      --milestone-table

Requires: matplotlib, pyyaml (falls back to JSON if the file is .json).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- palette ---
# Neutral defaults. Override any of these under `style.colors` in roadmap.yaml
# to match the Smart Data template's brand colours.
DEFAULT_COLORS = {
    "done": "#1F3A5F",        # completed portion of a phase
    "remaining": "#9DB4CF",   # remaining portion of a phase
    "baseline": "#C9CED6",    # ghost baseline bar / ghost milestone
    "deviation": "#D9822B",   # anything that departs from baseline
    "late": "#C0392B",        # past due and not complete
    "today": "#C0392B",       # today line
    "milestone": "#1F3A5F",
    "text": "#1E1E1E",
    "muted": "#6B7280",
    "grid": "#E5E7EB",
}


# ---------------------------------------------------------------- loading ---
def load(path: Path) -> dict:
    text = path.read_text()
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("pyyaml is not installed: pip install pyyaml (or supply roadmap.json)")
    return yaml.safe_load(text)


def d(v) -> dt.date | None:
    if v in (None, "", "null"):
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    return dt.date.fromisoformat(str(v))


def span(item: dict, key: str) -> tuple[dt.date | None, dt.date | None]:
    s = item.get(key) or {}
    return d(s.get("start")), d(s.get("end"))


def phase_current(p: dict) -> tuple[dt.date, dt.date]:
    """Current best view of a phase: actual > forecast > baseline, per end."""
    bs, be = span(p, "baseline")
    fs, fe = span(p, "forecast")
    as_, ae = span(p, "actual")
    return (as_ or fs or bs), (ae or fe or be)


def ms_current(m: dict) -> dt.date:
    return d(m.get("actual")) or d(m.get("forecast")) or d(m.get("baseline"))


def workdays_between(a: dt.date, b: dt.date) -> int:
    """Signed calendar-day variance (kept simple and explainable to clients)."""
    return (b - a).days


# -------------------------------------------------------------- deviation ---
def deviation_index(data: dict) -> dict[str, list[dict]]:
    idx: dict[str, list[dict]] = {}
    for dev in data.get("deviations") or []:
        for target in dev.get("affects") or []:
            idx.setdefault(target, []).append(dev)
    return idx


def open_devs(devs: list[dict]) -> list[dict]:
    return [x for x in devs if (x.get("status") or "open").lower() != "closed"]


def find_slips(data: dict) -> list[tuple[str, str, int]]:
    """(id, what, variance_days) for every slip beyond tolerance."""
    tol = int(data.get("tolerance_days", 0))
    out = []
    for p in data.get("phases") or []:
        bs, be = span(p, "baseline")
        cs, ce = phase_current(p)
        if bs and cs and abs((cs - bs).days) > tol:
            out.append((p["id"], "start", (cs - bs).days))
        if be and ce and abs((ce - be).days) > tol:
            out.append((p["id"], "end", (ce - be).days))
    for m in data.get("milestones") or []:
        b, c = d(m.get("baseline")), ms_current(m)
        if b and c and abs((c - b).days) > tol:
            out.append((m["id"], "date", (c - b).days))
    return out


def undocumented_slips(data: dict) -> list[tuple[str, str, int]]:
    idx = deviation_index(data)
    return [s for s in find_slips(data) if s[0] not in idx]


CR_STATUSES = ("draft", "submitted", "approved", "rejected", "withdrawn")


def cr_problems(data: dict) -> list[str]:
    """Change-request rules --check enforces."""
    crs = {c.get("id"): c for c in data.get("change_requests") or []}
    devs = {x.get("id") for x in data.get("deviations") or []}
    known = {p.get("id") for p in data.get("phases") or []} | {m.get("id") for m in data.get("milestones") or []}
    out = []
    for x in data.get("deviations") or []:
        if str(x.get("response", "")).lower() == "cr_raised":
            if not x.get("cr"):
                out.append(f"{x['id']} has response cr_raised but names no `cr: CR-##`")
            elif x["cr"] not in crs:
                out.append(f"{x['id']} names {x['cr']}, which is not in change_requests")
    for rb in data.get("rebaselines") or []:
        c = crs.get(rb.get("cr"))
        if not c:
            out.append(f"re-baseline v{rb.get('version')} names {rb.get('cr')}, which is not in change_requests")
        elif str(c.get("status", "")).lower() != "approved":
            out.append(f"re-baseline v{rb.get('version')} names {rb.get('cr')}, whose status is "
                       f"{c.get('status')!r}, not approved")
    for cid, c in crs.items():
        if not re.fullmatch(r"CR-\d{2,}", str(cid)):
            out.append(f"change request ID {cid!r} should look like CR-01")
        st = str(c.get("status", "")).lower()
        if st not in CR_STATUSES:
            out.append(f"{cid}: status {c.get('status')!r} is not one of {', '.join(CR_STATUSES)}")
        if st in ("approved", "rejected") and not (c.get("decided_on") and c.get("decided_by")):
            out.append(f"{cid}: {st} but decided_on / decided_by not recorded")
        for dv in c.get("from_deviations") or []:
            if dv not in devs:
                out.append(f"{cid}: from_deviations names {dv}, which is not in deviations")
        prop = c.get("proposed") or {}
        for k in list((prop.get("phases") or {})) + list((prop.get("milestones") or {})):
            if k not in known:
                out.append(f"{cid}: proposed dates for {k}, which the roadmap doesn't define")
    return out


def cr_get(data: dict, cid: str) -> dict:
    for c in data.get("change_requests") or []:
        if c.get("id") == cid:
            return c
    sys.exit(f"{cid} is not in roadmap.yaml change_requests")


def cr_table(data: dict, cid: str) -> str:
    c = cr_get(data, cid)
    prop = c.get("proposed") or {}
    fmt = lambda x: f"{x.day} {x:%b %Y}" if x else "—"
    rows = ["| ID | What's true for you | Baseline | Now expected | If approved | Change vs baseline |",
            "|----|---------------------|----------|--------------|-------------|--------------------|"]
    for p in data.get("phases") or []:
        new = (prop.get("phases") or {}).get(p["id"])
        if not new:
            continue
        bs, be = span(p, "baseline")
        cs, ce = phase_current(p)
        ns, ne = d(new.get("start")) or bs, d(new.get("end")) or be
        rows.append(f"| {p['id']} | {p['name']} | {fmt(bs)} – {fmt(be)} | {fmt(cs)} – {fmt(ce)} | "
                    f"{fmt(ns)} – {fmt(ne)} | end {(ne - be).days:+d} days |")
    for m in data.get("milestones") or []:
        new = d((prop.get("milestones") or {}).get(m["id"]))
        if not new:
            continue
        b = d(m.get("baseline"))
        rows.append(f"| {m['id']} | {m['name']} | {fmt(b)} | {fmt(ms_current(m))} | {fmt(new)} | "
                    f"{(new - b).days:+d} days |")
    unchanged = [m["id"] for m in data.get("milestones") or [] if m["id"] not in (prop.get("milestones") or {})]
    if unchanged:
        rows.append(f"\nNot affected: {', '.join(unchanged)}.")
    return "\n".join(rows)


def cr_view(data: dict, cid: str) -> dict:
    """A copy of the roadmap whose forecasts are the CR's proposed dates."""
    import copy
    c = cr_get(data, cid)
    prop = c.get("proposed") or {}
    v = copy.deepcopy(data)
    moved = []
    for p in v.get("phases") or []:
        new = (prop.get("phases") or {}).get(p["id"])
        if new:
            p["forecast"] = {**(p.get("forecast") or {}), **{k: d(x) for k, x in new.items()}}
            moved.append(p["id"])
    for m in v.get("milestones") or []:
        new = (prop.get("milestones") or {}).get(m["id"])
        if new:
            m["forecast"] = d(new)
            moved.append(m["id"])
    v["deviations"] = [x for x in v.get("deviations") or [] if (x.get("status") or "open").lower() != "closed"] + \
        [{"id": cid, "affects": moved, "status": "open"}]
    return v


def find_raid(roadmap: Path, explicit: Path | None) -> Path | None:
    if explicit:
        return explicit
    for cand in (roadmap.parent / "raid.yaml", roadmap.parent.parent / "raid.yaml"):
        if cand.exists():
            return cand
    return None


# ------------------------------------------------------------------ table ---
def milestone_status(m: dict, as_of: dt.date, tol: int) -> str:
    b, actual, cur = d(m.get("baseline")), d(m.get("actual")), ms_current(m)
    if actual:
        return "✅ Complete" if (actual - b).days <= tol else "✅ Complete (late)"
    if cur and cur < as_of:
        return "🔴 Overdue"
    if b and cur and (cur - b).days > tol:
        return "🟡 Later than planned"
    phase_started = cur and b and as_of >= (b - dt.timedelta(days=21))
    return "🟢 On track" if phase_started else "⚪ Not started"


def milestone_table(data: dict, as_of: dt.date) -> str:
    tol = int(data.get("tolerance_days", 0))
    idx = deviation_index(data)
    rows = [
        "| ID | What's true for you | Planned | Expected / Actual | Variance | Status | Change |",
        "|----|---------------------|---------|-------------------|----------|--------|--------|",
    ]
    for m in data.get("milestones") or []:
        b, a, cur = d(m.get("baseline")), d(m.get("actual")), ms_current(m)
        var = (cur - b).days if (b and cur) else 0
        var_s = "—" if var == 0 else f"{var:+d} days"
        fmt = lambda x: f"{x.day} {x:%b %Y}"
        fa = f"{fmt(a)} (actual)" if a else (fmt(cur) if cur else "—")
        devs = ", ".join(x["id"] for x in idx.get(m["id"], [])) or "—"
        rows.append(
            f"| {m['id']} | {m['name']} | {fmt(b) if b else '—'} | {fa} | "
            f"{var_s} | {milestone_status(m, as_of, tol)} | {devs} |"
        )
    return "\n".join(rows)


# ----------------------------------------------------------------- render ---
def render(data: dict, mode: str, as_of: dt.date | None, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    colors = {**DEFAULT_COLORS, **((data.get("style") or {}).get("colors") or {})}
    font = (data.get("style") or {}).get("font")
    if font:
        plt.rcParams["font.family"] = font

    phases = data.get("phases") or []
    milestones = data.get("milestones") or []
    tol = int(data.get("tolerance_days", 0))
    idx = deviation_index(data)
    status = mode == "status"

    # --- extent
    dates = []
    for p in phases:
        for k in ("baseline", "forecast", "actual"):
            dates += [x for x in span(p, k) if x]
    for m in milestones:
        dates += [x for x in (d(m.get("baseline")), d(m.get("forecast")), d(m.get("actual"))) if x]
    if status and as_of:
        dates.append(as_of)
    lo, hi = min(dates), max(dates)
    pad = max(3, (hi - lo).days // 25)
    x_lo, x_hi = lo - dt.timedelta(days=pad), hi + dt.timedelta(days=pad * 6)

    n = len(phases)
    fig_h = 1.6 + 0.85 * n + 0.6
    fig, ax = plt.subplots(figsize=(13, fig_h), dpi=200)

    num = mdates.date2num
    bar_h = 0.42
    ms_by_phase: dict[str, list[dict]] = {}
    for m in milestones:
        ms_by_phase.setdefault(m.get("phase", ""), []).append(m)

    for i, p in enumerate(phases):
        y = n - 1 - i
        bs, be = span(p, "baseline")
        cs, ce = phase_current(p) if status else (bs, be)
        devs = open_devs(idx.get(p["id"], [])) if status else []
        moved = status and (
            (bs and cs and abs((cs - bs).days) > tol) or (be and ce and abs((ce - be).days) > tol)
        )

        # ghost baseline (status only): thin bar just below the main bar
        if status:
            ax.barh(y - bar_h / 2 - 0.07, num(be) - num(bs), left=num(bs), height=0.1,
                    color=colors["baseline"], edgecolor="none", zorder=1)

        width = num(ce) - num(cs)
        if status:
            pct = max(0, min(100, float(p.get("percent_complete") or 0))) / 100.0
            ax.barh(y, width, left=num(cs), height=bar_h, color="white",
                    edgecolor=colors["deviation"] if moved or devs else colors["remaining"],
                    linewidth=1.8 if moved or devs else 1.0, zorder=2)
            ax.barh(y, width, left=num(cs), height=bar_h, color=colors["remaining"],
                    alpha=0.45, edgecolor="none", zorder=2)
            if pct > 0:
                ax.barh(y, width * pct, left=num(cs), height=bar_h, color=colors["done"],
                        edgecolor="none", zorder=3)
            overdue = as_of and ce < as_of and pct < 1.0
            if overdue:
                ax.barh(y, width, left=num(cs), height=bar_h, color="none",
                        edgecolor=colors["late"], linewidth=2.2, zorder=4)
            label = f"{int(round(pct * 100))}%"
            ax.text(num(cs) + width / 2, y, label, ha="center", va="center", fontsize=8,
                    color="white" if pct >= 0.5 else colors["text"], zorder=5, fontweight="bold")
        else:
            ax.barh(y, width, left=num(cs), height=bar_h, color=colors["done"],
                    edgecolor="none", zorder=2)

        # milestones on this phase row
        for m in ms_by_phase.get(p["id"], []):
            b = d(m.get("baseline"))
            cur = ms_current(m) if status else b
            hit = status and d(m.get("actual")) is not None
            m_moved = status and b and cur and abs((cur - b).days) > tol
            if m_moved:
                ax.plot(num(b), y + bar_h / 2 + 0.17, marker="D", markersize=8,
                        markerfacecolor="white", markeredgecolor=colors["baseline"],
                        markeredgewidth=1.4, zorder=5)
                ax.annotate("", xy=(num(cur), y + bar_h / 2 + 0.17),
                            xytext=(num(b), y + bar_h / 2 + 0.17),
                            arrowprops=dict(arrowstyle="->", color=colors["deviation"],
                                            lw=1.2, linestyle="--"), zorder=5)
            edge = colors["deviation"] if m_moved else colors["milestone"]
            face = edge if (hit or not status) else "white"
            ax.plot(num(cur), y + bar_h / 2 + 0.17, marker="D", markersize=9,
                    markerfacecolor=face, markeredgecolor=edge, markeredgewidth=1.6, zorder=6)
            ax.text(num(cur), y + bar_h / 2 + 0.38, m["id"], ha="center", va="bottom",
                    fontsize=7.5, color=edge, fontweight="bold", zorder=6)

        # deviation callouts to the right of the bar
        all_devs = []
        if status:
            all_devs = list(devs)
            for m in ms_by_phase.get(p["id"], []):
                all_devs += [x for x in open_devs(idx.get(m["id"], [])) if x not in all_devs]
        if all_devs:
            right = max(num(ce), num(be))
            txt = "  ".join(x["id"] for x in all_devs)
            ax.text(right + pad * 0.6, y, f"{txt}", va="center", ha="left", fontsize=8,
                    color=colors["deviation"], fontweight="bold", zorder=6)

    # today line
    if status and as_of:
        ax.axvline(num(as_of), color=colors["today"], lw=1.4, zorder=7)
        ax.text(num(as_of), n - 0.35, f" Today · {as_of:%d %b}", color=colors["today"],
                fontsize=8.5, fontweight="bold", va="bottom", ha="left", zorder=7)

    # axes
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{p['id']}  {p['name']}" for p in reversed(phases)], fontsize=9.5,
                       color=colors["text"])
    ax.set_ylim(-0.8, n - 0.1 + 0.55)
    ax.set_xlim(num(x_lo), num(x_hi))
    span_days = (x_hi - x_lo).days
    if span_days <= 120:
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=1 if span_days <= 70 else 2))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    else:
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.tick_params(axis="x", labelsize=8, colors=colors["muted"])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=colors["grid"], lw=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(colors["grid"])

    base = data.get("baseline") or {}
    title = data.get("engagement", "Project Roadmap")
    if status:
        sub = f"Progress as of {as_of:%d %b %Y}  ·  reported against Baseline v{base.get('version', '1.0')}"
    else:
        approved = base.get("approved")
        sub = f"Baseline v{base.get('version', '1.0')}" + (f"  ·  approved {d(approved):%d %b %Y}" if approved else "  ·  draft — not yet approved")
    fig.text(0.01, 0.985, title, fontsize=13, fontweight="bold", color=colors["text"], va="top")
    fig.text(0.01, 0.985 - 0.32 / fig_h, sub, fontsize=9, color=colors["muted"], va="top")

    # legend
    if status:
        handles = [
            Patch(color=colors["done"], label="Complete"),
            Patch(facecolor=colors["remaining"], alpha=0.6, label="Remaining"),
            Patch(color=colors["baseline"], label="Baseline"),
            Line2D([], [], marker="D", ls="", markerfacecolor=colors["milestone"],
                   markeredgecolor=colors["milestone"], label="Milestone met"),
            Line2D([], [], marker="D", ls="", markerfacecolor="white",
                   markeredgecolor=colors["milestone"], label="Milestone pending"),
            Patch(facecolor="white", edgecolor=colors["deviation"], lw=1.8, label="Deviation from baseline"),
        ]
    else:
        handles = [
            Patch(color=colors["done"], label="Phase"),
            Line2D([], [], marker="D", ls="", markerfacecolor=colors["milestone"],
                   markeredgecolor=colors["milestone"], label="Milestone"),
        ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.09 - 0.25 / fig_h),
              ncol=len(handles), frameon=False, fontsize=8)

    fig.subplots_adjust(left=0.2, right=0.98, top=1 - 0.75 / fig_h, bottom=0.55 / fig_h + 0.12)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# --------------------------------------------------------- compact render ---
def assign_lanes(items: list[tuple[dt.date, dt.date, dict]]) -> list[int]:
    """Greedy lane packing: sequential phases share one lane; overlaps stack."""
    lane_ends: list[dt.date] = []
    lanes = []
    for s, e, _ in items:
        for i, end in enumerate(lane_ends):
            if s > end:
                lane_ends[i] = e
                lanes.append(i)
                break
        else:
            lane_ends.append(e)
            lanes.append(len(lane_ends) - 1)
    return lanes


def render_compact(data: dict, as_of: dt.date | None, out: Path, width_in: float = 7.0,
                   show_title: bool = False, plan: bool = False, footer: str | None = None,
                   heading: str | None = None) -> None:
    """Half-page status strip for the top of a progress update.

    Layout, top to bottom: milestone lane · current/forecast lane(s) with %
    complete · thin baseline lane (shift shows as an offset) · month axis ·
    one-line footer with legend and open deviations.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.patheffects as pe
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    colors = {**DEFAULT_COLORS, **((data.get("style") or {}).get("colors") or {})}
    font = (data.get("style") or {}).get("font")
    if font:
        plt.rcParams["font.family"] = font
    num = mdates.date2num

    phases = data.get("phases") or []
    milestones = data.get("milestones") or []
    tol = int(data.get("tolerance_days", 0))
    idx = deviation_index(data)

    cur = sorted([((*span(p, "baseline"), p) if plan else (*phase_current(p), p)) for p in phases],
                 key=lambda t: t[0])
    base = sorted([(*span(p, "baseline"), p) for p in phases], key=lambda t: t[0])
    cur_lanes = assign_lanes(cur)
    base_lanes = assign_lanes(base)
    n_cur, n_base = max(cur_lanes) + 1, max(base_lanes) + 1

    dates = [x for s, e, _ in cur + base for x in (s, e)]
    dates += [x for m in milestones for x in (d(m.get("baseline")), ms_current(m)) if x]
    if as_of and not plan:
        dates.append(as_of)
    lo, hi = min(dates), max(dates)
    pad = max(2, (hi - lo).days // 40)
    x_lo, x_hi = lo - dt.timedelta(days=pad), hi + dt.timedelta(days=pad)

    # vertical layout (data units): baseline lanes at bottom, then current, then milestones
    bl_h, cur_h, gap = 0.22, 0.62, 0.18
    if plan:
        n_base, bl_h, gap = 0, 0.0, 0.0
    y_base0 = 0.0
    y_cur0 = y_base0 + n_base * (bl_h + 0.06) + gap
    y_ms = y_cur0 + n_cur * (cur_h + 0.1) + 0.28
    top = y_ms + 0.68

    height_in = 0.55 + top * 0.62 + (0.3 if show_title else 0)
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=220)
    days_per_in = (x_hi - x_lo).days / (width_in * 0.9)

    def fits(text: str, start: dt.date, end: dt.date, pt: float = 6.5) -> bool:
        need_in = len(text) * pt * 0.55 / 72 + 0.08
        return (end - start).days / days_per_in >= need_in

    # month bands for orientation
    m = dt.date(x_lo.year, x_lo.month, 1)
    shade = False
    while m <= x_hi:
        nxt = dt.date(m.year + (m.month // 12), m.month % 12 + 1, 1)
        if shade:
            ax.axvspan(num(max(m, x_lo)), num(min(nxt, x_hi)), color="#F6F7F9", zorder=0, lw=0)
        shade = not shade
        m = nxt

    # baseline lane
    for (s, e, p), lane in ([] if plan else zip(base, base_lanes)):
        y = y_base0 + lane * (bl_h + 0.06)
        ax.barh(y, num(e) - num(s), left=num(s), height=bl_h, align="edge",
                color=colors["baseline"], edgecolor="white", lw=0.8, zorder=2)
        if fits(p["id"], s, e, 5.5):
            ax.text(num(s) + (num(e) - num(s)) / 2, y + bl_h / 2, p["id"], ha="center",
                    va="center", fontsize=5.5, color=colors["muted"], zorder=3)
    if not plan:
        ax.text(num(x_lo), y_base0 + n_base * (bl_h + 0.06) / 2, "Baseline ", ha="right",
                va="center", fontsize=6.5, color=colors["muted"])

    # current lane(s)
    for (s, e, p), lane in zip(cur, cur_lanes):
        y = y_cur0 + lane * (cur_h + 0.1)
        bs, be = span(p, "baseline")
        moved = (bs and abs((s - bs).days) > tol) or (be and abs((e - be).days) > tol)
        devs = open_devs(idx.get(p["id"], []))
        pct = 1.0 if plan else max(0, min(100, float(p.get("percent_complete") or 0))) / 100.0
        if plan:
            moved, devs = False, []
        w = num(e) - num(s)
        overdue = (not plan) and e < as_of and pct < 1.0
        edge = colors["late"] if overdue else (colors["deviation"] if (moved or devs) else "white")
        ax.barh(y, w, left=num(s), height=cur_h, align="edge", color=colors["remaining"],
                alpha=0.55, lw=0, zorder=2)
        if pct:
            ax.barh(y, w * pct, left=num(s), height=cur_h, align="edge", color=colors["done"],
                    lw=0, zorder=3)
        ax.barh(y, w, left=num(s), height=cur_h, align="edge", color="none", edgecolor=edge,
                lw=1.6 if edge != "white" else 0.8, zorder=4)
        long = f"{p['id']} {p['name']}" if plan else f"{p['id']} {p['name']} · {int(round(pct * 100))}%"
        mid = p["id"] if plan else f"{p['id']} · {int(round(pct * 100))}%"
        label = long if fits(long, s, e) else (mid if fits(mid, s, e) else p["id"])
        if plan:
            ax.text(num(s) + w / 2, y + cur_h / 2, label, ha="center", va="center", fontsize=6.5,
                    color="white", fontweight="bold", zorder=5)
        else:
            ax.text(num(s) + w / 2, y + cur_h / 2, label, ha="center", va="center", fontsize=6.5,
                    color=colors["text"], fontweight="bold", zorder=5,
                    path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
    ax.text(num(x_lo), y_cur0 + n_cur * (cur_h + 0.1) / 2 - 0.05, "Phases " if plan else "Current ", ha="right",
            va="center", fontsize=6.5, color=colors["text"], fontweight="bold")

    # milestone lane
    for mrow in milestones:
        b, c = d(mrow.get("baseline")), ms_current(mrow)
        if plan:
            c = b
        hit = plan or d(mrow.get("actual")) is not None
        moved = b and c and abs((c - b).days) > tol
        edge = colors["deviation"] if moved else colors["milestone"]
        if not plan and not hit and c < as_of:
            edge = colors["late"]
        if moved:
            ax.plot(num(b), y_ms, marker="D", ms=5, mfc="white", mec=colors["baseline"],
                    mew=1.1, zorder=5)
            ax.annotate("", xy=(num(c), y_ms), xytext=(num(b), y_ms),
                        arrowprops=dict(arrowstyle="-|>", color=edge, lw=0.9,
                                        mutation_scale=6, shrinkA=3, shrinkB=4), zorder=5)
        ax.plot(num(c), y_ms, marker="D", ms=6, mfc=edge if hit else "white", mec=edge,
                mew=1.3, zorder=6)
        ax.text(num(c), y_ms + 0.17, mrow["id"], ha="center", va="bottom", fontsize=6,
                color=edge, fontweight="bold", zorder=6)
    ax.text(num(x_lo), y_ms, "Milestones ", ha="right", va="center", fontsize=6.5,
            color=colors["muted"])

    # today
    if not plan:
        ax.plot([num(as_of)] * 2, [-0.05, top - 0.2], color=colors["today"], lw=1.1, zorder=7)
        ax.text(num(as_of), top - 0.18, f"Today {as_of:%d %b}", color=colors["today"],
                fontsize=6, fontweight="bold", va="bottom", ha="center", zorder=7,
                path_effects=[pe.withStroke(linewidth=2, foreground="white")])

    # axes
    ax.set_xlim(num(x_lo), num(x_hi))
    ax.set_ylim(-0.05, top)
    ax.set_yticks([])
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    if (x_hi - x_lo).days <= 75:
        ax.xaxis.set_minor_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
        ax.tick_params(axis="x", which="minor", length=2, color=colors["grid"])
    ax.tick_params(axis="x", labelsize=6.5, colors=colors["muted"], length=2, pad=2)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(colors["grid"])

    # footer: legend keys + deviation summary, one line
    open_ids = [x["id"] for x in data.get("deviations") or []
                if (x.get("status") or "open").lower() != "closed"]
    dev_txt = (f"Open deviations: {', '.join(open_ids)}" if open_ids
               else "No deviations from baseline")
    if plan:
        b = data.get("baseline") or {}
        appr = d(b.get("approved"))
        dev_txt = f"Baseline v{b.get('version', '1.0')}" + (f" · approved {appr.day} {appr:%b %Y}" if appr else " · draft")
        open_ids = []
    if footer:
        dev_txt = footer
    handles = [Patch(color=colors["done"], label="Phase"),
               Line2D([], [], marker="D", ls="", ms=5, mfc=colors["milestone"], mec=colors["milestone"],
                      label="Milestone (baseline date)")] if plan else [
        Patch(color=colors["done"], label="Complete"),
        Patch(facecolor=colors["remaining"], alpha=0.55, label="Remaining"),
        Patch(facecolor="white", edgecolor=colors["deviation"], lw=1.4, label="Deviates from baseline"),
        Line2D([], [], marker="D", ls="", ms=5, mfc=colors["milestone"], mec=colors["milestone"], label="Met"),
        Line2D([], [], marker="D", ls="", ms=5, mfc="white", mec=colors["milestone"], label="Pending"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=len(handles),
               frameon=False, fontsize=6, handlelength=1.1, handleheight=0.8, columnspacing=1.2,
               borderaxespad=0.1)
    fig.text(0.995, 0.01, dev_txt, ha="right", va="bottom", fontsize=6.5, fontweight="bold",
             color=colors["deviation"] if open_ids else colors["done"])

    if show_title:
        b = data.get("baseline") or {}
        head = (f"{data.get('engagement', 'Roadmap')} — Baseline v{b.get('version', '1.0')}" if plan else
                f"{data.get('engagement', 'Roadmap')} — as of {as_of:%d %b %Y} · vs Baseline v{b.get('version', '1.0')}")
        head = heading or head
        fig.text(0.0, 0.995, head, fontsize=7.5, fontweight="bold", color=colors["text"], va="top")

    fig.subplots_adjust(left=0.1, right=0.995, top=0.97 - (0.3 / height_in if show_title else 0),
                        bottom=0.42 / height_in)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor="white", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


# ------------------------------------------------------------------- main ---
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roadmap", type=Path)
    ap.add_argument("--mode", choices=["plan", "plan-compact", "status", "compact", "cr"], default="plan")
    ap.add_argument("--cr", help="--mode cr: the change request to draw")
    ap.add_argument("--width", type=float, default=7.0,
                    help="compact mode: image width in inches (match the template's text width)")
    ap.add_argument("--title", action="store_true", help="compact mode: add a one-line title")
    ap.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--milestone-table", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--raid", type=Path, help="RAID register (default: raid.yaml beside or above the roadmap)")
    ap.add_argument("--raid-table", metavar="KIND")
    ap.add_argument("--since", type=dt.date.fromisoformat, help="--raid-table update-risks: changes after this date")
    ap.add_argument("--cr-table", metavar="CR-##")
    args = ap.parse_args()

    data = load(args.roadmap)
    raid_path = find_raid(args.roadmap, args.raid)
    sys.path.insert(0, str(Path(__file__).resolve().parent))

    if args.raid_table:
        import raid  # type: ignore
        if not raid_path:
            sys.exit("no RAID register found; pass --raid outputs/raid.yaml")
        print(raid.table(raid.load(raid_path), args.raid_table, args.since, args.as_of))
        return 0
    if args.cr_table:
        print(cr_table(data, args.cr_table))
        return 0

    missing = undocumented_slips(data)
    for pid, what, var in missing:
        print(f"WARNING: {pid} {what} is {var:+d}d from baseline with no DEV-### entry "
              f"in roadmap.yaml `deviations`.", file=sys.stderr)

    if args.check:
        problems = cr_problems(data)
        for p in problems:
            print(f"WARNING: {p}", file=sys.stderr)
        raid_errors = []
        if raid_path:
            import raid  # type: ignore
            raid_errors, raid_warn = raid.check(raid.load(raid_path), data, args.as_of)
            for e in raid_errors:
                print(f"WARNING: RAID {e}", file=sys.stderr)
            for w in raid_warn:
                print(f"note: RAID {w}", file=sys.stderr)
        else:
            print("note: no RAID register found (outputs/raid.yaml); RAID checks skipped", file=sys.stderr)
        return 2 if (missing or problems or raid_errors) else 0
    if args.milestone_table:
        print(milestone_table(data, args.as_of))
        return 0
    if not args.out:
        ap.error("-o/--out is required to render an image")
    if args.mode == "compact":
        render_compact(data, args.as_of, args.out, args.width, args.title)
    elif args.mode == "cr":
        if not args.cr:
            ap.error("--mode cr needs --cr CR-##")
        c = cr_get(data, args.cr)
        render_compact(cr_view(data, args.cr), args.as_of, args.out, args.width, args.title,
                       footer=f"{args.cr} if approved: {c.get('title', '')}",
                       heading=f"{data.get('engagement', 'Roadmap')} — {args.cr} proposed dates vs "
                               f"Baseline v{(data.get('baseline') or {}).get('version', '1.0')}")
    elif args.mode == "plan-compact":
        render_compact(data, None, args.out, args.width, args.title, plan=True)
    else:
        render(data, args.mode, args.as_of, args.out)
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
