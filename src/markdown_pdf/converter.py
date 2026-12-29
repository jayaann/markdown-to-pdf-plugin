from __future__ import annotations

import base64
import html
import os
import tempfile
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


class ConversionError(Exception):
    """A conversion failure that can be shown without a Python traceback."""


@dataclass(frozen=True)
class ConversionResult:
    output: Path
    warnings: tuple[str, ...] = ()


def _image_data(source: str, folder: Path) -> str:
    url = urlsplit(source)
    if url.scheme or url.netloc:
        raise ConversionError(
            f"Only relative local images are supported: {source!r}. "
            "Save the image beside your Markdown and use a relative path."
        )
    if url.query or url.fragment:
        raise ConversionError(f"Image paths cannot contain a query or fragment: {source!r}.")

    image = (folder / unquote(url.path)).resolve()
    if not image.is_relative_to(folder):
        raise ConversionError(f"Images must be inside the Markdown file's folder: {source!r}.")
    try:
        data = image.read_bytes()
    except OSError as error:
        raise ConversionError(f"Cannot read image {str(image)!r}: {error.strerror}.") from error

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith((b"GIF87a", b"GIF89a")):
        mime = "image/gif"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ConversionError(
            f"Unsupported image {source!r}. Use PNG, JPEG, GIF, or WebP; SVG is not supported."
        )
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def _build_html(markdown: str, source: Path) -> str:
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = parser.parse(markdown)
    for token in tokens:
        for child in token.children or []:
            if child.type == "image":
                child.attrSet("src", _image_data(child.attrGet("src") or "", source.parent))
    body = parser.renderer.render(tokens, parser.options, {})
    css = files("markdown_pdf").joinpath("theme.css").read_text(encoding="utf-8")
    title = html.escape(source.stem)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; img-src data:; style-src 'unsafe-inline';">
<title>{title}</title>
<style>{css}</style>
</head>
<body><main>{body}</main></body>
</html>"""


def _render_pdf(document: str) -> tuple[bytes, tuple[str, ...]]:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                context = browser.new_context(
                    java_script_enabled=False,
                    offline=True,
                    viewport={"width": 672, "height": 986},
                )
                context.route("**/*", lambda route: route.abort())
                page = context.new_page()
                page.set_content(document, wait_until="load")
                page.emulate_media(media="print")
                page.wait_for_function(
                    "() => Array.from(document.images).every(image => image.complete)"
                )
                if page.evaluate(
                    "() => Array.from(document.images).some(image => image.naturalWidth === 0)"
                ):
                    raise ConversionError("An image could not be decoded. Check the image files.")

                overflow = page.evaluate(
                    "() => document.documentElement.scrollWidth > "
                    "document.documentElement.clientWidth + 1"
                )
                pdf = page.pdf(
                    format="A4",
                    print_background=True,
                    prefer_css_page_size=True,
                    display_header_footer=True,
                    header_template="<span></span>",
                    footer_template=(
                        '<div style="font:9px Arial;color:#64748b;width:100%;text-align:center">'
                        'Page <span class="pageNumber"></span> of '
                        '<span class="totalPages"></span></div>'
                    ),
                    margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"},
                    tagged=True,
                    outline=True,
                )
                warnings = (
                    ("Some content is wider than a page. Inspect the PDF for clipped content.",)
                    if overflow
                    else ()
                )
                return pdf, warnings
            finally:
                browser.close()
    except PlaywrightError as error:
        if "Executable doesn't exist" in str(error):
            raise ConversionError(
                "Chromium is not installed for this Python environment. Run "
                "'python -m playwright install chromium --only-shell' using this environment, "
                "or run the plugin's scripts/setup.py."
            ) from error
        raise ConversionError(f"The PDF renderer failed: {error}") from error


def _write_pdf(output: Path, data: bytes, overwrite: bool) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=output.parent, prefix=".markdown-pdf-", suffix=".tmp", delete=False
        ) as file:
            temporary = Path(file.name)
            file.write(data)
        if overwrite:
            os.replace(temporary, output)
        else:
            # Linking publishes the complete file without replacing a concurrently created output.
            os.link(temporary, output)
    except FileExistsError as error:
        raise ConversionError(
            f"Output already exists: {output}. Choose another path or use --overwrite."
        ) from error
    except OSError as error:
        raise ConversionError(f"Cannot write PDF {str(output)!r}: {error.strerror}.") from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def convert(
    source: str | Path, output: str | Path | None = None, *, overwrite: bool = False
) -> ConversionResult:
    source = Path(source).expanduser().resolve()
    if source.suffix.lower() not in {".md", ".markdown"}:
        raise ConversionError("Input must be a .md or .markdown file.")
    try:
        markdown = source.read_text(encoding="utf-8-sig")
    except UnicodeError as error:
        raise ConversionError(
            "Input must be UTF-8 encoded. Save it as UTF-8 and try again."
        ) from error
    except OSError as error:
        raise ConversionError(f"Cannot read Markdown {str(source)!r}: {error.strerror}.") from error
    if not markdown.strip():
        raise ConversionError("The Markdown file is empty.")

    output = (
        Path(output).expanduser().absolute() if output is not None else source.with_suffix(".pdf")
    )
    if output.suffix.lower() != ".pdf":
        raise ConversionError("Output must have a .pdf extension.")
    if output.is_symlink():
        raise ConversionError("Output cannot be a symbolic link. Choose a regular PDF path.")
    if output.resolve() == source:
        raise ConversionError("Output must not replace the source Markdown.")
    if not output.parent.is_dir():
        raise ConversionError(f"Output folder does not exist: {output.parent}.")
    if output.exists() and not overwrite:
        raise ConversionError(
            f"Output already exists: {output}. Choose another path or use --overwrite."
        )

    document = _build_html(markdown, source)
    pdf, warnings = _render_pdf(document)
    _write_pdf(output, pdf, overwrite)
    return ConversionResult(output.resolve(), warnings)
