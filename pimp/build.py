#!/usr/bin/env python3
"""Assemble the PIMP extension into dist/org.pimp.skin and zip a release."""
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


def main():
    dist = HERE / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    release = dist / "pimp-skin"
    release.mkdir(parents=True)
    for name in ("extension", "icons", "layout"):
        shutil.copytree(HERE / name, release / name)
    for name in ("build.py", "install.py", "README.md"):
        shutil.copy2(HERE / name, release / name)
    shutil.copy2(HERE.parent / "LICENSE", release / "LICENSE")
    shutil.copy2(HERE.parent / "COPYING", release / "COPYING")
    for name in ("Default", "System"):
        shutil.copytree(HERE.parent / "themes" / name, release / "base-themes" / name,
                        ignore=shutil.ignore_patterns("meson.build"))
    print(shutil.make_archive(str(dist / "pimp-skin"), "zip", dist, "pimp-skin"))


if __name__ == "__main__":
    main()
