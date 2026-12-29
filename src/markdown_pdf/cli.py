from __future__ import annotations

import argparse
import sys

from .converter import ConversionError, convert


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert a local UTF-8 Markdown file into a paginated PDF."
    )
    parser.add_argument("input", help="Path to a .md or .markdown file")
    parser.add_argument("-o", "--output", help="PDF path; defaults to beside the Markdown file")
    parser.add_argument(
        "--overwrite", action="store_true", help="Explicitly replace an existing PDF"
    )
    args = parser.parse_args(argv)
    try:
        result = convert(args.input, args.output, overwrite=args.overwrite)
    except ConversionError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    for warning in result.warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    print(f"Created PDF: {result.output}")
    return 0
