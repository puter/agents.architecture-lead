---
name: time-recap
description: >
  This skill should be used when the user says "log my time", "recap my
  week", "time recap", "timesheet", "what did I work on this week", "how many
  hours did I spend on <engagement>", or "/time-recap". Run by the
  project-manager agent. It gathers the week's evidence — Cowork chat
  history, documents and other outputs created, session transcripts, and git
  commits — and produces, for each day, a total of estimated hours and one
  note describing the work as progress toward the project plan's outcomes,
  ready to paste into a time-entry app. Internal; the user confirms before
  logging.
metadata:
  version: "0.1.0"
---

## What this produces

**For each day: a total of estimated hours and one note** — the two fields the user's time-entry app takes, so they can paste them straight in. Format: `templates/time-recap-template.md`; worked example: `examples/riverbend-supply/time-recap-2027-W02.md`. No per-activity hours and no tables unless the user asks. Show the list in the chat **and** save it to `outputs/time/time-recap-<YYYY>-W<ww>.md`, with the evidence log `activity-<YYYY>-W<ww>.md/.json` from `scripts/gather_activity.py` beside it.

It is **not** a client document: plain Markdown, **not** the Smart Data template, unless the user asks for that. Per-activity hours, outcome IDs, a CSV, or a Word version are produced only on request. When several engagements had activity, each day has one entry per engagement (headed with its timesheet code), and the header gives per-engagement totals.

## 1. Settle the window and the engagements

- Window: the week the user names; default the most recent Monday–Friday (include weekend days only if there's activity on them). Use the user's timezone.
- Engagements: every project folder with an `outputs/plan/roadmap.yaml`. Each roadmap's optional `time_tracking` block says where that engagement's evidence lives: `repos`, `folders`, `chat_keywords`, and the `timesheet_project` code. If an engagement has no block, ask once which repos and folders belong to it, and offer to add the block.

## 2. Gather the evidence

Use every source that's available; say which ones weren't.

- **Cowork / Claude chat history** — use the past-chats tools: `recent_chats` with `after`/`before` set to the window (page through with `before` until the window is covered), and `conversation_search` with each engagement's `chat_keywords`. Open only the chats that look like engagement work and note in a sentence what was done in each. Write them to `chats.json` as `[{title, created_at, updated_at, url, engagement, summary}]`. Leave out anything personal or unrelated to an engagement.
- **Documents and outputs created** — the engagement's `outputs/` and other `folders` (by modification time), plus artifacts the user created or updated in the window (the Artifact tool's list, if available, shows when each last changed).
- **Session transcripts** — Claude Code / Cowork `.jsonl` transcripts, if they're readable (often under `~/.claude/projects/`). They're the best timing evidence because every turn is timestamped. Skip silently if not accessible.
- **Git commits** — every repo in `time_tracking.repos`, all branches, authored by the user.
- **Calendar** (optional) — if a calendar connector is available, pull the week's meetings with the client or about the engagement. Meetings leave no other evidence.

Then run:

`python scripts/gather_activity.py --start <Mon> --end <Fri> --tz <user tz> --repo <each repo> --outputs <each folder> [--transcripts "<glob>"] [--chats chats.json] -o outputs/time/activity-<YYYY>-W<ww>.json --markdown`

It groups events into work sessions per day (events within 45 minutes are one session; each session gets a 20-minute lead-in; a lone event counts 30 minutes), estimates hours per day, rates confidence, and flags commit-only sessions with large changes as likely undercounted.

## 3. Write the recap

1. **Turn events into activities.** One activity per meaningful piece of work — not one per commit or per file. Merge a chat, the document it produced and the commits that followed into a single activity.
2. **Phrase each activity as work toward an outcome,** in the plan's terms: "Built the data connection for the three acquired branches — O1". Use `roadmap.yaml` for outcome IDs. Planning, status reporting, client meetings and change requests go under **Engagement management**. Anything that ties to no engagement goes in *Check before logging* — never guess which engagement it belongs to.
3. **Set the day's total hours.** Start from the script's estimate and adjust only for reasons you can state (record them in the activity log): an undercounted commit-only session (estimate from the size of the change and the gap since the previous activity, and flag it), a calendar meeting not otherwise visible, two engagements interleaved in one session (split it by evidence). Round to 0.25 h. (Internally you may apportion a day across engagements; the recap shows only the totals.)
4. **Be honest about what you can't see.** Calls, reviews, reading and offline work leave no evidence — ask about them in *Check before logging* rather than inventing time; mention a low-confidence day there too. Never pad, and never shave a long day down to look normal.
5. **Write one note per day.** One or two sentences, activities separated by semicolons, describing what was done as progress toward the outcomes — named in plain words, not by ID — and worded so it can go on an invoice: outcome-first, client-safe, no internal jargon. The evidence and basis behind each day stay in the activity log, not the recap. *Check before logging* lists only what needs the user (unmapped work, a likely-undercounted day, a gap with no evidence) and is left out when empty.

## 4. Confirm, then use

Present the list. Apply the user's corrections and mark the recap **confirmed** in its header. Only confirmed hours feed the weekly close-out's **Budget burn** (actuals by role against `outputs/estimate.md`) — and if a close-out is due, offer to run it next.

## Never

- Never submit or enter time anywhere — the user does that.
- Never attribute unmapped work to an engagement without asking.
- Never present an estimate as observed fact; every day shows its basis and confidence.
- Never include personal or non-engagement chat content in the recap.
