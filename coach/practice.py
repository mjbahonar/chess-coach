"""Practice: the player's own mistakes first, then Lichess puzzles on the same theme.

Puzzles come from the downloaded file when it is there, otherwise from Lichess. Each one is stored in
the database, so anything missed comes back later, also without internet."""
import bisect
import io
import json
import random
import re
import struct
import urllib.parse
from http.client import HTTPException
from datetime import date, timedelta

import chess
import chess.pgn

from . import downloads, history, paths
from .engine import spoiler_free
from .motifs import story

# Our name for a mistake -> the Lichess puzzle theme that trains it.
ANGLES = {"Fork": "fork", "Pin": "pin", "Skewer": "skewer", "Discovered attack": "discoveredAttack",
          "Hanging piece": "hangingPiece", "Lost material": "hangingPiece", "Unequal trade": "hangingPiece",
          "Trapped piece": "trappedPiece", "Removed defender": "capturingDefender", "Promotion": "advancedPawn",
          "Missed mate": "mateIn2", "Allowed mate": "mateIn2", "King safety": "exposedKing", "Passed pawn": "advancedPawn", "King activity": "pawnEndgame", "Strong reply": "defensiveMove", "Missed tactic": "mix"}
MIXED = "Mixed"
BROWSE = ["mix", "fork", "pin", "skewer", "discoveredAttack", "hangingPiece", "trappedPiece", "capturingDefender",
          "deflection", "attraction", "sacrifice", "mateIn1", "mateIn2", "mateIn3", "backRankMate", "smotheredMate",
          "exposedKing", "kingsideAttack", "advancedPawn", "promotion", "defensiveMove", "quietMove", "zugzwang",
          "opening", "middlegame", "endgame", "pawnEndgame", "rookEndgame"]
RUSH = ("storm", "streak", "racer", "3", "5", "mates", "calm")  # kinds of runs; the page knows their rules
_rush = {}  # puzzles of the latest timed runs
_shown = {}  # puzzles lately listed on the browse page, until one is opened


def remember(kept, puzzles):
    """Add these and forget the oldest. Another tab may still be busy with its own."""
    for p in puzzles:
        kept.pop(p["id"], None)
        kept[p["id"]] = p
    for old in list(kept)[:-1000]:
        del kept[old]
DAYS = [1, 3, 7, 21, 60]  # wait after a miss, then after each right answer
BATCH = 10
SKIP_FRAME = 0x184D2A50


def named(angle):
    """What we call a Lichess theme: "kingsideAttack" is a "Kingside attack"."""
    return MIXED if angle == "mix" else re.sub(r"([A-Z0-9]+)", r" \1", angle).capitalize()


def is_mix(theme):
    return ANGLES.get(theme, "mix") == "mix"


# ---------- setting up a position ----------
def describe(board, answer=None):
    """What the page needs to let someone play this position."""
    out = {"fen": board.fen(), "legal": [m.uci() for m in board.legal_moves], "mates": {}}
    for move in board.legal_moves:
        board.push(move)
        if board.is_checkmate():
            out["mates"][move.uci()] = board.fen()
        board.pop()
    if answer:
        out["answer"], out["san"] = answer, board.san(chess.Move.from_uci(answer))
    return out


def steps(fen, moves):
    """The solver's positions, each with the answer and the opponent's reply."""
    board, out = chess.Board(fen), []
    for i in range(0, len(moves), 2):
        step = describe(board, moves[i])
        board.push_uci(moves[i])
        step["after"] = board.fen()
        if i + 1 < len(moves):
            step["reply"], step["reply_san"] = moves[i + 1], board.san(chess.Move.from_uci(moves[i + 1]))
            board.push_uci(moves[i + 1])
        out.append(step)
    return out


# ---------- where puzzles come from ----------
def frames(f):
    """(offset, size) of each independent block in the Lichess file."""
    size, at, out = f.seek(0, io.SEEK_END), 0, []
    while at + 12 <= size:
        f.seek(at)
        magic, length, block = struct.unpack("<III", f.read(12))
        if magic != SKIP_FRAME or length != 4 or at + 12 + block > size:
            break
        out.append((at + 12, block))
        at += 12 + block
    return out


def from_file(angle, level, count, seen):
    """Well-liked puzzles close to the level, from a random part of the downloaded file."""
    if not downloads.zstd:
        return []
    try:
        with open(paths.place("puzzles"), "rb") as f:
            blocks = frames(f)
            if not blocks:
                return []
            found = []
            for at, size in random.sample(blocks, min(3, len(blocks))):  # rare themes may need more than one
                f.seek(at)
                lines = downloads.zstd.decompress(f.read(size)).decode("utf-8", "replace").split("\n")
                for text in lines[1:-1]:  # the first and last line may be cut in two
                    if angle != "mix" and angle not in text:
                        continue
                    row = text.split(",")
                    if len(row) < 9 or row[0] in seen or int(row[5]) < 80 or int(row[6]) < 200:
                        continue
                    if angle == "mix" or angle in row[7].split():
                        found.append(row)
                if sum(abs(int(r[3]) - level) <= 150 for r in found) >= count:
                    break
    except (OSError, ValueError, downloads.zstd.ZstdError):
        return []
    near = [r for r in found if abs(int(r[3]) - level) <= 150]
    if len(near) < count:
        near = sorted(found, key=lambda r: abs(int(r[3]) - level))[:count]
    return [from_row(row) for row in random.sample(near, min(count, len(near)))]


def from_lichess(angle, level, count, seen):
    # Without an account Lichess picks around 1480; its steps are about 340 points.
    names = ["easiest", "easier", "normal", "harder", "hardest"]
    difficulty = names[max(0, min(4, round((level - 1480) / 340) + 2))]
    url = (f"https://lichess.org/api/puzzle/batch/{urllib.parse.quote(angle)}?"
           f"nb={count + 5}&difficulty={difficulty}")
    try:
        with downloads.ask(url) as res:
            data = json.load(res)
    except (OSError, HTTPException, ValueError):
        raise ValueError("Could not get puzzles from Lichess. Check your internet connection, "
                         "or download the puzzle file in Settings.") from None
    out = []
    for item in data.get("puzzles", []):
        if item["puzzle"]["id"] not in seen and (p := from_api(item)):
            out.append(p)
    return out[:count]


def from_api(item):
    """One puzzle the way Lichess sends it -> the way we keep it."""
    p = item["puzzle"]
    if not re.fullmatch(r"\w{1,12}", p["id"]):
        return None
    board, last = chess.Board(), None
    for san in item["game"]["pgn"].split():
        last = board.push_san(san)
    return {"id": p["id"], "fen": board.fen(), "last": last.uci() if last else "", "moves": p["solution"],
            "rating": p["rating"], "themes": p["themes"]}


def daily():
    try:
        with downloads.ask("https://lichess.org/api/puzzle/daily") as res:
            found = from_api(json.load(res))
    except (OSError, HTTPException, ValueError, KeyError):
        found = None
    if not found:
        raise ValueError("Could not get the daily puzzle. Check your internet connection.")
    return found


def ladder(level, count=50, theme=None):
    """Puzzles that start easy and get harder, for a run. `theme` keeps only puzzles with it."""
    targets = [max(400, level - 400) + 1250 * i // count for i in range(count)]
    pool = []
    if downloads.zstd and paths.place("puzzles").exists():
        try:
            with open(paths.place("puzzles"), "rb") as f:
                blocks = frames(f)
                at, size = random.choice(blocks)
                f.seek(at)
                lines = downloads.zstd.decompress(f.read(size)).decode("utf-8", "replace").split("\n")[1:-1]
            for text in random.sample(lines, min(20000, len(lines))):
                row = text.split(",")
                if len(row) >= 9 and int(row[5]) >= 80 and int(row[6]) >= 200 and len(row[2].split()) <= 6 and (not theme or theme in row[7].split()):
                    pool.append((int(row[3]), row))
        except (OSError, ValueError, IndexError, downloads.zstd.ZstdError):
            pool = []
    if len(pool) < count:
        out = {}
        for step in (-700, -300, 100):
            for p in from_lichess(theme or "mix", level + step, 15, set(out)):
                out[p["id"]] = p
        return sorted(out.values(), key=lambda p: p["rating"])
    pool.sort(key=lambda x: x[0])
    ratings, used, out = [x[0] for x in pool], set(), []
    for target in targets:
        i = min(bisect.bisect_left(ratings, target), len(pool) - 1)
        while i in used and i + 1 < len(pool):
            i += 1
        used.add(i)
        out.append(from_row(pool[i][1]))
    return out


def from_row(row):
    first, *moves = row[2].split()
    board = chess.Board(row[1])
    board.push_uci(first)
    return {"id": row[0], "fen": board.fen(), "last": first, "moves": moves, "rating": int(row[3]), "themes": row[7].split()}


# ---------- choosing what to practise ----------
class Practice:
    def __init__(self, store):
        self.store = store

    def level(self):
        """The player's puzzle strength: moves with every answer, starts at their latest game rating."""
        saved = self.store.settings().get("puzzle_level")
        if saved:
            return int(saved)
        for row in self.store.all("SELECT pgn, side FROM games WHERE side IN ('white','black') ORDER BY date LIKE '%?%', date DESC LIMIT 20"):
            elo = re.search(rf'\[{row["side"].title()}Elo "(\d+)"\]', row["pgn"])
            if elo:
                return max(600, min(2800, int(elo[1])))
        return 1200

    def rows(self):
        return {r["key"]: r for r in self.store.all("SELECT * FROM practice")}

    def own(self):
        """Every mistake not marked as learned, worst first, newest game first."""
        order = {"blunder": 0, "mistake": 1, "inaccuracy": 2}
        found = [m for m in self.store.mistakes() if not m["learned"] and m["best"]]
        return sorted(found, key=lambda m: order[m["cls"]])

    @staticmethod
    def key(m):
        return f"game:{m['game_id']}:{m['ply']}"

    def overview(self):
        rows, today, own = self.rows(), date.today().isoformat(), self.own()
        alive = {self.key(m) for m in own}
        due = [k for k, r in rows.items() if r["due"] and r["due"] <= today and (r["data"] or k in alive)]
        count = {}
        for m in own:
            if m["theme"] in ANGLES:
                count[m["theme"]] = count.get(m["theme"], 0) + 1
        tried = [r for r in rows.values() if r["tries"]]
        return {"level": self.level(), "due": len(due), "own": len(own),
                "own_new": sum(not rows.get(k, {}).get("tries") for k in alive),
                "topics": sorted(([t, n] for t, n in count.items()), key=lambda x: -x[1]),
                "solved": sum(r["right"] > 0 for r in tried), "tried": len(tried),
                "file": paths.place("puzzles").exists(),
                "learned": self.store.all("SELECT COUNT(*) n FROM drills WHERE tries>0 AND due<=?", (today,))[0]["n"]}

    def own_part(self, part):
        """Your mistakes from the opening, middlegame or endgame, those not tried yet first."""
        from .report import phase  # here, because the report needs this file
        rows = self.rows()
        return sorted((m for m in self.own() if phase(m["before"], m["number"]) == part), key=lambda m: rows.get(self.key(m), {}).get("tries") or 0)

    def own_item(self, m):
        """One of your positions as a puzzle; None when its game was deleted a moment ago."""
        game = self.store.game(m["game_id"])
        if not game or not game["analysis"]:
            return None
        ply = game["analysis"]["plies"][m["ply"] - 1]
        story(chess.Board(ply["fen"]), ply["reply_line"])
        why = spoiler_free(ply["why"], ply["best"]["san"]) | {"san": m["san"], "cls": m["cls"], "line": ply["reply_line"]}
        return {"why": why, "key": self.key(m), "kind": "own", "last": m["last"] or "", "steps": steps(m["before"], [m["best"]]),
                "played": m["uci"], "played_san": m["san"], "color": m["color"], "number": m["number"],
                "game_id": m["game_id"], "ply": m["ply"], "white": m["white"], "black": m["black"], "date": m["date"],
                "cls": m["cls"], "theme": m["theme"], "text": m["text"], "better": m["better"], "habit": m["habit"], "study": m["study"]}

    @staticmethod
    def puzzle_item(row):
        p = json.loads(row["data"])
        board, line = chess.Board(p["fen"]), []
        for uci in p["moves"]:
            number = f"{board.fullmove_number}." if board.turn else "" if line else f"{board.fullmove_number}..."
            line.append({"uci": uci, "num": number, "san": board.san(chess.Move.from_uci(uci))})
            board.push_uci(uci)
        story(chess.Board(p["fen"]), line, len(line))
        return {"line": line, "key": row["key"], "kind": "lichess", "id": p["id"], "last": p["last"], "steps": steps(p["fen"], p["moves"]),
                "rating": p["rating"], "themes": p["themes"], "theme": row["theme"]}

    def puzzles(self, theme, count, angle=None):
        """Unsolved stored puzzles on this theme; more are fetched when they run out."""
        def waiting():
            return self.store.all("SELECT * FROM practice WHERE data IS NOT NULL AND tries=0 AND theme=? LIMIT ?", (theme, count))
        ready = waiting()
        if len(ready) < count:
            seen = {k.split(":")[1] for k in self.rows() if k.startswith("lichess:")}
            angle, level = angle or ANGLES.get(theme, "mix"), self.level()
            try:
                new = from_file(angle, level, BATCH, seen) or from_lichess(angle, level, BATCH, seen)
            except ValueError:
                if not ready:
                    raise
                new = []
            for p in new:
                self.store.run("INSERT OR IGNORE INTO practice(key, data, theme) VALUES(?,?,?)",
                               (f"lichess:{p['id']}", json.dumps(p), theme))
            ready = waiting()
        if not ready:
            raise ValueError("Lichess has no new puzzles on this theme right now.")
        return [self.puzzle_item(r) for r in ready]

    def rush(self, mode="3"):
        if mode not in RUSH:
            raise ValueError("Unknown kind of practice.")
        found = ladder(self.level(), 100 if mode in ("storm", "streak", "racer") else 50, "mate" if mode == "mates" else None)
        remember(_rush, found)
        return [{"id": p["id"], "last": p["last"], "rating": p["rating"], "steps": steps(p["fen"], p["moves"])} for p in found]

    def rush_done(self, mode, solved, missed, points=None):
        """Keep the score. Missed puzzles come back tomorrow."""
        if mode not in RUSH or not isinstance(solved, list) or not isinstance(missed, list):
            raise ValueError("Unknown kind of practice.")
        solved, missed = ([_rush[i] for i in dict.fromkeys(map(str, ids)) if i in _rush] for ids in (solved, missed))
        tomorrow, today, level = (date.today() + timedelta(days=1)).isoformat(), date.today().isoformat(), self.level()
        name = f"rush_best_{mode}"
        old = int(self.store.settings().get(name, 0))
        run = self.store.db.execute
        with self.store.lock, self.store.db:  # all in one go: a long run has many rows
            for p in missed:
                key = f"lichess:{p['id']}"
                run("INSERT OR IGNORE INTO practice(key, data, theme) VALUES(?,?,?)", (key, json.dumps(p), MIXED))
                run("UPDATE practice SET tries=tries+1, box=0, due=?, last=? WHERE key=?", (tomorrow, today, key))
            for p in solved:  # kept too, so the history can show them
                key = f"lichess:{p['id']}"
                run("INSERT OR IGNORE INTO practice(key, data, theme) VALUES(?,?,?)", (key, json.dumps(p), MIXED))
                run("UPDATE practice SET tries=tries+1, right=right+1, last=? WHERE key=?", (today, key))
            for right, puzzles in ((1, solved), (0, missed)):
                for p in puzzles:
                    run("INSERT INTO answers(day, at, key, theme, right, level, mode) VALUES(?,?,?,?,?,?,?)",
                                   (today, history.now(), f"lichess:{p['id']}", MIXED, right, level, mode))
            # a race counts moves, the other runs count puzzles
            score = min(points, 2000) if mode == "racer" and type(points) is int and points >= 0 else len(solved)
            if solved or missed:
                run("INSERT INTO runs(at, mode, score, solved, missed) VALUES(?,?,?,?,?)", (history.now(), mode, score, len(solved), len(missed)))
        if score > old:
            self.store.set_setting(name, str(score))
        return {"score": score, "solved": len(solved), "best": max(old, score), "record": score > old > 0,
                "missed": [{k: p[k] for k in ("id", "fen", "last", "rating")} for p in missed]}

    def progress(self):
        """Answers per day and per theme, and the number of days in a row."""
        today, themes = date.today(), {}
        named = {self.key(m): m["theme"] for m in self.store.mistakes()}
        rows = self.rows()
        for key, row in rows.items():
            theme = row["theme"] or named.get(key)
            if theme and row["tries"]:
                t = themes.setdefault(theme, [0, 0])
                t[0] += row["right"]
                t[1] += row["tries"]
        days = {r["day"]: r for r in self.store.all("SELECT day, SUM(right) AS correct, COUNT(*) total FROM answers GROUP BY day")}
        active = set(days) | {r["last"] for r in rows.values() if r["last"]}
        day = today if today.isoformat() in active else today - timedelta(days=1)
        streak = 0
        while day.isoformat() in active:
            streak, day = streak + 1, day - timedelta(days=1)
        last = [(today - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
        settings = self.store.settings()
        pace = self.store.all("SELECT AVG(seconds) t FROM (SELECT seconds FROM answers WHERE right AND seconds IS NOT NULL ORDER BY rowid DESC LIMIT 50)")[0]["t"]
        return {"level": self.level(), "streak": streak, "pace": pace,
                "days": [{"day": d, "right": days[d]["correct"] if d in days else 0, "total": days[d]["total"] if d in days else 0} for d in last],
                "themes": [{"theme": t, "right": a, "total": b} for t, (a, b) in sorted(themes.items(), key=lambda x: x[1][0] / x[1][1])],
                "best": {m: int(settings.get(f"rush_best_{m}", 0)) for m in RUSH}}

    def browse(self, angle, level, count=24):
        if angle not in BROWSE:
            raise ValueError("Unknown theme.")
        level = level if isinstance(level, int) and 400 <= level <= 3200 else self.level()
        found = from_file(angle, level, count, set()) or from_lichess(angle, level, count, set())
        found.sort(key=lambda p: p["rating"])
        remember(_shown, found)
        rows = self.rows()
        for p in found:
            r = rows.get(f"lichess:{p['id']}")
            p["state"] = "" if not r or not r["tries"] else "solved" if r["right"] else "missed"
        return {"puzzles": found, "level": level, "file": paths.place("puzzles").exists()}

    def open_shown(self, puzzle_id, angle):
        key = f"lichess:{puzzle_id}"
        p = _shown.get(puzzle_id)
        if p:
            label = named(angle)
            data = {k: v for k, v in p.items() if k != "state"}
            self.store.run("INSERT OR IGNORE INTO practice(key, data, theme) VALUES(?,?,?)", (key, json.dumps(data), label))
        row = self.rows().get(key)
        if not row:
            raise ValueError("That puzzle is no longer listed. Load the list again.")
        return [self.puzzle_item(row)]

    def session(self, kind, theme="", mistake=None):
        own, rows, today = self.own(), self.rows(), date.today().isoformat()
        if kind == "due":
            mine = {self.key(m): m for m in own}
            due = sorted((r for r in rows.values() if r["due"] and r["due"] <= today), key=lambda r: r["due"])
            found = [self.puzzle_item(r) if r["data"] else self.own_item(mine[r["key"]]) for r in [r for r in due if r["data"] or r["key"] in mine][:20]]
            return [x for x in found if x]
        if kind == "daily":
            p = daily()
            key = f"lichess:{p['id']}"
            self.store.run("INSERT OR IGNORE INTO practice(key, data, theme) VALUES(?,?,?)", (key, json.dumps(p), MIXED))
            return [self.puzzle_item(self.rows()[key])]
        if kind == "own":
            fresh = [m for m in own if not rows.get(self.key(m), {}).get("tries")]
            return [x for x in map(self.own_item, fresh[:BATCH]) if x]
        if kind == "mistake":  # this position, then five puzzles like it
            hit = [m for m in self.store.mistakes() if m["id"] == mistake and m["best"]]
            if not hit:
                raise ValueError("That mistake no longer exists.")
            items = [self.own_item(hit[0])]
            if not items[0]:
                raise ValueError("That mistake no longer exists.")
            if hit[0]["theme"] in ANGLES:
                try:
                    items += self.puzzles(hit[0]["theme"], 5)
                except ValueError:
                    pass  # offline: the own position still works
            return items
        if kind == "theme" and (theme in ANGLES or theme == MIXED):
            return self.puzzles(theme, 5)
        if kind == "part" and theme in ("Opening", "Middlegame", "Endgame"):
            return [x for x in map(self.own_item, self.own_part(theme)[:BATCH]) if x]
        if kind == "angle":
            from .ideas import THEMES  # here, because the lessons need this file
            if theme in THEMES:
                return self.puzzles(named(theme), 5, theme)
        raise ValueError("Unknown kind of practice.")

    def result(self, key, right, seconds=None):
        """Save a first answer and decide when to show it again."""
        m = re.fullmatch(r"game:(\d{1,15}):(\d{1,5})|lichess:\w{1,12}", key)
        if not m:
            raise ValueError("Unknown puzzle.")
        seconds = round(seconds, 1) if type(seconds) in (int, float) and 0 <= seconds < 36000 else None
        with self.store.lock:
            if m[1] and not self.store.all("SELECT 1 FROM games WHERE id=?", (int(m[1]),)):
                raise ValueError("That game no longer exists.")
            if m[1]:
                self.store.run("INSERT OR IGNORE INTO practice(key, game_id) VALUES(?,?)", (key, int(m[1])))
            row = self.rows().get(key)
            if not row:
                raise ValueError("Unknown puzzle.")
            theme = row["theme"] or next((x["theme"] for x in self.store.all(
                "SELECT theme FROM mistakes WHERE game_id=? AND ply=?", (int(m[1] or 0), int(m[2] or 0)))), None)
            self.store.run("INSERT INTO answers(day, at, key, theme, right, level, seconds) VALUES(?,?,?,?,?,?,?)",
                           (date.today().isoformat(), history.now(), key, theme, int(right), self.level(), seconds))
            early = right and row["tries"] and not (row["due"] and row["due"] <= date.today().isoformat())
            if early:  # extra practice before its day must not stretch the waiting time
                return {"due": row["due"], "level": self.level()}
            box = row["box"] + 1 if right else 0
            # A Lichess puzzle solved at first sight need not come back.
            done = right and (box >= len(DAYS) or (row["data"] and not row["tries"]))
            due = None if done else (date.today() + timedelta(days=DAYS[box])).isoformat()
            self.store.run("UPDATE practice SET tries=tries+1, right=right+?, box=?, due=?, last=? WHERE key=?",
                           (int(right), box, due, date.today().isoformat(), key))
            if row["data"] and not row["tries"]:
                level, rating = self.level(), json.loads(row["data"])["rating"]
                expected = 1 / (1 + 10 ** ((rating - level) / 400))
                self.store.set_setting("puzzle_level", str(max(400, min(3000, round(level + 40 * (right - expected))))))
        return {"due": due, "level": self.level()}
