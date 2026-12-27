"""All named openings, and what people of each rating play in them. Built once from two free Lichess sources."""
import re
import sqlite3

import chess

from . import paths

BANDS = ["Under 1000", "1000 to 1400", "1400 to 1800", "1800 to 2200", "Over 2200"]
LIMITS = [1000, 1400, 1800, 2200]
DEPTH = 24  # half-moves kept from each game
FEW = 5  # a position reached less often says nothing
SHORT = 10  # a named line shorter than this is continued with the moves strong players choose
COMMENT, NOISE = re.compile(r"\{[^}]*\}"), re.compile(r"\d+\.+|[?!]+|\s\$\d+")
SCHEMA = """
CREATE TABLE names (eco TEXT, family TEXT, name TEXT, moves TEXT PRIMARY KEY, san TEXT, pos TEXT, fen TEXT, last TEXT, plies INTEGER, games INTEGER);
CREATE TABLE moves (pos TEXT, uci TEXT, band INTEGER, white INTEGER, draw INTEGER, black INTEGER, PRIMARY KEY (pos, uci, band)) WITHOUT ROWID;
CREATE TABLE facts (key TEXT PRIMARY KEY, value TEXT);
"""


def path():
    return paths.place("openings")


def band_of(rating):
    return sum(rating >= x for x in LIMITS)


def read_games(lines):
    """Blitz and rapid games from a Lichess file, as (band, result, first moves)."""
    head = {}
    for line in lines:
        if line.startswith("["):
            key, _, rest = line[1:].partition(" ")
            if key in ("Event", "Result", "WhiteElo", "BlackElo"):
                head[key] = rest.strip().rstrip("]").strip('"')
        elif line.startswith("1. "):
            result = {"1-0": 0, "1/2-1/2": 1, "0-1": 2}.get(head.get("Result"))
            if result is not None and re.search("blitz|rapid", head.get("Event", ""), re.I):
                try:
                    band = band_of((int(head["WhiteElo"]) + int(head["BlackElo"])) / 2)
                except (KeyError, ValueError):
                    continue
                moves = NOISE.sub(" ", COMMENT.sub(" ", line[:2600]).partition("{")[0]).split()
                yield band, result, [m for m in moves if m[0] in "abcdefghKQRBNO"][:DEPTH]
            head = {}


def count(games):
    """{position: {move: [[white, draw, black] for each band]}}, with other move orders counted together."""
    out = {}
    todo = [(chess.Board(), 0, games)]
    while todo:
        board, depth, group = todo.pop()
        parts = {}
        for g in group:
            if len(g[2]) > depth:
                parts.setdefault(g[2][depth], []).append(g)
        here = out.setdefault(board.epd(), {})
        for san, part in parts.items():
            try:
                move = board.parse_san(san)
            except ValueError:
                continue
            tally = here.setdefault(move.uci(), [[0, 0, 0] for _ in BANDS])
            for band, result, _ in part:
                tally[band][result] += 1
            if len(part) >= FEW:
                after = board.copy(stack=False)
                after.push(move)
                todo.append((after, depth + 1, part))
    return out


def read_names(text):
    """The rows of the Lichess list of openings: eco, name, moves."""
    for line in text.splitlines():
        cells = line.split("\t")
        if len(cells) < 3 or cells[0] == "eco":
            continue
        board, sans = chess.Board(), []
        try:
            for san in NOISE.sub(" ", cells[2]).split():
                board.push_san(san)
                sans.append(san)
        except ValueError:
            continue
        family, _, rest = cells[1].partition(": ")
        yield {"eco": cells[0], "family": family, "name": rest, "moves": ",".join(m.uci() for m in board.move_stack), "san": " ".join(sans),
               "pos": board.epd(), "fen": board.fen(), "last": board.peek().uci(), "plies": len(sans)}


def build(names, lines, month="", step=lambda: None):
    """Write openings.db. `names` is the text of the list, `lines` the lines of a game file."""
    games = []
    for g in read_games(lines):
        games.append(g)
        if len(games) % 2000 == 0:
            step()
    found = count(games)
    step()
    target = paths.own("openings")  # never over a file of the user
    part = target.with_name("openings.db.part")
    part.unlink(missing_ok=True)
    db = sqlite3.connect(part)
    try:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO moves VALUES(?,?,?,?,?,?)", ((pos, uci, band, *t) for pos, moves in found.items() for uci, tally in moves.items()
                                                                 for band, t in enumerate(tally) if sum(t)))
        reached = {pos: sum(sum(map(sum, tally)) for tally in moves.values()) for pos, moves in found.items()}
        db.executemany("INSERT OR IGNORE INTO names VALUES(:eco,:family,:name,:moves,:san,:pos,:fen,:last,:plies,:games)", (n | {"games": reached.get(n["pos"], 0)} for n in read_names(names)))
        db.executemany("INSERT INTO facts VALUES(?,?)", [("month", month), ("games", str(len(games)))])
        if not db.execute("SELECT COUNT(*) FROM names").fetchone()[0] or not games:
            raise OSError("Lichess sent something other than openings and games.")
        db.commit()
    except BaseException:
        db.close()
        part.unlink(missing_ok=True)
        raise
    db.close()
    part.replace(target)


def ask(sql, args=()):
    """Rows from openings.db; none when it has not been downloaded."""
    if not path().is_file():
        return []
    db = sqlite3.connect(f"{path().resolve().as_uri()}?mode=ro", uri=True)
    try:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute(sql, args)]
    finally:
        db.close()


def explore(board, band=None):
    """What people play in this position: most common move first. None without the download."""
    if not path().is_file():
        return None
    where, args = ("AND band=?", (band,)) if band in range(len(BANDS)) else ("", ())
    rows = ask(f"SELECT uci, SUM(white) white, SUM(draw) draw, SUM(black) black FROM moves WHERE pos=? {where} GROUP BY uci", (board.epd(), *args))
    moves = sorted(({**r, "san": board.san(chess.Move.from_uci(r["uci"])), "games": r["white"] + r["draw"] + r["black"]} for r in rows), key=lambda m: -m["games"])
    name = ask("SELECT family, name FROM names WHERE pos=? ORDER BY plies LIMIT 1", (board.epd(),))
    return {"moves": moves[:8], "games": sum(m["games"] for m in moves), "name": ": ".join(filter(None, name[0].values())) if name else ""}


def key(color, moves):
    return f"all/{color}/{moves}"


def families(drills):
    """One entry per opening, the most played first."""
    rows, out = ask("SELECT eco, family, moves, fen, last, plies, games FROM names ORDER BY plies, eco"), {}
    for r in rows:
        f = out.setdefault(r["family"], {"name": r["family"], "eco": r["eco"], "fen": r["fen"], "last": r["last"], "games": r["games"], "first": r["moves"][:4], "lines": 0, "learned": 0})
        f["lines"] += 1
        f["games"] = max(f["games"], r["games"])
        f["learned"] += any(drills.get(key(c, r["moves"]), {}).get("box") for c in ("white", "black"))
    return sorted(out.values(), key=lambda f: (-f["games"], f["name"]))


def family(name, drills):
    rows = ask("SELECT * FROM names WHERE family=? ORDER BY games DESC, plies, name", (name,))
    if not rows:
        raise ValueError("That opening is not in the list.")
    return {"name": name, "lines": [{k: r[k] for k in ("eco", "name", "moves", "san", "fen", "last", "games")} | {
        c: {"key": key(c, r["moves"]), **{k: drills.get(key(c, r["moves"]), {}).get(k) for k in ("tries", "box", "due")}} for c in ("white", "black") if c == "white" or r["plies"] > 1}
        for r in rows]}


def longer(board):
    """Short named lines go on with the moves most played by strong players. Returns the added moves."""
    out = []
    while len(board.move_stack) < SHORT:
        rows = ask("SELECT uci, SUM(white+draw+black) n FROM moves WHERE pos=? AND band>=3 GROUP BY uci ORDER BY n DESC, uci LIMIT 1", (board.epd(),))
        if not rows or rows[0]["n"] < FEW:
            break
        board.push_uci(rows[0]["uci"])
        out.append(rows[0]["uci"])
    return out


def find(text):
    """The line behind a key made by key(), in the shape coach/openings.py works with."""
    m = re.fullmatch(r"all/(white|black)/((?:[a-h][1-8][a-h][1-8][qrbn]?,?){1,60})", text)
    board = chess.Board()
    if m:
        for uci in m[2].strip(",").split(","):
            move = chess.Move.from_uci(uci)
            if move not in board.legal_moves:
                m = None
                break
            board.push(move)
    rows = ask("SELECT family, name FROM names WHERE moves=?", (m[2],)) if m else []
    if not rows:
        raise ValueError("That line no longer exists.")
    own = len(board.move_stack)
    longer(board)
    return ({"name": rows[0]["family"], "color": m[1]}, {"key": text, "name": rows[0]["name"] or "Main line", "moves": [u.uci() for u in board.move_stack], "named": own})


def about():
    facts = {r["key"]: r["value"] for r in ask("SELECT * FROM facts")}
    return {"month": facts.get("month", ""), "games": int(facts.get("games", 0)), "lines": ask("SELECT COUNT(*) n FROM names")[0]["n"]} if facts else None
