# Smart Data document template

Client-facing documents are Word documents built on the Smart Data template. Everything here is used by the `smartdata-document` skill.

| File | What it is |
|------|------------|
| `Smartdata_Word_Template_v1.1.docx` | The template (copied from `Smart Data Internal/Reference/`). Its body is a usage guide; the builder clears it and keeps the header logo, footer, page setup and styles. |
| `template-profile.yaml` | How to use this template: Markdown element → template style, which template components to clone (lists, tables, document-control table), footer placeholders, the roadmap palette, and notes. Written by reading the template; tied to it by `template_sha256`. |
| `template-report.md` | What `scripts/inspect_template.py` found in the template — the evidence behind the profile. |

**When the template changes:** drop the new version here, then run the `smartdata-document` skill. It sees that the checksum no longer matches, re-reads the template, and updates the profile before building anything.
