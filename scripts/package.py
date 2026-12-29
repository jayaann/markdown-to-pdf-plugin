import argparse
import json
import zipfile
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Build a clean, installable plugin ZIP.")
    parser.add_argument("-o", "--output", type=Path, help="ZIP path; defaults to dist/")
    args = parser.parse_args()
    manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    output = args.output or root / "dist" / f"markdown-to-pdf-{manifest['version']}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    roots = [
        root / name
        for name in (
            ".claude-plugin",
            "src",
            "scripts",
            "skills",
            "plugins",
            "examples",
            "tests",
            "pyproject.toml",
            "README.md",
            "PUBLISHING.md",
            "LICENSE",
        )
    ]
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for entry in roots:
            for path in sorted(entry.rglob("*")) if entry.is_dir() else [entry]:
                if not path.is_file() or path.resolve() == output.resolve():
                    continue
                relative = path.relative_to(root)
                if any(
                    part == "__pycache__" or part.endswith(".egg-info") for part in relative.parts
                ):
                    continue
                if path.suffix not in {".pdf", ".pyc", ".pyo"}:
                    archive.write(path, relative)
    print(f"Created plugin ZIP: {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
