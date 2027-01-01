"""The subnet drill: endless random subnetting questions (mixed into StudyPYGUI)."""
import tkinter as tk
from datetime import date

from app.subnet_drill import check_answer, make_question

GOAL_STREAK = 10


def _ui():
    from gui import main_window
    return main_window


class DrillMixin:
    def _render_drill(self, ch, rec):
        ui, t = _ui(), self.t
        self.pr_editor = None
        st = self.__dict__.setdefault("_drill", {"q": None, "streak": 0, "right": 0, "wrong": 0, "done": False})
        if st["q"] is None:
            st["q"], st["done"] = make_question(), False
        bg = t["bg"]
        wrap = tk.Frame(self.practice_view, bg=bg)
        wrap.pack(fill="both", expand=True, padx=24, pady=(12, 14))
        bar = tk.Frame(wrap, bg=bg)
        bar.pack(fill="x")
        ui.GlassButton(bar, self, "Check", self._drill_submit, primary=True, height=38, icon="check",
                       pad=24).pack(side="right", padx=(4, 0))
        ui.GlassButton(bar, self, "Skip", self._drill_skip, primary=False, height=38, pad=18,
                       font=self.F(-1, "bold")).pack(side="right", padx=4)
        tk.Label(bar, text=ch["title"] + ("  ✓" if rec["solved"] else ""), font=self.F(2, "bold"), fg=t["txt"],
                 bg=bg).pack(side="left")
        self._autowrap(tk.Label(wrap, text=ch["task"], font=self.F(0), fg=t["muted"], bg=bg, anchor="w",
                                justify="left", wraplength=640)).pack(fill="x", pady=(4, 18))
        self._drill_score = tk.Label(wrap, text="", font=self.F(-1), fg=t["muted"], bg=bg, anchor="w")
        self._drill_score.pack(fill="x")
        self._drill_q = tk.Label(wrap, text=st["q"]["question"], font=self.F(3, "bold"), fg=t["txt"], bg=bg,
                                 anchor="w", justify="left", wraplength=640)
        self._autowrap(self._drill_q).pack(fill="x", pady=(10, 14))
        box = ui.RoundBox(wrap, bg, t["code_bg"], t["border"], radius=16, padx=14, pady=10)
        box.pack(fill="x")
        self._drill_entry = tk.Entry(box.inner, bg=t["code_bg"], fg=t["code_fg"], bd=0, highlightthickness=0,
                                     insertbackground=t["txt"], font=(self.mono_font, self.font_size + 2))
        self._drill_entry.pack(fill="x")
        self._drill_entry.bind("<Return>", lambda e: self._drill_submit())
        self._drill_fb = tk.Label(wrap, text="", font=self.F(1, "bold"), fg=t["muted"], bg=bg, anchor="w",
                                  justify="left", wraplength=640)
        self._autowrap(self._drill_fb).pack(fill="x", pady=(16, 4))
        self._drill_why = tk.Label(wrap, text="", font=self.F(0), fg=t["muted"], bg=bg, anchor="w",
                                   justify="left", wraplength=640)
        self._autowrap(self._drill_why).pack(fill="x")
        self._drill_paint(rec)
        self._drill_entry.focus_set()

    def _drill_paint(self, rec):
        st = self._drill
        self._drill_score.config(text=f"Streak {st['streak']} of {GOAL_STREAK}   ·   Best {rec.get('best', 0)}   ·   "
                                      f"Correct {st['right']}   ·   Missed {st['wrong']}")

    def _drill_next(self):
        st = self._drill
        st["q"], st["done"] = make_question(), False
        self._drill_q.config(text=st["q"]["question"])
        self._drill_fb.config(text="")
        self._drill_why.config(text="")
        self._drill_entry.delete(0, "end")
        self._drill_entry.focus_set()

    def _drill_skip(self):
        st = self._drill
        if not st["done"]:
            st["streak"] = 0
            st["wrong"] += 1
        self._drill_next()
        self._drill_paint(self._record(self.practice_key))

    def _drill_submit(self):
        st, t = self._drill, self.t
        if st["done"]:
            self._drill_next()
            return
        answer = self._drill_entry.get().strip()
        if not answer:
            return
        ch, rec = self._challenge(), self._record(self.practice_key)
        ok = check_answer(st["q"], answer)
        st["done"] = True
        self._log_activity()
        if ok:
            st["streak"] += 1
            st["right"] += 1
            rec["best"] = max(rec.get("best", 0), st["streak"])
            self._drill_fb.config(text="✓ Correct. Press Enter for the next question.", fg=t["success"])
            self._drill_why.config(text="")
            if st["streak"] >= GOAL_STREAK and not rec["solved"]:
                rec["solved"], rec["on"] = True, date.today().isoformat()
                self.session["solved"] += 1
                self.show_toast("Subnet drill mastered!")
                self._goal("solved")
        else:
            st["streak"] = 0
            st["wrong"] += 1
            rec["fails"] += 1
            self._log_mistake("Practice", "", False, challenge=ch)
            self._drill_fb.config(text=f"✗ The answer is {st['q']['answer']}. Press Enter to continue.", fg=t["danger"])
            self._drill_why.config(text=st["q"]["explain"])
        self._drill_paint(rec)
        self._save_settings()