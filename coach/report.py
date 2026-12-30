"""The big picture over all analysed games: progress, phases, colours, time and causes, and one thing to work on."""
import io
import json
import re
from datetime import date, timedelta

import chess
import chess.pgn

from .motifs import times
from .practice import ANGLES

OPENING_MOVES = 10
SPEEDS = [("Under 5 seconds", 0, 5), ("5 to 15 seconds", 5, 15), ("15 to 30 seconds", 15, 30), ("Over 30 seconds", 30, None)]
VAGUE = {"Positional"}  # says too little to be the thing to work on
ENOUGH = 40  # moves on each side of a comparison before it is worth telling


def phase(fen, number):
    """Few pieces left is an endgame, wherever it happens; otherwise the first ten moves are the opening."""
    if len(re.findall("[qrbnQRBN]", fen.split(" ")[0])) <= 6:
        return "Endgame"
    return "Opening" if number <= OPENING_MOVES else "Middlegame"


_digests = {}


def digest(store, row):
    """Your moves of one game, boiled down. Kept in memory until the game is analysed again."""
    key = (str(store.path), row["id"], row["stamp"], row["side"])
    if key not in _digests:
        full = store.all("SELECT pgn, analysis FROM games WHERE id=?", (row["id"],))[0]
        analysis, parsed = json.loads(full["analysis"]), chess.pgn.read_game(io.StringIO(full["pgn"]))
        moves, before = [], analysis["start"]["fen"]
        for ply, (spent, _) in zip(analysis["plies"], times(parsed)):
            if ply["color"] == row["side"]:
                why = ply.get("why")
                moves.append({"phase": phase(before, ply["number"]), "number": ply["number"], "bad": ply["cls"] in ("mistake", "blunder"), "accuracy": ply["accuracy"], "spent": spent,
                              "theme": why["theme"] if why else None, "lost": max(0, why["chance"][0] - why["chance"][1]) if why else 0,
                              "slip": {k: ply[k] for k in ("ply", "number", "san", "uci", "fen", "cls")}})
            before = ply["fen"]
        _digests[key] = {"moves": moves}
    return _digests[key]


def opening(headers):
    name = headers.get("Opening", "")
    if not name:
        page = headers.get("ECOUrl", "").rpartition("/openings/")[2]
        name = " ".join(re.split(r"-\d", page)[0].split("-")[:3])
    return name.split(":")[0].split(",")[0].strip().strip("?")


def outcome(side, result):
    if result == "1/2-1/2":
        return "draw"
    return None if result not in ("1-0", "0-1") else "won" if (result == "1-0") == (side == "white") else "lost"


def tally(moves):
    return {"moves": len(moves), "bad": sum(m["bad"] for m in moves), "accuracy": mean([m["accuracy"] for m in moves])}


def mean(values):
    return round(sum(values) / len(values), 1) if values else None


def record(games):
    return {"games": len(games), **{how: sum(g["how"] == how for g in games) for how in ("won", "draw", "lost")},
            "accuracy": mean([g["accuracy"] for g in games if g.get("accuracy") is not None])}


def rate(part):
    return part["bad"] / part["moves"] if part["moves"] else 0


POOLS = [("Bullet", 0, 180), ("Blitz", 180, 480), ("Rapid", 480, 1500), ("Classical", 1500, None)]


def speed(control):
    """The kind of game, counted like Lichess does: start time plus 40 increments."""
    m = re.fullmatch(r"(\d+)(?:\+(\d+))?", control or "")
    if not m:
        return "Correspondence" if "/" in (control or "") else ""
    seconds = int(m[1]) + 40 * int(m[2] or 0)
    return next(name for name, low, high in POOLS if high is None or seconds < high)


_facts = {}


def facts(store, row):
    """What the PGN says about a game, whether it is analysed or not."""
    key = (row["key"], row["side"])
    if key not in _facts:
        game = chess.pgn.read_game(io.StringIO(store.all("SELECT pgn FROM games WHERE id=?", (row["id"],))[0]["pgn"]))
        h, me = game.headers, row["side"].capitalize()
        other = "Black" if me == "White" else "White"
        rating = re.fullmatch(r"(\d{3,4})\??", h.get(f"{me}Elo", ""))
        site = "chess.com" if "chess.com" in (h.get("Site", "") + h.get("Link", "")).lower() else "Lichess" if "lichess" in h.get("Site", "").lower() else ""
        name = h.get(other, "")
        machine = "BOT" in (h.get("WhiteTitle"), h.get("BlackTitle")) or bool(re.match(r"stockfish|lichess ai|computer", name, re.I))
        _facts[key] = {"speed": speed(h.get("TimeControl")), "rating": int(rating[1]) if rating else None, "site": site, "machine": machine, "opponent": name,
                       "opening": opening(h), "ending": ending(game, h)}
    return _facts[key]


def ending(game, headers):
    if headers.get("Result") == "1/2-1/2":
        return "Draw"
    board, said = game.end().board(), headers.get("Termination", "").lower()
    if board.is_checkmate():
        return "Checkmate"
    if "time" in said:
        return "Out of time"
    if "abandon" in said:
        return "Left the game"
    return "Resignation" if said else ""


def report(store, last=None, speed="", color="", against="", days=None):
    rows = store.all("SELECT id, key, white, black, side, result, date, status, level, length(analysis)||':'||length(pgn)||':'||level||':'||COALESCE(json_extract(analysis,'$.plies[#-1].cp'),'') stamp, "
                     "analysis IS NOT NULL analysed FROM games ORDER BY replace(date,'?','0'), id")
    every = [r for r in rows if r["side"] in ("white", "black")]
    skipped = len(rows) - len(every)
    since = (date.today() - timedelta(days=days)).isoformat().replace("-", ".") if type(days) is int and 0 < days < 40000 else ""
    every = [r | facts(store, r) | {"how": outcome(r["side"], r["result"])} for r in every]
    speeds_seen = [name for name in ("Bullet", "Blitz", "Rapid", "Classical", "Correspondence") if any(r["speed"] == name for r in every)]
    every = [r for r in every if (not speed or r["speed"] == speed) and (not color or r["side"] == color) and (r["date"] or "").replace("?", "0") >= since
             and (not against or r["machine"] == (against == "machine"))]
    if type(last) is int and last > 0:
        every = every[-last:]
    games = [r for r in every if r["analysed"] and r["status"] == "done"]
    for g in games:
        g |= digest(store, g)
        g |= {"accuracy": mean([m["accuracy"] for m in g["moves"]])}
    games = [g for g in games if g["moves"]]
    moves = [m for g in games for m in g["moves"]]
    phases = [{"name": p} | tally([m for m in moves if m["phase"] == p]) for p in ("Opening", "Middlegame", "Endgame")]
    timed = [m for m in moves if m["spent"] is not None and m["number"] > 5]  # the first moves are quick for everybody
    speeds = [{"name": name} | tally([m for m in timed if low <= m["spent"] and (high is None or m["spent"] < high)]) for name, low, high in SPEEDS] if timed else []
    causes = {}
    for m in moves:
        if m["theme"]:
            c = causes.setdefault(m["theme"], {"theme": m["theme"], "count": 0, "lost": 0})
            c["count"] += 1
            c["lost"] += m["lost"]
    causes = sorted(causes.values(), key=lambda c: -c["lost"])

    def split(field, limit=12):
        parts = {}
        for g in every:
            if g[field]:
                parts.setdefault(g[field], []).append(g)
        return sorted(({"name": n} | record(x) for n, x in parts.items()), key=lambda o: -o["games"])[:limit]
    names, ratings, ends = {}, {}, {}
    for g in every:
        if g["opening"]:
            names.setdefault((g["opening"], g["side"]), []).append(g)
        if g["rating"] and g["speed"]:
            ratings.setdefault(f"{g['site']} {g['speed']}".strip(), []).append({"id": g["id"], "date": g["date"], "rating": g["rating"]})
        if g["ending"] and g["how"]:
            ends.setdefault((g["how"], g["ending"]), []).append(g)
    finished = [g for g in every if g["how"]]
    points = sum({"won": 1, "draw": 0.5, "lost": 0}[g["how"]] for g in finished)
    todo = [g["id"] for g in every if not g["analysed"] and g["status"] in ("stopped", "error")]
    pace = store.settings().get("pace")
    slips = [{"game": g["id"], "white": g["white"], "black": g["black"], "date": g["date"], "color": g["side"]} | m["slip"] for g in reversed(games) for m in reversed(g["moves"]) if m["bad"]]
    return {**record(every), "analysed": len(games), "skipped": skipped, "score": round(100 * points / len(finished)) if finished else None, "speeds_seen": speeds_seen,
            "todo": todo, "waiting": sum(g["status"] in ("waiting", "running") for g in every), "minutes": round(len(todo) * float(pace) / 60) if pace and todo else None,
            "ratings": sorted(({"name": n, "points": p} for n, p in ratings.items()), key=lambda r: -len(r["points"])),
            "form": [{k: g[k] for k in ("id", "white", "black", "date", "how", "opponent")} for g in finished[-20:]], "slips": slips[:5], "slip_count": len(slips),
            "kinds": split("speed"), "opponents": split("opponent"), "endings": [{"how": how, "name": name, "count": len(x)} for (how, name), x in sorted(ends.items(), key=lambda e: -len(e[1]))],
            "causes": [c | {"lost": round(c["lost"])} for c in causes[:8]], "phases": phases, "speeds": speeds,
            "trend": [{"id": g["id"], "white": g["white"], "black": g["black"], "date": g["date"], "accuracy": g["accuracy"], "how": g["how"]} for g in games],
            "colors": [{"color": c} | record([g for g in every if g["side"] == c]) for c in ("white", "black")],
            "openings": sorted(({"name": n, "color": c} | record(list_) for (n, c), list_ in names.items()), key=lambda o: -o["games"])[:20],
            "focus": focus(causes), "notes": notes(games, phases, timed)}


def focus(causes):
    """The cause that cost the most winning chances, and whether there are puzzles for it."""
    clear = [c for c in causes if c["theme"] not in VAGUE and c["count"] > 1]
    if not clear:
        return None
    top = clear[0]
    return {"theme": top["theme"], "count": top["count"], "share": round(100 * top["lost"] / (sum(c["lost"] for c in causes) or 1)), "puzzles": top["theme"] in ANGLES}


def notes(games, phases, timed):
    """Differences that are large, and rest on enough moves, in sentences."""
    out, usable = [], [p for p in phases if p["moves"] >= ENOUGH]
    if len(usable) > 1:
        worst, best = max(usable, key=rate), min(usable, key=rate)
        if rate(worst) >= 1.4 * rate(best) and rate(worst) - rate(best) >= 0.03:
            out.append(f"Most mistakes per move come in the {worst['name'].lower()}: {round(100 * rate(worst))} in 100 moves, against {round(100 * rate(best))} in the {best['name'].lower()}.")
    quick, slow = tally([m for m in timed if m["spent"] < 5]), tally([m for m in timed if m["spent"] >= 5])
    if min(quick["moves"], slow["moves"]) >= ENOUGH:
        a, b = round(100 * rate(quick)), round(100 * rate(slow))
        if a >= 1.3 * b and a - b >= 3:
            out.append(f"Haste costs you: {a} in 100 moves played within 5 seconds are mistakes, against {b} in 100 slower ones.")
        elif b >= 1.3 * a and b - a >= 3:
            out.append(f"Haste is not the problem: {a} in 100 moves played within 5 seconds are mistakes, against {b} in 100 slower ones. You often think longest where it is hardest.")
    white, black = ([g["accuracy"] for g in games if g["side"] == c] for c in ("white", "black"))
    if min(len(white), len(black)) >= 8 and abs(mean(white) - mean(black)) >= 3:
        better = "White" if mean(white) > mean(black) else "Black"
        out.append(f"You play more accurately as {better}: {max(mean(white), mean(black))}% against {min(mean(white), mean(black))}%.")
    accuracy = [g["accuracy"] for g in games]
    if len(accuracy) >= 20:
        half = len(accuracy) // 2
        early, late = mean(accuracy[:half]), mean(accuracy[half:])
        if abs(late - early) >= 2:
            out.append(f"Your accuracy went {'up' if late > early else 'down'}: from {early}% in the first half of these games to {late}% in the second.")
    return out
