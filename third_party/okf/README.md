# Open Knowledge Format (OKF) — bundled skills

`skills/okf-generate/` and `skills/okf-consume/` are the official OKF agent skills, copied unmodified from
[open-knowledge-format/open-knowledge-format](https://github.com/open-knowledge-format/open-knowledge-format)
(`skills/`), commit `527e81aff55992be21507e97004286789126f88c` (2026-11-18, OKF spec v0.3).

- License: Apache-2.0 — see `LICENSE.md` in this folder. Copyright 2026 Google LLC and OKF contributors.
- The `librarian` agent writes the engagement library with `okf-generate` and answers from it with `okf-consume`.
  The spec they implement is `SPEC.md` in the upstream repository.
- The upstream repository has moved from `GoogleCloudPlatform/open-knowledge-format` (deprecated, v0.2) to
  `open-knowledge-format/open-knowledge-format` (v0.3).

**Updating:** copy `skills/okf-generate` and `skills/okf-consume` from a newer upstream commit over these folders,
update the commit above, read the upstream SPEC.md "Changes" section for anything that affects
`templates/library-types.md` or `scripts/okf_sync.py`, and run `python scripts/okf_sync.py check` on each library.
