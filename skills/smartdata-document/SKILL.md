---
name: smartdata-document
description: >
  This skill should be used whenever a client-facing Word document is
  produced for an engagement — the project plan, a progress update, a
  change request, the decision brief — or when the user says "put this in
  the Smart Data template", "make the Word version", or
  "/smartdata-document". It reads the Smart Data Word template, records how
  to use it in a template profile, and instantiates the document's content
  (blueprint-shaped Markdown) in that template so the result looks like a
  Smart Data document, not a generic one. Client-facing documents are always
  Word documents.
metadata:
  version: "0.1.0"
---

## The split

- **Content and structure** come from the blueprint (`templates/*-blueprint.md`), written to `templates/writing-for-the-customer.md`, drafted as Markdown — the working source.
- **Everything visual** comes from the Smart Data template: page setup, cover page, headers and footers, logo, theme colours, fonts, heading/body/list/table/caption styles.
- **The deliverable** is the `.docx`. Client-facing documents are always Word documents in the Smart Data template; the Markdown is never sent to a client.

## Where the template lives

1. `templates/smartdata/` in this plugin — `smartdata-template.dotx`, `smartdata-template.docx`, or the single `.dotx`/`.docx` there.
2. If not there, the Smart Data internal reference folder the user keeps it in (`~/Documents/projects/smartdata internal/` — look in its reference folder). If found there, copy it into `templates/smartdata/` so the plugin carries it.
3. If neither is reachable, say so and stop at the Markdown; the `.docx` is owed. Never substitute a generic Word style for the Smart Data template.

A `.dotx` works directly; `build_docx.py` opens it the same way as a `.docx`.

## Step 1 — Read the template (once per template version)

Skip to Step 2 if `templates/smartdata/template-profile.yaml` exists and its `template_sha256` matches the current template file (`shasum -a 256`). Otherwise:

1. **Inspect it:**
   `python scripts/inspect_template.py <template> --report templates/smartdata/template-report.md --profile templates/smartdata/template-profile.yaml`
   Read the whole report: page geometry and **usable text width**, theme colours and fonts, the cover page and its fill-in fields (placeholders and content controls), header/footer content, the styles the template's own sample body uses and in what order, custom styles, table styles.
2. **Look at it.** Render the template itself to page images (docx skill: `soffice --convert-to pdf`, `pdftoppm`) and view them. The report says what styles exist; the pictures say how the template intends them to be used — what a section heading looks like, whether tables have a coloured header band, what the cover shows.
3. **Correct the draft profile by hand.** `inspect_template.py`'s mapping is a guess. Confirm or fix, for each blueprint element, which template style it should use:
   - `title`, `subtitle` (document title block), `h1`/`h2`/`h3` (blueprint `##`/`###`/`####`), `body`, `bullet`, `bullet2`, `number`, `caption`, `table_text`, `table_style`
   - `keep_cover` and `cover_fields` — and add `cover_map:` naming which document fact fills each field (e.g. `"Client Name": client`, `"Document Title": title`, `"Date": issue_date`, `"Version": version`).
   - `accent` — the colour used for callout boxes; also copy the template's primary and accent colours into each engagement's `roadmap.yaml` `style.colors` (`done` = primary, `deviation` = the template's warning/accent colour) and its heading font into `style.font`, so the roadmap visuals match.
   - Add `template_sha256` and a short `notes:` list of anything the template does that the builder must respect (e.g. "cover is a content-control form", "H1 starts on a new page", "tables use the 'SD Table' style with a navy header row").
4. If the template has a style for something the blueprints need that the builder doesn't map (e.g. a status or callout style), record it in `notes` and use it.

## Step 2 — Build the document

`python scripts/build_docx.py <document>.md --template <template> --profile templates/smartdata/template-profile.yaml -o <document>.docx --set "<cover field>=<value>" ...`

- Fill every cover field from `cover_map`; never leave template placeholder text in a delivered document.
- Render roadmap images at the profile's usable text width (`render_roadmap.py --width`) so they sit full-width without scaling.
- Pass `--skip-example-banner` only for the worked examples.
- The builder only applies template styles. Don't add fonts, colours or styles the template doesn't have; if a blueprint element has no matching template style, use the nearest one and note it in the profile.

## Step 3 — Check it against the template

Render the `.docx` to page images and look at every page next to the rendered template:
- Cover filled, no placeholder text left; headers, footers, logo present.
- Headings, body, lists and tables look like the template's own, not like Word defaults.
- Roadmap / status strip full text width and legible; the status strip and the at-a-glance summary share the top half of page 1 of a progress update.
- Tables don't break words mid-word; long tables repeat their header row.
- Then run the self-check in `templates/writing-for-the-customer.md` on page 1.

Fix and rebuild until it passes. The Markdown and the `.docx` are regenerated together on every revision.
