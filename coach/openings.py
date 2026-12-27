"""Opening practice: short lines to learn move by move, and where your own games left them."""
import io
import json
import re
from datetime import date, timedelta

import chess
import chess.pgn

from . import ideas, library, traps
from .motifs import story
from .practice import DAYS

# Within one opening your move is always the same in the same position, so a line can be asked without doubt.
# "base": the moves after which a game counts as this opening.
BOOK = [
    {"id": "italian", "name": "Italian Game", "color": "white", "base": "e4 e5 Nf3", "idea": "Quick development, with the bishop aiming at f7.", "lines": {
        "Quiet main line": "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6",
        "Two Knights": "e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 c3",
        "Against Philidor's 2…d6": "e4 e5 Nf3 d6 d4 exd4 Nxd4 Nf6 Nc3 Be7 Be2 O-O O-O",
        "Against Petrov's 2…Nf6": "e4 e5 Nf3 Nf6 Nxe5 d6 Nf3 Nxe4 d4 d5 Bd3 Nc6 O-O"}},
    {"id": "scotch", "name": "Scotch Game", "color": "white", "base": "e4 e5 Nf3 Nc6 d4", "idea": "Opens the centre at once and gives the pieces free lines.", "lines": {
        "Classical 4…Bc5": "e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Bc5 Be3 Qf6 c3 Nge7 Bc4",
        "Mieses 4…Nf6": "e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Nf6 Nxc6 bxc6 e5 Qe7 Qe2 Nd5 c4",
        "Early trade 4…Nxd4": "e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Nxd4 Qxd4 d6 Nc3 Nf6 Bc4 Be7 O-O"}},
    {"id": "vienna", "name": "Vienna Game", "color": "white", "base": "e4 e5 Nc3", "idea": "The knight supports the centre, and the f-pawn attacks it.", "lines": {
        "Vienna Gambit": "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Be7 d4 O-O Bd3",
        "Gambit taken": "e4 e5 Nc3 Nf6 f4 exf4 e5 Ng8 Nf3 d6 d4 dxe5 Qe2",
        "Against 2…Nc6": "e4 e5 Nc3 Nc6 Bc4 Nf6 d3 Bc5 f4 d6 Nf3",
        "Against 2…d6": "e4 e5 Nc3 d6 Nf3 Nf6 d4 exd4 Nxd4 Be7 Be2 O-O O-O"}},
    {"id": "london", "name": "London System", "color": "white", "base": "d4 d5 Bf4", "also": ["d4 Nf6 Bf4"], "idea": "A solid setup you can play against almost everything.", "lines": {
        "Main setup": "d4 d5 Bf4 Nf6 e3 c5 c3 Nc6 Nd2 e6 Ngf3 Bd6 Bg3 O-O Bd3",
        "Early queen to b6": "d4 d5 Bf4 c5 e3 Nc6 c3 Qb6 Qb3 c4 Qc2",
        "Against the King's Indian setup": "d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Be2 d6 h3"}},
    {"id": "queens-gambit", "name": "Queen's Gambit", "color": "white", "base": "d4 d5 c4", "idea": "Offers a side pawn to win the centre.", "lines": {
        "Declined": "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6",
        "Slav": "d4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 a4 Bf5 e3 e6 Bxc4",
        "Accepted": "d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6"}},
    {"id": "vs-scandinavian", "name": "Against the Scandinavian", "color": "white", "base": "e4 d5", "idea": "Take the pawn, then develop while chasing the queen.", "lines": {
        "Queen to a5": "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bc4 e6 Bd2 c6",
        "Queen to d6": "e4 d5 exd5 Qxd5 Nc3 Qd6 d4 Nf6 Nf3 a6 Be3",
        "Queen back to d8": "e4 d5 exd5 Qxd5 Nc3 Qd8 d4 Nf6 Nf3 Bg4 h3",
        "Check on e6": "e4 d5 exd5 Qxd5 Nc3 Qe6+ Be2 Nf6 Nf3 c6 O-O",
        "Knight first": "e4 d5 exd5 Nf6 d4 Nxd5 c4 Nb6 Nf3 g6 Nc3"}},
    {"id": "vs-sicilian", "name": "Against the Sicilian", "color": "white", "base": "e4 c5", "idea": "Open the centre with d4 and use the lead in development.", "lines": {
        "Najdorf": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6 Be2 e5 Nb3 Be7 O-O",
        "Accelerated Dragon": "e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 g6 Nc3 Bg7 Be3 Nf6 Bc4",
        "Kan": "e4 c5 Nf3 e6 d4 cxd4 Nxd4 a6 Bd3 Nf6 O-O"}},
    {"id": "vs-french", "name": "Against the French", "color": "white", "base": "e4 e6", "idea": "Push to e5 to gain space, then hold the d4 pawn.", "lines": {
        "Queen to b6": "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 a3 Nh6 b4 cxd4 cxd4",
        "Bishop to d7": "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Bd7 Be2 Nge7 O-O"}},
    {"id": "vs-caro", "name": "Against the Caro-Kann", "color": "white", "base": "e4 c6", "idea": "Push to e5 to gain space and develop calmly behind it.", "lines": {
        "Bishop to f5": "e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 Nd7 O-O Ne7",
        "Early c5": "e4 c6 d4 d5 e5 c5 dxc5 e6 Be3"}},
    {"id": "e5", "name": "1…e5 against 1 e4", "color": "black", "base": "e4 e5", "idea": "Take your share of the centre and develop naturally.", "lines": {
        "Against the Italian": "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O",
        "Against the Ruy Lopez": "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 d6 c3 O-O",
        "Against the Scotch": "e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Nf6 Nc3 Bb4 Nxc6 bxc6 Bd3 d5",
        "Against the Four Knights": "e4 e5 Nf3 Nc6 Nc3 Nf6 Bb5 Bb4 O-O O-O d3 d6",
        "Against the King's Gambit": "e4 e5 f4 d5 exd5 exf4 Nf3 Nf6 Bc4 Nxd5",
        "Against an early queen": "e4 e5 Qh5 Nc6 Bc4 g6 Qf3 Nf6",
        "Against 2 Bc4": "e4 e5 Bc4 Nf6 d3 c6 Nf3 d5"}},
    {"id": "caro-kann", "name": "Caro-Kann Defence", "color": "black", "base": "e4 c6", "idea": "A solid centre, and the light-squared bishop gets out first.", "lines": {
        "Advance": "e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 c5 O-O Nc6",
        "Classical": "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng3 Bg6 h4 h6 Nf3 Nd7",
        "Exchange": "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6 Bf4 Bg4"}},
    {"id": "french", "name": "French Defence", "color": "black", "base": "e4 e6", "idea": "Let White build a centre, then attack it with c5.", "lines": {
        "Advance": "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Be2 cxd4 cxd4 Nh6",
        "Classical": "e4 e6 d4 d5 Nc3 Nf6 Bg5 Be7 e5 Nfd7 Bxe7 Qxe7",
        "Tarrasch": "e4 e6 d4 d5 Nd2 Nf6 e5 Nfd7 Bd3 c5 c3 Nc6",
        "Exchange": "e4 e6 d4 d5 exd5 exd5 Nf3 Nf6 Bd3 Bd6 O-O O-O"}},
    {"id": "sicilian", "name": "Sicilian Defence", "color": "black", "base": "e4 c5", "idea": "Fight for d4 from the side and keep the game unbalanced.", "lines": {
        "Najdorf": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6 Be2 e5 Nb3 Be7",
        "Against 2 c3": "e4 c5 c3 Nf6 e5 Nd5 d4 cxd4 Nf3 Nc6 cxd4 d6",
        "Closed": "e4 c5 Nc3 Nc6 g3 g6 Bg2 Bg7 d3 d6"}},
    {"id": "qgd", "name": "Queen's Gambit Declined", "color": "black", "base": "d4 d5", "idea": "Hold the d5 pawn, castle early, then free the game with c5.", "lines": {
        "Main line": "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6",
        "Exchange": "d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5 Bg5 c6 e3 Be7",
        "Against the London": "d4 d5 Bf4 Nf6 e3 c5 c3 Nc6 Nd2 e6 Ngf3 Bd6"}},
    {"id": "kings-indian", "name": "King's Indian Defence", "color": "black", "base": "d4 Nf6", "idea": "Castle first, then strike at the centre with e5.", "lines": {
        "Classical": "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5 O-O Nc6",
        "Fianchetto": "d4 Nf6 c4 g6 Nf3 Bg7 g3 O-O Bg2 d6 O-O Nbd7",
        "Against the London": "d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Be2 d6"}},
]
MAX_OWN = 60  # moves in a line of your own


def place(board):
    """A position without its move counters, so that other move orders are recognised."""
    return board.epd()


def read_line(san):
    board = chess.Board()
    for move in san.split():
        board.push_san(move)
    return [m.uci() for m in board.move_stack]


def shared(lines):
    """The moves that all these lines begin with."""
    out = []
    for moves in zip(*lines):
        if len(set(moves)) > 1:
            break
        out.append(moves[0])
    return out


def build():
    out = []
    for o in BOOK:
        out.append({k: o[k] for k in ("id", "name", "color", "idea")} | {
            "bases": [read_line(b) for b in (o["base"], *o.get("also", ()))],
            "lines": [{"key": f"{o['id']}/{i}", "name": name, "moves": read_line(san)} for i, (name, san) in enumerate(o["lines"].items())]})
    return out


_built = []


def catalogue(store):
    """The built-in openings, then your own ones grouped by their name."""
    if not _built:
        _built.extend(build())
    own = {}
    for r in store.all("SELECT * FROM lines ORDER BY id"):
        o = own.setdefault((r["opening"], r["color"]), {"id": f"own-{r['id']}", "name": r["opening"], "color": r["color"], "idea": "", "own": True, "lines": []})
        o["lines"].append({"key": f"own/{r['id']}", "name": r["name"], "moves": json.loads(r["moves"]), "row": r["id"]})
    for o in own.values():
        o["bases"] = [shared([x["moves"] for x in o["lines"]])[:4]]
    return _built + list(own.values())


def overview(store):
    today, state = date.today().isoformat(), {r["key"]: r for r in store.all("SELECT * FROM drills")}
    chosen, out, left = json.loads(store.settings().get("openings") or "[]"), [], []
    played = my_games(store)
    for o in catalogue(store):
        lines = [{"key": x["key"], "name": x["name"], "row": x.get("row"), "tries": state.get(x["key"], {}).get("tries", 0),
                  "box": state.get(x["key"], {}).get("box", 0), "due": state.get(x["key"], {}).get("due")} for x in o["lines"]]
        found = [f for g in played if (f := follow(o, g))]
        out.append({k: o.get(k) for k in ("id", "name", "color", "idea", "own")} | {
            "lines": lines, "games": len(found), "chosen": o["id"] in chosen or bool(o.get("own")), "fen": end_of(o["bases"][0])[0], "last": end_of(o["bases"][0])[1], "base": o["bases"][0], "plan": ideas.plan(store, o["id"]),
            "due": sum(bool(x["due"]) and x["due"] <= today for x in lines)})
        if out[-1]["chosen"]:
            left += [f | {"opening": o["name"]} for f in found if f["ply"]]
    left.sort(key=lambda f: (f["date"], f["game"]), reverse=True)
    return {"openings": out, "left": left[:40], "due": due(store), "library": library.about()}


def due(store):
    """Keys of the lines whose day has come."""
    return [r["key"] for r in store.all("SELECT key FROM drills WHERE key NOT LIKE 'end/%' AND key NOT LIKE 'idea/%' AND key NOT LIKE 'trap/%' AND key NOT LIKE 'guard/%' AND due IS NOT NULL AND due<=? ORDER BY due", (date.today().isoformat(),))]


def end_of(moves):
    board = chess.Board()
    for uci in moves:
        board.push_uci(uci)
    return board.fen(), moves[-1] if moves else ""


_games = {}  # opening moves of a game never change; keyed by the game's own key


def my_games(store):
    """The first moves of every game where we know which side was the player's."""
    out = []
    for r in store.all("SELECT id, key, white, black, side, date FROM games WHERE side IN ('white','black') AND status='done'"):
        if r["key"] not in _games:
            pgn = store.all("SELECT pgn FROM games WHERE id=?", (r["id"],))[0]["pgn"]
            game = chess.pgn.read_game(io.StringIO(pgn))
            standard = game.board().fen() == chess.STARTING_FEN
            _games[r["key"]] = [m.uci() for m in game.mainline_moves()][:MAX_OWN] if standard else []
        if _games[r["key"]]:
            out.append(r | {"moves": _games[r["key"]]})
    return out


def follow(opening, game):
    """How far a game stayed in this opening. None if it was another opening.

    "ply" is the move that left the lines (0 when a line was played to its end)."""
    if game["side"] != opening["color"]:
        return None
    if "book" not in opening:
        book, bases = {}, set()
        for line in opening["lines"]:
            board = chess.Board()
            for uci in line["moves"]:
                book.setdefault(place(board), {})[uci] = line["key"]
                board.push_uci(uci)
        for base in opening["bases"]:
            bases.add(place(chess.Board(end_of(base)[0])))
        opening["book"], opening["entry"] = book, bases
    book, board, inside = opening["book"], chess.Board(), False
    out = {"game": game["id"], "white": game["white"], "black": game["black"], "date": game["date"], "color": opening["color"], "ply": 0}
    for i, uci in enumerate(game["moves"]):
        inside = inside or place(board) in opening["entry"]
        known = book.get(place(board))
        if inside and not known:  # the end of a line
            break
        if inside and uci not in known:
            best = next(iter(known))
            return out | {"ply": i + 1, "you": board.turn == (opening["color"] == "white"), "number": board.fullmove_number, "turn": "white" if board.turn else "black",
                          "san": board.san(chess.Move.from_uci(uci)), "book": [board.san(chess.Move.from_uci(m)) for m in known], "line": known[best]}
        board.push_uci(uci)
    inside = inside or place(board) in opening["entry"]
    return out if inside else None


def find(store, key):
    kind, _, rest = key.partition("/")
    if kind in ("trap", "guard"):
        t = traps.find(rest)
        return {"name": "Opening traps", "color": t["color"]}, {"key": key, "name": ideas.words(store)(t["name"]), "moves": traps.line(t), "trap": t}
    if key.startswith("all/"):
        return library.find(key)
    for o in catalogue(store):
        for line in o["lines"]:
            if line["key"] == key:
                return o, line
    raise ValueError("That line no longer exists.")


def drill(store, key):
    """One line, move by move, with the reason for each move."""
    opening, line = find(store, key)
    board, steps = chess.Board(), []
    words = [{"uci": u} for u in line["moves"]]
    story(board, words, len(words))
    for word in words:
        move = chess.Move.from_uci(word["uci"])
        mine = board.turn == (opening["color"] == "white")
        step = {"uci": word["uci"], "san": board.san(move), "color": "white" if board.turn else "black", "number": board.fullmove_number, "mine": mine,
                "before": board.fen(), "text": word["text"], "legal": [m.uci() for m in board.legal_moves] if mine else []}
        board.push(move)
        steps.append(step | {"fen": board.fen()})
    row = store.all("SELECT tries, due FROM drills WHERE key=?", (key,))
    trap, say = line.get("trap"), ideas.words(store)
    more = {"trap": {k: trap[k] for k in ("id", "bad", "sound")} | {"how": say(trap["how"]), "avoid": say(trap["avoid"])}} if trap else {}
    return more | {"key": key, "named": line.get("named", len(steps)), "name": line["name"], "opening": opening["name"], "color": opening["color"], "steps": steps, "tries": row[0]["tries"] if row else 0}


def result(store, key, right):
    """Without a mistake the line waits longer, otherwise it comes back tomorrow."""
    find(store, key)
    return keep(store, key, right)


def keep(store, key, right):
    """Note an answer and when to ask again."""
    today = date.today()
    with store.lock:
        store.run("INSERT OR IGNORE INTO drills(key) VALUES(?)", (key,))
        row = store.all("SELECT * FROM drills WHERE key=?", (key,))[0]
        if right and row["tries"] and row["due"] and row["due"] > today.isoformat():
            return {"due": row["due"]}  # early practice does not stretch the waiting time
        box = min(row["box"] + 1, len(DAYS) - 1) if right else 0
        when = (today + timedelta(days=DAYS[box])).isoformat()
        store.run("UPDATE drills SET tries=tries+1, right=right+?, box=?, due=?, last=? WHERE key=?", (int(right), box, when, today.isoformat(), key))
    return {"due": when}


def choose(store, opening_id, on):
    if opening_id not in [o["id"] for o in catalogue(store)]:
        raise ValueError("That line no longer exists.")
    chosen = [x for x in json.loads(store.settings().get("openings") or "[]") if x != opening_id]
    store.set_setting("openings", json.dumps(chosen + [opening_id] if on else chosen))


def add(store, opening, name, color, moves):
    """Keep a line of your own, for example from the analysis board."""
    opening, name = (re.sub(r"\s+", " ", str(t or "")).strip()[:60] for t in (opening, name))
    if not opening:
        raise ValueError("Give the opening a name.")
    if color not in ("white", "black"):
        raise ValueError("Choose a side.")
    if not isinstance(moves, list) or not 2 <= len(moves) <= MAX_OWN:
        raise ValueError(f"A line needs 2 to {MAX_OWN} moves.")
    board = chess.Board()
    for uci in moves:
        try:
            move = chess.Move.from_uci(str(uci))
        except ValueError:
            raise ValueError("That move is not possible here.") from None
        if move not in board.legal_moves:
            raise ValueError("A line must start from the usual starting position.")
        board.push(move)
    data = json.dumps([m.uci() for m in board.move_stack])
    if store.all("SELECT 1 FROM lines WHERE opening=? AND color=? AND moves=?", (opening, color, data)):
        raise ValueError("You already have this line.")
    n = store.all("SELECT COUNT(*) n FROM lines WHERE opening=? AND color=?", (opening, color))[0]["n"]
    return store.run("INSERT INTO lines(opening, name, color, moves) VALUES(?,?,?,?)", (opening, name or f"Line {n + 1}", color, data)).lastrowid


def remove(store, row_id):
    store.run("DELETE FROM drills WHERE key=?", (f"own/{row_id}",))
    store.run("DELETE FROM lines WHERE id=?", (row_id,))
