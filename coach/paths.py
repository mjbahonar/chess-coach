"""Where Chess Coach keeps its files."""
import json
import os
import shutil
import threading
from pathlib import Path

HOME = Path(os.environ.get("CHESS_COACH_HOME") or Path(__file__).resolve().parent.parent)
DATA = HOME / "data"
DOWNLOADS = HOME / "downloads"  # everything the app gets from the internet
ENGINE = DOWNLOADS / "stockfish"
PUZZLES = DOWNLOADS / "puzzles" / "lichess_db_puzzle.csv.zst"
OPENINGS = DOWNLOADS / "openings"
TABLES = DOWNLOADS / "endgames"
CONFIG = DATA / "config.json"  # what must be known before a database is open


def tidy():
    """Move files from the folders older versions used, and drop unfinished downloads."""
    old = DATA / "puzzles"
    moves = [(old / PUZZLES.name, PUZZLES)]
    if (HOME / "engine").is_dir():
        moves += [(f, ENGINE / f.name) for f in (HOME / "engine").iterdir()]
    for source, target in moves:
        try:
            if source.exists() and not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(source, target)
        except OSError as exc:  # in use; it stays where it is until the next start
            print(f"Could not move {source}: {exc}")
    for part in [*old.glob("*.part"), *DOWNLOADS.glob("*/*.part")]:
        try:
            part.unlink()
        except OSError:
            pass
    for folder in (old, HOME / "engine"):
        try:
            folder.rmdir()  # only when empty
        except OSError:
            pass


def own(kind):
    """Where the app itself puts a download."""
    return {"engine": ENGINE, "puzzles": PUZZLES, "openings": OPENINGS / "openings.db", "endgames": TABLES}[kind]


def address(kind):
    """The address of a file the user already had, or None."""
    chosen = config().get("files")
    text = chosen.get(kind) if isinstance(chosen, dict) else None
    return Path(text) if isinstance(text, str) and text else None


def place(kind):
    """The file or folder in use: the user's own one while it is there, else the app's."""
    chosen = address(kind)
    return chosen if chosen and chosen.exists() else own(kind)


def point(kind, path=None):
    """Use the file at this address from now on. None: the app's own one."""
    with _lock:
        chosen = config().get("files")
        chosen = {k: v for k, v in chosen.items() if k != kind} if isinstance(chosen, dict) else {}
        save_config(files={**chosen, kind: str(path)} if path else chosen)


_lock = threading.RLock()


def config():
    try:
        found = json.loads(CONFIG.read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(**values):
    with _lock:
        DATA.mkdir(parents=True, exist_ok=True)
        part = CONFIG.with_name(CONFIG.name + ".new")
        part.write_text(json.dumps({**config(), **values}, indent=1), encoding="utf-8")
        try:
            os.replace(part, CONFIG)
        except PermissionError:  # somebody reads it at this moment
            CONFIG.write_text(part.read_text(encoding="utf-8"), encoding="utf-8")
            part.unlink(missing_ok=True)
