"""Says in words what a quiet move does: no capture, check or direct threat. Pure board geometry."""
import chess

from .explain import SLIDERS, VALUE, at, name

CENTRE = (chess.D4, chess.E4, chess.D5, chess.E5)


def safe_squares(board, sq):
    """How many squares the piece on `sq` can use without being taken by a pawn."""
    me = board.color_at(sq)
    hits = chess.SquareSet()
    for p in board.pieces(chess.PAWN, not me):
        hits |= board.attacks(p)
    return len(board.attacks(sq) - chess.SquareSet(board.occupied_co[me]) - hits)


def escapes(board, color):
    king = board.king(color)
    if king is None:
        return 0
    return sum(1 for s in board.attacks(king) if board.color_at(s) != color and not board.is_attacked_by(not color, s))


def purpose(before, move):
    me, enemy, to = before.turn, not before.turn, move.to_square
    after = before.copy(stack=False)
    after.push(move)
    kind, here = before.piece_type_at(move.from_square), chess.square_name(to)
    mine = chess.SquareSet(after.occupied_co[me] & ~after.kings)
    theirs = chess.SquareSet(after.occupied_co[enemy] & ~after.kings)
    by_worth = lambda squares: sorted(squares, key=lambda s: -VALUE[after.piece_type_at(s)])
    alone = not after.is_attacked_by(enemy, to) or after.is_attacked_by(me, to)

    if kind == chess.PAWN and to in CENTRE:
        return "Takes space in the centre."
    # An enemy bishop, rook or queen that no longer reaches one of my pieces.
    for s in by_worth(mine):
        if s == to or before.color_at(s) != me or after.piece_type_at(s) == chess.PAWN:
            continue
        shut = [a for a in before.attackers(enemy, s) - after.attackers(enemy, s) if after.piece_type_at(a) in SLIDERS]
        if shut:
            return f"Blocks the line from {at(after, shut[0])} to {at(after, s)}."
    if alone:
        hit = by_worth(after.attacks(to) & theirs)
        if kind == chess.PAWN and hit:
            return f"Challenges {at(after, hit[0])}."
    if kind == chess.ROOK and chess.square_file(to) != chess.square_file(move.from_square):
        pawns = [after.color_at(s) for s in after.pieces(chess.PAWN, me) | after.pieces(chess.PAWN, enemy)
                 if chess.square_file(s) == chess.square_file(to)]
        if me not in pawns:
            return f"Puts the rook on the {'half-open' if pawns else 'open'} {here[0]}-file."
    if alone and kind != chess.KING:
        new = [s for s in hit if move.from_square not in before.attackers(me, s)]
        if new:
            return f"Adds pressure on {at(after, new[0])}."
    for s in by_worth(after.attacks(to) & mine):
        if before.is_attacked_by(enemy, s) and move.from_square not in before.attackers(me, s):
            return f"Supports {at(after, s)}."
    if kind == chess.PAWN:
        king = after.king(me)
        if king is not None and chess.square_distance(king, move.from_square) == 1 and escapes(after, me) > escapes(before, me) <= 1:
            return "Gives the king an escape square."
        freed = [(len(after.attacks(s)) - len(before.attacks(s)), s) for s in mine if after.piece_type_at(s) in SLIDERS and before.color_at(s) == me]
        gain, s = max(freed, default=(0, None))
        if gain >= 2:
            return f"Opens the way for {at(after, s)}."
        watched = [chess.square_name(s) for s in after.attacks(to) if after.color_at(s) != me]
        if len(watched) == 2:
            return f"Takes control of {watched[0]} and {watched[1]}."
        if watched:
            return f"Takes control of {watched[0]}."
        return f"Moves the pawn to {here}."
    if kind == chess.KING:
        middle = lambda s: min(abs(chess.square_distance(s, c)) for c in CENTRE)
        heavy = after.queens & after.occupied_co[enemy]
        return "The king walks towards the centre." if not heavy and middle(to) < middle(move.from_square) else f"Moves the king to {here}."
    was, now = safe_squares(before, move.from_square), safe_squares(after, to)
    if now > was:
        return f"Improves the {name(kind)}: from {here} it reaches {now} squares instead of {was}."
    back = (chess.square_rank(to) - chess.square_rank(move.from_square)) * (1 if me else -1) < 0
    return f"Brings the {name(kind)} back to {here}." if back else f"Moves the {name(kind)} to {here}."
