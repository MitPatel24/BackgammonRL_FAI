"""Launch the BackgammonRL GUI (double-click this file or run `python play_backgammon.py`).

Opponents are random, heuristic, pubeval, and any saved network named td:<path>.
Choosing an agent in the window starts a new game.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
if sys.platform == "win32":
    VENV_PYTHON = VENV / "Scripts" / "pythonw.exe"     # pythonw = no console window
else:
    VENV_PYTHON = VENV / "bin" / "python"


def running_in_venv() -> bool:
    return VENV.exists() and Path(sys.prefix).resolve() == VENV.resolve()


def show_error(message: str) -> None:
    print(message, file=sys.stderr)
    try:
        import tkinter
        from tkinter import messagebox

        root = tkinter.Tk()
        root.withdraw()
        messagebox.showerror("BackgammonRL", message)
        root.destroy()
    except Exception:
        pass


def main() -> None:
    # Started with the system Python (e.g. by double-clicking)? Restart with the project's
    # .venv Python, which has the packages installed.
    if not running_in_venv() and VENV_PYTHON.exists():
        flags = 0
        if sys.platform == "win32":
            flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        subprocess.Popen([str(VENV_PYTHON), str(Path(__file__).resolve())], cwd=ROOT, creationflags=flags)
        return

    sys.path.insert(0, str(ROOT / "src"))      # works without `pip install -e .`
    try:
        from bgrl.gui.app import main as run_gui
    except ImportError as err:
        show_error(
            f"Could not start BackgammonRL: {err}\n\n"
            "Do the one-time setup from README.md first:\n"
            "  python -m venv .venv\n"
            "  .venv\\Scripts\\activate   (macOS/Linux: source .venv/bin/activate)\n"
            "  pip install -r requirements.txt\n"
            "  pip install -e ."
        )
        sys.exit(1)
    run_gui()


if __name__ == "__main__":
    main()
