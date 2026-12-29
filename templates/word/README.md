# Word document template

Client-facing documents are Word documents built on this brand-neutral template. Everything here is used by the `word-document` skill.

| File | What it is |
|------|------------|
| `word-template.docx` | The template. Its body is a usage guide; the builder clears it and keeps the header, footer, page setup and styles. The header holds `{Insert logo}` and `{Insert company name / branding}` placeholders, and the palette is neutral charcoal/slate gray. |
| `template-profile.yaml` | How to use this template: Markdown element → template style, which template components to clone (lists, tables, document-control table), footer placeholders, the roadmap palette, and notes. Written by reading the template; tied to it by `template_sha256`. |
| `template-report.md` | What `scripts/inspect_template.py` found in the template — the evidence behind the profile. |

**Making it yours:** open `word-template.docx` in Word, double-click the header to replace `{Insert logo}` with your logo and `{Insert company name / branding}` with your name, and change the style colours if you want your brand palette. Then run the `word-document` skill: it sees that the checksum no longer matches, re-reads the template, and updates the profile (including `roadmap_style` colours) before building anything.
