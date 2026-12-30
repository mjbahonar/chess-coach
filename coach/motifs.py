"""Labels what each move does: pin, fork, check, trade, development...

Pure board geometry, no engine, so labels also work for games analysed earlier.
"""
import io
import re

import chess
import chess.pgn

from .explain import SLIDERS, VALUE, at, name, side
from .quiet import purpose

KING, PAWN = chess.KING, chess.PAWN


def exchange(board, sq):
    """Points the side to move wins by starting captures on `sq` (0 if none)."""
    attackers = board.attackers_mask(board.turn, sq)
    if not attackers or not board.piece_type_at(sq):  # most squares: nothing to work out
        return 0
    captures = [m for m in board.generate_legal_captures(attackers, chess.BB_SQUARES[sq]) if m.to_square == sq]
    if not captures:
        return 0
    move = min(captures, key=lambda m: VALUE[board.piece_type_at(m.from_square)] or 100)
    gain = VALUE[board.piece_type_at(sq)]
    after = board.copy(stack=False)
    after.push(move)
    return max(0, gain - exchange(after, sq))


def behind(board, slider):
    """(front, back) pairs of enemy pieces lined up in front of a slider."""
    enemy = not board.color_at(slider)
    seen = board.attacks(slider)
    for front in seen & chess.SquareSet(board.occupied_co[enemy]):
        xray = board.copy(stack=False)
        xray.remove_piece_at(front)
        for back in (xray.attacks(slider) - seen) & chess.SquareSet(board.occupied_co[enemy]):
            yield front, back


def is_passed(board, sq):
    color = board.color_at(sq)
    file, rank = chess.square_file(sq), chess.square_rank(sq)
    for enemy in board.pieces(PAWN, not color):
        ahead = chess.square_rank(enemy) > rank if color else chess.square_rank(enemy) < rank
        if ahead and abs(chess.square_file(enemy) - file) <= 1:
            return False
    return True


def motifs(before, move, cls="", recapture=False, lost=False):
    """`lost`: the mover is already losing, so giving up a piece is no real sacrifice."""
    me, enemy, to = before.turn, not before.turn, move.to_square
    after = before.copy(stack=False)
    after.push(move)
    kind = before.piece_type_at(move.from_square)
    piece = after.piece_type_at(to)
    castling, passant = before.is_castling(move), before.is_en_passant(move)
    captured = None
    if before.is_capture(move):
        captured = PAWN if passant else before.piece_type_at(to)
    taken = VALUE[captured] if captured else 0
    out = []

    def add(tag, text, *squares):
        out.append({"tag": tag, "text": text, "squares": [chess.square_name(s) for s in squares]})

    if after.is_checkmate():
        add("Checkmate", "The king is attacked and has no way out.", after.king(enemy))
        return out
    if after.is_stalemate():
        add("Stalemate", f"{side(enemy)} has no legal move, so the game is a draw.", after.king(enemy))
        return out

    checkers = after.checkers()
    if len(checkers) > 1:
        add("Double check", "Two pieces give check at once, so the king must move.", *checkers)
    elif checkers and to not in checkers and not castling:
        add("Discovered check", f"Moving the {name(kind)} uncovers a check from {at(after, min(checkers))}.",
            min(checkers), after.king(enemy))
    elif checkers:
        add("Check", f"Attacks the king on {chess.square_name(after.king(enemy))}.", after.king(enemy))

    # What the moved piece attacks. Ignored when the piece can simply be won.
    safe = exchange(after, to) <= taken

    def winnable(sq, attacker):
        value = VALUE[after.piece_type_at(sq)]
        return value > VALUE[after.piece_type_at(attacker)] or not after.attackers(enemy, sq)

    if safe and not castling:
        big = [s for s in after.attacks(to) & chess.SquareSet(after.occupied_co[enemy])
               if after.piece_type_at(s) != PAWN]
        targets = [s for s in big if after.piece_type_at(s) == KING or winnable(s, to)]
        targets.sort(key=lambda s: -(VALUE[after.piece_type_at(s)] or 100))
        if len(targets) >= 2:
            add("Fork", "Attacks " + " and ".join(at(after, s) for s in targets) + " at the same time.", *targets)
        elif targets and after.piece_type_at(targets[0]) != KING:
            if move.from_square not in before.attackers(me, targets[0]):
                add("Threat", f"Threatens to win {at(after, targets[0])}.", targets[0])

    for sq in chess.SquareSet(after.occupied_co[enemy] & ~after.kings & ~after.pawns):
        if after.is_pinned(enemy, sq) and not before.is_pinned(enemy, sq):
            add("Pin", f"{at(after, sq).capitalize()} is pinned to its king and cannot leave the line.",
                sq, after.king(enemy))
    if safe and piece in SLIDERS:
        for front, back in behind(after, to):
            f, b = after.piece_type_at(front), after.piece_type_at(back)
            if PAWN in (f, b) or b == KING:
                continue
            if f != KING and VALUE[b] > VALUE[f] and VALUE[b] > VALUE[piece]:
                add("Pin", f"{at(after, front).capitalize()} is pinned: if it moves, {at(after, back)} is lost.",
                    front, back)
            elif (f == KING or VALUE[f] > max(VALUE[b], VALUE[piece])) and winnable(back, to):
                add("Skewer", f"Attacks {at(after, front)}; when it moves, {at(after, back)} behind it is exposed.",
                    front, back)

    if not castling:
        for sq in chess.SquareSet(after.occupied_co[enemy] & ~after.kings & ~after.pawns):
            new = after.attackers(me, sq) - before.attackers(me, sq)
            new.discard(to)
            new = [s for s in new if after.piece_type_at(s) in SLIDERS and winnable(sq, s)]
            if new:
                add("Discovered attack", f"Opens the line from {at(after, new[0])} to {at(after, sq)}.", new[0], sq)

    if captured:
        net = taken - exchange(after, to)
        what = f"the {name(captured)}"
        if recapture:
            add("Recapture", f"Takes back {what}.")
        elif net > 0:
            add("Wins material", f"Takes {what}; {net} {'point' if net == 1 else 'points'} up in this exchange.")
        elif net == 0:
            add("Trade", f"Takes {what} in an even exchange.")
    if passant:
        add("En passant", "Takes a pawn that just moved two squares.")

    mine = chess.SquareSet(after.occupied_co[me] & ~after.kings)
    risk, sq = max(((exchange(after, s), s) for s in mine), default=(0, None))
    approved = cls in ("best", "good") and not lost
    if risk > taken and not approved:
        add("Left hanging", f"{at(after, sq).capitalize()} can now be won by {side(enemy)}.", sq)
    elif approved and sq == to and risk - taken >= 2:
        add("Sacrifice", f"Offers {at(after, sq)} for something better.", sq)

    if castling:
        add("Castling", "Brings the king to safety and a rook into play.")
    if move.promotion:
        add("Promotion", f"The pawn becomes a {name(move.promotion)}.", to)
    if kind == PAWN and not move.promotion:
        was_passed = is_passed(before, move.from_square)
        if is_passed(after, to) and not was_passed:
            add("Passed pawn", "No enemy pawn can stop this pawn any more.", to)
        if before.fullmove_number <= 6 and to in (chess.D4, chess.E4, chess.D5, chess.E5) and not captured:
            add("Centre", "Takes space in the centre.")
    if kind in (chess.KNIGHT, chess.BISHOP) and before.fullmove_number <= 12:
        if chess.square_rank(move.from_square) == (0 if me else 7) != chess.square_rank(to):
            add("Development", f"Brings the {name(kind)} into the game.")

    if before.is_check():
        how = ("The king steps away." if kind == KING and not captured else
               "Captures to stop the check." if captured else f"The {name(kind)} blocks the check.")
        add("Answers check", how, to)
    else:
        # Compare what the enemy could win before this move with what they can win now.
        waiting = before.copy(stack=False)
        waiting.turn, waiting.ep_square = enemy, None
        if kind != KING and exchange(waiting, move.from_square) and not exchange(after, to) and not captured:
            add("Escape", f"Moves the {name(kind)} out of danger.", to)
        for s in mine:
            if s != to and before.color_at(s) == me and exchange(waiting, s) and not exchange(after, s):
                add("Defence", f"Protects {at(after, s)}, which was under attack.", s)
    if not out:
        add("Quiet move", purpose(before, move))
    return out


def story(board, line, steps=5):
    """Say in words what the first moves of a suggested line do."""
    b, last_capture = board.copy(stack=False), None
    for step in line[:steps]:
        move = chess.Move.from_uci(step["uci"])
        found = motifs(b, move, "best", last_capture == move.to_square)
        told = [m["text"] for m in found if m["tag"] != "Sacrifice"]
        gain = next((m["text"] for m in found if m["tag"] in ("Wins material", "Trade", "Recapture")), None)
        if gain and b.is_capture(move) and found[0]["tag"] == "Check":  # what is taken matters more than the check
            told = [f"{gain} {told[0]}"]
        step["text"] = told[0] if told else purpose(b, move)
        last_capture = move.to_square if b.is_capture(move) else None
        b.push(move)


def label(board, ply, last_capture=None, lost=False):
    """Add move labels, and words for the suggested lines, to one analysed move. `board` is the position before it."""
    move = chess.Move.from_uci(ply["uci"])
    ply["motifs"] = motifs(board, move, ply["cls"], last_capture == move.to_square, lost)
    if "why" not in ply:
        return
    if ply["best"]:
        best = chess.Move.from_uci(ply["best"]["uci"])
        ply["best_motifs"] = motifs(board, best, "best", last_capture == best.to_square)
    story(board, ply["best_line"])
    after = board.copy(stack=False)
    after.push(move)
    story(after, ply["reply_line"])


def times(parsed):
    """[(seconds spent, seconds left on the clock)] for each move; None where the PGN does not say."""
    limit = re.fullmatch(r"(\d+)(?:\+(\d+))?", parsed.headers.get("TimeControl", ""))
    start, extra = (float(limit[1]), float(limit[2] or 0)) if limit else (None, 0)
    left, out = {True: start, False: start}, []
    for node in parsed.mainline():
        color, clock, spent = not node.turn(), node.clock(), node.emt()
        if clock is not None:
            if spent is None and left[color] is not None:
                spent = max(0.0, left[color] + extra - clock)
            left[color] = clock
        out.append((None if spent is None else round(spent, 1), clock))
    return out


def moves_only(parsed):
    """The moves of a game in the form of an analysis, for looking at a game that was not analysed."""
    board, plies = parsed.board(), []
    empty = {"cp": None, "mate": None, "win": 50}
    start = {"fen": board.fen(), **empty}
    for i, move in enumerate(parsed.mainline_moves(), 1):
        ply = {"ply": i, "color": "white" if board.turn else "black", "number": board.fullmove_number, "san": board.san(move), "uci": move.uci(),
               "cls": "", "loss": 0, "accuracy": None, "best": None, **empty}
        board.push(move)
        plies.append(ply | {"fen": board.fen()})
    return {"start": start, "plies": plies, "summary": {c: {"accuracy": None} for c in ("white", "black")}}


def enrich(game):
    """Add header details and move labels to a stored game before it is shown."""
    parsed = chess.pgn.read_game(io.StringIO(game["pgn"]))
    h = parsed.headers
    game["info"] = {k: h.get(k, "") for k in
                    ("Site", "WhiteElo", "BlackElo", "Opening", "ECO", "TimeControl", "Termination", "Link")}
    if not game["info"]["Opening"]:  # chess.com only gives the address of its page about the opening
        page = h.get("ECOUrl", "").rpartition("/openings/")[2]
        game["info"]["Opening"] = re.split(r"-\d", page)[0].replace("-", " ")
    game["plain"] = not game["analysis"]  # only the moves, nothing judged yet
    if game["plain"]:
        game["analysis"] = moves_only(parsed)
    board, last_capture = parsed.board(), None
    game["analysis"]["start"]["legal"] = [m.uci() for m in board.legal_moves]  # lets the page try other moves
    win = game["analysis"]["start"]["win"]
    for ply in game["analysis"]["plies"]:
        lost = (win if ply["color"] == "white" else 100 - win) < 30
        win = ply["win"]
        move = chess.Move.from_uci(ply["uci"])
        label(board, ply, last_capture, lost)
        last_capture = move.to_square if board.is_capture(move) else None
        board.push(move)
        ply["legal"] = [m.uci() for m in board.legal_moves]
    for ply, (spent, clock) in zip(game["analysis"]["plies"], times(parsed)):
        ply["spent"], ply["clock"] = spent, clock
    if game["plain"]:
        for ply in game["analysis"]["plies"]:
            ply["motifs"] = [m for m in ply["motifs"] if m["tag"] != "Left hanging"]  # a judgement, and those wait for Stockfish
        return game
    from .ranks import add_ranks  # here, because ranks needs the labels of this file
    add_ranks(game["analysis"])
    return game
