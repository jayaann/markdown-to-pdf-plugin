import base64
import errno
import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pypdf import PdfReader

from markdown_pdf import ConversionError, convert
from markdown_pdf.cli import main
from markdown_pdf.converter import _build_html, _write_pdf

ROOT = Path(__file__).resolve().parents[1]
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
)


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="markdown pdf test ")
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)
        self.source = self.folder / "My Notes.md"
        self.source.write_text("# My Notes\n\nOriginal source.", encoding="utf-8")

    def test_table_code_and_raw_html_handling(self):
        document = _build_html(
            "# Heading\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n"
            "```python\nprint('<hello>')\n```\n\n<script>alert('bad')</script>",
            self.source,
        )
        self.assertIn("<table>", document)
        self.assertIn('class="language-python"', document)
        self.assertIn("&lt;hello&gt;", document)
        self.assertNotIn("<script>", document)
        self.assertIn("&lt;script&gt;", document)
        self.assertIn("default-src 'none'", document)

    def test_local_image_is_embedded(self):
        images = self.folder / "my images"
        images.mkdir()
        (images / "pixel.png").write_bytes(PNG)
        document = _build_html("![pixel](my%20images/pixel.png)", self.source)
        self.assertIn("data:image/png;base64,", document)

    def test_invalid_images_fail_instead_of_disappearing(self):
        (self.folder / "fake.png").write_text("Not an image", encoding="utf-8")
        for path in [
            "missing.png",
            "https://example.com/image.png",
            "../outside.png",
            "fake.png",
        ]:
            with self.subTest(path=path), self.assertRaises(ConversionError):
                _build_html(f"![image]({path})", self.source)

    def test_invalid_inputs_and_output_paths(self):
        cases = [
            (self.folder / "missing.md", None, "Cannot read Markdown"),
            (self.folder / "input.txt", None, "Input must"),
            (self.source, self.folder / "output.txt", "Output must"),
            (self.source, self.folder / "missing" / "output.pdf", "folder does not exist"),
        ]
        for source, output, message in cases:
            with self.subTest(source=source, output=output):
                with self.assertRaisesRegex(ConversionError, message):
                    convert(source, output)
        self.source.write_text("   \n", encoding="utf-8")
        with self.assertRaisesRegex(ConversionError, "empty"):
            convert(self.source)
        self.source.write_bytes(b"\xff\xfe")
        with self.assertRaisesRegex(ConversionError, "UTF-8"):
            convert(self.source)

    def test_existing_output_is_preserved(self):
        output = self.source.with_suffix(".pdf")
        output.write_bytes(b"existing file")
        with self.assertRaisesRegex(ConversionError, "already exists"):
            convert(self.source)
        self.assertEqual(output.read_bytes(), b"existing file")

    def test_atomic_publish_preserves_a_racing_output(self):
        output = self.folder / "existing.pdf"
        output.write_bytes(b"original")
        with self.assertRaisesRegex(ConversionError, "already exists"):
            _write_pdf(output, b"new", overwrite=False)
        self.assertEqual(output.read_bytes(), b"original")
        self.assertEqual(list(self.folder.glob(".markdown-pdf-*.tmp")), [])
        _write_pdf(output, b"replacement", overwrite=True)
        self.assertEqual(output.read_bytes(), b"replacement")

    def test_cli_reports_a_clean_error(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            status = main([str(self.folder / "missing.md")])
        self.assertEqual(status, 2)
        self.assertIn("Cannot read Markdown", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_unwritable_output_has_a_useful_error(self):
        error = PermissionError(errno.EACCES, "Access denied")
        with patch("markdown_pdf.converter.tempfile.NamedTemporaryFile", side_effect=error):
            with self.assertRaisesRegex(ConversionError, "Cannot write PDF.*Access denied"):
                _write_pdf(self.folder / "denied.pdf", b"pdf", overwrite=False)

    def test_cli_reports_result_and_warning(self):
        from markdown_pdf import ConversionResult

        stdout, stderr = io.StringIO(), io.StringIO()
        result = ConversionResult(self.folder / "out.pdf", ("Check layout.",))
        with patch("markdown_pdf.cli.convert", return_value=result):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                self.assertEqual(main([str(self.source)]), 0)
        self.assertIn(str(result.output), stdout.getvalue())
        self.assertIn("Check layout.", stderr.getvalue())


class RenderingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="markdown pdf render ")
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)

    def test_sample_preserves_content_images_links_and_page_number(self):
        source = ROOT / "examples" / "sample.md"
        original = source.read_bytes()
        output = self.folder / "sample output.pdf"
        result = convert(source, output)
        self.assertEqual(result.output, output)
        reader = PdfReader(output)
        text = "\n".join(page.extract_text() for page in reader.pages)
        for phrase in [
            "Markdown to PDF: Sample",
            "Source content",
            "return f",
            'print(greet("Python learner"))',
            "Unicode examples:",
            "café",
            "The source Markdown remains unchanged.",
        ]:
            self.assertIn(phrase, text)
        for index, page in enumerate(reader.pages, 1):
            self.assertIn(f"Page {index} of {len(reader.pages)}", page.extract_text())
        images = [
            resource.get_object()
            for page in reader.pages
            for resource in page["/Resources"].get("/XObject", {}).values()
            if resource.get_object().get("/Subtype") == "/Image"
        ]
        self.assertTrue(images)
        links = [
            annotation.get_object().get("/A", {}).get("/URI")
            for page in reader.pages
            for annotation in page.get("/Annots", [])
        ]
        self.assertIn("https://example.com/", links)
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(result.warnings, ())

    def test_multi_page_document_has_all_rows_and_footers(self):
        source = self.folder / "long.md"
        rows = "\n".join(f"| Row {index:03d} | Value {index:03d} |" for index in range(90))
        source.write_text(
            "# Long table\n\n| Record | Value |\n|---|---|\n" + rows, encoding="utf-8"
        )
        output = convert(source).output
        reader = PdfReader(output)
        self.assertGreaterEqual(len(reader.pages), 2)
        all_text = "\n".join(page.extract_text() for page in reader.pages)
        for index in range(90):
            self.assertIn(f"Row {index:03d}", all_text)
            self.assertIn(f"Value {index:03d}", all_text)
        for index, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            self.assertIn(f"Page {index} of {len(reader.pages)}", text)
            self.assertIn("Record", text)

    def test_cli_handles_spaces_images_and_another_working_directory(self):
        source = self.folder / "Document with spaces.md"
        (self.folder / "pixel.png").write_bytes(PNG)
        source.write_text("# Outside checkout\n\n![pixel](pixel.png)", encoding="utf-8")
        output = self.folder / "Output with spaces.pdf"
        result = subprocess.run(
            [sys.executable, "-m", "markdown_pdf", str(source), "-o", str(output)],
            cwd=self.folder.parent,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.is_file())
        self.assertIn(str(output), result.stdout)
        self.assertEqual(len(PdfReader(output).pages), 1)

    def test_broken_raster_image_leaves_no_pdf(self):
        source = self.folder / "broken.md"
        (self.folder / "broken.png").write_bytes(b"\x89PNG\r\n\x1a\nnot a real png")
        source.write_text("![broken](broken.png)", encoding="utf-8")
        with self.assertRaisesRegex(ConversionError, "could not be decoded"):
            convert(source)
        self.assertFalse(source.with_suffix(".pdf").exists())

    def test_long_code_line_wraps_without_losing_text(self):
        source = self.folder / "wide.md"
        line = 'print("' + "abcdefghij" * 60 + '")'
        source.write_text(f"# Long code\n\n```python\n{line}\n```", encoding="utf-8")
        result = convert(source)
        reader = PdfReader(result.output)
        text = "".join(page.extract_text() for page in reader.pages)
        self.assertIn(line, "".join(text.split()))
        self.assertEqual(result.warnings, ())


if __name__ == "__main__":
    unittest.main()
