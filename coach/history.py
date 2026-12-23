"""What was played and solved here: every game against Stockfish, every puzzle answer and every puzzle run."""
import json
import re
from datetime import datetime

PAGE = 48


def now():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def keep_game(store, key, board, start, state, body, base):
    """Save this game against Stockfish or between two people, from your first move on. `key` is the page's own name for the game."""
    if not re.fullmatch(r"[\w-]{6,40}", str(key or "")):
        return
    you = body["color"] == "white"
    base = base if type(base) is int and 0 <= base <= len(board.move_stack) else 0
    names = body.get("names")  # only two people at one board have names
    if not any(names or (i % 2 == 0) == (board.root().turn == you) for i in range(base, len(board.move_stack))):
        return
    over, resigned = state["over"], int(body.get("resigned") or 0)
    result = over["result"] if over else ("0-1" if you else "1-0") if resigned else "*"
    flag = body.get("flag") if body.get("flag") in ("white", "black") else None
    moves, times, clock = json.dumps(state["moves"]), json.dumps(body.get("times") or []), json.dumps(body.get("clock"))
    with store.lock:
        old = store.all("SELECT moves, result FROM matches WHERE key=?", (key,))
        if old and (old[0]["moves"], old[0]["result"]) == (moves, result):  # only looked at again
            store.run("UPDATE matches SET times=?, clock=?, level=?, names=? WHERE key=?", (times, clock, body["level"], json.dumps(names), key))
            return
        store.run("INSERT OR IGNORE INTO matches(key, start, color, base, created) VALUES(?,?,?,?,?)", (key, start, body["color"], base, now()))
        store.run("UPDATE matches SET moves=?, times=?, clock=?, level=?, flag=?, resigned=?, result=?, reason=?, fen=?, updated=?, names=?, "
                  "game_id=NULL WHERE key=?",
                  (moves, times, clock, body["level"], flag, resigned, result, over["text"] if over else "You resigned." if resigned else "",
                   board.fen(), now(), json.dumps(names), key))


def games(store):
    rows = store.all("SELECT * FROM matches WHERE moves IS NOT NULL ORDER BY updated DESC, id DESC")
    for r in rows:
        for k in ("moves", "times", "clock", "names"):
            r[k] = json.loads(r[k]) if r[k] else None
    return rows


def puzzles(store, show="", before=None):
    """The latest answers with their positions, newest first; `before` continues the list."""
    where, args = ["1"], []
    if show in ("solved", "missed"):
        where.append("a.right=?")
        args.append(int(show == "solved"))
    if type(before) is int:
        where.append("a.rowid<?")
        args.append(before)
    rows = store.all("SELECT a.rowid id, a.day, a.at, a.key, a.theme, a.right, a.seconds, a.mode, p.data FROM answers a "
                     f"LEFT JOIN practice p ON p.key=a.key WHERE {' AND '.join(where)} ORDER BY a.rowid DESC LIMIT {PAGE + 1}", args)
    for r in rows[:PAGE]:
        data = r.pop("data")
        if data:
            p = json.loads(data)
            r |= {"puzzle": p["id"], "fen": p["fen"], "last": p["last"], "rating": p["rating"]}
        elif m := re.fullmatch(r"game:(\d+):(\d+)", r["key"] or ""):
            r |= own(store, int(m[1]), int(m[2]))
    total = store.all("SELECT COUNT(*) total, COALESCE(SUM(right),0) solved, COALESCE(SUM(seconds),0) seconds FROM answers")[0]
    return {"items": rows[:PAGE], "more": len(rows) > PAGE, **total,
            "runs": store.all("SELECT * FROM runs ORDER BY id DESC LIMIT 12") if before is None else []}


def own(store, game_id, ply):
    """The position before one of the player's own mistakes."""
    row = store.all("SELECT m.id mistake, m.cls, m.san, g.white, g.black, "
                    "CASE m.ply WHEN 1 THEN json_extract(g.analysis,'$.start.fen') ELSE json_extract(g.analysis,'$.plies['||(m.ply-2)||'].fen') END fen, "
                    "CASE m.ply WHEN 1 THEN '' ELSE json_extract(g.analysis,'$.plies['||(m.ply-2)||'].uci') END last "
                    "FROM mistakes m JOIN games g ON g.id=m.game_id WHERE m.game_id=? AND m.ply=?", (game_id, ply))
    return row[0] if row else {}
