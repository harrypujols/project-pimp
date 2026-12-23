#!/usr/bin/env python3
"""Install and remove with a built installer, in a throwaway settings folder.

    python3 tools/smoke_test.py path/to/installer
"""
import subprocess
import sys
import tempfile
from pathlib import Path

command = [sys.argv[1]] if not sys.argv[1].endswith(".py") else [sys.executable, sys.argv[1]]
with tempfile.TemporaryDirectory() as tmp:
    config = Path(tmp) / "3.2"
    config.mkdir()
    (config / "gimprc").write_text('(theme "Mine")\n(undo-levels 7)\n')
    (config / "toolrc").write_text("(mine)\n")

    subprocess.run([*command, "--config-dir", str(config)], check=True, timeout=120)
    assert '(theme "PIMP")' in (config / "gimprc").read_text()
    assert "org.pimp.skin" in (config / "extensionrc").read_text()
    for path in ("extensions/org.pimp.skin/org.pimp.skin.metainfo.xml",
                 "extensions/org.pimp.skin/theme/PIMP/base/Default/common-dark.css",
                 "extensions/org.pimp.skin/theme/PIMP/base/System/gimp.css",
                 "extensions/org.pimp.skin/splashes/pimp-splash.svg",
                 "icons/PIMP/index.theme", "icons/hicolor/index.theme", "sessionrc"):
        assert (config / path).is_file(), path

    subprocess.run([*command, "--uninstall", "--config-dir", str(config)], check=True, timeout=120)
    assert sorted((config / "gimprc").read_text().split("\n")) == sorted('(theme "Mine")\n(undo-levels 7)\n'.split("\n"))
    assert (config / "toolrc").read_text() == "(mine)\n"
    left = [p.name for p in config.rglob("*") if p.is_file()]
    assert sorted(left) == ["extensionrc", "gimprc", "toolrc"], left
print("Installer works")
