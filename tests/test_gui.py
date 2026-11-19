"""Tests for the GUI: layout geometry and click-through games."""

import types

import pytest

from bgrl.board import OFF
from bgrl.gui.layout import BoardLayout, LayoutSpec


@pytest.mark.parametrize("size", [(952, 700), (1600, 900), (700, 900)])
def test_hit_test_round_trip(size):
    L = BoardLayout(LayoutSpec(), *size, margin=10)
    for p in range(1, 25):
        for x, y in L.checker_centers(p, 5):
            assert L.hit_test(x, y) == p
        _, _, _, y_tip, xm = L.triangle(p)
        assert L.hit_test(xm, y_tip) == p
    bx, by = L.bar_centers(True, 1)[0]
    assert L.hit_test(bx, by) == 25
    x0, y0, x1, y1 = L.tray_rect(True)
    assert L.hit_test((x0 + x1) / 2, (y0 + y1) / 2) == 0
    assert L.hit_test(L.ox - 5, L.y_mid) is None


def test_point_layout_matches_ascii_render():
    L = BoardLayout(LayoutSpec(), 952, 700)
    # bottom row runs right to left (1..12), top row left to right (13..24)
    xs = [L.triangle(p)[4] for p in range(1, 13)]
    assert xs == sorted(xs, reverse=True)
    assert L.triangle(6)[4] > L.x_right > L.triangle(7)[4]
    xs = [L.triangle(p)[4] for p in range(13, 25)]
    assert xs == sorted(xs)
    assert L.point_column(24) == (11, True) and L.point_column(1) == (11, False)


def test_tall_stacks_stay_inside_their_point():
    L = BoardLayout(LayoutSpec(), 952, 700)
    centers = L.checker_centers(6, 15)
    assert all(L.y_mid < y < L.y_bottom for _, y in centers)


# end-to-end (needs a display)
@pytest.fixture(scope="module")
def tk_root():
    # shared Tk instance: repeated tk.Tk() calls fail intermittently on Windows
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError as err:
        pytest.skip(f"no display available ({err})")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def app(monkeypatch, tk_root):
    import tkinter as tk

    import bgrl.gui.app as app_module

    monkeypatch.setattr(app_module, "AGENT_DELAY_MS", 1)
    monkeypatch.setattr(app_module, "PASS_DELAY_MS", 1)
    window = tk.Toplevel(tk_root)
    window.withdraw()
    gui = app_module.BackgammonApp(window)
    window.update()
    yield gui, window
    gui._cancel_job()
    window.destroy()


def _pump(root, cond, limit=20000):
    for _ in range(limit):
        if cond():
            return
        root.update()
    raise AssertionError("GUI did not reach the expected state")


def _click_target(L, loc):
    if loc == 0:
        x0, y0, x1, y1 = L.tray_rect(True)
        return (x0 + x1) / 2, (y0 + y1) / 2
    if loc == 25:
        return L.bar_centers(True, 1)[0]
    _, _, y_base, y_tip, xm = L.triangle(loc)
    return xm, (y_base + y_tip) / 2


def test_play_full_games_by_clicking(app):
    gui, root = app
    from bgrl.gui.layout import BoardLayout

    # fixed geometry so the click coordinates stay valid
    gui.redraw = lambda: None
    gui.layout = BoardLayout(gui.theme.spec, 1200, 800, margin=10)
    gui.opponent.set("random")
    for seed in ("11", "12"):
        gui.seed.set(seed)
        gui.new_game()
        while not gui.game_over:
            _pump(root, lambda: gui.game_over or (gui.player == 0 and gui.turn is not None))
            if gui.game_over:
                break
            turn = gui.turn
            if turn.is_pass:
                _pump(root, lambda: gui.turn is not turn or gui.game_over)
                continue
            src, die = turn.legal_moves()[0]
            dest = max(src - die, 0)
            for loc in (src, dest):
                x, y = _click_target(gui.layout, loc)
                gui.on_click(types.SimpleNamespace(x=x, y=y))
            assert turn.moves and turn.moves[-1][0] == src
        assert gui.banner and ("You win" in gui.banner or "random wins" in gui.banner)
        assert gui.board[OFF] == 15 or gui.board[27] == 15


def test_agent_move_is_shown_one_checker_at_a_time(app):
    gui, root = app
    import numpy as np

    from bgrl.agents import HeuristicAgent
    from bgrl.board import flip, initial_board
    from bgrl.moves import legal_boards

    gui.seed.set("3")
    gui.new_game()
    gui._cancel_job()
    shown = []
    gui.redraw = lambda: shown.append((gui.player, gui.board.copy(), list(gui.dice_view[1])))
    gui.agent, gui.opponent_name = HeuristicAgent(), "heuristic"
    gui.board, gui.player, gui.dice, gui.game_over = initial_board(), 1, (3, 1), False
    gui.agent_delay.set(1)
    gui._agent_move()
    _pump(root, lambda: gui.player == 0)

    agent_frames = [(board, used) for player, board, used in shown if player == 1]
    assert [sum(used) for _, used in agent_frames] == [1, 2]
    first, last = agent_frames[0][0], agent_frames[1][0]
    assert np.abs(first - initial_board()).sum() == 2             # one checker moved
    start = flip(initial_board())
    expected = HeuristicAgent().choose(start, legal_boards(start, (3, 1)), (3, 1))
    assert np.array_equal(last, flip(expected))


def test_rulebook_window_runs_the_checklist(app):
    gui, root = app
    gui.open_rulebook()
    window = gui.rulebook
    window.run()
    statuses = [window.tree.item(iid, "values")[0] for iid in window.tree.get_children()]
    assert statuses and all(s.endswith(("Pass", "Not used")) for s in statuses)
    assert "rules verified" in window.summary.cget("text")
    gui.open_rulebook()                           # reuses the open window
    assert gui.rulebook is window
    window.top.destroy()


def test_menus_list_pubeval_and_four_networks(monkeypatch, tk_root):
    import tkinter as tk

    import bgrl.gui.app as app_module

    four = (
        "td:runs/h40_lam0.7_a0.1_s42/games_030000.pt",
        "td:runs/h80_lam0.7_a0.1_s42/games_030000.pt",
        "td:runs/h40_lam0_a0.1_s42/games_030000.pt",
        "td:runs/h80_lam0_a0.1_s42/games_030000.pt",
    )
    monkeypatch.setattr(
        app_module, "agent_choices", lambda: ("random", "heuristic", "pubeval", *four)
    )
    window = tk.Toplevel(tk_root)
    window.withdraw()
    gui = app_module.BackgammonApp(window)
    window.update()
    try:
        values = tuple(gui.opponent_box["values"])
        assert values[:3] == ("random", "heuristic", "pubeval")
        assert values[3:] == four
        assert len(four) == 4
        for box in gui.watch_boxes:
            assert tuple(box["values"]) == values
    finally:
        gui._cancel_job()
        window.destroy()


def test_choosing_an_opponent_starts_a_new_game(app):
    gui, root = app
    gui.seed.set("7")
    gui.opponent.set("heuristic")
    gui.new_game()
    gui.log.insert("end", "sentinel")
    gui.opponent.set("pubeval")
    gui.opponent_box.event_generate("<<ComboboxSelected>>")
    root.update()
    lines = [gui.log.get(i) for i in range(gui.log.size())]
    assert "sentinel" not in lines
    assert lines and lines[0].startswith("Seed 7.")
    assert "pubeval" in lines[0]


def test_launcher_starts_the_gui(monkeypatch):
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    import play_backgammon

    monkeypatch.setattr(play_backgammon, "running_in_venv", lambda: True)
    started = []
    import bgrl.gui.app as app_module
    monkeypatch.setattr(app_module, "main", lambda: started.append(True))
    play_backgammon.main()
    assert started == [True]
    assert str((root / "src").resolve()) in [str(Path(p).resolve()) for p in sys.path if p]


def test_watch_mode_steps_through_game(app):
    gui, root = app
    gui.mode.set("watch")
    gui.seed.set("1")
    gui.new_game()
    assert gui.index == -1 and gui.history
    gui.step(1)
    assert gui.index == 0 and gui.log.size() == 1
    root.update()
    gui.redraw()
    if gui.canvas.winfo_width() >= 20:            # not mapped while withdrawn
        assert len(gui.canvas.find_all()) > 50
    gui.goto(len(gui.history) - 1)
    assert "wins" in gui.banner
    gui.step(1)
    assert gui.index == len(gui.history) - 1
