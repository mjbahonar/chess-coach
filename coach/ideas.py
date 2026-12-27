"""Guided lessons for opening, middlegame and endgame: shown move by move, then asked, and repeated after some days."""
from datetime import date

import chess

from .ideas_book import LESSONS as FIRST, PLANS
from .ideas_more import ASK, MORE, TEACH
from .practice import describe

PARTS = {"opening": "Opening", "middle": "Middlegame", "ending": "Endgame"}  # the names the report uses
LEVELS = ["Easy", "Medium", "Hard"]
LESSONS = sorted([x | {"quiz": x["quiz"] + ASK.get(f"{x['part']}/{x['id']}", [])} for x in FIRST] + MORE, key=lambda x: LEVELS.index(x["level"]))
THEMES = {t for x in LESSONS for t in x["themes"]}
BY_ID = {(x["part"], x["id"]): x for x in LESSONS}


def key(x):
    return f"idea/{x['part']}/{x['id']}"


def words(store):
    """Every text is there in both languages; this picks the one that is switched on."""
    i = 1 if store.settings().get("lang") == "fa" else 0
    return lambda pair: pair[i]


def stand(text):
    """A position given as a FEN or as the moves from the start."""
    if "/" in text:
        return chess.Board(text)
    board = chess.Board()
    for san in text.split():
        board.push_san(san)
    return board


def played(board, sans):
    """Push the moves; [{uci, san, fen}]"""
    out = []
    for san in sans.split():
        move = board.parse_san(san)
        out.append({"uci": move.uci(), "san": board.san(move)})
        board.push(move)
        out[-1]["fen"] = board.fen()
    return out


def fen_after(board, move):
    out = board.copy(stack=False)
    out.push(move)
    return out.fen()


def last(board):
    return board.peek().uci() if board.move_stack else ""


def overview(store, part):
    say, rows = words(store), {r["key"]: r for r in store.all("SELECT * FROM drills WHERE key LIKE 'idea/%'")}
    out = []
    for x in LESSONS:
        if x["part"] == part:
            board = stand(x["quiz"][0][0])
            row = rows.get(key(x), {})
            out.append({"id": x["id"], "level": x["level"], "name": say(x["name"]), "about": say(x["about"]), "fen": board.fen(), "last": last(board),
                        "color": "white" if board.turn else "black", "themes": x["themes"], "questions": len(x["quiz"]), **{k: row.get(k) for k in ("tries", "box", "due")}})
    return out


def names(store):
    """{"middle/fork": "Double attack"}, for the links from a mistake to its lesson."""
    return {f"{x['part']}/{x['id']}": words(store)(x["name"]) for x in LESSONS}


def due(store, part):
    return store.all("SELECT COUNT(*) n FROM drills WHERE key LIKE ? AND due IS NOT NULL AND due<=?", (f"idea/{part}/%", date.today().isoformat()))[0]["n"]


def find(part, lesson_id):
    if (part, lesson_id) not in BY_ID:
        raise ValueError("That lesson is not in the list.")
    return BY_ID[part, lesson_id]


def lesson(store, part, lesson_id):
    x, say, board, steps = find(part, lesson_id), words(store), chess.Board(), []
    asked = "white" if stand(x["quiz"][0][0]).turn else "black"
    view = asked  # whose side the board is seen from
    for place, moves, text, arrows in x["steps"]:
        if place:
            board = stand(place)
            view = ("white" if board.turn else "black") if "/" in place else asked
        start = {"fen": board.fen(), "last": last(board)}
        steps.append(start | {"new": bool(place), "color": view, "moves": played(board, moves), "text": say(text), "arrows": arrows.split()})
    quiz = []
    for place, right, task, why, then in x["quiz"]:
        board = stand(place)
        moves = [board.parse_san(m) for m in right.split()]
        after = board.copy()
        after.push(moves[0])
        quiz.append(describe(board) | {"last": last(board), "color": "white" if board.turn else "black", "task": say(task), "why": say(why),
                                       "right": {m.uci(): fen_after(board, m) for m in moves}, "san": board.san(moves[0]), "then": played(after, then)})
    row = [y for y in LESSONS if y["part"] == part]
    after = row[(row.index(x) + 1) % len(row)]
    hello, slip = TEACH[f"{part}/{x['id']}"]
    return {"part": part, "hello": say(hello), "slip": say(slip), "next": {"id": after["id"], "name": say(after["name"])}, "id": x["id"], "name": say(x["name"]), "about": say(x["about"]), "remember": say(x["remember"]), "themes": x["themes"],
            "steps": steps, "quiz": quiz}


def result(store, part, lesson_id, right):
    from .openings import keep  # here, because openings shows the plans from this file
    return keep(store, key(find(part, lesson_id)), right)


def plan(store, opening_id):
    return [words(store)(p) for p in PLANS.get(opening_id, [])]
