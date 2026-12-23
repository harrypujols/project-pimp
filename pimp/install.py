#!/usr/bin/env python3
"""Install or remove the PIMP skin for GIMP 3.2 and later.

    python3 install.py                 install
    python3 install.py --skin-only     install, but keep your panel layout
    python3 install.py --uninstall     put everything back

Needs only Python 3.8+. GIMP must be closed, because it rewrites its settings
files on exit.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import build

EXT_ID = build.EXT_ID
BACKUP = "pimp-backup"

# gimprc settings the skin changes
SETTINGS = {
    "theme": '"PIMP"',
    "icon-theme": '"PIMP"',
    "prefer-symbolic-icons": "yes",
    "toolbox-wilber": "no",
    "show-welcome-dialog": "no",
    "image-title-format": '"%D*%f @ %z%% (%L, %o)"',
}


def gimp_roots():
    home = Path.home()
    if sys.platform == "win32":
        return [Path(os.environ.get("APPDATA", home / "AppData/Roaming")) / "GIMP"]
    if sys.platform == "darwin":
        return [home / "Library/Application Support/GIMP"]
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    return [config / "GIMP",
            home / ".var/app/org.gimp.GIMP/config/GIMP",
            home / "snap/gimp/current/.config/GIMP"]


def find_config_dirs():
    """The newest GIMP 3.2+ settings folder of every installed flavour."""
    found = []
    for root in gimp_roots():
        versions = [d for d in root.glob("3.*") if d.is_dir() and re.fullmatch(r"3\.\d+", d.name) and d.name not in ("3.0", "3.1")]
        if versions:
            found.append(max(versions, key=lambda d: int(d.name.split(".")[1])))
    return found


def gimp_running():
    # A packaged installer must not pass its own bundled libraries on to `ps`
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    windows = sys.platform == "win32"
    command = ["tasklist"] if windows else ["ps", "-A", "-o", "comm="]
    try:
        out = subprocess.run(command, capture_output=True, text=True, errors="replace", env=env,
                             stdin=subprocess.DEVNULL,
                             creationflags=subprocess.CREATE_NO_WINDOW if windows else 0).stdout
    except OSError:
        return False
    if windows:
        return re.search(r"^gimp(-\d[\d.]*)?\.exe", out, re.M | re.I) is not None
    return any(re.fullmatch(r"gimp(-\d[\d.]*)?", Path(c.strip()).name) for c in out.splitlines())


# --- GIMP's settings files are lists of (name value) expressions -----------

def split_top_level(text):
    """Split a GIMP settings file into (is_expression, text) chunks."""
    chunks, start, depth, i = [], 0, 0, 0
    while i < len(text):
        c = text[i]
        if c == "#" and depth == 0:
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            continue
        if c == '"':
            i += 1
            while i < len(text) and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        elif c == "(":
            if depth == 0:
                chunks.append((False, text[start:i]))
                start = i
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                chunks.append((True, text[start:i + 1]))
                start = i + 1
        i += 1
    chunks.append((False, text[start:]))
    return chunks


def without(text, pattern):
    """Drop the top-level expressions that match `pattern`."""
    kept = "".join(c for is_expr, c in split_top_level(text)
                   if not (is_expr and re.match(pattern, c)))
    return re.sub(r"\n{3,}", "\n\n", kept)


def setting_pattern(name):
    return r"\(\s*" + re.escape(name) + r"[\s)]"


EXTENSION_PATTERN = r'\(\s*GimpExtension\s+"' + re.escape(EXT_ID) + '"'


def read(path):
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write(path, text):
    path.write_text(text.strip("\n") + "\n", encoding="utf-8")


# --- install / uninstall ---------------------------------------------------

def remove_files(config):
    for folder in (config / "extensions" / EXT_ID, config / "icons" / "PIMP"):
        if folder.exists():
            shutil.rmtree(folder)


def install(config, layout):
    backup = config / BACKUP
    first_time = not backup.exists()
    if not first_time:
        state = json.loads(read(backup / "state.json"))
    else:
        backup.mkdir()
        old = {}
        for is_expr, chunk in split_top_level(read(config / "gimprc")):
            for name in SETTINGS:
                if is_expr and re.match(setting_pattern(name), chunk):
                    old[name] = chunk
        state = {"gimprc": old, "layout": {}, "made_hicolor": not (config / "icons" / "hicolor").exists()}

    if layout:
        for name in ("sessionrc", "toolrc"):
            if name not in state["layout"]:
                exists = (config / name).exists()
                state["layout"][name] = exists
                if exists:
                    shutil.copy2(config / name, backup / name)
    # Saved before anything is changed, so an interrupted install can be undone
    write(backup / "state.json", json.dumps(state, indent=2))

    remove_files(config)
    (config / "extensions").mkdir(exist_ok=True)
    build.assemble(config / "extensions" / EXT_ID)
    # GIMP reads icon themes before it loads extensions, so this one has to
    # live in the regular user icon theme folder.
    shutil.copytree(build.HERE / "icons" / "PIMP", config / "icons" / "PIMP")
    # GIMP 3.2 rejects a user icon theme unless this sits next to it.
    hicolor = config / "icons" / "hicolor"
    if not (hicolor / "index.theme").exists():
        hicolor.mkdir(exist_ok=True)
        write(hicolor / "index.theme", "[Icon Theme]\nName=Hicolor\nHidden=true\nDirectories=")

    text = without(read(config / "extensionrc"), EXTENSION_PATTERN)
    write(config / "extensionrc", text + f'\n(GimpExtension "{EXT_ID}"\n    (active yes))\n')

    text = read(config / "gimprc")
    for name in SETTINGS:
        text = without(text, setting_pattern(name))
    write(config / "gimprc", text.rstrip() + "\n" +
          "".join(f"({n} {v})\n" for n, v in SETTINGS.items()))

    if layout:
        for name in ("sessionrc", "toolrc"):
            shutil.copyfile(build.HERE / "layout" / name, config / name)


def uninstall(config):
    backup = config / BACKUP
    if not backup.exists():
        return False
    state = json.loads(read(backup / "state.json"))

    text = read(config / "gimprc")
    for name in SETTINGS:
        text = without(text, setting_pattern(name))
    write(config / "gimprc", text.rstrip() + "\n" + "\n".join(state["gimprc"].values()))

    write(config / "extensionrc", without(read(config / "extensionrc"), EXTENSION_PATTERN))
    remove_files(config)
    if state["made_hicolor"]:
        hicolor = config / "icons" / "hicolor"
        (hicolor / "index.theme").unlink(missing_ok=True)
        try:
            hicolor.rmdir()
        except OSError:
            pass    # something else was added to it since

    for name, existed in state["layout"].items():
        if existed:
            shutil.copy2(backup / name, config / name)
        else:
            (config / name).unlink(missing_ok=True)
    shutil.rmtree(backup)
    return True


# --- Linux application menu entry ------------------------------------------

LAUNCHER_MARK = "X-PIMP-Skin=true"


def data_home():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")


def install_launcher():
    """Shadow GIMP's menu entry with one that has PIMP's name and icon."""
    home = Path.home()
    dirs = [Path(d) for d in (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if d]
    dirs += [home / ".local/share/flatpak/exports/share", Path("/var/lib/flatpak/exports/share"),
             Path("/var/lib/snapd/desktop")]
    icon = data_home() / "icons/hicolor/scalable/apps/pimp.svg"
    for name in ("gimp.desktop", "org.gimp.GIMP.desktop", "gimp_gimp.desktop"):
        source = next((d / "applications" / name for d in dirs if (d / "applications" / name).exists()), None)
        target = data_home() / "applications" / name
        if source is None or (target.exists() and LAUNCHER_MARK not in read(target)):
            continue
        out, section = [], ""
        for line in read(source).splitlines():
            if line.startswith("["):
                section = line
            if section == "[Desktop Entry]":
                if re.match(r"(Name|X-GNOME-FullName)\[", line):
                    continue
                line = re.sub(r"^(Name|X-GNOME-FullName)=.*", r"\1=PIMP", line)
                line = re.sub(r"^Icon=.*", f"Icon={icon}", line)
            out.append(line)
            if line == "[Desktop Entry]":
                out.append(LAUNCHER_MARK)
        icon.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(build.HERE / "icons/PIMP/scalable/apps/pimp.svg", icon)
        target.parent.mkdir(parents=True, exist_ok=True)
        write(target, "\n".join(out))


def remove_launcher():
    for name in ("gimp.desktop", "org.gimp.GIMP.desktop", "gimp_gimp.desktop"):
        target = data_home() / "applications" / name
        if target.exists() and LAUNCHER_MARK in read(target):
            target.unlink()
    (data_home() / "icons/hicolor/scalable/apps/pimp.svg").unlink(missing_ok=True)


class InstallError(Exception):
    """Something the user has to sort out first; the message says what."""


def run(remove=False, layout=True, config_dir=None):
    """Install or remove the skin. Returns the settings folders it changed."""
    if gimp_running():
        raise InstallError("GIMP is running. Close it first, then try again.")
    if config_dir and not config_dir.is_dir():
        raise InstallError(f"No such folder: {config_dir}")
    configs = [config_dir] if config_dir else find_config_dirs()
    if not configs:
        raise InstallError("No GIMP 3.2 (or later) settings found. "
                           "Start GIMP once, close it, then try again.")
    if remove:
        changed = [c for c in configs if uninstall(c)]
    else:
        for config in configs:
            install(config, layout)
        changed = configs
    if sys.platform.startswith("linux"):
        remove_launcher() if remove else install_launcher()
    return changed


def main():
    ap = argparse.ArgumentParser(description="Install the PIMP skin for GIMP 3.2 and later.")
    ap.add_argument("--uninstall", action="store_true", help="remove the skin and restore your settings")
    ap.add_argument("--skin-only", action="store_true", help="leave your panel layout and toolbox order alone")
    ap.add_argument("--config-dir", type=Path, help="GIMP settings folder (found automatically by default)")
    args = ap.parse_args()
    try:
        changed = run(args.uninstall, not args.skin_only, args.config_dir)
    except InstallError as e:
        sys.exit(str(e))
    for config in changed:
        print(("Removed from " if args.uninstall else "Installed in ") + str(config))
    if not args.uninstall:
        print("Start GIMP to see it. To undo, run this again with --uninstall")
    elif not changed:
        print("PIMP is not installed.")


if __name__ == "__main__":
    main()
