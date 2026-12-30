"""Downloads Stockfish and the Lichess files when the user asks for them, or uses the ones already on the computer."""
import csv
import hashlib
import io
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import threading
import time
import urllib.error
import urllib.request
import zipfile
from http.client import HTTPException
from pathlib import Path

import chess

from . import endgames, engine as eng, library, paths

try:
    from compression import zstd
except ImportError:  # before Python 3.14
    try:
        from backports import zstd
    except ImportError:
        zstd = None

PUZZLE_URL = "https://database.lichess.org/lichess_db_puzzle.csv.zst"
STOCKFISH_API = "https://api.github.com/repos/official-stockfish/Stockfish/releases/latest"
STOCKFISH_FILES = "https://github.com/official-stockfish/Stockfish/releases/download/"


OPENING_NAMES = "https://raw.githubusercontent.com/lichess-org/chess-openings/master/{}.tsv"
GAMES_LIST = "https://database.lichess.org/standard/list.txt"
GAMES_FILE = re.compile(r"https://database\.lichess\.org/standard/lichess_db_standard_rated_(\d{4}-\d{2})\.pgn\.zst")
GAMES_PART = 80_000_000  # bytes from the start of the newest month; the whole file is 30 GB
TABLES = "https://tablebase.lichess.ovh/tables/standard/3-4-5-{}/"
SOURCES = {"engine": "https://stockfishchess.org/download/", "puzzles": "https://database.lichess.org/#puzzles",
           "openings": "https://github.com/lichess-org/chess-openings", "endgames": "https://tablebase.lichess.ovh/tables/standard/"}  # for people to look at
NO_ZSTD = "A Python package is missing. Close Chess Coach, connect to the internet and run start.bat again."
MAGIC = {"w": b"\x71\xe8\x23\x5d", "z": b"\xd7\x66\x0c\xa5"}


class Cancelled(Exception):
    pass


def ask(url, **headers):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "chess-coach"} | headers), timeout=30)


def stockfish_asset(release):
    """The official Windows program for this processor."""
    if os.name != "nt":
        raise ValueError("Automatic download is for Windows. Install Stockfish with your package manager.")
    chip = "arm64" if platform.machine().upper() == "ARM64" else "x86-64"
    for name in (f"stockfish-windows-{chip}-universal.zip", f"stockfish-windows-{chip}-avx2.zip"):
        for asset in release.get("assets", []):
            if asset["name"] == name and asset["browser_download_url"].startswith(STOCKFISH_FILES):
                return asset
    raise ValueError("The Stockfish release has no file for this computer.")


class Downloads:
    """At most one download per kind; progress is read by the settings page."""

    def __init__(self):
        self.state = {}
        self.lock = threading.Lock()

    def start(self, kind):
        job = {"puzzles": self.puzzles, "engine": self.engine, "openings": self.openings,
               "endgames": self.endgames, "endgames_all": lambda state: self.endgames(state, True)}[kind]
        with self.lock:
            if self.state.get(kind, {}).get("running"):
                return
            state = self.state[kind] = {"running": True, "done": 0, "total": 0, "error": "", "cancel": False, "reading": False}
        threading.Thread(target=self.work, args=(kind, job, state), daemon=True).start()

    def cancel(self, kind):
        if kind in self.state:
            self.state[kind]["cancel"] = True

    def work(self, kind, job, state):
        try:
            job(state)
            paths.point("endgames" if kind == "endgames_all" else kind)  # what was just downloaded is used
        except Cancelled:
            pass
        except PermissionError:
            state["error"] = "Download failed: the old file is in use. Wait until the analysis is over and try again."
        except urllib.error.HTTPError as exc:
            state["error"] = f"Download failed: the server answered with an error ({exc.code}). Try again later."
        except (urllib.error.URLError, HTTPException, ConnectionError, TimeoutError):
            state["error"] = "Download failed: the connection was lost. Try again."
        except Exception as exc:  # shown on the settings page
            state["error"] = f"Download failed: {exc}"
        finally:
            state["running"] = False

    def fetch(self, url, target, state, sha256=None, first=None, size=None):
        """`first`: only that many bytes. `size`: this is one file of many, and state["total"] covers them all."""
        """Download to a temporary name; the real file appears only when it is complete."""
        target.parent.mkdir(parents=True, exist_ok=True)
        part, digest = target.with_name(target.name + ".part"), hashlib.sha256()
        try:
            with ask(url, **({"Range": f"bytes=0-{first - 1}"} if first else {})) as res, open(part, "wb") as out:
                before, length = state["done"], int(res.headers.get("Content-Length") or 0)
                if first and length > first:
                    raise OSError("the server did not send a part of the file.")
                if size is None:
                    state["total"] = length
                if shutil.disk_usage(target.parent).free < (size or length) + 50_000_000:
                    raise OSError("there is not enough free disk space.")
                while chunk := res.read(256 * 1024):
                    if state["cancel"]:
                        raise Cancelled
                    out.write(chunk)
                    digest.update(chunk)
                    state["done"] += len(chunk)
            if (size or length) and state["done"] - before != (size or length):
                raise OSError("the connection was lost. Try again.")
            if sha256 and digest.hexdigest() != sha256:
                raise OSError("the file is damaged. Try again.")
            os.replace(part, target)
        finally:
            part.unlink(missing_ok=True)

    def openings(self, state):
        """The list of named openings, and the first games of the newest month to see what people play."""
        if not zstd:
            raise OSError(NO_ZSTD)
        names = []
        for letter in "abcde":
            with ask(OPENING_NAMES.format(letter)) as res:
                names.append(res.read(4_000_000).decode("utf-8"))
        with ask(GAMES_LIST) as res:
            month = GAMES_FILE.search(res.read(1_000_000).decode("utf-8"))
        if not month:
            raise OSError("Lichess has no list of games right now.")
        raw = paths.OPENINGS / "games.pgn.zst"

        def step():
            if state["cancel"]:
                raise Cancelled
        try:
            self.fetch(month[0], raw, state, first=GAMES_PART)
            state["reading"] = True
            library.build("\n".join(names), part_lines(raw), month[1], step)
        finally:
            raw.unlink(missing_ok=True)

    def endgames(self, state, everything=False):
        small, more, results = endgames.needed()
        wanted = []
        for folder, kind in (("wdl", "w"), ("dtz", "z")):
            with ask(TABLES.format(folder)) as res:
                page = res.read(1_000_000).decode("utf-8")
            for name, size in re.findall(r">(K[QRBNP]*vK[QRBNP]*)\.rtb[wz]</a>\s+\S+ \S+\s+(\d+)", page):
                if everything or name in small | more or kind == "w" and name in results:
                    wanted.append((TABLES.format(folder) + f"{name}.rtb{kind}", paths.TABLES / f"{name}.rtb{kind}", int(size), kind))
        if not wanted:
            raise OSError("the list of tables could not be read.")
        state["total"] = sum(size for _, _, size, _ in wanted)
        for url, target, size, kind in wanted:
            if target.is_file() and target.stat().st_size == size:
                state["done"] += size
                continue
            self.fetch(url, target, state, size=size)
            with open(target, "rb") as f:
                good = f.read(4) == MAGIC[kind]
            if not good:
                target.unlink()
                raise OSError("a table is damaged. Try again.")
        if not everything and not endgames.ready(paths.TABLES):
            raise OSError("some tables are missing. Try again.")

    def puzzles(self, state):
        self.fetch(PUZZLE_URL, paths.PUZZLES, state)
        if zstd:
            try:
                sample_puzzles(1, paths.PUZZLES)
            except ValueError:
                paths.PUZZLES.unlink()
                raise OSError("Lichess sent something other than the puzzle file.") from None

    def engine(self, state):
        with ask(STOCKFISH_API) as res:
            asset = stockfish_asset(json.load(res))
        archive = paths.ENGINE / asset["name"]
        kind, _, checksum = (asset.get("digest") or "").partition(":")
        self.fetch(asset["browser_download_url"], archive, state, checksum if kind == "sha256" else None)
        try:
            with zipfile.ZipFile(archive) as z:
                name = next((n for n in z.namelist() if n.lower().endswith(".exe")), None)
                if not name:
                    raise OSError("no program was found in the Stockfish file.")
                target = paths.ENGINE / "stockfish.exe"
                part = target.with_name(target.name + ".part")
                with z.open(name) as src, open(part, "wb") as out:
                    shutil.copyfileobj(src, out)
                os.replace(part, target)
        finally:
            archive.unlink(missing_ok=True)
            (paths.ENGINE / "stockfish.exe.part").unlink(missing_ok=True)


def use(kind, text):
    """Use a file or folder that is already on this computer. It stays where it is; an empty address means the app's own file."""
    text = str(text or "").strip().strip('"').strip()
    if not text:
        return paths.point(kind)
    path = Path(text)
    if not path.is_absolute():
        raise ValueError("Enter the full address, for example D:\\Chess")
    try:
        if not path.exists():
            raise ValueError("There is nothing at that address.")
        found = {"engine": use_engine, "puzzles": use_puzzles, "openings": use_openings, "endgames": use_endgames}[kind](path)
    except OSError as exc:
        raise ValueError("Windows does not let Chess Coach read that address.") from exc
    paths.point(kind, found.resolve())


def use_engine(path):
    if path.is_dir():
        hits = sorted(f for pattern in ("stockfish*", "*/stockfish*") for f in path.glob(pattern)
                      if f.is_file() and (f.suffix.lower() == ".exe" if os.name == "nt" else os.access(f, os.X_OK)))
        if not hits:
            raise ValueError("Stockfish is not in that folder.")
        path = hits[0]
    if os.name == "nt" and path.suffix.lower() != ".exe" or not eng.engine_name(str(path)):
        raise ValueError("That file does not start as a chess engine.")
    return path


def use_puzzles(path):
    from .practice import frames  # practice needs this file too
    if path.is_dir():
        path = next(iter(sorted(path.glob("*puzzle*.csv.zst"))), None)
        if not path:
            raise ValueError("The puzzle file is not in that folder. It is called lichess_db_puzzle.csv.zst")
    with open(path, "rb") as f:
        good = bool(frames(f))
    if not zstd:
        raise ValueError(NO_ZSTD)
    try:
        good = good and bool(sample_puzzles(1, path))
    except ValueError:
        good = False
    if not good:
        raise ValueError("That is not the puzzle file from Lichess. It is called lichess_db_puzzle.csv.zst")
    return path


def use_openings(path):
    if path.is_dir():
        path /= "openings.db"
        if not path.is_file():
            raise ValueError("The file openings.db is not in that folder.")
    try:
        db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        try:
            good = db.execute("SELECT eco, family, name, moves, san, pos, fen, last, plies, games FROM names").fetchone()
            db.execute("SELECT pos, uci, band, white, draw, black FROM moves").fetchone()
            db.execute("SELECT key, value FROM facts").fetchone()
        finally:
            db.close()
    except sqlite3.Error:
        good = None
    if not good:
        raise ValueError("That is not an openings file made by Chess Coach. It is called openings.db")
    return path


def use_endgames(path):
    path = path if path.is_dir() else path.parent
    if lost := endgames.missing(path):
        if not endgames.files(path):
            raise ValueError("There are no endgame tables in that folder. Their names end in .rtbw and .rtbz")
        raise ValueError(f"That folder is not complete: {len(lost)} of the tables for the drills are missing.")
    return path


def part_lines(path):
    """The complete lines in the first part of a compressed file."""
    rest, unpack = b"", zstd.ZstdDecompressor()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            while chunk:
                rest += unpack.decompress(chunk)
                chunk = b""
                if unpack.eof:
                    chunk, unpack = unpack.unused_data, zstd.ZstdDecompressor()
            *lines, rest = rest.split(b"\n")
            for line in lines:
                yield line.decode("utf-8", "replace")


def folder_info(folder, pattern):
    """Like file_info, for a folder with many files."""
    found = [f.stat() for f in folder.glob(pattern)] if folder.is_dir() else []
    return {"path": str(folder), "name": folder.name, "size": sum(s.st_size for s in found), "files": len(found),
            "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(max(s.st_mtime for s in found)))} if found else None


def file_info(path):
    try:
        s = os.stat(path)
        return {"path": str(path), "name": Path(path).name, "size": s.st_size,
                "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(s.st_mtime))}
    except OSError:
        return None


def reveal(path):
    """Show a file in the system's file manager."""
    if os.name == "nt":
        subprocess.Popen(f'explorer /select,"{path}"')
    else:
        subprocess.Popen(["xdg-open", str(Path(path).parent)])


def sample_puzzles(count=12, path=None):
    """The first puzzles of the downloaded file, set up for the solver to move."""
    if not zstd:
        raise ValueError(NO_ZSTD)
    out = []
    try:
        with zstd.open(path or paths.place("puzzles"), "rb") as raw:
            for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", newline="")):
                board = chess.Board(row["FEN"])
                first = row["Moves"].split()[0]
                board.push_uci(first)  # the file starts one move early
                out.append({"id": row["PuzzleId"], "fen": board.fen(), "uci": first, "rating": int(row["Rating"]),
                            "themes": row["Themes"].split()})
                if len(out) == count:
                    break
    except FileNotFoundError:
        raise ValueError("The puzzle file has not been downloaded.") from None
    except (zstd.ZstdError, EOFError, KeyError, IndexError, ValueError) as exc:
        raise ValueError("The puzzle file could not be read. Download it again.") from exc
    return out
