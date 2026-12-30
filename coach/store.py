"""SQLite storage for games and the mistake notebook."""
import hashlib
import io
import json
import re
import sqlite3
import threading
from pathlib import Path

import chess.pgn

SCHEMA = """
CREATE TABLE IF NOT EXISTS games (
  id INTEGER PRIMARY KEY, key TEXT UNIQUE, pgn TEXT NOT NULL,
  white TEXT, black TEXT, result TEXT, date TEXT, event TEXT,
  side TEXT NOT NULL DEFAULT 'both', level TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'waiting', error TEXT, analysis TEXT,
  created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS mistakes (
  id INTEGER PRIMARY KEY, game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  ply INTEGER, number INTEGER, color TEXT, san TEXT, cls TEXT, theme TEXT, title TEXT,
  text TEXT, better TEXT, note TEXT NOT NULL DEFAULT '', learned INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS practice (
  key TEXT PRIMARY KEY, game_id INTEGER REFERENCES games(id) ON DELETE CASCADE,
  data TEXT, theme TEXT, tries INTEGER NOT NULL DEFAULT 0, right INTEGER NOT NULL DEFAULT 0,
  box INTEGER NOT NULL DEFAULT 0, due TEXT, last TEXT);
CREATE TABLE IF NOT EXISTS answers (
  day TEXT NOT NULL, key TEXT, theme TEXT, right INTEGER NOT NULL, level INTEGER);
CREATE TABLE IF NOT EXISTS matches (
  id INTEGER PRIMARY KEY, key TEXT UNIQUE NOT NULL, start TEXT, moves TEXT, times TEXT, clock TEXT, level TEXT, color TEXT,
  base INTEGER NOT NULL DEFAULT 0, flag TEXT, resigned INTEGER NOT NULL DEFAULT 0, result TEXT, reason TEXT, fen TEXT,
  created TEXT, updated TEXT, game_id INTEGER REFERENCES games(id) ON DELETE SET NULL);
CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY, at TEXT NOT NULL, mode TEXT NOT NULL, score INTEGER NOT NULL, solved INTEGER NOT NULL, missed INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS drills (
  key TEXT PRIMARY KEY, tries INTEGER NOT NULL DEFAULT 0, right INTEGER NOT NULL DEFAULT 0, box INTEGER NOT NULL DEFAULT 0, due TEXT, last TEXT);
CREATE TABLE IF NOT EXISTS lines (
  id INTEGER PRIMARY KEY, opening TEXT NOT NULL, name TEXT NOT NULL, color TEXT NOT NULL, moves TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""

# Whose mistakes count as yours. A guest game was played by other people, until you say that one side was you.
MINE = "(g.side = m.color OR (g.side = 'both' AND NOT g.guest))"


def check(path):
    """Raise ValueError unless this file is a Chess Coach database. Reads only."""
    if not Path(path).is_file():
        raise ValueError("There is no file at that address.")
    try:
        db = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
        try:
            for table, column in (("games", "analysis"), ("mistakes", "learned")):
                db.execute(f"SELECT {column} FROM {table} LIMIT 1").fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        raise ValueError("That file is not a Chess Coach database.") from None


class Store:
    def __init__(self, path):
        self.path = Path(path).resolve()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.lasts = {}  # last position of games without an analysis; moves never change
        with self.lock, self.db:
            self.db.execute("PRAGMA foreign_keys = ON")
            self.db.executescript(SCHEMA)
            for table, column, kind in (("answers", "seconds", "REAL"), ("answers", "at", "TEXT"), ("answers", "mode", "TEXT"),
                                        ("games", "star", "INTEGER NOT NULL DEFAULT 0"), ("matches", "names", "TEXT"),
                                        ("games", "guest", "INTEGER NOT NULL DEFAULT 0")):  # newer than some databases
                if column not in [r["name"] for r in self.db.execute(f"PRAGMA table_info({table})")]:
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
            self.db.execute("UPDATE games SET status='waiting' WHERE status='running'")
            # The number of a deleted game is not used again: the history and a running analysis may still name it.
            self.top = self.db.execute("SELECT MAX(COALESCE((SELECT MAX(id) FROM games), 0), COALESCE((SELECT MAX(CAST(substr(key, 6) AS INTEGER)) "
                                       "FROM answers WHERE key LIKE 'game:%'), 0))").fetchone()[0]

    def close(self):
        with self.lock:
            self.db.close()

    def counts(self):
        return self.all("SELECT (SELECT COUNT(*) FROM games) games, (SELECT COUNT(*) FROM mistakes m "
                        f"JOIN games g ON g.id=m.game_id WHERE {MINE}) mistakes")[0]

    def all(self, sql, args=()):
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, args)]

    def run(self, sql, args=()):
        with self.lock, self.db:
            return self.db.execute(sql, args)

    def settings(self):
        return {r["key"]: r["value"] for r in self.all("SELECT key, value FROM settings")}

    def set_setting(self, key, value):
        self.run("INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 (key, value))

    def my_names(self):
        """The player's names: from the settings, and from games where they already said who they are."""
        return {r["n"].lower() for r in self.all(
            "SELECT white n FROM games WHERE side='white' UNION SELECT black FROM games WHERE side='black' "
            "UNION SELECT value FROM settings WHERE key IN ('lichess','chesscom')")
            if r["n"] and r["n"] != "?"}

    def guess_side(self, white, black):
        mine = self.my_names()
        w, b = white.lower() in mine, black.lower() in mine
        return "white" if w and not b else "black" if b and not w else "both"

    def add_game(self, game, side, level, guest=None):
        """-> (id, True if new). `guest`: played by other people; None works it out from the names."""
        h = game.headers
        white, black = h.get("White", "?"), h.get("Black", "?")
        moves = " ".join(m.uci() for m in game.mainline_moves())
        key = hashlib.sha256("|".join(
            [white, black, h.get("Date", ""), h.get("FEN", ""), moves]).encode()).hexdigest()
        with self.lock:
            found = self.all("SELECT id, pgn FROM games WHERE key=?", (key,))
            if found:
                if "[%clk" in str(game) and "[%clk" not in found[0]["pgn"]:  # fetched before clock times were kept
                    self.run("UPDATE games SET pgn=? WHERE id=?", (str(game), found[0]["id"]))
                if side in ("white", "black"):  # now we know who the player is
                    self.run("UPDATE games SET side=? WHERE id=? AND side='both'", (side, found[0]["id"]))
                return found[0]["id"], False
            if side not in ("white", "black", "both"):
                side = self.guess_side(white, black)
                if guest is None:
                    guest = bool(self.my_names())
            self.top += 1
            cur = self.run(
                "INSERT INTO games(id,key,pgn,white,black,result,date,event,side,level,guest) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (self.top, key, str(game), white, black, h.get("Result", "*"), h.get("Date", ""),
                 h.get("Event", ""), side, level, int(side == "both" and bool(guest))))
            return cur.lastrowid, True

    def add_times(self, get):
        """Fill in the clock times of Lichess games saved without them. `get` turns game ids into PGN text."""
        wanted = {}
        for r in self.all("SELECT id, pgn FROM games WHERE instr(pgn, '[%clk') = 0"):
            site = re.search(r"lichess\.org/(?:game/)?([A-Za-z0-9]{8})", r["pgn"])
            if site and re.search(r'\[TimeControl "\d+\+\d+"\]', r["pgn"]):
                wanted[site[1]] = r
        if not wanted:
            return 0
        done, stream = 0, io.StringIO(get(list(wanted)[:300]))
        while (game := chess.pgn.read_game(stream)) is not None:
            site = re.search(r"lichess\.org/(?:game/)?([A-Za-z0-9]{8})", game.headers.get("Site", ""))
            old = wanted.pop(site[1], None) if site else None
            if old and "[%clk" in str(game):
                mine = chess.pgn.read_game(io.StringIO(old["pgn"]))
                if list(mine.mainline_moves()) == list(game.mainline_moves()):
                    self.run("UPDATE games SET pgn=? WHERE id=?", (str(game), old["id"]))
                    done += 1
        return done

    def games(self):
        rows = self.all("SELECT id,white,black,result,date,event,side,level,status,error,star,guest,"
                        "json_extract(analysis,'$.summary') summary, "
                        "json_extract(analysis,'$.plies[#-1].fen') fen, "
                        "json_extract(analysis,'$.plies[#-1].uci') uci FROM games ORDER BY id DESC")
        for r in rows:
            if not r["fen"]:  # not analysed yet: the last position comes from the moves
                r["fen"], r["uci"] = self.last_position(r["id"])
            r["summary"] = json.loads(r["summary"]) if r["summary"] else None
        return rows

    def last_position(self, game_id):
        if game_id not in self.lasts:
            found = self.all("SELECT pgn FROM games WHERE id=?", (game_id,))
            end = chess.pgn.read_game(io.StringIO(found[0]["pgn"])).end() if found else None
            self.lasts[game_id] = (end.board().fen(), end.move.uci() if end.move else "") if end else (chess.STARTING_FEN, "")
        return self.lasts[game_id]

    def game(self, game_id):
        rows = self.all("SELECT * FROM games WHERE id=?", (game_id,))
        if not rows:
            return None
        rows[0]["mistakes"] = {r["ply"]: r for r in self.all(
            "SELECT id, ply, note, learned FROM mistakes WHERE game_id=?", (game_id,))}
        rows[0]["analysis"] = json.loads(rows[0]["analysis"]) if rows[0]["analysis"] else None
        return rows[0]

    def save_analysis(self, game_id, analysis):
        with self.lock, self.db:
            # Keep notes when a game is analysed again.
            kept = {(r["ply"], r["san"]): (r["note"], r["learned"]) for r in self.db.execute(
                "SELECT ply, san, note, learned FROM mistakes WHERE game_id=?", (game_id,))}
            self.db.execute("DELETE FROM mistakes WHERE game_id=?", (game_id,))
            cur = self.db.execute("UPDATE games SET analysis=?, status='done', error=NULL WHERE id=?",
                                  (json.dumps(analysis), game_id))
            if not cur.rowcount:  # deleted while it was being analysed
                return
            for p in analysis["plies"]:
                if "why" in p:
                    w = p["why"]
                    self.db.execute(
                        "INSERT INTO mistakes(game_id,ply,number,color,san,cls,theme,title,text,better,note,learned)"
                        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                        (game_id, p["ply"], p["number"], p["color"], p["san"], p["cls"],
                         w["theme"], w["title"], w["text"], w["better"],
                         *kept.get((p["ply"], p["san"]), ("", 0))))

    def mistakes(self):
        return self.all("SELECT m.*, g.white, g.black, g.date, g.side, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].fen') fen, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].uci') uci, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].why.habit') habit, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].why.idea') idea, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].why.study') study, "
                        "json_extract(g.analysis,'$.plies['||(m.ply-1)||'].best.uci') best, "
                        "CASE m.ply WHEN 1 THEN json_extract(g.analysis,'$.start.fen') "
                        "ELSE json_extract(g.analysis,'$.plies['||(m.ply-2)||'].fen') END before, "
                        "CASE m.ply WHEN 1 THEN NULL ELSE json_extract(g.analysis,'$.plies['||(m.ply-2)||'].uci') END last "
                        "FROM mistakes m JOIN games g ON g.id=m.game_id "
                        f"WHERE {MINE} ORDER BY m.game_id DESC, m.ply")
