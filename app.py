"""Chess Coach: offline game review in the browser. Run: python app.py"""
import argparse
import hashlib
import io
import json
import platform
import re
import socket
import sqlite3
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import metadata
from pathlib import Path

import chess
import chess.pgn

from coach import downloads as dl
from coach import engine as eng
from coach import chesscom, endgames, found as own_games, history, ideas, learned, library, lichess, online, openings, paths, play, ranks, report, shortcuts, spot, today, traps
from coach.explain import VERSION
from coach.motifs import enrich, story
from coach.practice import BROWSE, Practice
from coach.store import Store, check

ROOT = Path(__file__).resolve().parent
STATIC = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/fa.js": ("fa.js", "text/javascript"), "/easy.js": ("easy.js", "text/javascript"),
          "/teen.js": ("teen.js", "text/javascript"), "/teacher.js": ("teacher.js", "text/javascript"), "/coaches.js": ("coaches.js", "text/javascript"),
          "/style.css": ("style.css", "text/css"), "/logo.svg": ("logo.svg", "image/svg+xml")}
# Read once at start, so page and server always belong to the same version.
PAGES = {url: (ROOT / "static" / file).read_bytes() for url, (file, _) in STATIC.items()}
BUILD = hashlib.sha256(b"".join(PAGES.values()) + b"".join(
    p.read_bytes() for p in [ROOT / "app.py", *sorted((ROOT / "coach").glob("*.py"))])).hexdigest()[:12]
PACKAGES = {d.metadata["Name"]: d.version for d in metadata.distributions() if d.metadata["Name"] in ("chess", "backports.zstd")}
MAX_BODY = 10 * 1024 * 1024
MAX_GAMES = 200
LOOKS = {"mode": ("system", "light", "dark"), "colour": ("sage", "blue", "sand", "mac"), "board": ("theme", "sage", "blue", "wood", "grey"),
         "pieces": ("staunty", "classic", "modern")}  # the first of each is the usual one
SETTINGS = {*LOOKS, "theme", "hints", "lichess", "chesscom", "level", "count", "lang", "glide", "sound", "g_warn", "g_ahead", "g_clock", "g_talk", "g_turn", "g_who", "g_white", "g_black", "tone", "band", "later"}


def looks(saved):
    """How the page should look, for the attributes of <html>. A dark mode chosen before "System" existed is kept."""
    saved = {**saved, "mode": saved.get("mode") or ("dark" if saved.get("theme") == "dark" else "")}
    out = {name: saved[name] if saved.get(name) in known else known[0] for name, known in LOOKS.items()}
    if out["mode"] != "system":
        out["theme"] = out["mode"]
    return out


class Stopped(Exception):
    pass


class Worker(threading.Thread):
    """Analyses waiting games one at a time."""

    def __init__(self, store, after=None):
        """`after`: a worker of the same database that is about to end; this one waits for it."""
        super().__init__(daemon=True)
        self.after = after
        self.store, self.wake, self.progress = store, threading.Event(), {}
        self.stopping, self.unprobed = set(), set()
        self.closing = False

    def stop(self, game_id=None):
        """Stop one game, or everything. Finished games keep their analysis."""
        where, args = ("AND id=?", (game_id,)) if game_id else ("", ())
        self.stopping |= {r["id"] for r in self.store.all(f"SELECT id FROM games WHERE status='running' {where}", args)}
        self.store.run(f"UPDATE games SET status={self.AFTER_STOP} WHERE status='waiting' {where}", args)

    def close(self):
        """End this worker. A half-analysed game goes back to waiting."""
        self.closing = True
        self.wake.set()
        self.join(60)
        return not self.is_alive()

    AFTER_STOP = "CASE WHEN analysis IS NULL THEN 'stopped' ELSE 'done' END"

    def refresh_texts(self):
        """Give games analysed by an earlier version today's explanations."""
        if self.store.settings().get("explain_version") == VERSION:
            return
        for row in self.store.all("SELECT id FROM games WHERE status='done'"):
            game = self.store.game(row["id"])
            if game and game["analysis"]:
                self.store.save_analysis(row["id"], eng.refresh(game["pgn"], game["analysis"]))
        self.store.set_setting("explain_version", VERSION)

    def run(self):
        if self.after:
            self.after.join()
        try:
            self.refresh_texts()
        except Exception as exc:  # old texts stay usable
            print("Could not update old explanations:", exc)
        while not self.closing:
            try:
                rows = self.store.all("SELECT id FROM games WHERE status='waiting' ORDER BY id LIMIT 1")
                if rows:
                    self.analyse(rows[0]["id"])
                elif not self.probe_old():
                    self.wake.wait()
                    self.wake.clear()
            except sqlite3.Error as exc:  # another program holds the file: the queue must go on afterwards
                if self.closing:
                    break
                print("The database could not be used, trying again:", exc)
                time.sleep(1)
                try:  # a game whose result could not be saved is analysed again
                    self.store.run("UPDATE games SET status='waiting' WHERE status='running'")
                except sqlite3.Error:
                    pass

    def probe_old(self):
        """Look for great and brilliant moves in one game analysed before the app knew them. False when none is left."""
        rows = [r for r in self.store.all("SELECT id FROM games WHERE status='done' AND analysis IS NOT NULL AND json_extract(analysis,'$.probed') IS NULL ORDER BY id DESC")
                if r["id"] not in self.unprobed]
        if not rows:
            return False
        game_id = rows[0]["id"]

        def step():
            if self.closing or self.wake.is_set():  # something more important came in
                raise Stopped
        try:
            old = self.store.all("SELECT analysis FROM games WHERE id=?", (game_id,))[0]["analysis"]
            analysis = json.loads(old)
            with eng.open_engine() as engine:
                ranks.probe(engine, analysis, eng.without, step)
            self.store.run("UPDATE games SET analysis=? WHERE id=? AND analysis=?", (json.dumps(analysis), game_id, old))
        except Stopped:
            self.wake.clear()
        except Exception as exc:  # the game stays as it was; tried again at the next start
            print("Could not look for great moves:", exc)
            self.unprobed.add(game_id)
        return True

    def analyse(self, game_id):
        row = self.store.game(game_id)
        if not row:
            return
        self.stopping.discard(game_id)  # left over when it was stopped just as it finished
        if not self.store.run("UPDATE games SET status='running' WHERE id=? AND status='waiting'", (game_id,)).rowcount:
            return  # stopped just now

        def step(done, total):
            if self.closing or game_id in self.stopping:
                raise Stopped
            self.progress[game_id] = round(100 * done / total)
        began = time.time()
        try:
            with eng.open_engine() as engine:
                result = eng.analyse_game(
                    engine, eng.read_games(row["pgn"])[0], row["level"], step)
            self.store.save_analysis(game_id, result)
            took, usual = time.time() - began, self.store.settings().get("pace")
            self.store.set_setting("pace", str(round(took if not usual else 0.7 * float(usual) + 0.3 * took, 1)))  # seconds per game
        except Stopped:
            after = self.AFTER_STOP if game_id in self.stopping else "'waiting'"
            self.store.run(f"UPDATE games SET status={after} WHERE id=?", (game_id,))
        except Exception as exc:  # shown to the user next to the game
            self.store.run("UPDATE games SET status='error', error=? WHERE id=?",
                           (str(exc) or type(exc).__name__, game_id))
        finally:
            self.progress.pop(game_id, None)
            self.stopping.discard(game_id)


class Handler(BaseHTTPRequestHandler):
    store = worker = None
    downloads = dl.Downloads()
    remember = True  # keep the chosen database for the next start
    switching = threading.Lock()

    @classmethod
    def open_database(cls, path):
        """Use this database from now on."""
        with cls.switching:
            old, worker = cls.store, cls.worker
            if old and old.path == Path(path).resolve():
                return
            new = Store(path)
            if old:
                try:
                    have = new.settings()
                    for key, value in old.settings().items():  # same look and preferences in every database
                        if key in SETTINGS and key not in have:
                            new.set_setting(key, value)
                except sqlite3.Error:  # nothing has changed yet: the open database stays in use
                    new.close()
                    raise
                if not worker.close():
                    new.close()
                    cls.worker = Worker(old, after=worker)  # the queue goes on when that game has ended
                    cls.worker.start()
                    raise ValueError("The current analysis is still finishing. Try again in a moment.")
            cls.store, cls.worker = new, Worker(new)
            cls.worker.start()
            if old:
                old.close()

    def system(self):
        engine = eng.find_engine()
        return {
            "database": {**(dl.file_info(self.store.path) or {}), **self.store.counts(),
                         "folder": str(paths.DATA), "others": [
                             dl.file_info(p) for p in sorted(paths.DATA.glob("*.db")) if p.resolve() != self.store.path]},
            "engine": {**dl.file_info(engine), "version": eng.engine_name(engine)} if engine else None,
            "puzzles": dl.file_info(paths.place("puzzles")),
            "openings": dl.file_info(library.path()), "explorer": library.about(),
            "endgames": dl.folder_info(paths.place("endgames"), "*.rtb?"), "tables_ready": endgames.ready(),
            "downloads": self.downloads.state, "sources": dl.SOURCES,
            "chosen": {k: {"path": str(p), "there": p.exists()} for k in dl.SOURCES if (p := paths.address(k))},
            "program": {"folder": str(ROOT), "downloads": str(paths.DOWNLOADS), "data": str(paths.DATA),
                        "python": platform.python_version(), "python_path": sys.executable, "packages": PACKAGES, "zstd": bool(dl.zstd)},
        }

    @staticmethod
    def first_start():
        """Show the set-up window? Once, and only when something can still be downloaded."""
        return not paths.config().get("setup") and not (
            eng.find_engine() and paths.place("puzzles").exists() and library.path().exists() and endgames.ready())

    def log_message(self, *args):
        pass

    def send(self, body, ctype="application/json", status=200, extra=()):
        if ctype == "application/json":
            body = json.dumps(body)
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if not any(k == "Cache-Control" for k, _ in extra):
            self.send_header("Cache-Control", "no-store")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def fail(self, message, status=400):
        self.send({"error": message}, status=status)

    def local(self):
        """Only this computer's own page may talk to the server."""
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (
            origin is None or origin in {f"http://{h}" for h in hosts})

    def handle_request(self, method):
        if not self.local():
            return self.fail("Forbidden", 403)
        try:
            body = {}
            if method == "POST":
                size = int(self.headers.get("Content-Length") or 0)
                if size > MAX_BODY:
                    while size > 0 and (chunk := self.rfile.read(min(size, 1 << 20))):
                        size -= len(chunk)  # take it all in, or the browser never sees the answer
                    return self.fail("That file is too large (10 MB at most).", 413)
                body = json.loads(self.rfile.read(size) or b"{}")
                if not isinstance(body, dict):
                    return self.fail("Expected a JSON object.")
            self.route(method, self.path.split("?")[0], body)
        except ValueError as exc:
            self.fail(str(exc))
        except sqlite3.Error as exc:
            self.fail(f"The database could not be used: {exc}", 500)
        except ConnectionError:
            pass  # the page was closed meanwhile
        except Exception as exc:  # a clear message beats a dropped connection
            traceback.print_exc()
            self.fail(f"Something went wrong: {exc}", 500)

    def do_GET(self):
        self.handle_request("GET")

    def do_POST(self):
        self.handle_request("POST")

    def do_DELETE(self):
        self.handle_request("DELETE")

    def add(self, games, side_of, body):
        level = str(body.get("level"))
        level = level if level in eng.LEVELS else "normal"
        # Newest first in Lichess files; add in reverse so the list shows them in order.
        guest = True if body.get("guest") or body.get("side") == "both" else None
        added = [self.store.add_game(g, side_of(g), level, guest) for g in reversed(games)]
        if body.get("later"):  # only keep them; they can be analysed another time
            for game_id, new in added:
                if new:
                    self.store.run("UPDATE games SET status='stopped' WHERE id=? AND status='waiting'", (game_id,))
        self.worker.wake.set()
        self.send({"ids": [a[0] for a in added], "new": sum(a[1] for a in added)})

    def play(self, body):
        """Continue the game against Stockfish: check the moves, let it answer, or file the finished game."""
        color, level = body.get("color"), str(body.get("level"))
        if color not in ("white", "black") or level not in (*play.LEVELS, play.PAIR):
            raise ValueError("Choose a side and a level.")
        pair = level == play.PAIR
        names = play.read_names(body.get("names")) if pair else None
        start = str(body.get("start") or "")
        board = play.setup(start, body.get("moves"))
        times = play.read_times(body.get("times"), len(board.move_stack))
        clock, base = play.read_clock(body.get("clock")), body.get("base")
        state = play.state(board)
        flag = body.get("flag") if body.get("flag") in ("white", "black") and not state["over"] else None
        if flag:
            state |= {"over": play.out_of_time(board, flag), "legal": []}
        resigned = 0 if state["over"] else 2 if body.get("resigned") == 2 and pair else int(bool(body.get("resigned")))
        if pair and resigned:
            state |= {"over": play.ended_by_players(board, resigned), "legal": []}
        body |= {"color": color, "level": level, "resigned": resigned, "names": names}
        if body.get("save"):
            if not board.move_stack:
                raise ValueError("Play a move first.")
            result = state["over"]["result"] if state["over"] else ("0-1" if color == "white" else "1-0") if resigned else "*"
            player = self.store.settings().get("lichess") or self.store.settings().get("chesscom") or "You"
            game_id, _ = self.store.add_game(play.pgn(board, color, level, player, result, times, names), "both" if pair else color, "normal")
            history.keep_game(self.store, body.get("key"), board, start, state, body, base)
            self.store.run("UPDATE matches SET game_id=? WHERE key=?", (game_id, str(body.get("key"))))
            self.worker.wake.set()
            return self.send({"id": game_id})
        if body.get("think") and not pair and not state["over"] and state["turn"] != color:
            try:
                board.push(play.reply(board, level))
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
            state = play.state(board)
        history.keep_game(self.store, body.get("key"), board, start, state, body, base)
        self.store.set_setting("play", json.dumps({"key": str(body.get("key") or "")[:40], "start": start, "moves": state["moves"], "level": level, "color": color,
                                                   "clock": clock, "flag": flag, "times": times or [], "base": base if isinstance(base, int) else 0,
                                                   "resigned": resigned, "names": names}))
        return self.send(state)

    def route(self, method, path, body):
        store = self.store
        if method == "GET":
            if path in STATIC:
                data, ctype = PAGES[path], STATIC[path][1]
                if path == "/":
                    saved = store.settings()
                    html = '<html lang="fa" dir="rtl"' if saved.get("lang") == "fa" else '<html lang="en"'
                    for name, value in looks(saved).items():
                        html += f' data-{name}="{value}"'
                    html += f' data-tone="{saved["tone"] if saved.get("tone") in ("exact", "teen") else "easy"}"'
                    data = data.replace(b'<html lang="en">', f"{html}>".encode())
                return self.send(data, ctype)
            if m := re.fullmatch(r"/pieces/(staunty|classic|modern)/([wb][PNBRQK]\.svg)", path):
                return self.send((ROOT / "static" / "pieces" / m[1] / m[2]).read_bytes(), "image/svg+xml",
                                 extra=[("Cache-Control", "max-age=604800")])
            if m := re.fullmatch(r"/(fonts/Vazirmatn-(?:Regular|Medium|SemiBold)\.ttf|flags/(?:fa|en)\.svg|coaches/(?:exact|easy|teen|teacher(?:-(?:happy|proud|think|oops|sly))?)\.svg)", path):
                return self.send((ROOT / "static" / m[1]).read_bytes(), "font/ttf" if path.endswith("ttf") else "image/svg+xml",
                                 extra=[("Cache-Control", "max-age=604800")])
            if path == "/api/status":
                return self.send({"app": "chess-coach", "build": BUILD, "engine": bool(eng.find_engine()), "setup": self.first_start()})
            if path == "/api/settings":
                saved = store.settings()
                return self.send({**saved, "looks": looks(saved)})
            if path == "/api/system":
                return self.send(self.system())
            if path == "/api/play":
                saved = json.loads(store.settings().get("play") or "null")
                if saved and (kept := store.all("SELECT game_id FROM matches WHERE key=?", (str(saved.get("key")),))):
                    saved["id"] = kept[0]["game_id"]
                return self.send({"levels": list(play.LEVELS), "starts": play.starts(), "game": saved})
            if path == "/api/openings":
                return self.send(openings.overview(store))
            if path == "/api/endgames":
                return self.send(endgames.overview(store))
            if m := re.fullmatch(r"/api/ideas/(opening|middle|ending)", path):
                return self.send({"lessons": ideas.overview(store, m[1]), "own": len(Practice(store).own_part(ideas.PARTS[m[1]]))})
            if path == "/api/ideas":
                return self.send(ideas.names(store))
            if path == "/api/shortcuts":
                return self.send(shortcuts.found())
            if path == "/api/learn":
                return self.send(learned.overview(store))
            if path == "/api/learned":
                return self.send({"items": learned.items(store)})
            if path == "/api/traps":
                return self.send({"traps": traps.overview(store, ideas.words(store))})
            if path == "/api/today":
                return self.send(today.overview(store))
            if path == "/api/history/games":
                return self.send(history.games(store))
            if path == "/api/puzzles":
                return self.send({"themes": BROWSE})
            if path == "/api/practice/progress":
                return self.send(Practice(store).progress())
            if path == "/api/practice":
                return self.send(Practice(store).overview() | {"today": today.left(store)})
            if path == "/api/games":
                games = store.games()
                for g in games:
                    g["progress"] = self.worker.progress.get(g["id"], 0)
                return self.send(games)
            if path == "/api/mistakes":
                return self.send(store.mistakes())
        if m := re.fullmatch(r"/api/games/(\d{1,15})(/pgn)?", path):
            game = store.game(int(m[1]))
            if not game:
                return self.fail("That game no longer exists.", 404)
            if method == "GET" and m[2]:
                notes = eng.annotated_pgn(game["pgn"], game["analysis"]) if game["analysis"] else game["pgn"]
                return self.send(notes, "application/x-chess-pgn",
                                 extra=[("Content-Disposition", f'attachment; filename="game-{game["id"]}.pgn"')])
            if method == "GET":
                return self.send(enrich(game))
            if method == "DELETE" and not m[2]:
                self.worker.stop(game["id"])
                store.run("DELETE FROM games WHERE id=?", (game["id"],))
                return self.send({"ok": True})
            if method == "POST" and not m[2]:
                if body.get("stop"):
                    self.worker.stop(game["id"])
                if "star" in body:
                    store.run("UPDATE games SET star=? WHERE id=?", (int(bool(body["star"])), game["id"]))
                if body.get("side") in ("white", "black", "both"):
                    store.run("UPDATE games SET side=? WHERE id=?", (body["side"], game["id"]))
                if str(body.get("level")) in eng.LEVELS and game["status"] in ("done", "error", "stopped"):
                    store.run("UPDATE games SET level=?, status='waiting' WHERE id=?", (body["level"], game["id"]))
                    self.worker.wake.set()
                return self.send({"ok": True})
        if method == "POST" and path == "/api/history/puzzles":
            return self.send(history.puzzles(store, str(body.get("show") or ""), body.get("before")))
        if method == "DELETE" and (m := re.fullmatch(r"/api/history/games/(\d{1,15})", path)):
            store.run("DELETE FROM matches WHERE id=?", (int(m[1]),))
            return self.send({"ok": True})
        if method == "POST" and path == "/api/times":
            return self.send({"updated": store.add_times(lichess.with_clocks)})
        if method == "POST" and path == "/api/import":
            text = str(body.get("pgn") or "")
            games = eng.read_games(online.by_link(text) or text)
            if len(games) > MAX_GAMES:
                raise ValueError(f"That file has {len(games)} games; import at most {MAX_GAMES} at a time.")
            return self.add(games, lambda g: body.get("side"), body)
        if method == "POST" and (m := re.fullmatch(r"/api/(lichess|chesscom)", path)):
            try:
                count = int(body.get("count", 10))
            except (TypeError, ValueError):
                count = 10
            text, user = {"lichess": lichess, "chesscom": chesscom}[m[1]].fetch(str(body.get("source") or ""), count)
            games = eng.read_games(text, skip_bad=True)[:max(1, count)]  # Lichess may send a few more than asked
            if user:
                store.set_setting(m[1], user)

            def played(g):
                for color in ("White", "Black"):
                    if user and g.headers.get(color, "").lower() == user.lower():
                        return color.lower()
                return "auto"
            return self.add(games, played, body)
        if method == "POST" and path == "/api/database":
            if "create" in body:
                name = str(body["create"]).strip().removesuffix(".db").strip()
                if not re.fullmatch(r"[\w][\w \-]{0,60}", name):
                    raise ValueError("Use only letters, numbers, spaces and dashes in the name.")
                if re.fullmatch(r"(?i)con|prn|aux|nul|(com|lpt)\d", name):
                    raise ValueError("Windows does not allow that name.")
                target = paths.DATA / f"{name}.db"
                if target.exists():
                    raise ValueError("A database with that name already exists.")
            else:
                target = Path(str(body.get("path", "")).strip().strip('"'))
                if not target.is_absolute():
                    raise ValueError("Enter the full address of the file, for example D:\\Chess\\my-games.db")
                check(target)
            try:
                self.open_database(target)
            except OSError as exc:
                raise ValueError(f"That database could not be opened: {exc}") from None
            if self.remember:
                paths.save_config(database=str(target))
            return self.send({"ok": True})
        if method == "POST" and (m := re.fullmatch(r"/api/downloads/(engine|puzzles|openings|endgames|endgames_all)", path)):
            if body.get("cancel"):
                self.downloads.cancel(m[1])
            else:
                self.downloads.start(m[1])
            return self.send({"ok": True})
        if method == "POST" and (m := re.fullmatch(r"/api/files/(engine|puzzles|openings|endgames)", path)):
            dl.use(m[1], body.get("path"))
            return self.send({"ok": True})
        if method == "POST" and path == "/api/setup":  # the set-up window was closed
            paths.save_config(setup=True)
            return self.send({"ok": True})
        if method == "POST" and path in ("/api/play/hint", "/api/play/check"):
            board = play.setup(str(body.get("start") or ""), body.get("moves"))
            try:
                if path.endswith("hint"):
                    return self.send(play.hint(board))
                found = eng.judge(board.fen(), str(body.get("move")))
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
            if "why" in found:
                story(chess.Board(found["fen"]), found["why"]["line"])
            return self.send({"warn": found["why"] if "why" in found and found["why"]["cls"] in ("mistake", "blunder") else None})
        if method == "POST" and path == "/api/play/evals":
            try:
                return self.send(play.evals(str(body.get("start") or ""), body.get("moves"), body.get("from"), body.get("before")))
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
        if method == "POST" and path == "/api/play/comment":
            try:
                return self.send(play.comment(str(body.get("start") or ""), body.get("moves"), body.get("number")))
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
        if method == "POST" and path == "/api/practice/rush":
            return self.send(Practice(store).rush(str(body.get("mode"))))
        if method == "POST" and path == "/api/practice/rush/done":
            return self.send(Practice(store).rush_done(body.get("mode"), body.get("solved"), body.get("missed"), body.get("points")))
        if method == "POST" and path == "/api/practice/start":
            if body.get("kind") == "puzzle":
                return self.send(Practice(store).open_shown(str(body.get("id")), str(body.get("theme"))))
            if body.get("kind") == "today":
                return self.send(today.session(store, str(body.get("theme"))))
            return self.send(Practice(store).session(body.get("kind"), str(body.get("theme", "")), body.get("mistake")))
        if method == "POST" and path == "/api/practice/check":
            try:
                found = eng.judge(str(body.get("fen")), str(body.get("move")), str(body.get("best")))
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
            if "why" in found:
                story(chess.Board(found["fen"]), found["why"]["line"])
            return self.send(found)
        if method == "POST" and path == "/api/puzzles":
            return self.send(Practice(store).browse(str(body.get("theme")), body.get("level")))
        if method == "POST" and path == "/api/report":
            pick = {k: str(body.get(k) or "") for k in ("speed", "color", "against")}
            return self.send(report.report(store, body.get("last"), days=body.get("days"), **pick))
        if method == "POST" and path == "/api/analyse":  # games that were kept without analysis
            for game_id in body.get("ids") if isinstance(body.get("ids"), list) else []:
                if type(game_id) is int:
                    store.run("UPDATE games SET status='waiting' WHERE id=? AND analysis IS NULL AND status IN ('stopped','error')", (game_id,))
            self.worker.wake.set()
            return self.send({"ok": True})
        if method == "POST" and path == "/api/available":
            site = {"lichess": lichess, "chesscom": chesscom}.get(str(body.get("site")))
            if not site:
                raise ValueError("Enter your username on Lichess or chess.com first.")
            total, user = site.total(str(body.get("source") or ""))
            mark = "%lichess.org%" if site is lichess else "%chess.com%"
            have = store.all("SELECT COUNT(*) n FROM games WHERE (lower(white)=? OR lower(black)=?) AND pgn LIKE ?", (user.lower(), user.lower(), mark))[0]["n"]
            return self.send({"total": total, "have": have})
        if method == "POST" and path == "/api/explorer":
            board = play.setup(str(body.get("start") or ""), body.get("moves"))
            return self.send({"bands": library.BANDS, "found": library.explore(board, body.get("band"))})
        if method == "POST" and path == "/api/library":
            drills = {r["key"]: r for r in store.all("SELECT * FROM drills WHERE key LIKE 'all/%'")}
            return self.send(library.family(str(body["name"]), drills) if body.get("name") else {"about": library.about(), "families": library.families(drills)})
        if method == "POST" and (m := re.fullmatch(r"/api/endgames/(start|step|hint|show|result)", path)):
            if m[1] == "start":
                return self.send(endgames.start(str(body.get("topic"))))
            if m[1] == "result":
                return self.send(endgames.result(store, str(body.get("topic")), bool(body.get("right"))))
            return self.send({"step": endgames.step, "hint": endgames.hint, "show": endgames.show}[m[1]](body))
        if method == "POST" and path == "/api/found/game":
            number = body.get("id")
            rows = store.all("SELECT * FROM games WHERE id=? AND analysis IS NOT NULL", (number,)) if type(number) is int and 0 < number < 1 << 60 else []
            if not rows:
                return self.fail("That game no longer exists.", 404)
            header = chess.pgn.read_headers(io.StringIO(rows[0]["pgn"]))
            return self.send(spot.identify(rows[0] | {"opening": header.get("Opening", "")}, ideas.words(store)))
        if method == "POST" and path == "/api/found":
            return self.send(own_games.look(store, str(body.get("kind")), str(body.get("name"))))
        if method == "POST" and path == "/api/ideas/lesson":
            return self.send(ideas.lesson(store, str(body.get("part")), str(body.get("id"))))
        if method == "POST" and path == "/api/ideas/result":
            answer = ideas.result(store, str(body.get("part")), str(body.get("id")), bool(body.get("right")))
            today.lesson_done(store, str(body.get("part")), str(body.get("id")))
            return self.send(answer)
        if method == "POST" and path == "/api/shortcuts":
            shortcuts.switch(str(body.get("where")), bool(body.get("on")))
            return self.send(shortcuts.found())
        if method == "POST" and path == "/api/today/done":
            today.done(store, str(body.get("step")))
            return self.send(today.overview(store))
        if method == "POST" and path == "/api/traps/guard":
            t, say = traps.find(str(body.get("id"))), ideas.words(store)
            return self.send({"id": t["id"], "name": say(t["name"]), "how": say(t["how"]), "avoid": say(t["avoid"]), "quiz": [traps.guard(t, say)],
                              "next": next(({"id": x["id"], "name": say(x["name"])} for x in traps.after(store.all("SELECT key, box FROM drills")) if x is not t), None)})
        if method == "POST" and path == "/api/openings/line":
            return self.send(openings.drill(store, str(body.get("key"))))
        if method == "POST" and path == "/api/openings/result":
            return self.send(openings.result(store, str(body.get("key")), bool(body.get("right"))))
        if method == "POST" and path == "/api/openings/choose":
            openings.choose(store, str(body.get("id")), bool(body.get("on")))
            return self.send({"ok": True})
        if method == "POST" and path == "/api/openings/own":
            return self.send({"id": openings.add(store, body.get("opening"), body.get("name"), body.get("color"), body.get("moves"))})
        if method == "DELETE" and (m := re.fullmatch(r"/api/openings/own/(\d{1,15})", path)):
            openings.remove(store, int(m[1]))
            return self.send({"ok": True})
        if method == "POST" and path == "/api/board":  # a position or a game for the analysis board
            text = str(body.get("text") or "")
            return self.send(play.read_position(online.by_link(text) or text))
        if method == "POST" and path == "/api/player":  # games of any player, to look through
            return self.send(online.latest(str(body.get("site")), body.get("source"), body.get("count")))
        if method == "POST" and path == "/api/board/lines":
            board = play.setup(str(body.get("start") or ""), body.get("moves"))
            try:
                found = eng.best_lines(board)
            except RuntimeError as exc:
                raise ValueError(str(exc)) from None
            for x in found:
                story(board, x["line"], 1)
            return self.send(found)
        if method == "POST" and path == "/api/play/look":  # the moves of a game from the history, without playing on
            return self.send(play.state(play.setup(str(body.get("start") or ""), body.get("moves"))))
        if method == "POST" and path == "/api/play":
            return self.play(body)
        if method == "POST" and path == "/api/practice/result":
            return self.send(Practice(store).result(str(body.get("key")), bool(body.get("right")), body.get("seconds")))
        if method == "POST" and path == "/api/reveal":
            target = {"database": store.path, "engine": eng.find_engine(), "puzzles": paths.place("puzzles"), "app": ROOT / "start.bat", "downloads": paths.DOWNLOADS,
                      "openings": library.path(), "endgames": next(iter(sorted(paths.place("endgames").glob("*.rtbw"))), None)}.get(str(body.get("what")))
            if not target or not Path(target).exists():
                raise ValueError("That file no longer exists.")
            dl.reveal(target)
            return self.send({"ok": True})
        if method == "POST" and path == "/api/stop":
            self.worker.stop()
            return self.send({"ok": True})
        if method == "POST" and path == "/api/quit":  # a newer version is starting
            self.send({"ok": True})
            threading.Thread(target=self.server.shutdown).start()
            return None
        if method == "POST" and path == "/api/settings":
            for key in SETTINGS & body.keys():
                store.set_setting(key, str(body[key])[:100])
            return self.send({"ok": True})
        if method == "POST" and (m := re.fullmatch(r"/api/mistakes/(\d{1,15})", path)):
            if "note" in body:
                store.run("UPDATE mistakes SET note=? WHERE id=?", (str(body["note"] or "")[:5000], int(m[1])))
            if "learned" in body:
                store.run("UPDATE mistakes SET learned=? WHERE id=?", (int(bool(body["learned"])), int(m[1])))
            return self.send({"ok": True})
        self.fail("Not found", 404)


class Server(ThreadingHTTPServer):
    request_queue_size = 64  # a page asks for many small pictures at once; the usual 5 can turn some away
    allow_reuse_address = False
    daemon_threads = True

    def server_bind(self):
        # Without this, Windows can hand out a port that another program already uses.
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def in_use(port):
    """Does something answer here? Windows may let us open a port that another program listens on."""
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


def running_build(port):
    """Build id of the Chess Coach on this port, "" for one without an id, None if it is not ours."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/status", timeout=2) as r:
            info = json.load(r)
            return info.get("build", "") if info.get("app") == "chess-coach" else None
    except (OSError, ValueError, AttributeError):
        return None


def replace_running(port):
    """Ask an older copy to stop, then take over its port. None if it does not stop."""
    try:
        urllib.request.urlopen(urllib.request.Request(
            f"http://127.0.0.1:{port}/api/quit", data=b"{}", method="POST"), timeout=2).close()
    except OSError:
        return None
    for _ in range(50):
        try:
            return Server(("127.0.0.1", port), Handler)
        except OSError:
            time.sleep(0.1)
    return None


def open_server(first):
    """-> (server, None), or (None, port) when this version is already running there.

    Tries ten ports from `first`, then takes any port Windows says is free."""
    last = paths.config().get("port")
    if isinstance(last, int) and running_build(last) == BUILD:
        return None, last
    for port in range(first, first + 10):
        try:
            if in_use(port):
                raise OSError("in use")
            return Server(("127.0.0.1", port), Handler), None
        except OSError:
            build = running_build(port)
            if build == BUILD:
                return None, port
            if build:
                print("Replacing an older running version.")
                if server := replace_running(port):
                    return server, None
            print(f"Port {port} is busy, trying another one.")
    return Server(("127.0.0.1", 0), Handler), None


def start_database(asked):
    """The database from the command line, else the one chosen in Settings, else the usual one."""
    usual = paths.DATA / "chess.db"
    chosen = asked or paths.config().get("database")
    if chosen and not asked:
        try:
            check(chosen)
        except ValueError as exc:
            print(f"{chosen}: {exc} Using {usual} instead.")
            chosen = None
    return chosen or usual


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--data", help="database file to use this time")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    server, running = open_server(args.port)
    port = running or server.server_address[1]
    url = f"http://127.0.0.1:{port}"
    if running:
        print(f"Chess Coach is already running at {url}")
    else:
        Handler.remember = not args.data
        paths.tidy()
        Handler.open_database(start_database(args.data))
        paths.save_config(port=port)
        print(f"Chess Coach is running at {url}\nClose this window to stop it.", flush=True)
    if not args.no_browser:
        shortcuts.refresh()
        webbrowser.open(url)
    if server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
