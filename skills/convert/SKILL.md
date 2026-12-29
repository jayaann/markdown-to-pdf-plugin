---
name: convert
description: Convert a local Markdown file into a readable PDF with tables, code blocks, local images, and page numbers, without rewriting the source.
argument-hint: '"input.md" [-o "output.pdf"] [--overwrite]'
---

# Convert Markdown to PDF

Use the Python converter bundled with this plugin. Do not generate a replacement
document, rewrite the Markdown, or use a separate AI conversion service.

## Resolve the request

1. Identify the input file from `$ARGUMENTS` or the user's request. If no file is
   specified and the intended file is unclear, ask which file to convert.
2. Resolve a relative input path against the user's working directory, not the
   plugin folder. Accept an optional output path and explicit `--overwrite`.
3. Use this plugin's installed root, `${CLAUDE_PLUGIN_ROOT}`, to locate `scripts`
   and other resources. Never assume a development checkout or a fixed username.
   On Windows use Windows paths and quote paths containing spaces.

## Run the converter

From any working directory, invoke the bundled launcher with the available
Python 3.10+ executable:

```text
python "<plugin-root>\scripts\convert.py" "<absolute-input.md>" -o "<absolute-output.pdf>"
```

Omit `-o` when the user has not requested an output location. On macOS or Linux,
use that platform's path separators and `python3` if needed.

If the launcher reports that setup is missing, explain that setup downloads Python
dependencies and Chromium into a per-user environment, then run:

```text
python "<plugin-root>\scripts\setup.py"
```

Follow normal tool permissions. If setup is unavailable or fails, report the
actual error; do not claim a PDF was created. Retry conversion only after setup
succeeds. Run setup again if an update requires new dependencies.

## Preserve the document

- Never edit the input or add explanatory prose to it.
- Never pass `--overwrite` unless the user explicitly requested replacement.
- Do not silently drop unsupported images. The converter supports local PNG,
  JPEG, GIF, and WebP files within the Markdown folder and its subfolders.
- Do not download remote images or other document resources automatically.
- Raw HTML, SVG, Mermaid, math rendering, and custom CSS are not supported.
- Keep any converter warning visible in your response.

## Report the result

Use the launcher's exit status and reported path. On success, verify the output
exists and report its path concisely. On failure, explain the specific error and
the smallest corrective action. Do not describe a failed conversion as complete.

Currently target Claude Code. Do not claim compatibility with claude.ai chat or
Cowork until dependencies, rendering, and output delivery are tested there.
