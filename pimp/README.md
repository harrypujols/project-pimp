# PIMP

A skin for GIMP 3 that makes it look like Photopea: flat grey panels, a dark
canvas, a slim one-column toolbox, text tabs and a blue accent. It also swaps
GIMP's mascot, icons and splash screen for PIMP's own.

It works on a normal GIMP 3.2 or later, without modifying GIMP itself.

## Install

Download PIMP Setup for Windows or Linux (macOS is coming soon) from
<https://harrypujols.github.io/project-pimp/>, close GIMP, and choose
Install PIMP. Remove PIMP in the same window puts your settings back.

From this repository, with Python 3.8 or later:

```bash
python3 pimp/install.py
```

```bash
python3 pimp/install.py --uninstall
```

Add `--skin-only` to keep your own panel layout and toolbox order.

## Publish a new version

The installers are built and tested by GitHub Actions
(`.github/workflows/pimp-installers.yml`) on every change to `rebrand`. To
publish them, update the version in `extension/org.pimp.skin.metainfo.xml` and
create a release on GitHub from `rebrand` with a tag such as `pimp-v0.1.0`.
The installers are added to it a few minutes later. Pushing the tag with git
works too.

The download page is `docs/index.html`. It is served by GitHub Pages from the
`rebrand` branch, `/docs` folder, and always links to the latest release.

## Skin and fork

A few things are compiled into GIMP, where no skin or plug-in can reach them.
This repository changes those in the source:

|                                              | Skin on stock GIMP | Built from this repository, plus the skin |
| -------------------------------------------- | :----------------: | :---------------------------------------: |
| Colours, icons, layout, splash               | yes                | yes                                       |
| No mascot in the toolbox or on the canvas    | yes                | yes                                       |
| Name and icon in the Linux application menu  | yes                | yes                                       |
| Name and icon in the window title bar        | no                 | yes                                       |
| Name and logo in Help > About                | no                 | yes                                       |

GIMP's welcome window still shows GIMP's own splash image the first time a new
version starts. The copyright and licence notices are GIMP's and must stay.

## What is where

| Path                         | What it is                                                 |
| ---------------------------- | ---------------------------------------------------------- |
| `extension/theme/PIMP/`      | The theme. Colours are at the top of `gimp.css`             |
| `extension/splashes/`        | Splash screen                                              |
| `icons/PIMP/`                | Icon theme and application icon                            |
| `layout/`                    | Panel layout (`sessionrc`) and toolbox order (`toolrc`)    |
| `tools/make_icons.py`        | Draws all the artwork (needs `pip install shapely`)        |
| `install.py`, `setup_app.py` | The installer, and the window around it                    |
| `build.py`                   | Builds the downloads into `dist/`                          |

The theme is layered over GIMP's own from `../themes`, so upstream theme fixes
carry over. Icons that PIMP does not draw fall back to GIMP's.

The look follows Photopea but no artwork is copied from it, Photoshop or GIMP.
