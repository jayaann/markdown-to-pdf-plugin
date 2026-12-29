import subprocess
import sys
from pathlib import Path

from _environment import environment_path, environment_python


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    python = environment_python()
    if not python.is_file():
        print(
            f'Error: Run setup first: python "{root / "scripts" / "setup.py"}"',
            file=sys.stderr,
        )
        return 2
    if Path(sys.prefix).resolve() != environment_path().resolve():
        return subprocess.run(
            [str(python), str(Path(__file__).resolve()), *sys.argv[1:]]
        ).returncode

    # Use this installed plugin's source and theme, including after a plugin update.
    sys.path.insert(0, str(root / "src"))
    try:
        from markdown_pdf.cli import main as convert_main
    except ModuleNotFoundError as error:
        print(f'Error: Missing {error.name}. Run python "{root / "scripts" / "setup.py"}".')
        return 2
    return convert_main()


if __name__ == "__main__":
    raise SystemExit(main())
