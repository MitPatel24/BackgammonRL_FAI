"""Tkinter GUI: play against an agent, or watch two agents play.

Moves are validated by ``TurnBuilder``, so only legal plays are accepted.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from bgrl.agents import agent_choices, make_agent
from bgrl.board import (BAR, OFF, OPP_BAR, OPP_OFF, apply_single_move, flip, initial_board,
                        pip_counts, win_points)
from bgrl.game import RESULT_NAMES, opening_roll, play_game, roll_dice
from bgrl.gui.layout import BoardLayout
from bgrl.gui.rulebook_window import RuleBookWindow, book_icon
from bgrl.gui.theme import Theme
from bgrl.interactive import TurnBuilder
from bgrl.moves import find_play, format_moves, legal_boards

AGENT_DELAY_MS = 1000       # pause after the agent's roll and after each checker it moves
MAX_AGENT_DELAY_MS = 3000
PASS_DELAY_MS = 1500        # how long a pass is shown

# Pip offsets on a die face, in thirds of the die size.
PIPS = {
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
    5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
    6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],
}


def _expand(dice: tuple[int, int]) -> list[int]:
    return [dice[0]] * 4 if dice[0] == dice[1] else list(dice)


def _dice_state(dice: tuple[int, int], remaining) -> tuple[list[int], list[bool]]:
    """Die faces to draw and which are used up."""
    remaining = list(remaining)
    values = _expand(dice)
    used = []
    for v in values:
        if v in remaining:
            remaining.remove(v)
            used.append(False)
        else:
            used.append(True)
    return values, used


def _points_word(points: int) -> str:
    return f"{points} point{'s' if points > 1 else ''}"


class BackgammonApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.theme = Theme()
        self.colors = self.theme.colors
        self.job: str | None = None

        # Drawn state, always from X's perspective.
        self.board = initial_board()
        self.dice_view: tuple[list[int], list[bool], bool] | None = None   # values, used, on X's side
        self.selected: int | None = None
        self.targets: dict[int, int] = {}
        self.last_points: set[int] = set()
        self.banner: str | None = None
        self.layout: BoardLayout | None = None

        # play mode
        self.turn: TurnBuilder | None = None
        self.player = 0
        self.game_over = True

        # watch mode
        self.history = []
        self.notes: list[tuple[str, str, set[int]]] = []   # (log line, status text, moved-to points)
        self.index = -1
        self.playing = False

        self._build_ui()
        self.new_game()

    def _build_ui(self) -> None:
        root = self.root
        root.title("BackgammonRL")
        ui = max(root.winfo_fpixels("1i") / 96, 1.0)          # Windows display scaling
        width = min(int(1280 * ui), int(root.winfo_screenwidth() * 0.92))
        height = min(int(800 * ui), int(root.winfo_screenheight() * 0.85))
        root.geometry(f"{width}x{height}")
        root.minsize(int(900 * ui), int(600 * ui))
        root.configure(bg=self.colors["background"])

        self.canvas = tk.Canvas(root, bg=self.colors["background"], highlightthickness=0)
        panel = ttk.Frame(root, padding=12)
        panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _e: self.redraw())
        self.canvas.bind("<Button-1>", self.on_click)

        title_row = ttk.Frame(panel)
        title_row.pack(fill=tk.X)
        ttk.Label(title_row, text="BackgammonRL", font=("Segoe UI", 16, "bold")).pack(side=tk.LEFT)
        self.ui = ui
        self.book_icon = book_icon(int(22 * ui))
        ttk.Button(title_row, text="Rules", image=self.book_icon or "", compound=tk.LEFT,
                   command=self.open_rulebook).pack(side=tk.RIGHT)
        self.rulebook: RuleBookWindow | None = None

        self.mode = tk.StringVar(value="play")
        modes = ttk.Frame(panel)
        modes.pack(fill=tk.X, pady=(8, 4))
        ttk.Radiobutton(modes, text="Play vs agent", value="play", variable=self.mode,
                        command=self.new_game).pack(anchor="w")
        ttk.Radiobutton(modes, text="Watch AI vs AI", value="watch", variable=self.mode,
                        command=self.new_game).pack(anchor="w")

        self.settings_slot = ttk.Frame(panel)
        self.settings_slot.pack(fill=tk.X)

        self.play_settings = ttk.LabelFrame(self.settings_slot, text="Opponent (plays O)", padding=8)
        self.opponent = tk.StringVar(value="heuristic")
        choices = agent_choices()
        self.opponent_box = ttk.Combobox(self.play_settings, textvariable=self.opponent, values=choices,
                                         state="readonly", width=36)
        self.opponent_box.pack(anchor="w", fill=tk.X)
        self.opponent_box.bind("<<ComboboxSelected>>", self._on_agent_chosen)
        delay_row = ttk.Frame(self.play_settings)
        delay_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Label(delay_row, text="Move delay").pack(side=tk.LEFT)
        self.agent_delay = tk.IntVar(value=AGENT_DELAY_MS)
        self.agent_delay_label = ttk.Label(delay_row, width=5, anchor="e")
        self.agent_delay_label.pack(side=tk.RIGHT)
        ttk.Scale(delay_row, from_=0, to=MAX_AGENT_DELAY_MS, variable=self.agent_delay,
                  orient=tk.HORIZONTAL, command=lambda _v: self._show_agent_delay()
                  ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        self._show_agent_delay()
        ttk.Label(self.play_settings, text="pause after its roll and each checker it moves",
                  foreground="#777").pack(anchor="w")

        self.watch_settings = ttk.LabelFrame(self.settings_slot, text="Agents", padding=8)
        self.agent_x = tk.StringVar(value="random")
        self.agent_o = tk.StringVar(value="heuristic")
        self.watch_boxes = []
        for label, var in (("X (light):", self.agent_x), ("O (dark):", self.agent_o)):
            row = ttk.Frame(self.watch_settings)
            row.pack(fill=tk.X, pady=1)
            ttk.Label(row, text=label, width=9).pack(side=tk.LEFT)
            box = ttk.Combobox(row, textvariable=var, values=choices, state="readonly", width=28)
            box.pack(side=tk.LEFT, fill=tk.X, expand=True)
            box.bind("<<ComboboxSelected>>", self._on_agent_chosen)
            self.watch_boxes.append(box)

        seed_row = ttk.Frame(panel)
        seed_row.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(seed_row, text="Seed:").pack(side=tk.LEFT)
        self.seed = tk.StringVar(value="")
        ttk.Entry(seed_row, textvariable=self.seed, width=10).pack(side=tk.LEFT, padx=4)
        ttk.Label(seed_row, text="(blank = random)", foreground="#777").pack(side=tk.LEFT)

        ttk.Button(panel, text="New game", command=self.new_game).pack(fill=tk.X, pady=(8, 4))

        self.controls_slot = ttk.Frame(panel)
        self.controls_slot.pack(fill=tk.X)

        self.play_controls = ttk.Frame(self.controls_slot)
        ttk.Button(self.play_controls, text="Undo move", command=self.undo).pack(fill=tk.X)

        self.watch_controls = ttk.Frame(self.controls_slot)
        nav = ttk.Frame(self.watch_controls)
        nav.pack(fill=tk.X)
        for text, cmd in (("|<", lambda: self.goto(-1)), ("< Back", lambda: self.step(-1)),
                          ("Step >", lambda: self.step(1)), (">|", lambda: self.goto(len(self.history) - 1))):
            ttk.Button(nav, text=text, width=6, command=cmd).pack(side=tk.LEFT, expand=True, fill=tk.X)
        self.play_button = ttk.Button(self.watch_controls, text="Play", command=self.toggle_play)
        self.play_button.pack(fill=tk.X, pady=(4, 0))
        speed_row = ttk.Frame(self.watch_controls)
        speed_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(speed_row, text="Delay").pack(side=tk.LEFT)
        self.speed = tk.IntVar(value=600)
        ttk.Scale(speed_row, from_=50, to=2000, variable=self.speed,
                  orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        self.status = ttk.Label(panel, text="", wraplength=int(270 * ui), justify=tk.LEFT,
                                font=("Segoe UI", 10, "bold"))
        self.status.pack(fill=tk.X, pady=(12, 2))
        self.pips = ttk.Label(panel, text="", foreground="#555")
        self.pips.pack(anchor="w")

        ttk.Label(panel, text="Moves (in X's point numbers, * = hit)").pack(anchor="w", pady=(10, 0))
        log_frame = ttk.Frame(panel)
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.log = tk.Listbox(log_frame, font=("Consolas", 9), activestyle="none", width=38)
        scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        root.bind("<Control-z>", lambda _e: self.undo())
        root.bind("<Right>", lambda _e: self.step(1))
        root.bind("<Left>", lambda _e: self.step(-1))
        root.bind("<space>", lambda _e: self.toggle_play())
        root.bind("<F1>", lambda _e: self.open_rulebook())

    def open_rulebook(self) -> None:
        if self.rulebook is not None and self.rulebook.top.winfo_exists():
            self.rulebook.top.deiconify()
            self.rulebook.top.lift()
            return
        self.rulebook = RuleBookWindow(self.root, self.ui)

    def _show_mode_widgets(self) -> None:
        watch = self.mode.get() == "watch"
        for w in (self.play_settings, self.watch_settings, self.play_controls, self.watch_controls):
            w.pack_forget()
        (self.watch_settings if watch else self.play_settings).pack(fill=tk.X)
        (self.watch_controls if watch else self.play_controls).pack(fill=tk.X)

    def _on_agent_chosen(self, _event=None) -> None:
        """Picking an agent in either mode starts a new game with that choice."""
        self.new_game()

    def new_game(self) -> None:
        self._cancel_job()
        self.playing = False
        self.play_button.configure(text="Play")
        self._show_mode_widgets()
        self.selected, self.targets, self.last_points, self.banner = None, {}, set(), None
        self.turn, self.dice_view = None, None
        self.log.delete(0, tk.END)

        text = self.seed.get().strip()
        try:
            seed = int(text) if text else int(np.random.default_rng().integers(1_000_000))
        except ValueError:
            messagebox.showerror("BackgammonRL", "The seed must be a whole number (or blank).")
            return
        if self.mode.get() == "play":
            self._start_play(seed)
        else:
            self._start_watch(seed)
        self.redraw()

    def _cancel_job(self) -> None:
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def _later(self, ms: int, func) -> None:
        # Only one timer runs at a time, so New game can cancel a pending agent move.
        self._cancel_job()
        self.job = self.root.after(ms, func)

    def _log(self, line: str) -> None:
        self.log.insert(tk.END, line)
        self.log.see(tk.END)

    def _set_status(self, text: str) -> None:
        self.status.configure(text=text)

    def _agent_delay_ms(self) -> int:
        return int(self.agent_delay.get())

    def _show_agent_delay(self) -> None:
        self.agent_delay_label.configure(text=f"{self._agent_delay_ms() / 1000:.1f} s")

    def _start_play(self, seed: int) -> None:
        dice_seed, agent_seed = np.random.SeedSequence(seed).spawn(2)
        self.opponent_name = self.opponent.get()
        self.agent = make_agent(self.opponent_name, np.random.default_rng(agent_seed))
        self.rng = np.random.default_rng(dice_seed)
        self.board = initial_board()
        self.game_over = False
        first, dice = opening_roll(self.rng)
        self._log(f"Seed {seed}. Opening roll: you {dice[0]}, {self.opponent_name} {dice[1]}")
        self._log("You move first." if first == 0 else f"{self.opponent_name} moves first.")
        self.player = first
        self._begin_turn(dice)

    def _begin_turn(self, dice: tuple[int, int]) -> None:
        self.dice = dice
        roll = f"{dice[0]}-{dice[1]}"
        if self.player == 0:
            self.turn = TurnBuilder(self.board, dice)
            self._update_dice_view()
            if self.turn.is_pass:
                self._set_status(f"You rolled {roll}: no legal move, your turn passes.")
                self._later(PASS_DELAY_MS, self._finish_human_turn)
            else:
                self._set_status(f"Your roll: {roll}. Click a checker, then where to move it.")
        else:
            self.turn = None
            self.dice_view = (_expand(dice), [False] * len(_expand(dice)), False)
            self._set_status(f"{self.opponent_name} rolled {roll}...")
            self._later(self._agent_delay_ms(), self._agent_move)
        self.redraw()

    def _update_dice_view(self) -> None:
        self.dice_view = (*_dice_state(self.turn.dice, self.turn.remaining), True)

    def on_click(self, event) -> None:
        if (self.mode.get() != "play" or self.game_over or self.player != 0
                or self.turn is None or self.turn.done or self.layout is None):
            return
        target = self.layout.hit_test(event.x, event.y)
        if self.selected is not None and target in self.targets:
            self.turn.play(self.selected, self.targets[target])
            self.selected, self.targets = None, {}
            self._update_dice_view()
            if self.turn.done:
                self._finish_human_turn()
                return
            self._set_status(f"Your roll: {self.dice[0]}-{self.dice[1]}. Keep going.")
        else:
            sources = {s for s, _ in self.turn.legal_moves()}
            if target in sources and target != self.selected:
                self.selected = target
                self.targets = self.turn.destinations(target)
            else:
                if target is not None and target not in sources and self._own_checker_at(target):
                    self._set_status("That checker can't move with the dice you have left.")
                self.selected, self.targets = None, {}
        self.redraw()

    def _own_checker_at(self, loc: int) -> bool:
        if loc == 25:
            return self.turn.board[BAR] > 0
        return 1 <= loc <= 24 and self.turn.board[loc] > 0

    def undo(self) -> None:
        if self.mode.get() == "play" and self.player == 0 and self.turn and self.turn.moves:
            self.turn.undo()
            self.selected, self.targets = None, {}
            self._update_dice_view()
            self.redraw()

    def _finish_human_turn(self) -> None:
        turn = self.turn
        text = format_moves(turn.moves, turn.start) if turn.moves else "no legal move"
        self._log(f"{'You':<9} {turn.dice[0]}-{turn.dice[1]}: {text}")
        self.last_points = {s - d for s, d in turn.moves if s - d >= 1}
        self.board = turn.board.copy()
        self.turn = None
        if self.board[OFF] == 15:
            self._end_game(0, win_points(self.board))
            return
        self.player = 1
        self._begin_turn(roll_dice(self.rng))

    def _agent_move(self) -> None:
        self.job = None
        # self.board is drawn from X's side; the engine wants the agent's own view.
        b = flip(self.board)
        candidates = legal_boards(b, self.dice)
        chosen = candidates[0] if len(candidates) == 1 else self.agent.choose(b, candidates, self.dice)
        moves = find_play(b, chosen, self.dice) or ()
        # mirror=True prints the agent's moves in X's point numbers, like the rest of the log.
        text = format_moves(moves, b, mirror=True) if moves else "no legal move"
        self._log(f"{self.opponent_name[:9]:<9} {self.dice[0]}-{self.dice[1]}: {text}")
        self._set_status(f"{self.opponent_name} rolled {self.dice[0]}-{self.dice[1]}: {text}")
        self.last_points = set()
        self._agent_step(b, moves, 0)

    def _agent_step(self, b: np.ndarray, moves: tuple, done: int) -> None:
        """Show the agent's play one checker at a time, pausing after each."""
        self.job = None
        if done < len(moves):
            src, die = moves[done]
            b = apply_single_move(b, src, die)
            self.board = flip(b)
            played = [d for _, d in moves[: done + 1]]
            remaining = list(_expand(self.dice))
            for d in played:
                remaining.remove(d)
            self.dice_view = (*_dice_state(self.dice, remaining), False)
            # Point p in the agent's numbering is point 25 - p on X's side.
            self.last_points = {25 - (s - d) for s, d in moves[: done + 1] if s - d >= 1}
            self.redraw()
            # Show the next checker after the delay (the slider value is read each time).
            self._later(self._agent_delay_ms(), lambda: self._agent_step(b, moves, done + 1))
            return
        if not moves and done == 0:          # pass: keep the roll on screen for one delay
            self.redraw()
            self._later(self._agent_delay_ms(), lambda: self._agent_step(b, moves, 1))
            return
        if b[OFF] == 15:
            self._end_game(1, win_points(b))
            return
        self.player = 0
        self._begin_turn(roll_dice(self.rng))

    def _end_game(self, winner: int, points: int) -> None:
        self.game_over = True
        self.dice_view = None
        kind = RESULT_NAMES[points]
        who = "You win" if winner == 0 else f"{self.opponent_name} wins"
        self.banner = f"{who} a {kind}! ({_points_word(points)})"
        self._set_status(self.banner + "  Press New game to play again.")
        self._log(self.banner)
        self.redraw()

    def _start_watch(self, seed: int) -> None:
        dice_seed, seed_x, seed_o = np.random.SeedSequence(seed).spawn(3)   # same seeds as watch_game.py
        names = (self.agent_x.get(), self.agent_o.get())
        agents = (make_agent(names[0], np.random.default_rng(seed_x)),
                  make_agent(names[1], np.random.default_rng(seed_o)))
        self.watch_names = names
        self.game_over = True          # disables board clicks
        result = play_game(agents[0], agents[1], np.random.default_rng(dice_seed), record_history=True)
        self.result, self.history = result, result.history
        self.notes = []
        for turn, rec in enumerate(self.history, start=1):
            moves = find_play(rec.board, rec.after, rec.dice) or ()
            mirror = rec.player == 1
            text = format_moves(moves, rec.board, mirror=mirror) if moves else "no legal move"
            dests = {s - d for s, d in moves if s - d >= 1}
            points = {25 - p for p in dests} if mirror else dests
            who = f"{'XO'[rec.player]} ({names[rec.player]})"
            self.notes.append((f"{turn:3d} {'XO'[rec.player]} {rec.dice[0]}-{rec.dice[1]}: {text}",
                               f"{who} rolls {rec.dice[0]}-{rec.dice[1]}: {text}", points))
        self.seed_used = seed
        self.goto(-1)

    def goto(self, index: int) -> None:
        if self.mode.get() != "watch" or not self.history:
            return
        self.index = max(-1, min(index, len(self.history) - 1))
        x_name, o_name = self.watch_names
        self.banner = None
        if self.index == -1:
            self.board = initial_board()
            first = self.result.first_player
            d = self.history[0].dice
            self.dice_view = ([d[0], d[1]], [False, False], first == 0)
            self._set_status(f"Seed {self.seed_used}. Opening roll {d[0]}-{d[1]}: "
                             f"{'X' if first == 0 else 'O'} moves first. Press Step or Play.")
            self.last_points = set()
        else:
            rec = self.history[self.index]
            self.board = rec.after if rec.player == 0 else flip(rec.after)
            values = _expand(rec.dice)
            self.dice_view = (values, [False] * len(values), rec.player == 0)
            _, status, self.last_points = self.notes[self.index]
            self._set_status(f"Turn {self.index + 1} of {len(self.history)}\n{status}")
            if self.index == len(self.history) - 1:
                r = self.result
                winner = f"X ({x_name})" if r.winner == 0 else f"O ({o_name})"
                self.banner = f"{winner} wins a {r.result_type} ({_points_word(r.points)})"
                self.dice_view = None
        self.log.delete(0, tk.END)
        for line, _, _ in self.notes[: self.index + 1]:
            self.log.insert(tk.END, line)
        if self.banner:
            self.log.insert(tk.END, self.banner)
        self.log.see(tk.END)
        self.redraw()

    def step(self, delta: int) -> None:
        if self.mode.get() == "watch":
            self.goto(self.index + delta)

    def toggle_play(self) -> None:
        if self.mode.get() != "watch":
            return
        self.playing = not self.playing
        self.play_button.configure(text="Pause" if self.playing else "Play")
        if self.playing:
            if self.index >= len(self.history) - 1:
                self.goto(-1)
            self._tick()
        else:
            self._cancel_job()

    def _tick(self) -> None:
        self.job = None
        if not self.playing:
            return
        if self.index < len(self.history) - 1:
            self.goto(self.index + 1)
            self._later(int(self.speed.get()), self._tick)
        else:
            self.playing = False
            self.play_button.configure(text="Play")

    def redraw(self) -> None:
        c = self.canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 20 or h < 20:
            return
        L = self.layout = BoardLayout(self.theme.spec, w, h, margin=10)
        self._draw_board(L)
        self._draw_markers(L)
        self._draw_checkers(L)
        self._draw_dice(L)
        self._draw_banner(L)
        ours, theirs = pip_counts(self.board)
        self.pips.configure(text=f"Pip count   X: {ours}    O: {theirs}")

    def _draw_board(self, L: BoardLayout) -> None:
        c, col = self.canvas, self.colors
        if self.theme.has("board"):
            c.create_image(L.ox, L.oy, anchor="nw", image=self.theme.photo("board", L.width, L.height))
        else:
            c.create_rectangle(L.ox, L.oy, L.ox + L.width, L.oy + L.height, fill=col["frame"], outline="")
            for x0, x1 in ((L.x_left, L.x_bar), (L.x_right, L.x_right + 6 * L.pw)):
                c.create_rectangle(x0, L.y_top, x1, L.y_bottom, fill=col["felt"], outline="")
            c.create_rectangle(L.x_bar, L.oy, L.x_right, L.oy + L.height, fill=col["bar"], outline="")
            for is_x in (True, False):
                c.create_rectangle(*L.tray_rect(is_x), fill=col["tray"], outline="")
            for p in range(1, 25):
                x0, x1, yb, yt, xm = L.triangle(p)
                column, top = L.point_column(p)
                fill = col["point_light"] if (column + top) % 2 == 0 else col["point_dark"]
                c.create_polygon(x0, yb, x1, yb, xm, yt, fill=fill, outline="")
        if col.get("point_label", "none") != "none" and L.y_top - L.oy >= 10:
            size = max(7, int(11 * L.scale))
            for p in range(1, 25):
                _, _, _, _, xm = L.triangle(p)
                _, top = L.point_column(p)
                y = (L.oy + L.y_top) / 2 if top else (L.y_bottom + L.oy + L.height) / 2
                c.create_text(xm, y, text=str(p), fill=col["point_label"], font=("Segoe UI", size))

    def _draw_markers(self, L: BoardLayout) -> None:
        c, col = self.canvas, self.colors
        dot = L.radius * 0.28
        for p in self.last_points:
            _, _, _, yt, xm = L.triangle(p)
            c.create_oval(xm - dot, yt - dot, xm + dot, yt + dot, fill=col["last_move"], outline="")
        for dest in self.targets:
            if dest == 0:
                c.create_rectangle(*L.tray_rect(True), outline=col["target"], width=4)
            else:
                x0, x1, yb, yt, xm = L.triangle(dest)
                c.create_polygon(x0, yb, x1, yb, xm, yt, fill="", outline=col["target"], width=4)
                c.create_oval(xm - dot, yt - dot, xm + dot, yt + dot, fill=col["target"], outline="")

    def _draw_checker(self, L: BoardLayout, x: float, y: float, is_x: bool) -> None:
        c, col, r = self.canvas, self.colors, L.radius
        name = "checker_x" if is_x else "checker_o"
        if self.theme.has(name):
            c.create_image(x, y, image=self.theme.photo(name, 2 * r, 2 * r))
            return
        fill, edge = (col["checker_x"], col["checker_x_edge"]) if is_x else (col["checker_o"], col["checker_o_edge"])
        c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=edge, width=max(1, r * 0.08))
        ri = r * 0.68
        c.create_oval(x - ri, y - ri, x + ri, y + ri, outline=edge, width=max(1, r * 0.05))

    def _draw_stack(self, L: BoardLayout, centers, is_x: bool) -> None:
        for x, y in centers:
            self._draw_checker(L, x, y, is_x)
        if len(centers) > 5:
            x, y = centers[-1]
            self.canvas.create_text(x, y, text=str(len(centers)), font=("Segoe UI", max(8, int(L.radius * 0.6)), "bold"),
                                    fill=self.colors["count_x" if is_x else "count_o"])

    def _draw_checkers(self, L: BoardLayout) -> None:
        c, col = self.canvas, self.colors
        b = self.turn.board if self.turn is not None else self.board
        for p in range(1, 25):
            n = int(b[p])
            if n:
                self._draw_stack(L, L.checker_centers(p, abs(n)), n > 0)
        self._draw_stack(L, L.bar_centers(True, int(b[BAR])), True)
        self._draw_stack(L, L.bar_centers(False, int(b[OPP_BAR])), False)
        for is_x, n in ((True, int(b[OFF])), (False, int(b[OPP_OFF]))):
            fill, edge = (col["checker_x"], col["checker_x_edge"]) if is_x else (col["checker_o"], col["checker_o_edge"])
            for rect in L.off_slabs(is_x, n):
                c.create_rectangle(*rect, fill=fill, outline=edge)

        if self.selected is not None:
            if self.selected == 25:
                centers = L.bar_centers(True, int(b[BAR]))
            else:
                centers = L.checker_centers(self.selected, int(b[self.selected]))
            if centers:
                x, y = centers[-1]
                r = L.radius + 3
                c.create_oval(x - r, y - r, x + r, y + r, outline=col["select"], width=4)

    def _draw_dice(self, L: BoardLayout) -> None:
        if not self.dice_view:
            return
        values, used, x_side = self.dice_view
        c, col = self.canvas, self.colors
        centers, size = L.dice_centers(x_side, len(values))
        half, pip_r, step = size / 2, size * 0.09, size * 0.27
        for (x, y), v, is_used in zip(centers, values, used):
            name = f"die_{v}"
            if self.theme.has(name):
                c.create_image(x, y, image=self.theme.photo(name, size, size))
                if is_used:
                    c.create_rectangle(x - half, y - half, x + half, y + half, fill=col["die_used"],
                                       stipple="gray50", outline="")
                continue
            c.create_rectangle(x - half, y - half, x + half, y + half,
                               fill=col["die_used"] if is_used else col["die"], outline=col["pip"], width=2)
            for dx, dy in PIPS[v]:
                px, py = x + dx * step, y + dy * step
                c.create_oval(px - pip_r, py - pip_r, px + pip_r, py + pip_r, fill=col["pip"], outline="")

    def _draw_banner(self, L: BoardLayout) -> None:
        if not self.banner:
            return
        c, col = self.canvas, self.colors
        text = c.create_text(L.ox + L.width / 2, L.y_mid, text=self.banner, fill=col["banner_fg"],
                             font=("Segoe UI", max(11, int(17 * L.scale)), "bold"))
        x0, y0, x1, y1 = c.bbox(text)
        pad = 16 * L.scale
        box = c.create_rectangle(x0 - pad, y0 - pad / 2, x1 + pad, y1 + pad / 2,
                                 fill=col["banner_bg"], outline=col["select"], width=3)
        c.tag_lower(box, text)


def main() -> None:
    try:   # crisp rendering on high-DPI Windows displays
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    BackgammonApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
