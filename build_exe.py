
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Build TG Deleter into a single windowed .exe.

Run: python build_exe.py

Produces TGDeleter.exe in the project root. Regenerates the icon if missing,
bundles the assets folder, and wires the hidden imports pystray/pyrogram need.
Build artifacts land in build/ and dist/ (both gitignored).

After the build tools/check_exe.py unpacks the exe and looks for paths of this
machine inside; the build fails if it finds any.
"""
import os
import shutil
import subprocess
import sys


def _ensure_icon(root):
    """Generate assets/icon.ico if it is not already present."""
    ico = os.path.join(root, "assets", "icon.ico")
    if os.path.isfile(ico):
        return ico
    gen = os.path.join(root, "assets", "make_icon.py")
    if os.path.isfile(gen):
        print("Icon missing — generating...", flush=True)
        subprocess.run([sys.executable, gen], check=False)
    return ico if os.path.isfile(ico) else None


def _check_exe(root, exe):
    """Fail the build when the exe carries paths of this machine (see tools/check_exe.py)."""
    checker = os.path.join(root, "tools", "check_exe.py")
    if not os.path.isfile(checker):
        return
    print("Checking the exe for traces of this machine...", flush=True)
    code = subprocess.run([sys.executable, checker, exe]).returncode
    if code == 1:
        print("Do not publish this exe: it carries traces of this machine (listed above).")
        sys.exit(1)
    if code != 0:
        print("WARNING: the exe was not inspected (see above). Check it by hand before publishing.")


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)

    try:
        import customtkinter  # noqa: F401
    except Exception:
        print("Install customtkinter first: pip install -r requirements.txt")
        sys.exit(1)

    sep = os.pathsep  # ; on Windows, : elsewhere

    icon = _ensure_icon(root)
    assets_dir = os.path.join(root, "assets")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "TGDeleter",
        "--distpath", "dist",
        "--specpath", "build",
        "--workpath", "build",
        # Only the data files of customtkinter (themes, fonts, icons). Adding the whole package folder
        # also bundled its __pycache__, and those .pyc files carry the absolute path of the build folder.
        "--collect-data", "customtkinter",
    ]
    if os.path.isdir(assets_dir):
        cmd.append(f"--add-data={assets_dir}{sep}assets")
    if icon:
        cmd += ["--icon", icon]
    cmd += [
        "--hidden-import", "pyrogram",
        "--hidden-import", "pyrogram.errors",
        "--hidden-import", "pyrogram.enums",
        "--hidden-import", "customtkinter",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "pystray",
        "--hidden-import", "pystray._win32",
        "--collect-submodules", "pystray",
        "script.py",
    ]

    print("Running PyInstaller...", flush=True)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)

    src = os.path.join(root, "dist", "TGDeleter.exe")
    dst = os.path.join(root, "TGDeleter.exe")
    if os.path.isfile(src):
        shutil.copy2(src, dst)
        size_mb = os.path.getsize(dst) / (1024 * 1024)
        print(f"Done: TGDeleter.exe in project root ({size_mb:.1f} MB)", flush=True)
        _check_exe(root, dst)
    else:
        print("Build finished — check dist/TGDeleter.exe")


if __name__ == "__main__":
    main()
