# Jayaann Markdown PDF Guide

An instructions-only skill that helps Claude turn supplied Markdown into a
readable PDF using document capabilities already available in the session.
It preserves the source wording and structure, asks for visible page numbers,
and checks the result before reporting success.

This plugin contains guidance, metadata, a privacy notice, a license, and an icon. It does not
include a renderer, executable scripts, dependency lists, installation steps,
or a service that processes documents. It is a directory-submission candidate,
not an approved Anthropic listing.

## Use

In Claude Code, install this guide from the community marketplace:

```text
/plugin install jayaann-markdown-pdf --marketplace jayaann/markdown-to-pdf-plugin
```

Provide the Markdown file in a session that already supports creating PDFs.
Ask Claude to convert it with the Jayaann Markdown PDF Guide. In Claude Code,
the skill is named `/jayaann-markdown-pdf:convert`.

The skill checks whether suitable PDF capabilities are available. If they are
not, it explains that it cannot produce a PDF in that session. It does not
install a renderer or invoke the separate converter elsewhere in this
repository.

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

Document generation through this guide still needs testing in an authenticated
Claude session with appropriate PDF capabilities. A skill loading successfully
does not prove that the host can create a PDF.

Report problems through the
[project issue tracker](https://github.com/jayaann/markdown-to-pdf-plugin/issues).
Use a non-sensitive example and describe which Claude surface you used.
