"""Where Chess Coach keeps its files."""
import json
import os
import shutil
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


def config():
    try:
        found = json.loads(CONFIG.read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(**values):
    DATA.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps({**config(), **values}, indent=1), encoding="utf-8")
