"""Install the IJava kernelspec into this uv project's virtual environment."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path


IJAVA_VERSION = "1.3.0"
IJAVA_URL = (
    "https://github.com/SpencerPark/IJava/releases/download/"
    f"v{IJAVA_VERSION}/ijava-{IJAVA_VERSION}.zip"
)
REPO_ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], *, cwd: Path = REPO_ROOT) -> None:
    print("+", " ".join(command))
    subprocess.run(command, cwd=cwd, check=True)


def require_jshell() -> None:
    if shutil.which("jshell") is None:
        message = "jshell was not found. Install a JDK (not only a JRE) and retry."
        raise SystemExit(message)
    run(["jshell", "--version"])


def extract_safely(archive: zipfile.ZipFile, destination: Path) -> None:
    destination = destination.resolve()
    for member in archive.infolist():
        target = (destination / member.filename).resolve()
        if destination not in target.parents and target != destination:
            raise RuntimeError(f"Archive contains an unsafe path: {member.filename}")
        archive.extract(member, destination)


def main() -> None:
    require_jshell()
    run(["uv", "sync"])

    with tempfile.TemporaryDirectory(prefix="ijava-") as temporary_directory:
        temporary_path = Path(temporary_directory)
        archive_path = temporary_path / f"ijava-{IJAVA_VERSION}.zip"
        print(f"Downloading IJava {IJAVA_VERSION}...")
        urllib.request.urlretrieve(IJAVA_URL, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            extract_safely(archive, temporary_path)

        installers = list(temporary_path.rglob("install.py"))
        if len(installers) != 1:
            raise RuntimeError("Could not find IJava's install.py in the downloaded archive.")
        run(["uv", "run", "python", str(installers[0]), "--sys-prefix"], cwd=installers[0].parent)

    print("\nInstalled project-local IJava kernelspec:")
    run(["uv", "run", "jupyter", "kernelspec", "list"])


if __name__ == "__main__":
    main()
