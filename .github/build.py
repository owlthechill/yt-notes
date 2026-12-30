"""Build the binary, pack it with the licences, and check that the packed one starts.

Run it with a Python that has the runtime and build requirements installed:

    python .github/build.py linux-x64 runtime.txt
"""

import importlib.metadata
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
target, requirements = sys.argv[1], Path(sys.argv[2])
name = f"yt-notes-{target}"
windows = sys.platform == "win32"
binary = "yt-notes.exe" if windows else "yt-notes"
folder = ROOT / "build" / name
shutil.rmtree(folder, ignore_errors=True)

subprocess.run(
    [
        sys.executable, "-m", "PyInstaller", "--onefile", "--name", "yt-notes",
        "--distpath", folder, "--workpath", ROOT / "build" / "work",
        "--specpath", ROOT / "build", ROOT / "yt_notes.py",
    ],
    check=True,
)

licences = folder / "licenses"
licences.mkdir()
for document in ("LICENSE", "NOTICE", "README.md"):
    shutil.copy(ROOT / document, folder)
# PyInstaller's bootloader is part of the binary, so its licence goes along too.
packages = re.findall(r"^([A-Za-z0-9._-]+)==", requirements.read_text(), re.M)
for package in [*packages, "pyinstaller"]:
    found = [
        file for file in importlib.metadata.files(package)
        if file.name.upper().startswith(("LICENSE", "COPYING", "NOTICE"))
        and file.suffix != ".py"
    ]
    if not found:
        sys.exit(f"No licence file found for {package}")
    for file in found:
        shutil.copy(file.locate(), licences / f"{package}-{file.name}")
python = [Path(sysconfig.get_path("stdlib")) / "LICENSE.txt", Path(sys.base_prefix) / "LICENSE.txt"]
shutil.copy(next(path for path in python if path.is_file()), licences / "python-LICENSE.txt")

archive = shutil.make_archive(
    str(ROOT / "dist" / name), "zip" if windows else "gztar", folder.parent, name
)

with tempfile.TemporaryDirectory() as temporary:
    shutil.unpack_archive(archive, temporary)
    for option in ("--help", "--usage"):
        subprocess.run(
            [Path(temporary) / name / binary, option],
            check=True, cwd=temporary, env={**os.environ, "XDG_STATE_HOME": temporary},
        )
print(archive)
