# Markdown Print Guide

By **Jayalakshmi Annamalai**.

Turn Markdown notes and documentation into a readable PDF without asking Claude
to rewrite them. This guide gives Claude a repeatable workflow: check the input,
use available PDF tools, preserve the content, and inspect the output.

**This is guidance, not a PDF engine.** A session must already support creating
PDFs. The plugin bundles no renderer, executable scripts, dependency lists, or
document-processing service. It is a directory-submission candidate, not an
approved Anthropic listing.

## What it helps with

| Your document | What the guide asks Claude to preserve |
|---|---|
| Study notes | Heading structure, lists, examples, and original wording |
| Technical documentation | Code indentation, complete tables, links, and supplied images |
| Project and meeting notes | Section order, names, dates, decisions, and numbers |

Every PDF should have visible page numbers and readable margins. The guide asks
Claude to disclose incomplete checks instead of claiming an unverified result.

## Use

In Claude Code, install this guide from the community marketplace:

```text
/plugin install jayaann-markdown-pdf --marketplace jayaann/markdown-to-pdf-plugin
```

Provide the Markdown file in a session that already supports creating PDFs.
Ask Claude to convert it with Markdown Print Guide. In Claude Code,
the skill is named `/jayaann-markdown-pdf:convert`.

The skill checks whether suitable PDF capabilities are available. If they are
not, it explains that it cannot produce a PDF in that session. It does not
install a renderer or invoke the separate converter elsewhere in this
repository.

## Example requests

**Study notes**

> Use Markdown Print Guide to convert the attached notes into study-notes.pdf.
> Keep the wording, headings, lists, and examples unchanged. Add page numbers.

**A document with a long table**

> Convert the attached Markdown to PDF without summarizing it. Keep every table
> row and repeat the header where supported. Check for clipped text and tell me
> which checks you could not complete.

**An output that must not replace an existing file**

> Create a PDF from these project notes. Save it as project-notes-review.pdf.
> Do not replace an existing file or add a cover page.

These are example requests, not claims that guide-generated outputs have
already been tested on every Claude surface.

## Try a small sample

Attach or open the [sample study notes](examples/study-notes.md) and ask Claude:

> Use Markdown Print Guide on these sample notes. Preserve every section and
> table row, keep the text block in a fixed-width font, and add page numbers.

Expected checks:

- The title is "Python Study Notes".
- The table includes Variables, Conditions, and Loops.
- The text block retains its line breaks and alignment.
- The last sentence, "End of sample notes.", is present.
- Every output page has a visible number, with no unnecessary blank pages.

The sample is read-only document content, not a script or installer. No
generated PDF is bundled.

## Formatting goals

- Preserve wording, document order, headings, lists, and links.
- Keep code indentation and table content readable.
- Include visible page numbers on every page.
- Fit supplied images within the printable area.
- Avoid clipped text and unnecessary blank pages.
- Leave the original Markdown unchanged.

Appearance and supported features depend on the session's existing tools and
fonts. This guide does not promise identical layout between environments.
If an image, font, or required feature is unavailable, Claude explains the
limitation rather than silently dropping content.

## Output checks and limits

Before reporting success, the guide asks Claude to compare representative source
content with the PDF, inspect page numbers and layout, and report any check the
available tools cannot perform. This does not guarantee error-free output.
Review the PDF before sharing it, particularly for long tables and documents
with many images.

The packaging and eligibility-related checks are automated in the project
tests. Actual PDF creation through this guide still requires testing in an
authenticated Claude session with suitable document tools. The companion
standalone converter's rendering tests do not establish this guide's results.

## Data handling

The guidance does not request credentials, read environment settings, download
dependencies, or direct documents to an external conversion service. Claude and
its selected document tools still handle input and output under their own data
and retention policies. This is not a guarantee of fully local processing.
The output is delivered through the current session's normal file mechanism.

[Privacy](https://github.com/jayaann/markdown-to-pdf-plugin/blob/main/plugins/jayaann-markdown-pdf/PRIVACY.md)
explains document access, PDF output, processing, and retention.

## Availability

The separate standalone converter remains available from the
[project repository](https://github.com/jayaann/markdown-to-pdf-plugin).
It is not bundled with or invoked by this skill.

Report problems through the
[project issue tracker](https://github.com/jayaann/markdown-to-pdf-plugin/issues).
Use a non-sensitive example and describe which Claude surface you used.
