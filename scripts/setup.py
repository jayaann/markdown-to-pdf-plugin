import argparse
import subprocess
import sys
import venv
from pathlib import Path

from _environment import environment_path, environment_python


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install the converter and Chromium in an isolated user environment."
    )
    parser.add_argument("--dev", action="store_true", help="Also install test and lint tools")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        print("Error: Python 3.10 or later is required.", file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parents[1]
    python = environment_python()
    try:
        if not python.is_file():
            venv.EnvBuilder(with_pip=True).create(environment_path())
        package = str(root) + ("[test]" if args.dev else "")
        command = [str(python), "-m", "pip", "install", "--upgrade"]
        if args.dev:
            command.append("--editable")
        subprocess.run([*command, package], check=True)
        subprocess.run(
            [str(python), "-m", "playwright", "install", "chromium", "--only-shell"], check=True
        )
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Error: Setup failed: {error}", file=sys.stderr)
        return 2
    print(f"Setup complete. Python environment: {environment_path()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
