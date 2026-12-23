"""Downloads Stockfish and the Lichess puzzle file, only when the user asks for them."""
import csv
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

import chess

from . import endgames, library, paths

try:
    from compression import zstd
except ImportError:  # before Python 3.14
    zstd = None

PUZZLE_URL = "https://database.lichess.org/lichess_db_puzzle.csv.zst"
STOCKFISH_API = "https://api.github.com/repos/official-stockfish/Stockfish/releases/latest"
STOCKFISH_FILES = "https://github.com/official-stockfish/Stockfish/releases/download/"


OPENING_NAMES = "https://raw.githubusercontent.com/lichess-org/chess-openings/master/{}.tsv"
GAMES_LIST = "https://database.lichess.org/standard/list.txt"
GAMES_FILE = re.compile(r"https://database\.lichess\.org/standard/lichess_db_standard_rated_(\d{4}-\d{2})\.pgn\.zst")
GAMES_PART = 80_000_000  # bytes from the start of the newest month; the whole file is 30 GB
TABLES = "https://tablebase.lichess.ovh/tables/standard/3-4-5-{}/"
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
        threading.Thread(target=self.work, args=(job, state), daemon=True).start()

    def cancel(self, kind):
        if kind in self.state:
            self.state[kind]["cancel"] = True

    def work(self, job, state):
        try:
            job(state)
        except Cancelled:
            pass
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
            raise OSError("this needs Python 3.14 or newer.")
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
        if not everything and not endgames.ready():
            raise OSError("some tables are missing. Try again.")

    def puzzles(self, state):
        self.fetch(PUZZLE_URL, paths.PUZZLES, state)
        if zstd:
            try:
                sample_puzzles(1)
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


def sample_puzzles(count=12):
    """The first puzzles of the downloaded file, set up for the solver to move."""
    if not zstd:
        raise ValueError("Reading the puzzle file needs Python 3.14 or newer.")
    out = []
    try:
        with zstd.open(paths.PUZZLES, "rb") as raw:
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
