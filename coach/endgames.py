"""Endgame lessons and drills. The Syzygy tables know the result of every position, so each move is judged exactly."""
import io
import random
import threading
from datetime import date

import chess
import chess.pgn
import chess.syzygy

from . import paths, play

HOLD = 12  # moves to survive in a drill where a draw is the goal


def seventh(board):
    """A black rook or bishop pawn, the only ones that hold against the queen, with its king beside it."""
    pawn, king = next(iter(board.pieces(chess.PAWN, chess.BLACK))), board.king(chess.BLACK)
    return chess.square_file(pawn) in (0, 2, 5, 7) and chess.square_distance(pawn, king) == 1


def wrong_corner(board):
    pawn, bishop = next(iter(board.pieces(chess.PAWN, chess.WHITE))), next(iter(board.pieces(chess.BISHOP, chess.WHITE)))
    corner = chess.square(chess.square_file(pawn), 7)
    return chess.square_file(pawn) in (0, 7) and (corner in chess.SquareSet(chess.BB_LIGHT_SQUARES)) != (bishop in chess.SquareSet(chess.BB_LIGHT_SQUARES))


# "fit" sorts out positions that do not show the idea. "make" places the pieces: letters are pieces (capital: White), then the ranks they may stand on.
TOPICS = [
    {"id": "two-rooks", "name": "Mate with two rooks", "level": "Easy", "goal": "mate", "color": "white", "fen": "8/8/3k4/8/R7/1R6/8/4K3 w - - 0 1", "make": {"K": "12", "R": "1234", "r2": "1234", "k": "45"},
     "about": "The rooks drive the king to the edge on their own, one row at a time.",
     "tips": ["One rook holds a row, so the king cannot come back over it.", "The other rook gives check on the next row and pushes the king one row further.", "If the king attacks a rook, move that rook far to the other side on the same row."]},
    {"id": "queen", "name": "Mate with the queen", "level": "Easy", "goal": "mate", "color": "white", "fen": "8/8/8/3k4/8/8/8/Q3K3 w - - 0 1", "make": {"K": "1234", "Q": "1234", "k": "3456"},
     "about": "The queen makes the box around the king smaller; your king comes to help.",
     "tips": ["Put the queen a knight's move away from the king. Then copy his steps.", "When the king is on the edge, stop moving the queen and bring your own king.", "Watch out for stalemate: the king must always have a free square until you give mate."]},
    {"id": "rook", "name": "Mate with the rook", "level": "Medium", "goal": "mate", "color": "white", "fen": "8/8/8/3k4/8/8/4K3/R7 w - - 0 1", "make": {"K": "1234", "R": "1234", "k": "3456"},
     "about": "The rook cuts off part of the board, and the two kings do the rest.",
     "tips": ["Cut the king off with the rook, so that he has only one side of the board.", "Bring your king opposite his king. Then a check with the rook pushes him one row back.", "If the kings are not opposite each other, make a waiting move with the rook."]},
    {"id": "two-bishops", "name": "Mate with two bishops", "level": "Hard", "goal": "mate", "color": "white", "fen": "8/8/8/3k4/8/8/8/2B1KB2 w - - 0 1", "make": {"K": "1234", "B": "1234", "b2": "1234", "k": "3456"},
     "about": "Side by side, the bishops build a wall. The mate comes in a corner.",
     "tips": ["Keep the bishops next to each other. Together they cover two neighbouring diagonals.", "Bring your king close: the bishops cannot do it alone.", "Drive the king into a corner. Any corner will do."]},
    {"id": "bishop-knight", "name": "Mate with bishop and knight", "level": "Very hard", "goal": "mate", "color": "white", "fen": "8/8/8/3k4/8/8/8/4KBN1 w - - 0 1", "make": {"K": "3456", "B": "123456", "N": "123456", "k": "12345678"},
     "about": "The hardest basic mate. It works only in a corner of the bishop's colour.",
     "tips": ["Drive the king to the edge with all three pieces. He will run to the wrong corner.", "Push him along the edge to a corner of the bishop's colour.", "The knight guards the squares the bishop cannot reach.", "You have 50 moves, so no hurry, but no wasted moves either."]},
    {"id": "pawn", "name": "King and pawn: win", "level": "Easy", "goal": "progress", "color": "white", "fen": "8/8/4k3/8/4K3/8/4P3/8 w - - 0 1", "make": {"K": "23456", "P": "23456", "k": "45678"},
     "about": "Whether the pawn queens depends on the kings. The king goes first, the pawn follows.",
     "tips": ["Bring your king in front of the pawn, not behind it.", "Opposition: the kings stand opposite each other with one square between them. The side that must move has to give way.", "With your king on the sixth row in front of the pawn, you always win, except with a rook pawn."]},
    {"id": "pawn-hold", "name": "King and pawn: hold the draw", "level": "Medium", "goal": "draw", "color": "black", "fen": "8/8/4k3/8/4P3/4K3/8/8 b - - 0 1", "make": {"K": "3456", "P": "3456", "k": "5678"},
     "about": "One king can stop king and pawn if he stands in the right place.",
     "tips": ["Stay in front of the pawn.", "If you must step back, go straight back, so that you can step opposite the white king next.", "Against a rook pawn, reach the corner in front of it and it is a draw."]},
    {"id": "pawn-race", "name": "Pawn against pawn", "level": "Medium", "goal": "progress", "color": "white", "fen": "8/p7/8/8/4P3/8/k7/4K3 w - - 0 1", "make": {"K": "12345678", "P": "2345", "k": "12345678", "p": "4567"},
     "about": "Every move counts: run, stop the other pawn, or do both at once.",
     "tips": ["Count first: how many moves does each pawn need to queen?", "Queening with check, or controlling the other queening square, decides many races.", "A king walking diagonally can chase a pawn and help his own at the same time."]},
    {"id": "queen-pawn", "name": "Queen against a far pawn", "level": "Medium", "goal": "progress", "color": "white", "fen": "8/8/8/1K6/8/2Q5/3pk3/8 w - - 0 1", "make": {"K": "12345678", "Q": "12345678", "k": "123", "p": "2"},
     "about": "The pawn is one step from queening. Checks win time for your king.",
     "tips": ["Give checks until the king has to stand in front of his own pawn.", "Each time that happens, bring your king one step closer.", "Against a rook or bishop pawn, stalemate can save the other side. Then your king must already be near."]},
    {"id": "rook-pawn", "name": "Rook against a pawn", "level": "Medium", "goal": "progress", "color": "white", "fen": "8/8/8/8/2kp4/8/8/3RK3 w - - 0 1", "make": {"K": "12345678", "R": "12345678", "k": "123456", "p": "3456"},
     "about": "The rook alone cannot always stop the pawn. The king has to help.",
     "tips": ["Bring your king towards the pawn at once.", "Cut the other king off from his pawn with the rook on the row in between.", "A rook behind or in front of the pawn holds it while your king comes."]},
    {"id": "queen-rook", "name": "Queen against rook", "level": "Very hard", "goal": "progress", "color": "white", "fen": "8/8/8/3k4/3r4/8/8/Q3K3 w - - 0 1", "make": {"K": "3456", "Q": "12345678", "k": "12345678", "r": "12345678"},
     "about": "The queen wins, but only by separating king and rook.",
     "tips": ["Bring your king close; the queen alone makes no progress.", "Drive the king to the edge. There he and his rook run out of good moves.", "When king and rook are apart, look for a check that attacks both."]},
    {"id": "rook-win", "name": "Rook and pawn: win", "level": "Hard", "goal": "progress", "color": "white", "fen": "1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1", "make": {"K": "5678", "R": "12345678", "P": "456", "k": "5678", "r": "12345678"},
     "about": "The most common endgame of all. The winning plan is to build a bridge (Lucena).",
     "tips": ["Get your king in front of the pawn, on the queening square.", "Drive the other king one more file away with a rook check.", "Build the bridge: put the rook on the fourth row, step out with the king, and block the checks with the rook."]},
    {"id": "rook-hold", "name": "Rook and pawn: hold the draw", "level": "Hard", "goal": "draw", "color": "black", "fen": "4k3/R7/8/3KP3/8/7r/8/8 b - - 0 1", "make": {"K": "456", "R": "12345678", "P": "45", "k": "78", "r": "12345678"},
     "about": "A pawn down and still a draw, if you know where the rook belongs (Philidor).",
     "tips": ["Keep your king in front of the pawn.", "Keep the rook on the sixth row (from White's side) so that the white king cannot come forward.", "As soon as the pawn steps to the sixth row, go far back with the rook and give checks from behind."]},
    {"id": "queen-hold", "name": "Pawn against the queen: hold the draw", "level": "Medium", "goal": "draw", "color": "black", "fen": "8/8/8/8/3K4/1Q6/2p5/1k6 b - - 0 1", "make": {"K": "345678", "Q": "12345678", "k": "12", "p": "2"}, "fit": seventh,
     "about": "With a rook or bishop pawn one step from queening, stalemate can save you.",
     "tips": ["Stay next to your pawn, so that it threatens to queen on every move.", "Bishop pawn: when the queen checks, go to the corner. If she takes the pawn, it is stalemate.", "Rook pawn: in the corner in front of your pawn you have no moves left, so the white king gets no time to come."]},
    {"id": "wrong-bishop", "name": "The wrong bishop: hold the draw", "level": "Medium", "goal": "draw", "color": "black", "fen": "8/2k5/8/P1K5/8/4B3/8/8 b - - 0 1", "make": {"K": "3456", "B": "123456", "P": "3456", "k": "5678"}, "fit": wrong_corner,
     "about": "A rook pawn and a bishop that cannot reach the queening square: run to the corner.",
     "tips": ["Check the colour: the bishop must not control the corner where the pawn queens.", "Go to that corner by the shortest way.", "Once you are there, step back and forth next to it. Nobody can drive you out."]},
    {"id": "knight-stops", "name": "Knight against a pawn: hold the draw", "level": "Medium", "goal": "draw", "color": "white", "fen": "8/8/8/8/4N3/2pk4/8/6K1 w - - 0 1", "make": {"K": "12345678", "N": "12345678", "k": "123456", "p": "3456"},
     "about": "The knight can stop a pawn alone, but it must find the right squares.",
     "tips": ["Look for a square from which the knight controls the next step of the pawn.", "If you cannot reach the pawn directly, look for a check that brings the knight closer.", "Giving the knight for the pawn is a draw. Do it when you can."]},
    {"id": "bishop-hold", "name": "Bishop against rook: hold the draw", "level": "Hard", "goal": "draw", "color": "black", "fen": "7k/8/5K2/8/8/8/2b5/6R1 b - - 0 1", "make": {"K": "3456", "R": "12345678", "k": "78", "b": "12345678"},
     "about": "Without pawns the rook usually cannot win. The king needs the right corner.",
     "tips": ["If you are pushed to the edge, go to a corner of the colour your bishop cannot reach.", "Answer a check on the last row with the bishop. In the right corner, if the rook just waits, it is stalemate.", "Keep the bishop where no check can attack it and the king together."]},
    {"id": "knight-hold", "name": "Knight against rook: hold the draw", "level": "Hard", "goal": "draw", "color": "black", "fen": "3k4/1n6/4K3/8/8/8/8/7R b - - 0 1", "make": {"K": "3456", "R": "12345678", "k": "78", "n": "5678"},
     "about": "King and knight must stay together. Alone, the knight gets caught.",
     "tips": ["Keep the knight next to your king.", "Stay away from the corner: there the knight has too few squares.", "A knight's check often wins the time you need."]},
]
BY_ID = {t["id"]: t for t in TOPICS}
LONG = {"pawn": 9, "pawn-hold": 11, "pawn-race": 7, "queen-pawn": 9, "rook-pawn": 7, "rook-win": 9}  # half-moves of a well-played line from the start
FEWEST = {"two-rooks": 5, "queen": 9, "rook": 15, "two-bishops": 16, "bishop-knight": 30, "queen-pawn": 6, "queen-rook": 12}  # moves until the win, so a drill is not over at once


def needed():
    """The table files the drills use: everything with up to four pieces, and rook and pawn against rook."""
    side = [a + b for i, a in enumerate("QRBNP") for b in ["", *"QRBNP"[i:]]]
    small = {f"K{a}vK{b}" for a in "QRBNP" for b in ["", *"QRBNP"] if not b or "QRBNP".index(a) <= "QRBNP".index(b)}
    small |= {f"K{a}vK" for a in side if len(a) == 2}
    return small, {"KRPvKR"}, {"KQRvKR", "KRRvKR", "KRBvKR", "KRNvKR"}  # both files, both files, results only


_open = {"stamp": None, "tables": None}
_lock = threading.RLock()


def files(folder=None):
    folder = folder or paths.place("endgames")
    return {f.name for f in folder.glob("*.rtb?")} if folder.is_dir() else set()


def missing(folder=None):
    """The tables the drills need that are not in the folder."""
    small, more, results = needed()
    return ({f"{n}.rtb{x}" for n in small | more for x in "wz"} | {f"{n}.rtbw" for n in results}) - files(folder)


def ready(folder=None):
    return not missing(folder)


def tables():
    folder = paths.place("endgames")
    here = files(folder)
    with _lock:
        stamp = (str(folder), len(here))
        if _open["stamp"] != stamp:
            close()
            _open.update(stamp=stamp, tables=chess.syzygy.open_tablebase(str(folder)) if here else chess.syzygy.Tablebase())
        return _open["tables"]


def close():
    with _lock:
        if _open["tables"]:
            _open["tables"].close()
        _open.update(stamp=None, tables=None)


def value(board, color):
    """2 win, 0 draw, -2 loss for `color`; None when no table covers the position. Wins too slow for the 50-move rule are draws."""
    if board.is_checkmate():
        return -2 if board.turn == color else 2
    if board.is_stalemate() or board.is_insufficient_material():
        return 0
    with _lock:
        wdl = tables().get_wdl(board)
    if wdl is None:
        return None
    wdl = wdl if abs(wdl) == 2 else 0
    return wdl if board.turn == color else -wdl


def distance(board):
    """Moves until the next capture, pawn move or mate with best play."""
    with _lock:
        found = tables().get_dtz(board)
    return abs(found) if found is not None else 0


def after(board, move):
    out = board.copy(stack=False)
    out.push(move)
    return out


def rated(board):
    """[(result for the side to move, distance, move)] for every legal move."""
    out = []
    for move in board.legal_moves:
        b = after(board, move)
        v = value(b, board.turn)
        if v is None:
            raise ValueError("No table covers this position.")
        out.append((v, 0 if b.is_game_over() else distance(b) if v else 0, move))
    return out


def best_move(board):
    """The fastest win, or the move that keeps the draw. Captures and pawn moves that keep the win count as progress."""
    moves = rated(board)
    top = max(v for v, _, _ in moves)
    if top <= 0:
        return stubborn(board)
    good = [((d if not board.is_zeroing(m) or after(board, m).is_checkmate() else 0.5) + (m.promotion not in (None, chess.QUEEN)), m.uci(), m) for v, d, m in moves if v == top]
    return min(good, key=lambda x: (0 if after(board, x[2]).is_checkmate() else 1, x[0], x[1]))[2]


def stubborn(board):
    """The hardest answer: lose as slowly as possible, or in a draw, leave the fewest good replies."""
    moves = rated(board)
    top = max(v for v, _, _ in moves)
    if top < 0:
        return max(((not board.is_capture(m), d, m.uci(), m) for v, d, m in moves), key=lambda x: (x[1], x[2]))[3]
    good = [m for v, _, m in moves if v == top]
    if top > 0:
        return best_move(board)

    def traps(move):
        b = after(board, move)
        replies = [value(after(b, m), b.turn) for m in b.legal_moves]
        return sum(v < 0 for v in replies if v is not None) / (len(replies) or 1)
    found = [(traps(m), random.random(), m) for m in good]
    return max(found, key=lambda x: x[:2])[2]


def place(topic):
    """A fresh position for a topic: the result is right, and it is not trivial."""
    want, white = (0 if topic["goal"] == "draw" else 2), topic["color"] == "white"
    for _ in range(6000):
        board = chess.Board(None)
        used = set()
        for name, ranks in topic["make"].items():
            square = chess.square(random.randrange(8), int(random.choice(ranks)) - 1)
            if square in used:
                break
            used.add(square)
            board.set_piece_at(square, chess.Piece.from_symbol({"r2": "R", "b2": "B"}.get(name, name)))
        else:
            board.turn = white
            bishops = list(board.pieces(chess.BISHOP, chess.WHITE))
            if not board.is_valid() or board.is_check():
                continue
            if len(bishops) == 2 and len({(chess.square_file(s) + chess.square_rank(s)) % 2 for s in bishops}) < 2:
                continue
            if "fit" in topic and not topic["fit"](board):
                continue
            if value(board, board.turn) != want or topic["id"] in FEWEST and distance(board) < FEWEST[topic["id"]]:
                continue
            if topic["goal"] != "mate":
                replies = [value(after(board, m), board.turn) for m in board.legal_moves]
                if replies.count(want) > 0.5 * len(replies):
                    continue
                if topic["id"] in LONG and len(play_out(board, white, topic["goal"], LONG[topic["id"]])) < LONG[topic["id"]]:
                    continue
            return board.fen()
    return topic["fen"]


def overview(store):
    rows, have = {r["key"]: r for r in store.all("SELECT * FROM drills WHERE key LIKE 'end/%'")}, ready()
    return {"ready": have, "topics": [{k: t[k] for k in ("id", "name", "level", "goal", "color", "fen", "about", "tips")} | {
        k: rows.get(f"end/{t['id']}", {}).get(k) for k in ("tries", "right", "box", "due")} for t in TOPICS], "own": own(store) if have else []}


def due(store):
    return store.all("SELECT COUNT(*) n FROM drills WHERE key LIKE 'end/%' AND due IS NOT NULL AND due<=?", (date.today().isoformat(),))[0]["n"]


def start(topic_id):
    topic = BY_ID.get(topic_id)
    if not topic:
        raise ValueError("That endgame is not in the list.")
    if not ready():
        raise ValueError("Download the endgame tables first.")
    return look(chess.Board(place(topic)), topic["color"], topic["goal"])


def read(body):
    color, goal = body.get("color"), body.get("goal")
    if color not in ("white", "black") or goal not in ("mate", "progress", "draw"):
        raise ValueError("That endgame is not in the list.")
    return play.setup(str(body.get("start") or ""), body.get("moves")), color, goal


def look(board, color, goal, **more):
    return {"start": board.root().fen(), "moves": [m.uci() for m in board.move_stack], "fen": board.fen(), "last": board.peek().uci() if board.move_stack else "", "color": color, "goal": goal,
            "legal": [m.uci() for m in board.legal_moves], "distance": (distance(board) + 1) // 2 if goal != "draw" else 0, **more}


def step(body):
    """Judge your move, then answer it. "ok" is False when the move gives the result away."""
    board, color, goal = read(body)
    me = color == "white"
    try:
        move = chess.Move.from_uci(str(body.get("move")))
    except ValueError:
        raise ValueError("That move is not possible here.") from None
    if move not in board.legal_moves or board.turn != me:
        raise ValueError("That move is not possible here.")
    want = 0 if goal == "draw" else 2
    san, big = board.san(move), board.is_capture(move) or bool(move.promotion)
    board.push(move)
    now = value(board, me)
    if now is None:
        raise ValueError("No table covers this position.")
    if now < want:
        stale = board.is_stalemate()
        return {"ok": False, "san": san, "result": "stalemate" if stale else "draw" if now == 0 else "loss"}
    if goal != "draw" and (end := board.outcome(claim_draw=True)) and end.winner is None:
        return look(board, color, goal, ok=True, over="slow")
    mine = (len(board.move_stack) + 1) // 2
    if board.is_checkmate() or goal == "progress" and big or goal == "draw" and (mine >= HOLD or board.is_game_over() or now > 0):
        return look(board, color, goal, ok=True, over="won")
    answer = stubborn(board)
    reply = {"uci": answer.uci(), "san": board.san(answer)}
    between = board.fen()
    board.push(answer)
    over = "won" if goal == "draw" and board.is_game_over() else "slow" if goal != "draw" and board.is_game_over(claim_draw=True) else ""
    return look(board, color, goal, ok=True, over=over, reply=reply, between=between)


def hint(body):
    board, color, _ = read(body)
    if board.turn != (color == "white"):
        raise ValueError("That move is not possible here.")
    move = best_move(board)
    return {"uci": move.uci(), "san": board.san(move)}


def show(body):
    """Both sides play well from here until the goal is reached."""
    board, color, goal = read(body)
    return play_out(board, color == "white", goal, 2 * HOLD if goal == "draw" else 100)


def play_out(board, me, goal, most):
    board, line = board.copy(), []
    while len(line) < most and not board.is_game_over():
        move = best_move(board) if board.turn == me else stubborn(board)
        big = board.turn == me and (board.is_capture(move) or bool(move.promotion))
        line.append({"uci": move.uci(), "san": board.san(move), "color": "white" if board.turn else "black", "number": board.fullmove_number})
        board.push(move)
        line[-1]["fen"] = board.fen()
        if goal == "progress" and big:
            break
    return line


def result(store, topic_id, right):
    if topic_id not in BY_ID:
        raise ValueError("That endgame is not in the list.")
    from .openings import keep  # here, because openings needs practice, which needs this file
    return keep(store, f"end/{topic_id}", right)


_seen = {}


def own(store):
    """Moments in your own games where the tables say you let a win or a draw go."""
    out, stamp = [], len(files())
    for g in store.all("SELECT id, key, white, black, side, date FROM games WHERE side IN ('white','black')"):
        key = (g["key"], g["side"], stamp)
        if key not in _seen:
            _seen[key] = slips(store.all("SELECT pgn FROM games WHERE id=?", (g["id"],))[0]["pgn"], g["side"])
        out += [s | {k: g[k] for k in ("white", "black", "date")} | {"game": g["id"], "color": g["side"]} for s in _seen[key]]
    return sorted(out, key=lambda s: (s["date"] or "", s["game"]), reverse=True)[:30]


def slips(pgn, side):
    game, out = chess.pgn.read_game(io.StringIO(pgn)), []
    board, me = game.board(), side == "white"
    for ply, move in enumerate(game.mainline_moves(), 1):
        if board.turn == me and chess.popcount(board.occupied) <= 5 and (was := value(board, me)) is not None and was > -2:
            then = value(after(board, move), me)
            if then is not None and then < was:
                bare = board.occupied_co[not me] == board.kings & board.occupied_co[not me] and not board.pawns
                out.append({"ply": ply, "number": board.fullmove_number, "san": board.san(move), "fen": board.fen(), "last": move.uci(), "was": was, "now": then,
                            "goal": "draw" if was == 0 else "mate" if bare else "progress"})
        board.push(move)
    return out
