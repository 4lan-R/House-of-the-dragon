"""Build and validate a portable Windows release."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
NAME = "House of Dragons"


def build():
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output) as work:
        folder = Path(work)
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onedir",
                "--windowed",
                "--name",
                NAME,
                "--icon",
                "data/dragon.ico",
                "--noupx",
                "--specpath",
                str(ROOT),
                "--distpath",
                work,
                "--workpath",
                str(ROOT / "build"),
                "--log-level",
                "WARN",
                "--add-data",
                "data:data",
                "--collect-data",
                "ursina",
                "--collect-data",
                "panda3d",
                "--collect-binaries",
                "panda3d",
                "--hidden-import",
                "panda3d.core",
                "--hidden-import",
                "panda3d.direct",
                "--exclude-module",
                "pytest",
                "--exclude-module",
                "pygame",
                "main.py",
            ],
            cwd=ROOT,
            check=True,
        )
        print("Creating portable ZIP...", flush=True)
        archive = folder / (NAME + ".zip")
        with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=5) as bundle:
            for path in (folder / NAME).rglob("*"):
                if path.is_file():
                    bundle.write(path, path.relative_to(folder))
        check = folder / "extracted"
        with ZipFile(archive) as bundle:
            bundle.extractall(check)
        print("Testing the extracted game...", flush=True)
        result = subprocess.run(
            [check / NAME / (NAME + ".exe"), "--check-launch"],
            cwd=check,
            timeout=180,
            check=False,
        )
        if result.returncode:
            log = check / "launch-error.txt"
            if log.exists():
                print(log.read_text(encoding="utf-8"))
            result.check_returncode()
        destination = output / archive.name
        archive.replace(destination)
        print("Ready to share:", destination)


if __name__ == "__main__":
    build()
