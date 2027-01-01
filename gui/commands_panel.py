"""The command reference panel, docked on the right (mixed into StudyPYGUI)."""
import tkinter as tk

from app.commands import MODE_NAMES, OS_LABELS, categories, lab_supported, search

MAX_ROWS = 120
PLATFORMS = (("all", "All"), ("ios", "Cisco IOS"), ("linux", "Linux"), ("win", "Windows"), ("py", "Python"))
PLACEHOLDER = "Search commands…"


def _ui():
    from gui import main_window
    return main_window


class CommandsMixin:
    def _init_commands(self):
        self._cmd_panel = self._cmd_scroll = self._cmd_detail = self._cmd_job = None
        self._cmd_open, self.cmd_os, self.cmd_cat, self._cmd_ph = False, "all", None, True

    def _study_width(self):
        """Width of the study and quiz column: 640 when there is room, narrower when the panel takes space."""
        avail = self.cards_view.winfo_width()
        return 640 if avail < 120 else max(380, min(640, avail - 70))

    def _after_panel_change(self):
        if self.mode == "cards":                       # re-fit the study screens to the new width
            self._render_study()

    # ---------------------------------------------------------- open / close
    def _toggle_cmd_panel(self, os_name=None):
        if self._cmd_panel is not None and self._cmd_panel.winfo_exists():
            self._close_cmd_panel()
        else:
            if os_name:
                self.cmd_os, self.cmd_cat = os_name, None
            self._show_cmd_panel()

    def _close_cmd_panel(self):
        if self._cmd_panel is not None and self._cmd_panel.winfo_exists():
            self._cmd_panel.destroy()
        self._cmd_panel = self._cmd_scroll = self._cmd_detail = None
        self._cmd_open = False
        self.root.after(80, self._after_panel_change)

    def _show_cmd_panel(self):
        ui, t = _ui(), self.t
        bg = t["side"]
        self._cmd_open = True
        panel = tk.Frame(self.main, bg=bg, width=390)
        panel.pack(side="right", fill="y", before=self.body)
        panel.pack_propagate(False)
        self._cmd_panel = panel
        tk.Frame(panel, bg=t["border"], width=1).pack(side="left", fill="y")
        inner = tk.Frame(panel, bg=bg)
        inner.pack(side="left", fill="both", expand=True)

        head = tk.Frame(inner, bg=bg)
        head.pack(fill="x", padx=16, pady=(14, 8))
        tk.Label(head, text="Command reference", font=self.F(1, "bold"), fg=t["txt"], bg=bg).pack(side="left")
        close = self.icon_label(head, "close", 10, t["muted"], bg, padx=4, pady=0, cursor="hand2")
        close.pack(side="right")
        close.bind("<Button-1>", lambda e: self._close_cmd_panel())
        close.bind("<Enter>", lambda e: close.config(fg=t["txt"]))
        close.bind("<Leave>", lambda e: close.config(fg=t["muted"]))

        box = ui.RoundBox(inner, bg, t["entry"], t["hair"], radius=16, padx=12, pady=7)
        box.pack(fill="x", padx=14)
        self._cmd_entry = ent = tk.Entry(box.inner, bg=t["entry"], fg=t["muted"], bd=0, highlightthickness=0,
                                         insertbackground=t["txt"], font=self.F(0))
        ent.pack(fill="x")
        ent.insert(0, PLACEHOLDER)
        self._cmd_ph = True
        ent.bind("<FocusIn>", self._cmd_focus_in)
        ent.bind("<FocusOut>", self._cmd_focus_out)
        ent.bind("<KeyRelease>", lambda e: self._cmd_schedule())

        chips = tk.Frame(inner, bg=bg)
        chips.pack(fill="x", padx=14, pady=(10, 2))
        self._cmd_chips = {}
        for key, label in PLATFORMS:
            chip = ui.RoundBox(chips, bg, bg, None, radius=12, padx=2, pady=2)
            chip.pack(side="left", padx=(0, 3))
            lbl = tk.Label(chip.inner, text=label, font=self.F(-2, "bold"), fg=t["muted"], bg=bg, padx=7)
            lbl.pack()
            self._cmd_chips[key] = (chip, lbl)
            for w in (chip, lbl):
                w.bind("<Button-1>", lambda e, k=key: self._cmd_set_os(k))
                w.configure(cursor="hand2")
        for w in chip.inner.winfo_children() + [chip]:
            pass
        self._cmd_catlbl = self._hover_label(inner, "", lambda: None, self.F(-2), t["muted"], bg, t["hover"],
                                             padx=14, pady=4, anchor="w")
        self._cmd_catlbl.pack(fill="x")
        self._cmd_catlbl.bind("<Button-1>", lambda e: self._cmd_cat_menu(self._cmd_catlbl))
        self._cmd_count = tk.Label(inner, text="", font=self.F(-3), fg=t["muted"], bg=bg, anchor="w", padx=16)
        self._cmd_count.pack(side="bottom", fill="x", pady=(0, 8))
        self._cmd_scroll = ui.ScrollFrame(inner, bg, max_w=380)
        self._cmd_scroll.pack(fill="both", expand=True)
        self._cmd_paint_chips()
        self._cmd_render()
        self.root.after(80, self._after_panel_change)

    # --------------------------------------------------------------- search
    def _cmd_focus_in(self, _e):
        if self._cmd_ph:
            self._cmd_entry.delete(0, "end")
            self._cmd_entry.config(fg=self.t["txt"])
            self._cmd_ph = False

    def _cmd_focus_out(self, _e):
        if not self._cmd_entry.get().strip():
            self._cmd_entry.delete(0, "end")
            self._cmd_entry.insert(0, PLACEHOLDER)
            self._cmd_entry.config(fg=self.t["muted"])
            self._cmd_ph = True

    def _cmd_schedule(self):
        if self._cmd_job is not None:
            self.root.after_cancel(self._cmd_job)
        self._cmd_job = self.root.after(130, self._cmd_render)

    def _cmd_query(self):
        return "" if self._cmd_ph else self._cmd_entry.get().strip()

    def _cmd_set_os(self, key):
        self.cmd_os, self.cmd_cat = key, None
        self._cmd_paint_chips()
        self._cmd_render()

    def _cmd_paint_chips(self):
        t = self.t
        for key, (chip, lbl) in self._cmd_chips.items():
            active = key == self.cmd_os
            chip.set_colors(fill=t["soft"] if active else t["side"])
            lbl.config(bg=t["soft"] if active else t["side"], fg=t["accent"] if active else t["muted"])

    def _cmd_cat_menu(self, anchor):
        if self._menu is not None:
            self._close_menu()
            return
        rows = [("All categories", None, lambda: self._cmd_set_cat(None), self.cmd_cat is None)]
        rows += [(c, None, lambda x=c: self._cmd_set_cat(x), c == self.cmd_cat) for c in categories(self.cmd_os)]
        self._dropdown(anchor, rows)

    def _cmd_set_cat(self, cat):
        self.cmd_cat = cat
        self._cmd_render()

    # -------------------------------------------------------------- the list
    def _cmd_render(self):
        self._cmd_job = None
        if self._cmd_scroll is None or not self._cmd_scroll.winfo_exists():
            return
        t = self.t
        bg = t["side"]
        if self.cmd_cat and self.cmd_cat not in categories(self.cmd_os):
            self.cmd_cat = None
        self._cmd_catlbl.config(text=f"{self.cmd_cat or 'All categories'} ▾")
        found = search(self._cmd_query(), self.cmd_os, self.cmd_cat)
        self._cmd_scroll.clear()
        self._cmd_detail = None
        body = self._cmd_scroll.body
        last = None
        for e in found[:MAX_ROWS]:
            key = (e["os"], e["cat"])
            if key != last:
                last = key
                label = e["cat"] if self.cmd_os != "all" or e["os"] != "ios" else e["cat"]
                prefix = "" if e["os"] == "ios" and self.cmd_os == "ios" else OS_LABELS[e["os"]] + "  ·  "
                tk.Label(body, text=(prefix if e["os"] != "ios" or self.cmd_os == "all" else "") + label,
                         font=self.F(-2, "bold"), fg=t["muted"], bg=bg, anchor="w").pack(fill="x", pady=(10, 2))
            self._cmd_row(body, e)
        if not found:
            tk.Label(body, text="No commands match. Try a shorter word like ospf, vlan or dns.", font=self.F(-1),
                     fg=t["muted"], bg=bg, anchor="w", wraplength=330, justify="left").pack(fill="x", pady=12)
        extra = len(found) - MAX_ROWS
        self._cmd_count.config(text=f"{len(found)} commands" + (f"  ·  showing the first {MAX_ROWS}, search to narrow" if extra > 0 else ""))

    def _cmd_row(self, parent, e):
        t = self.t
        bg = t["side"]
        row = tk.Frame(parent, bg=bg)
        row.pack(fill="x", pady=1)
        top = tk.Frame(row, bg=bg, cursor="hand2")
        top.pack(fill="x")
        cmd = tk.Label(top, text=e["cmd"], font=(self.mono_font, self.font_size - 1, "bold"), fg=t["txt"], bg=bg,
                       anchor="w", justify="left", wraplength=300, padx=6, pady=3)
        cmd.pack(fill="x")
        desc = tk.Label(top, text=e["desc"], font=self.F(-2), fg=t["muted"], bg=bg, anchor="w", justify="left",
                        wraplength=320, padx=6)
        desc.pack(fill="x", pady=(0, 4))
        parts = (top, cmd, desc)

        def paint(color):
            for w in parts:
                w.config(bg=color)

        for w in parts:
            w.bind("<Enter>", lambda ev: paint(t["hover"]))
            w.bind("<Leave>", lambda ev: paint(bg))
            w.bind("<Button-1>", lambda ev, r=row, x=e: self._cmd_toggle(r, x))

    def _cmd_toggle(self, row, e):
        if self._cmd_detail is not None:
            old_row, old = self._cmd_detail
            if old.winfo_exists():
                old.destroy()
            self._cmd_detail = None
            if old_row is row:
                return
        t = self.t
        bg = t["side"]
        detail = tk.Frame(row, bg=bg)
        detail.pack(fill="x", padx=4, pady=(0, 6))
        code = tk.Frame(detail, bg=t["code_bg"])
        code.pack(fill="x")
        tk.Label(code, text=e["ex"], font=(self.mono_font, self.font_size - 1), fg=t["code_fg"], bg=t["code_bg"],
                 anchor="w", justify="left", wraplength=320, padx=10, pady=7).pack(fill="x")
        mode = MODE_NAMES.get(e["mode"], e["mode"])
        tk.Label(detail, text=f"Use it in: {mode}", font=self.F(-2), fg=t["muted"], bg=bg, anchor="w",
                 justify="left", wraplength=340).pack(fill="x", pady=(6, 0))
        if e["os"] == "ios":
            works = lab_supported(e)
            tk.Label(detail, text="Works in the lab simulator" if works else "Reference only: not in the lab simulator",
                     font=self.F(-2), fg=t["success"] if works else t["muted"], bg=bg, anchor="w").pack(fill="x")
        links = tk.Frame(detail, bg=bg)
        links.pack(anchor="w", pady=(6, 0))
        actions = [("Copy", lambda: self._cmd_copy(e["ex"]))]
        if e["os"] == "ios" and self._cmd_can_insert():
            actions.append(("Insert into lab", lambda: self._cmd_insert(e["ex"])))
        if e["os"] == "py":
            actions.append(("Open in Playground", lambda: self.open_code(e["ex"])))
        actions.append(("Ask the bot", lambda: self._cmd_ask(e)))
        for text, fn in actions:
            lbl = tk.Label(links, text=text, font=self.F(-1, "bold"), fg=t["accent"], bg=bg, cursor="hand2")
            lbl.pack(side="left", padx=(0, 14))
            lbl.bind("<Button-1>", lambda ev, f=fn: f())
        self._cmd_detail = (row, detail)

    # ---------------------------------------------------------------- actions
    def _cmd_copy(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.show_toast("Copied")

    def _cmd_can_insert(self):
        ed = getattr(self, "pr_editor", None)
        try:
            return (self.mode == "practice" and ed is not None and ed.winfo_exists()
                    and self._challenge().get("kind") == "cli")
        except tk.TclError:
            return False

    def _cmd_insert(self, text):
        if not self._cmd_can_insert():
            self.show_toast("Open a CLI lab first")
            return
        ed = self.pr_editor
        lead = "" if ed.get("end-2c", "end-1c") in ("\n", "") else "\n"
        ed.insert("end", lead + text + "\n")
        ed.see("end")
        self._pr_changed()
        ed.focus_set()
        self.show_toast("Inserted into the lab")

    def _cmd_ask(self, e):
        self.send_message(f"Explain the command `{e['cmd']}`: what it does, when to use it, and one short example.")