"""What you have learned so far, from every kind of lesson, and how far each part of Learn is."""
import json
from datetime import date

import chess

from . import endgames, ideas, library, openings, traps

PARTS = ("opening", "traps", "middle", "ending")


def show(store, key, say):
    """What to write about one learned thing; None when it no longer exists."""
    kind, _, rest = key.partition("/")
    try:
        if kind == "idea":
            x = ideas.find(*rest.split("/", 1))
            board = ideas.stand(x["quiz"][0][0])
            return {"kind": "idea", "part": x["part"], "name": say(x["name"]), "of": "Lesson", "fen": board.fen(), "last": ideas.last(board), "color": "white" if board.turn else "black"}
        if kind in ("trap", "guard"):
            t = traps.find(rest)
            board = traps.stand(t, t["bad"] + 1 if kind == "trap" else t["guard"])
            other = "black" if t["color"] == "white" else "white"
            return {"kind": kind, "part": "traps", "name": say(t["name"]), "of": "Trap" if kind == "trap" else "Avoid the trap", "fen": board.fen(),
                    "last": board.peek().uci() if board.move_stack else "", "color": t["color"] if kind == "trap" else other}
        if kind == "end":
            t = endgames.BY_ID[rest]
            return {"kind": "end", "part": "ending", "name": t["name"], "of": "Endgame drill", "fen": t["fen"], "last": "", "color": t["color"]}
        opening, line = openings.find(store, key)
        fen, last = openings.end_of(line["moves"])
        return {"kind": "line", "part": "opening", "name": line["name"] or "Main line", "of": opening["name"], "fen": fen, "last": last, "color": opening["color"]}
    except (KeyError, ValueError, TypeError):  # a line that was deleted, or openings that are not downloaded any more
        return None


def items(store):
    """Everything practised at least once, what is due first and the shakiest before the others."""
    say, now, out = ideas.words(store), date.today().isoformat(), []
    for r in store.all("SELECT * FROM drills WHERE tries>0"):
        if x := show(store, r["key"], say):
            out.append(x | {"key": r["key"], "tries": r["tries"], "right": r["right"], "box": r["box"], "due": r["due"], "now": bool(r["due"]) and r["due"] <= now})
    return sorted(out, key=lambda x: (not x["now"], x["box"], x["due"] or ""))


def due(store):
    return [x["key"] for x in items(store) if x["now"]]


def overview(store):
    """The start page of Learn: what is done in each part, and the next lesson in each."""
    say, rows = ideas.words(store), {r["key"]: r["box"] for r in store.all("SELECT key, box FROM drills")}
    known = lambda keys: sum(bool(rows.get(k)) for k in keys)
    lessons = {p: ideas.overview(store, p) for p in ideas.PARTS}
    parts = []
    for part in PARTS:
        if part == "traps":
            keys = [f"trap/{t['id']}" for t in traps.TRAPS]
            parts.append({"id": part, "bars": [{"of": "traps", "done": known(keys), "all": len(keys)}]})
            continue
        bars = [{"of": "lessons", "done": sum(bool(x["box"]) for x in lessons[part]), "all": len(lessons[part])}]
        if part == "opening":
            chosen = json.loads(store.settings().get("openings") or "[]")
            lines = [x["key"] for o in openings.catalogue(store) if o["id"] in chosen or o.get("own") for x in o["lines"]]
            if lines:
                bars.append({"of": "lines of your openings", "done": known(lines), "all": len(lines)})
        if part == "ending":
            bars.append({"of": "drills", "done": known([f"end/{t['id']}" for t in endgames.TOPICS]), "all": len(endgames.TOPICS)})
        parts.append({"id": part, "bars": bars})
    following = []
    for part in ("opening", "middle", "ending"):
        if x := next((x for x in lessons[part] if not x["box"]), None):
            following.append({"kind": "idea", "part": part} | {k: x[k] for k in ("id", "name", "about", "level", "fen", "last", "color")})
    if t := next((t for t in traps.TRAPS if not rows.get(f"trap/{t['id']}")), None):
        board = traps.stand(t, t["bad"] + 1)
        following.insert(1, {"kind": "trap", "part": "traps", "id": t["id"], "name": say(t["name"]), "about": say(t["how"]), "level": t["level"], "fen": board.fen(), "last": board.peek().uci(), "color": t["color"]})
    guards = [{"id": t["id"], "name": say(t["name"]), "level": t["level"]} | traps.victim(t) for t in traps.after([{"key": k, "box": b} for k, b in rows.items()], 4)]
    keys = [f"guard/{t['id']}" for t in traps.TRAPS]
    done = items(store)
    return {"guards": guards, "guarded": {"of": "traps", "done": known(keys), "all": len(keys)}, "parts": parts, "next": following, "learned": len(done), "due": sum(x["now"] for x in done)}
