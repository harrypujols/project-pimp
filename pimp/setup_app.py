#!/usr/bin/env python3
"""The double-click installer: a small window around install.py.

Given command line options it behaves exactly like install.py instead.
"""
import sys
import tkinter as tk

import build
import install

PANEL, FIELD, TEXT, DIM = "#474747", "#262626", "#dddddd", "#b4b4b4"
GOLD, INK = "#ffc53d", "#221538"


class Setup(tk.Tk):
    def __init__(self):
        super().__init__(className="PIMP Setup")
        self.title("PIMP Setup")
        self.configure(bg=PANEL, padx=36, pady=28)
        self.resizable(False, False)
        self.logo = tk.PhotoImage(file=str(build.HERE / "setup-icon.png"))
        self.iconphoto(True, self.logo)
        self.small = self.logo.subsample(4)

        tk.Label(self, image=self.small, bg=PANEL).grid(row=0, column=0, rowspan=2, padx=(0, 20))
        tk.Label(self, text="PIMP for GIMP", bg=PANEL, fg=TEXT, font=("TkDefaultFont", 18, "bold"),
                 anchor="w").grid(row=0, column=1, sticky="sw")
        tk.Label(self, text="Close GIMP before you start. Your settings are backed up.",
                 bg=PANEL, fg=DIM, anchor="w").grid(row=1, column=1, sticky="nw")

        self.layout = tk.BooleanVar(value=True)
        tk.Checkbutton(self, text="Also arrange the panels and toolbox like Photopea", variable=self.layout,
                       bg=PANEL, fg=TEXT, selectcolor=FIELD, activebackground=PANEL, activeforeground=TEXT,
                       highlightthickness=0, bd=0).grid(row=2, column=0, columnspan=2, sticky="w", pady=(24, 18))

        buttons = tk.Frame(self, bg=PANEL)
        buttons.grid(row=3, column=0, columnspan=2, sticky="w")
        self.button(buttons, "Install PIMP", GOLD, INK, lambda: self.go(False)).pack(side="left")
        self.button(buttons, "Remove PIMP", "#5e5e5e", TEXT, lambda: self.go(True)).pack(side="left", padx=12)

        self.status = tk.Label(self, text="", bg=PANEL, fg=TEXT, justify="left", anchor="nw",
                               wraplength=430, height=3)
        self.status.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(20, 0))

    def button(self, parent, text, bg, fg, command):
        """A label acting as a button: native macOS buttons ignore colours."""
        b = tk.Label(parent, text=text, bg=bg, fg=fg, padx=20, pady=10, cursor="hand2", takefocus=True,
                     font=("TkDefaultFont", 12, "bold"), highlightthickness=2,
                     highlightbackground=PANEL, highlightcolor="#ffffff")
        for event in ("<Button-1>", "<Return>", "<space>"):
            b.bind(event, lambda _e: command())
        return b

    def go(self, remove):
        self.status.config(text="Working...", fg=TEXT)
        self.update_idletasks()
        try:
            changed = install.run(remove, self.layout.get())
        except install.InstallError as e:
            self.status.config(text=str(e), fg=GOLD)
        except OSError as e:
            self.status.config(text=f"Could not write GIMP's settings: {e}", fg=GOLD)
        else:
            self.status.config(fg=TEXT, text=(
                "PIMP is installed. Start GIMP to see it." if not remove else
                "PIMP is removed and your settings are back." if changed else
                "PIMP is not installed, so there was nothing to remove."))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        install.main()
    else:
        Setup().mainloop()
