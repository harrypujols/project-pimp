# PIMP

A skin for GIMP 3 that makes it look like Photopea: flat grey panels, a dark
canvas, a slim one-column toolbox, text tabs and a blue accent. It also swaps
GIMP's mascot, icons and splash screen for PIMP's own.

It works on a normal GIMP 3.2 or later, without modifying GIMP itself.

## Install

1. Start GIMP once, so that it creates its settings folder, then close it.
2. Run:

```bash
python3 pimp/install.py
```

Your existing settings are backed up. To put everything back:

```bash
python3 pimp/install.py --uninstall
```

Add `--skin-only` to keep your own panel layout and toolbox order.

To make a zip that others can install without this repository, run
`python3 pimp/build.py`. The result is `pimp/dist/pimp-skin.zip`.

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
| `install.py`, `build.py`     | Installer and release packager                             |

The theme is layered over GIMP's own from `../themes`, so upstream theme fixes
carry over. Icons that PIMP does not draw fall back to GIMP's.

The look follows Photopea but no artwork is copied from it, Photoshop or GIMP.
