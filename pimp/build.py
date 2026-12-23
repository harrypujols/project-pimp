#!/usr/bin/env python3
"""Build the PIMP downloads into dist/.

    python3 build.py          the zip with the Python installer
    python3 build.py --app    also the double-click installer for this system
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXT_ID = "org.pimp.skin"


def assemble(dest):
    """Write the complete extension folder to `dest`, which must not exist."""
    shutil.copytree(HERE / "extension", dest)
    base = dest / "theme" / "PIMP" / "base"
    bundled = HERE / "base-themes"          # present in a release zip
    themes = bundled if bundled.is_dir() else HERE.parent / "themes"
    for name in ("Default", "System"):
        shutil.copytree(themes / name, base / name,
                        ignore=shutil.ignore_patterns("meson.build"))


def stage(dest):
    """Collect everything the installer needs into `dest`."""
    dest.mkdir(parents=True)
    for name in ("extension", "icons", "layout"):
        shutil.copytree(HERE / name, dest / name)
    for name in ("Default", "System"):
        shutil.copytree(HERE.parent / "themes" / name, dest / "base-themes" / name,
                        ignore=shutil.ignore_patterns("meson.build"))
    shutil.copy2(HERE.parent / "LICENSE", dest / "LICENSE")
    shutil.copy2(HERE.parent / "COPYING", dest / "COPYING")


def script_zip(dist):
    """The skin with the plain Python installer, for any system."""
    release = dist / "pimp-skin"
    stage(release)
    for name in ("build.py", "install.py", "README.md"):
        shutil.copy2(HERE / name, release / name)
    print(shutil.make_archive(str(dist / "PIMP-Setup-Script"), "zip", dist, "pimp-skin"))


def app(dist):
    """A double-click installer for the system this runs on (needs PyInstaller)."""
    import platform
    import subprocess
    import sys
    data, work = dist / "data", dist / "work"
    stage(data)
    command = [sys.executable, "-m", "PyInstaller", str(HERE / "setup_app.py"),
               "--noconfirm", "--clean", "--windowed", "--name", "PIMP Setup",
               "--icon", str(HERE / "setup-icon.png"), "--add-data", f"{HERE / 'setup-icon.png'}:.",
               "--distpath", str(dist / "app"), "--workpath", str(work), "--specpath", str(work)]
    for item in data.iterdir():
        command += ["--add-data", f"{item}:{item.name if item.is_dir() else '.'}"]
    if sys.platform == "darwin":
        command += ["--osx-bundle-identifier", "org.pimp.setup"]
    else:
        command.append("--onefile")
    subprocess.run(command, check=True)

    if sys.platform == "win32":
        out = dist / "PIMP-Setup-Windows.exe"
        shutil.copy2(dist / "app" / "PIMP Setup.exe", out)
    elif sys.platform == "darwin":
        chip = "Apple-Silicon" if platform.machine() == "arm64" else "Intel"
        out = dist / f"PIMP-Setup-macOS-{chip}.dmg"
        shutil.rmtree(dist / "app" / "PIMP Setup")      # leave only the .app
        subprocess.run(["hdiutil", "create", "-volname", "PIMP Setup", "-srcfolder", str(dist / "app"),
                        "-format", "UDZO", "-ov", str(out)], check=True)
    else:
        out = dist / "PIMP-Setup-Linux.tar.gz"
        subprocess.run(["tar", "czf", str(out), "-C", str(dist / "app"), "PIMP Setup"], check=True)
    print(out)


def main():
    import sys
    dist = HERE / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir()
    script_zip(dist)
    if "--app" in sys.argv[1:]:
        app(dist)


if __name__ == "__main__":
    main()
