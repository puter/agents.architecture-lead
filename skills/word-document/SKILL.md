---
name: word-document
description: >
  This skill should be used whenever a client-facing Word document is
  produced for an engagement — the project plan, a progress update, a
  change request, the decision brief — or when the user says "put this in
  the Word template", "make the Word version", or "/word-document". It
  reads the Word template (templates/word/, or the engagement's own),
  records how to use it in a template profile, and instantiates the
  document's content (blueprint-shaped Markdown) in that template so the
  result carries the template's branding and styles, not Word defaults.
  Client-facing documents are always Word documents.
metadata:
  version: "0.1.0"
---

## The split

- **Content and structure** come from the blueprint (`templates/*-blueprint.md`), written to `templates/writing-for-the-customer.md`, drafted as Markdown — the working source.
- **Everything visual** comes from the Word template: page setup, cover page, headers and footers, logo, theme colours, fonts, heading/body/list/table/caption styles.
- **The deliverable** is the `.docx`. Client-facing documents are always Word documents in the template; the Markdown is never sent to a client.

## Where the template lives

0. If the engagement's `roadmap.yaml` has a `document_template:` block (`template:` and `profile:`), use those: that's how an engagement uses another company's template (see "Another company's template" below). Otherwise:
1. `templates/word/` in this plugin — `word-template.docx` (or the single `.dotx`/`.docx` there). It ships brand-neutral: `{Insert logo}` and `{Insert company name / branding}` in the header and a charcoal/slate palette.
2. If those header placeholders are still in the template, tell the user once that the documents will carry them until they put their logo and name in the template's header (see `templates/word/README.md`); build anyway.
3. If no template is reachable, say so and stop at the Markdown; the `.docx` is owed. Never substitute default Word styles for the template.

A `.dotx` works directly; `build_docx.py` opens it the same way as a `.docx`.

## Step 1 — Read the template (once per template version)

Skip to Step 2 if `templates/word/template-profile.yaml` exists and its `template_sha256` matches the current template file (`shasum -a 256`). Otherwise:

1. **Inspect it:**
   `python scripts/inspect_template.py <template> --report templates/word/template-report.md --profile templates/word/template-profile.yaml`
   Read the whole report: page geometry and **usable text width**, theme colours and fonts, the cover page and its fill-in fields (placeholders and content controls), header/footer content, the styles the template's own sample body uses and in what order, custom styles, table styles.
2. **Look at it.** Render the template itself to page images (docx skill: `soffice --convert-to pdf`, `pdftoppm`) and view them. The report says what styles exist; the pictures say how the template intends them to be used — what a section heading looks like, whether tables have a coloured header band, what the cover shows.
3. **Correct the draft profile by hand.** `inspect_template.py`'s mapping is a guess. Confirm or fix, for each blueprint element, which template style it should use:
   - `title`, `subtitle` (document title block), `h1`/`h2`/`h3` (blueprint `##`/`###`/`####`), `body`, `bullet`, `bullet2`, `number`, `caption`, `table_text`, `table_style`
   - `prototypes` (the bullet / number / checklist `num_id`s and the table indexes the builder clones) and `footer_placeholders`: the inspector proposes both; confirm them against the rendered pages.
   - `keep_cover` and `cover_fields`: set `keep_cover: true` only when the template has a separate cover page (content before the first page break) that should survive; the builder then keeps it, fills it and starts the document on the next page. Complete `cover_map:`, naming which front-matter key fills each field (e.g. `"Client Name": client`, `"Document Title": title`, `"Date": issue_date`, `"Version": version`); keys may also come from `doc_control`.
   - `accent` — the colour used for callout boxes; also copy the template's primary and accent colours into each engagement's `roadmap.yaml` `style.colors` (`done` = primary, `deviation` = the template's warning/accent colour) and its heading font into `style.font`, so the roadmap visuals match.
   - Add `template_sha256` and a short `notes:` list of anything the template does that the builder must respect (e.g. "cover is a content-control form", "H1 starts on a new page", "tables use the 'Company Table' style with a dark header row").
4. If the template has a style for something the blueprints need that the builder doesn't map (e.g. a status or callout style), record it in `notes` and use it.

## Step 2 — Build the document

`python scripts/build_docx.py <document>.md --template <template> --profile <profile> -o <document>.docx [--set "<cover field>=<value>" ...]`

- Fields are filled from the profile's `cover_map` (field → front-matter key) and `footer_placeholders`; `--set "Field=value"` fills or overrides any field directly. A field can be a `[Bracketed]`, `{{Braced}}` or `«Merge»` placeholder or a Word content control whose title or tag is the field name, in the kept cover, headers or footers.
- The builder **exits 3** if a placeholder the profile knows about is still unfilled, and warns about any other text that looks like a placeholder. Never deliver a document it refused; fix the front matter or pass `--set`.
- It also exits 3 if the Markdown carries a `WORKED EXAMPLE` callout. Pass `--skip-example-banner` only when building the plugin's own worked examples.
- Render roadmap images at the profile's usable text width (`render_roadmap.py --width`) so they sit full-width without scaling.
- The builder only applies template styles. Don't add fonts, colours or styles the template doesn't have; if a blueprint element has no matching template style, use the nearest one and note it in the profile.

## AI usage disclosure

Every client document has a provenance sidecar, `<doc>.provenance.yaml` beside the Markdown (schema `templates/provenance-template.yaml`), kept by `scripts/disclosure.py` while the document is drafted: which agent drafted each section, the files, IN IDs and library concepts (with trust tier, status and freshness) it was based on, edits a person made, and reviews a person stated.

- **Before building:** run `python scripts/disclosure.py observe <doc>.md` so any edits since the last stamp are recorded as edits.
- **Client opt-in only.** If the engagement's `roadmap.yaml` has `disclosure: client` (or the user says the client asked), run `python scripts/disclosure.py appendix <doc>.md --write` before `build_docx.py`. It writes the "How this document was prepared" appendix between `<!-- disclosure:begin/end -->` markers at the end of the Markdown and a `Preparation:` line into `doc_control`. Otherwise (`disclosure: internal`, the default) nothing is added to the document; the sidecar stays in `outputs/`.
- Disclosure wording is standard (`templates/writing-for-the-customer.md`, rule 9). Never edit the generated appendix by hand.

## Review at handover

Review is warn, don't block.

1. Hand the `.docx` over with the section checklist from `python scripts/disclosure.py status <doc>.md`: each section, who drafted it, whether anyone has reviewed it. The plan, the brief and change requests are reviewed per section; progress updates as a whole.
2. The user replies in plain words ("I've read sections 1 to 4", "reviewed the whole thing"). Record exactly that: `disclosure.py review <doc>.md --by "<their name>" --section ...` or `--all`. Never record a review the user didn't state; an edit they made is recorded by `observe` as *edited*, never as reviewed or approved. Approval belongs to client sign-off.
3. When the user says it was sent, run `disclosure.py send <doc>.md --to <who>`. If sections were still unreviewed it says so and records them; don't block the send, and mention it once.
4. If the user confirms a fact that came from the library while reviewing and gives their id, the librarian can also record it as a `human:<id>` verification on that concept (OKF §5.3), so the library's trust tier and the disclosure agree.

The weekly close-out lists anything still unreviewed (`disclosure.py outstanding outputs/`) as a safety net.

## Step 3 — Check it against the template

Render the `.docx` to page images and look at every page next to the rendered template:
- Cover filled, no placeholder text left; headers, footers, logo present.
- Headings, body, lists and tables look like the template's own, not like Word defaults.
- Roadmap / status strip full text width and legible; the status strip and the at-a-glance summary share the top half of page 1 of a progress update.
- Tables don't break words mid-word; long tables repeat their header row.
- Then run the self-check in `templates/writing-for-the-customer.md` on page 1.

Fix and rebuild until it passes. The Markdown and the `.docx` are regenerated together on every revision.

## Another company's template

The builder is company-agnostic; everything company-specific is in the profile.

1. Put the company's `.docx` or `.dotx` in `templates/<company>/`.
2. Run `inspect_template.py` on it with `--profile templates/<company>/template-profile.yaml`, render its pages, and correct the draft (Step 1). The template must contain at least one sample bullet, numbered item and table, because prototypes are cloned from its body; without them lists fall back to body text and tables to pipe-separated paragraphs.
3. Point the engagement at it: `document_template: { template: templates/<company>/<file>.docx, profile: templates/<company>/template-profile.yaml }` in `roadmap.yaml`.

Known limits: picture width uses the narrowest section; placeholders are searched in every section's headers and footers, but landscape sections inside the body aren't rebuilt.
