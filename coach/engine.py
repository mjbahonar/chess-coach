"""Runs Stockfish over a game and grades each move."""
import glob
import io
import math
import os
import shutil
from pathlib import Path

import chess
import chess.engine
import chess.pgn

from . import paths, ranks
from .explain import explain

LEVELS = {"quick": 150_000, "normal": 500_000, "deep": 2_000_000}  # nodes per position
LINE_LENGTH = 8
NAGS = {"inaccuracy": chess.pgn.NAG_DUBIOUS_MOVE, "mistake": chess.pgn.NAG_MISTAKE,
        "blunder": chess.pgn.NAG_BLUNDER}


def find_engine():
    """The address given in Settings, then STOCKFISH_PATH, then ./downloads/stockfish, then PATH, then the usual Windows folder."""
    chosen = paths.address("engine")
    if chosen and chosen.is_file():
        return str(chosen)
    env = os.environ.get("STOCKFISH_PATH")
    if env and Path(env).is_file():
        return env
    for hit in sorted(glob.glob(str(paths.ENGINE / "**" / "stockfish*"), recursive=True)):
        if Path(hit).is_file() and not hit.endswith((".part", ".zip")) and (os.name != "nt" or hit.lower().endswith(".exe")):
            return hit
    if shutil.which("stockfish"):
        return shutil.which("stockfish")
    for base in (os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        hits = sorted(glob.glob(os.path.join(base, "stockfish", "stockfish*.exe"))) if base else []
        if hits:
            return hits[0]
    return None


def open_engine():
    path = find_engine()
    if not path:
        raise RuntimeError("Stockfish was not found. Open Settings to download it.")
    engine = chess.engine.SimpleEngine.popen_uci(path)
    engine.configure({"Threads": max(1, min(4, (os.cpu_count() or 2) // 2)), "Hash": 128})
    return engine


_names = {}


def engine_name(path):
    """What the program calls itself, e.g. "Stockfish 17.1". None if it does not start."""
    key = (path, os.path.getmtime(path))
    if key not in _names:
        try:
            with chess.engine.SimpleEngine.popen_uci(path) as engine:
                _names[key] = engine.id.get("name", "Unknown engine")
        except (OSError, chess.engine.EngineError, TimeoutError):
            return None
    return _names[key]


def win_percent(cp):
    """Winning chances from centipawns (the formula Lichess publishes)."""
    cp = max(-1000, min(1000, cp))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def move_accuracy(drop):
    return max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * max(0, drop)) - 3.1669))


def grade(drop, is_best):
    if is_best:
        return "best"
    if drop >= 15:
        return "blunder"
    if drop >= 10:
        return "mistake"
    if drop >= 5:
        return "inaccuracy"
    return "good"


def read_games(text, skip_bad=False):
    """Parse PGN text. Raises ValueError with a readable message.

    With skip_bad, unusable games (variants, aborted games) are left out instead."""
    games, stream = [], io.StringIO(text.replace("\ufeff", "").strip())
    while (game := chess.pgn.read_game(stream)) is not None:
        start = game.board()
        skips = any(not move for move in game.mainline_moves())  # a "move" that only passes the turn
        if skip_bad and (game.errors or type(start) is not chess.Board or start.chess960 or not start.is_valid() or not game.next() or skips):
            continue
        label = f"Game {len(games) + 1}"
        if game.errors:
            raise ValueError(f"{label} contains a move that could not be read: {game.errors[0]}")
        if type(start) is not chess.Board or start.chess960:
            raise ValueError(f"{label} is a chess variant; only standard chess is supported.")
        if not start.is_valid():
            raise ValueError(f"{label} starts from an invalid position.")
        if skips:
            raise ValueError(f"{label} contains a move that could not be read: --")
        if not game.next():
            raise ValueError(f"{label} has no moves. Paste the full PGN, including the move list.")
        games.append(game)
    if not games:
        raise ValueError("No game found. Paste the PGN text of a game.")
    return games


def evaluate(engine, board, nodes, game_key, only=None):
    """`only`: look at these moves and no others. -> (white centipawns, white mate or None, principal variation)"""
    if board.is_checkmate():
        return (-1000 if board.turn else 1000), 0, []
    if board.is_stalemate() or board.is_insufficient_material():
        return 0, None, []
    # Stockfish also reports half-finished results (bounds) with cut-off lines.
    # Keep the last complete one.
    info = last = None
    with engine.analysis(board, chess.engine.Limit(nodes=nodes), game=game_key, root_moves=only) as search:
        for item in search:
            if "score" in item and item.get("pv"):
                last = item
                if not item.get("lowerbound") and not item.get("upperbound"):
                    info = item
    info = info or last
    if info is None:
        raise RuntimeError("Stockfish returned no evaluation.")
    score = info["score"].white()
    mate = score.mate()
    cp = (1000 if mate > 0 else -1000) if mate is not None else score.score()
    return cp, mate, list(info.get("pv", []))


def without(engine, board, move):
    """White's winning chance if this move were not possible."""
    others = [m for m in board.legal_moves if m != move]
    return win_percent(evaluate(engine, board, LEVELS["quick"], object(), others)[0])


def judge(fen, uci, best=None):
    """Is this move about as good as the best one? If not, `why` explains it without naming the best move.

    Without `best`, Stockfish looks for it first."""
    board = chess.Board(fen)
    move = chess.Move.from_uci(uci)
    if move not in board.legal_moves:
        raise ValueError("That move is not possible here.")
    best = chess.Move.from_uci(best) if best else best_move(board)
    if best not in board.legal_moves:
        raise ValueError("That move is not possible here.")
    san, best_san, sign = board.san(move), board.san(best), 1 if board.turn else -1
    after = board.copy(stack=False)
    after.push(move)
    out = {"right": True, "san": san, "fen": after.fen()}
    if move == best:
        return out
    good = board.copy(stack=False)
    good.push(best)
    nodes, key = LEVELS["normal"], object()
    with open_engine() as engine:
        (cp0, mate0, line), (cp1, mate1, answer) = evaluate(engine, good, nodes, key), evaluate(engine, after, nodes, key)
        win0, win1 = win_percent(cp0 * sign), win_percent(cp1 * sign)
        if win0 - win1 < 5:  # the same limit as an inaccuracy
            return out
        if answer:
            answer = extend_line(engine, after, answer, nodes, key)
    if mate0 is not None:  # counted before the best move instead of after it
        mate0 = 1 if mate0 == 0 else mate0 * sign + (mate0 * sign > 0)
    why = explain(board, move, [best, *line][:LINE_LENGTH], answer[:LINE_LENGTH], mate0,
                  mate1 * sign if mate1 is not None else None, win0, win1)
    return out | {"right": False, "why": spoiler_free(why, best_san) | {
        "san": san, "cls": grade(win0 - win1, False), "line": line_json(after, answer)}}


def best_move(board):
    with open_engine() as engine:
        return evaluate(engine, board, LEVELS["normal"], object())[2][0]


def best_lines(board, count=3):
    """The best few moves with how each continues, best first."""
    if board.is_game_over():
        return []
    found = {}
    with open_engine() as engine:
        with engine.analysis(board, chess.engine.Limit(nodes=LEVELS["normal"]), multipv=min(count, board.legal_moves.count())) as search:
            for item in search:  # keep complete results only, see evaluate()
                if item.get("pv") and "score" in item and (item.get("multipv", 1) not in found or not (item.get("lowerbound") or item.get("upperbound"))):
                    found[item.get("multipv", 1)] = item
    out = []
    for item in sorted(found.values(), key=lambda x: x["score"].relative, reverse=True):  # the last complete answers can be from different depths
        score = item["score"].white()
        mate = score.mate()
        cp = (1000 if mate > 0 else -1000) if mate is not None else score.score()
        out.append({"cp": cp, "mate": mate, "win": round(win_percent(cp), 1), "line": line_json(board, item["pv"])})
    if not out:
        raise RuntimeError("Stockfish returned no evaluation.")
    return out


def standings(boards, before=None):
    """Quick evaluations of positions that follow each other, for the chart shown while playing.

    `before` is White's winning chance ahead of the first one, to tell how good the move between them was."""
    out = []
    with open_engine() as engine:
        for board in boards:
            cp, mate, _ = evaluate(engine, board, LEVELS["quick"], object())
            win = round(win_percent(cp), 1)
            drop = 0 if before is None else (win - before) * (1 if board.turn else -1)  # the side that just moved
            out.append({"fen": board.fen(), "cp": cp, "mate": mate, "win": win, "cls": grade(drop, False)})
            before = win
    return out


def spoiler_free(why, best_san):
    """The reasons, leaving out any sentence that gives the solution away."""
    return {"title": why["title"], "theme": why["theme"], "chance": why["chance"],
            "text": "" if best_san in why["text"] else why["text"],
            "points": [p for p in why["points"] if best_san not in p]}


def extend_line(engine, board, moves, nodes, game_key):
    """Continue a short line so the explanation can see how it ends."""
    moves = list(moves)
    for _ in range(4):
        if len(moves) >= LINE_LENGTH:
            break
        b = board.copy(stack=False)
        for move in moves:
            b.push(move)
        more = evaluate(engine, b, nodes // 3, game_key)[2]
        if not more:
            break
        moves += more
    return moves


def line_json(board, moves):
    b, out = board.copy(stack=False), []
    for move in moves[:LINE_LENGTH]:
        san = b.san(move)
        number = f"{b.fullmove_number}." if b.turn else (f"{b.fullmove_number}..." if not out else "")
        b.push(move)
        out.append({"san": san, "num": number, "uci": move.uci(), "fen": b.fen()})
    return out


def explain_ply(before, ply, best, reply, mate0, mate1, win0, win1):
    """Attach the explanation. Evaluations are from White's side."""
    white = before.turn
    sign = 1 if white else -1
    ply["why"] = explain(before, chess.Move.from_uci(ply["uci"]), best[:LINE_LENGTH], reply[:LINE_LENGTH],
                         mate0 * sign if mate0 is not None else None,
                         mate1 * sign if mate1 is not None else None,
                         win0 if white else 100 - win0, win1 if white else 100 - win1)


def refresh(pgn_text, analysis):
    """Rewrite the explanations of a stored analysis from its saved lines, without the engine."""
    board = chess.pgn.read_game(io.StringIO(pgn_text)).board()
    last = analysis["start"]
    for ply in analysis["plies"]:
        if "why" in ply:
            best, reply = ([chess.Move.from_uci(m["uci"]) for m in ply[k]] for k in ("best_line", "reply_line"))
            explain_ply(board, ply, best, reply, last["mate"], ply["mate"], last["win"], ply["win"])
        board.push_uci(ply["uci"])
        last = ply
    return analysis


def review_move(engine, before, after, move, was, now, nodes, key):
    """Grade one move from the evaluations before and after it, and explain it when it was bad."""
    me = before.turn
    (cp0, mate0, best), (cp1, mate1, reply) = was, now
    sign = 1 if me else -1
    win0, win1 = win_percent(cp0 * sign), win_percent(cp1 * sign)
    is_best = not best or move == best[0]
    drop = 0 if is_best or after.is_checkmate() else max(0.0, win0 - win1)
    cls = grade(drop, is_best)
    ply = {"color": "white" if me else "black", "number": before.fullmove_number,
           "san": before.san(move), "uci": move.uci(), "fen": after.fen(),
           "cp": cp1, "mate": mate1, "win": round(win_percent(cp1), 1), "cls": cls,
           "loss": 0 if is_best else max(0, (cp0 - cp1) * sign),
           "accuracy": round(move_accuracy(drop), 1),
           "best": {"san": before.san(best[0]), "uci": best[0].uci()} if best else None}
    if cls in NAGS:
        best = extend_line(engine, before, best, nodes, key)
        reply = extend_line(engine, after, reply, nodes, key)
        explain_ply(before, ply, best, reply, mate0, mate1, win_percent(cp0), win_percent(cp1))
        ply["best_line"] = line_json(before, best)
        ply["reply_line"] = line_json(after, reply)
    return ply


def comment(before, move):
    """What a coach would say about this move right after it was played."""
    after = before.copy(stack=False)
    after.push(move)
    nodes, key = LEVELS["normal"], object()
    with open_engine() as engine:
        was, now = evaluate(engine, before, nodes, key), evaluate(engine, after, nodes, key)
        ply = review_move(engine, before, after, move, was, now, nodes, key)
        start = {"fen": before.fen(), "win": win_percent(was[0])}
        ranks.probe(engine, {"start": start, "plies": [ply]}, without)
    mine = [ranks.chance(w, before.turn) for w in (start["win"], ply["win"])]
    ply["rank"] = ranks.rank(before, move, ply, *mine)
    return ply


def analyse_game(engine, game, level="normal", progress=lambda done, total: None):
    nodes = LEVELS.get(level, LEVELS["normal"])
    moves = list(game.mainline_moves())
    board = game.board()
    boards = [board.copy()]
    for move in moves:
        board.push(move)
        boards.append(board.copy())

    evals, key = [], object()
    for i, b in enumerate(boards):
        evals.append(evaluate(engine, b, nodes, key))
        progress(i + 1, len(boards))

    plies = []
    for i, move in enumerate(moves):
        before = boards[i]
        ply = review_move(engine, before, boards[i + 1], move, evals[i], evals[i + 1], nodes, key)
        ply["ply"] = i + 1
        plies.append(ply)

    summary = {}
    for color in ("white", "black"):
        mine = [p for p in plies if p["color"] == color]
        count = len(mine) or 1
        summary[color] = {
            "accuracy": round(sum(p["accuracy"] for p in mine) / count, 1) if mine else None,
            "avg_loss": round(sum(p["loss"] for p in mine) / count) if mine else None,
            **{c: sum(p["cls"] == c for p in mine) for c in ("best", "inaccuracy", "mistake", "blunder")}}
    start = {"fen": boards[0].fen(), "cp": evals[0][0], "mate": evals[0][1],
             "win": round(win_percent(evals[0][0]), 1)}
    analysis = {"start": start, "plies": plies, "summary": summary, "level": level}
    ranks.probe(engine, analysis, without, lambda: progress(len(boards), len(boards)))
    return analysis


def annotated_pgn(pgn_text, analysis):
    """The original game with marks, reasons and the better line as a variation."""
    game = chess.pgn.read_game(io.StringIO(pgn_text))
    node = game
    for ply in analysis["plies"]:
        parent, node = node, node.next()
        if "why" not in ply:
            continue
        why = ply["why"]
        node.nags.add(NAGS[ply["cls"]])
        note = " ".join([why["title"] + ".", why["text"], *why["points"], why["better"]])
        node.comments = [*node.comments, note]
        parent.add_line([chess.Move.from_uci(m["uci"]) for m in ply["best_line"]])
    return str(game)
