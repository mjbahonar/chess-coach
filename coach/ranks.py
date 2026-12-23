"""Finer names for moves: brilliant, great, best, excellent, good, book; and "miss" for a chance that was let go.

They are worked out when a game is shown. Brilliant and great also need `second`, the mover's winning chance with
the best other move, which `probe` looks up once per game."""
import chess
import chess.engine

from . import library
from .motifs import motifs

BAD = ("inaccuracy", "mistake", "blunder")
CLOSE = 2  # an excellent move loses less than this many points of winning chance
GAP = 15  # a great move is this much better than every other move
_book = {"stamp": None, "places": frozenset()}


def book():
    """All positions on the way through the named openings: the downloaded ones, or else the short courses."""
    from . import openings  # here, because openings needs practice, which needs the downloads
    file = library.path()
    stamp = (str(file), file.stat().st_mtime) if file.is_file() else ("courses", 0)
    if _book["stamp"] != stamp:
        lines = [r["moves"].split(",") for r in library.ask("SELECT moves FROM names")] if stamp[1] else []
        lines += [x["moves"] for o in openings.build() for x in o["lines"]]
        places, board, on = set(), chess.Board(), []
        for line in sorted(lines):  # neighbours share their first moves, which need not be played again
            while on != line[:len(on)]:
                board.pop()
                on.pop()
            for uci in line[len(on):]:
                board.push_uci(uci)
                on.append(uci)
                places.add(board.epd())
        _book.update(stamp=stamp, places=frozenset(places))
    return _book["places"]


def chance(win, white):
    return win if white else 100 - win


def offers_piece(board, move):
    return not move.promotion and any(m["tag"] == "Sacrifice" for m in motifs(board, move, "best"))


def worth_asking(board, move, cls, before, after, last_capture):
    """Could this move be great or brilliant, if the other moves are clearly worse?"""
    if cls != "best" or board.legal_moves.count() < 4 or after < 30:
        return False
    if offers_piece(board, move):
        return after >= 45
    # taking back, taking something for free and queening are strong, but nobody needs praise for them
    easy = {"Wins material", "Recapture"}
    return not (move.promotion or any(m["tag"] in easy for m in motifs(board, move, cls, last_capture == move.to_square)))


def walk(start, plies):
    """(position before, move, ply, chance before, chance after, square of the last capture), chances for the mover."""
    board, win, last = chess.Board(start["fen"]), start["win"], None
    for ply in plies:
        white, move = board.turn, chess.Move.from_uci(ply["uci"])
        yield board, move, ply, chance(win, white), chance(ply["win"], white), last
        last = move.to_square if board.is_capture(move) else None
        win = ply["win"]
        board.push(move)


def probe(engine, analysis, evaluate, step=lambda: None):
    """Look up `second` for the moves where it matters. `evaluate(engine, board, without)` -> White's chance."""
    for board, move, ply, before, after, last in walk(analysis["start"], analysis["plies"]):
        if worth_asking(board, move, ply["cls"], before, after, last):
            step()
            ply["second"] = round(chance(evaluate(engine, board, move), board.turn), 1)
    analysis["probed"] = 1


def rank(board, move, ply, before, after):
    """The name of a move that was not a mistake, without looking at the book."""
    if ply["cls"] in BAD:
        return ply["cls"]
    second = ply.get("second")
    if second is not None and ply["cls"] == "best":
        if after >= 45 and second < 85 and after - second >= 5 and offers_piece(board, move):
            return "brilliant"
        if after - second >= GAP:
            return "great"
    if ply["cls"] == "good" and before - after < CLOSE:
        return "excellent"
    return ply["cls"]


def add_ranks(analysis):
    """Give every move of an analysed game its `rank`, and `miss` where the opponent's mistake was not used."""
    places, theory, previous = book(), analysis["start"]["fen"] == chess.STARTING_FEN, None
    for board, move, ply, before, after, _ in walk(analysis["start"], analysis["plies"]):
        ply["rank"] = rank(board, move, ply, before, after)
        if theory:
            now = board.copy(stack=False)
            now.push(move)
            theory = now.epd() in places
            if theory and ply["cls"] not in BAD and not now.is_checkmate():
                ply["rank"] = "book"
        # The opponent slipped, and this move gives the gift back without ending up worse than before it.
        if previous and previous[0] in ("mistake", "blunder") and ply["cls"] in ("mistake", "blunder") and after >= 100 - previous[1] - 5:
            ply["miss"] = True
        previous = ply["cls"], before
