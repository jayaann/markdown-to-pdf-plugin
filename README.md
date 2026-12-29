# Markdown to PDF

A free Claude Code plugin and standalone Python converter. Convert one local
Markdown file into a paginated PDF without rewriting its content.

There are two separate plugins:

| Plugin | What it provides | Distribution |
|---|---|---|
| `markdown-to-pdf` | The Python/Chromium converter described below | GitHub community marketplace; not eligible for unverified directory submission |
| `jayaann-markdown-pdf` (Markdown Print Guide) | Instructions that use Claude's existing PDF capabilities, without a bundled renderer | Separate directory-submission candidate; not an approved listing |

The instructions-only variant is in
[plugins/jayaann-markdown-pdf](plugins/jayaann-markdown-pdf).
It does not run or install the standalone converter.

## Requirements

- Python 3.10 or later, with pip and venv.
- Claude Code for plugin use; not required for standalone conversion.
- Internet access during setup to install Python dependencies and Playwright's
  Chromium headless shell. Conversion itself runs locally and offline.

## Install from GitHub

```powershell
claude plugin marketplace add jayaann/markdown-to-pdf-plugin
claude plugin install markdown-to-pdf@jayaann-document-tools
```

Start a new authenticated Claude Code session, then enter:

```text
/markdown-to-pdf:convert "C:\Documents\My Notes.md"
```

For the separate instructions-only guide, install
`jayaann-markdown-pdf@jayaann-document-tools` instead and use
`/jayaann-markdown-pdf:convert`. That guide requires PDF capabilities already
available in the session; it does not supply or install them.

On first use, the skill runs the included setup script if its isolated environment
is missing. Setup follows your normal tool permissions and needs network access.

## Quick start on Windows

For standalone use, clone the repository and run:

```powershell
git clone https://github.com/jayaann/markdown-to-pdf-plugin.git
Set-Location .\markdown-to-pdf-plugin
python .\scripts\setup.py
python .\scripts\convert.py ".\examples\sample.md"
```

Setup creates an isolated environment under
`%LOCALAPPDATA%\markdown-to-pdf\venv`; it does not install into your global Python.
The browser is stored in Playwright's normal per-user browser cache.
Run setup again after updating the plugin. To choose another environment location,
set `MARKDOWN_PDF_HOME` before both setup and conversion.

On macOS and Linux, the scripts use the normal per-user application data folder;
use `python3` if `python` is unavailable. These platforms need separate validation.
Linux may also need Playwright's operating-system browser dependencies.

### Options

```powershell
python .\scripts\convert.py "C:\Documents\My Notes.md" -o "C:\Documents\My Notes.pdf"
python .\scripts\convert.py ".\examples\sample.md" --overwrite
```

The default PDF is beside the source. Existing PDFs are not replaced unless you
pass `--overwrite`. The output folder must already exist.

## Use in Claude Code

For one local session:

```powershell
claude --plugin-dir "C:\AI\Projects\markdown-to-pdf-plugin"
```

Then enter:

```text
/markdown-to-pdf:convert "C:\Documents\My Notes.md"
```

The skill runs the included converter. It does not summarize, edit, or send the
document to a conversion service. Claude itself still operates under your usual
account, tool permissions, and data settings.

To test marketplace installation locally:

```powershell
claude plugin marketplace add "C:\AI\Projects\markdown-to-pdf-plugin"
claude plugin install markdown-to-pdf@jayaann-document-tools
```

Start a new Claude session to use the installed skill. The skill locates its own
installed resources rather than relying on the development folder above.

## Supported Markdown

- Headings, paragraphs, emphasis, links, lists, and block quotes.
- Tables, fenced code blocks, and horizontal rules.
- PNG, JPEG, GIF, and WebP images within the Markdown file's folder or subfolders.
  Relative paths are resolved from that folder, not the terminal's directory.
- UTF-8 text, using fonts installed on the rendering machine.
- A4 pages with visible `Page X of Y` footers and selectable text.

Raw HTML is shown as text, never executed. Remote images, embedded data images,
SVG, Mermaid, math, and custom CSS are not supported in this release. Remote
links remain clickable, but conversion does not fetch their destinations.

Long code lines wrap to fit. Tables use fixed-width columns and wrapping;
extremely wide tables may be less readable. A row taller than a page must split.
Installed fonts determine Unicode coverage; no universal-script support is
claimed. Layout is repeatable for the same renderer and fonts, but PDF metadata
may differ between runs.

## Standalone Python package

If you prefer managing your own virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m playwright install chromium --only-shell
.\.venv\Scripts\python.exe -m markdown_pdf ".\examples\sample.md"
```

The installed package also provides the `md-to-pdf` console command.

## Development

```powershell
python .\scripts\setup.py --dev
```

On Windows, use the isolated environment's Python to run:

```powershell
$python = Join-Path $env:LOCALAPPDATA "markdown-to-pdf\venv\Scripts\python.exe"
& $python -m unittest discover -s tests -v
& $python -m ruff check .
& $python -m ruff format --check .
```

Adjust the path if you set `MARKDOWN_PDF_HOME`. Build a clean plugin archive with
`python .\scripts\package.py`.

## Validation status

Verified on Windows ARM64 with Python 3.12.10 and Claude Code 2.1.334:

- All 17 tests pass: 14 converter tests, including actual Chromium PDF rendering,
  and three checks of the instructions-only guide's packaging constraints.
- Ruff lint and formatting checks pass.
- Strict plugin/marketplace and directory-profile validation pass.
- An isolated Claude configuration installs the marketplace and discovers the
  `markdown-to-pdf:convert` skill.
- The clean release ZIP installs its Python dependencies in a fresh environment
  and converts the sample when launched from outside its folder.
- The two-page sample and representative pages of a seven-page Python guide were
  visually inspected.

Conversational slash-command execution still requires an authenticated Claude
session. The CLI on the implementation machine was not logged in, so that
end-to-end check remains pending. Portal feedback rejects the bundled-code
variant for an unverified organization even though local validation passed.
Submit only the instructions-only subfolder if using the unverified route.
Its eligibility must still be checked in the portal.

See [PUBLISHING.md](PUBLISHING.md) for release and marketplace submission steps.
Report a problem in [GitHub Issues](https://github.com/jayaann/markdown-to-pdf-plugin/issues).
Include the command, error, operating system, and a
non-sensitive minimal example; do not attach private source documents.
