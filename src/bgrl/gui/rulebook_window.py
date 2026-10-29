"""Rule book window: the rules, and a checklist that runs the checks in ``bgrl.rulebook``."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from bgrl.rulebook import CHECKLIST, NOT_USED, RULE_BOOK, CheckResult, run_checks

STATUS_TEXT = {True: "✓ Pass", False: "✗ FAIL", None: "— Not used"}
STATUS_TAG = {True: "pass", False: "fail", None: "unused"}


def book_icon(size: int):
    """Open-book icon drawn with Pillow (None if Pillow is missing)."""
    try:
        from PIL import Image, ImageDraw, ImageTk
    except ImportError:
        return None
    s = size * 4                                           # draw at 4x, then downscale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def pts(*xy):
        return [(x * s, y * s) for x, y in xy]

    d.rounded_rectangle([0.04 * s, 0.20 * s, 0.96 * s, 0.90 * s], radius=0.06 * s, fill="#2f5d9b")
    d.polygon(pts((0.10, 0.12), (0.48, 0.20), (0.48, 0.84), (0.10, 0.76)), fill="#fbf6e9")
    d.polygon(pts((0.52, 0.20), (0.90, 0.12), (0.90, 0.76), (0.52, 0.84)), fill="#fbf6e9")
    d.line(pts((0.50, 0.20), (0.50, 0.86)), fill="#1f3f6b", width=max(1, s // 24))
    for k in range(4):
        dy = 0.14 * k
        d.line(pts((0.16, 0.30 + dy), (0.42, 0.36 + dy)), fill="#8b97a8", width=max(1, s // 32))
        d.line(pts((0.58, 0.36 + dy), (0.84, 0.30 + dy)), fill="#8b97a8", width=max(1, s // 32))
    return ImageTk.PhotoImage(img.resize((size, size), Image.LANCZOS))


class RuleBookWindow:
    def __init__(self, root: tk.Misc, ui: float = 1.0):
        self.top = tk.Toplevel(root)
        self.top.title("Backgammon rule book")
        self.top.geometry(f"{int(820 * ui)}x{int(640 * ui)}")
        self.icon = book_icon(int(32 * ui))
        if self.icon is not None:
            self.top.iconphoto(False, self.icon)

        notebook = ttk.Notebook(self.top)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        notebook.add(self._build_rules(notebook), text="  Rules  ")
        notebook.add(self._build_checklist(notebook, ui), text="  Checklist  ")
        self.top.bind("<Escape>", lambda _e: self.top.destroy())
        self.top.after(150, self.run)

    def _build_rules(self, parent) -> ttk.Frame:
        frame = ttk.Frame(parent)
        text = tk.Text(frame, wrap=tk.WORD, padx=16, pady=12, relief=tk.FLAT,
                       font=("Segoe UI", 10), background="#fffdf7", cursor="arrow")
        scroll = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        text.tag_configure("title", font=("Segoe UI", 16, "bold"), spacing3=4)
        text.tag_configure("note", foreground="#666", spacing3=10)
        text.tag_configure("heading", font=("Segoe UI", 12, "bold"), foreground="#2f5d9b",
                           spacing1=10, spacing3=4)
        text.tag_configure("body", lmargin1=12, lmargin2=26, spacing3=4)
        text.insert(tk.END, "Backgammon rules\n", "title")
        text.insert(tk.END, "Point numbers are from your side: you move from point 24 down to 1 "
                            "and your home board is points 1-6.\n", "note")
        for number, (heading, paragraphs) in enumerate(RULE_BOOK, start=1):
            text.insert(tk.END, f"{number}. {heading}\n", "heading")
            for paragraph in paragraphs:
                text.insert(tk.END, f"•  {paragraph}\n", "body")
        text.configure(state=tk.DISABLED)
        return frame

    def _build_checklist(self, parent, ui: float) -> ttk.Frame:
        frame = ttk.Frame(parent, padding=8)
        bar = ttk.Frame(frame)
        bar.pack(fill=tk.X)
        ttk.Button(bar, text="Run all checks", command=self.run).pack(side=tk.LEFT)
        self.summary = ttk.Label(bar, text="", font=("Segoe UI", 10, "bold"))
        self.summary.pack(side=tk.LEFT, padx=12)

        ttk.Label(frame, foreground="#666", wraplength=int(780 * ui), justify=tk.LEFT,
                  text="Each check plays example positions through the real game engine and fails "
                       "if a rule is broken. The same rules are covered in depth by the pytest "
                       "tests shown below a selected row.").pack(fill=tk.X, pady=(6, 6))

        table = ttk.Frame(frame)
        table.pack(fill=tk.BOTH, expand=True)
        style = ttk.Style(self.top)
        style.configure("Rules.Treeview", rowheight=int(24 * ui))
        self.tree = ttk.Treeview(table, columns=("status", "section"), style="Rules.Treeview",
                                 selectmode="browse")
        self.tree.heading("#0", text="Rule", anchor="w")
        self.tree.heading("status", text="Status", anchor="w")
        self.tree.heading("section", text="Section", anchor="w")
        self.tree.column("#0", width=int(400 * ui))
        self.tree.column("status", width=int(110 * ui), stretch=False)
        self.tree.column("section", width=int(180 * ui))
        self.tree.tag_configure("pass", foreground="#1b7f3b")
        self.tree.tag_configure("fail", foreground="#c62828", background="#fdecea")
        self.tree.tag_configure("unused", foreground="#888")
        scroll = ttk.Scrollbar(table, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self._show_detail())

        self.items: dict[str, CheckResult | None] = {}
        for rule in CHECKLIST + NOT_USED:
            iid = self.tree.insert("", tk.END, text=rule.title, values=("…", rule.section))
            self.items[iid] = None

        self.detail = tk.Text(frame, height=5, wrap=tk.WORD, relief=tk.FLAT, padx=8, pady=6,
                              font=("Segoe UI", 10), background="#f5f5f5")
        self.detail.pack(fill=tk.X, pady=(8, 0))
        self.detail.tag_configure("label", font=("Segoe UI", 10, "bold"))
        self._set_detail([("Select a rule to see what was checked.", "")])
        return frame

    def run(self) -> None:
        self.summary.configure(text="Checking…", foreground="#555")
        self.top.update_idletasks()
        results = run_checks()
        for iid, result in zip(self.items, results):
            self.items[iid] = result
            self.tree.item(iid, values=(STATUS_TEXT[result.passed], result.rule.section),
                           tags=(STATUS_TAG[result.passed],))
        checked = [r for r in results if r.passed is not None]
        passed = sum(r.passed for r in checked)
        ok = passed == len(checked)
        self.summary.configure(text=f"{passed} of {len(checked)} rules verified"
                                    + ("  ✓" if ok else "  ✗ some rules FAILED"),
                               foreground="#1b7f3b" if ok else "#c62828")
        self._show_detail()

    def _show_detail(self) -> None:
        selection = self.tree.selection()
        result = self.items.get(selection[0]) if selection else None
        if result is None:
            return
        parts = [("Checked: ", "label"), (result.detail + "\n", "")]
        if result.rule.tests:
            parts += [("Pytest tests: ", "label"), (", ".join(result.rule.tests), "")]
        self._set_detail(parts)

    def _set_detail(self, parts: list[tuple[str, str]]) -> None:
        self.detail.configure(state=tk.NORMAL)
        self.detail.delete("1.0", tk.END)
        for text, tag in parts:
            self.detail.insert(tk.END, text, tag)
        self.detail.configure(state=tk.DISABLED)
