"""Concrete reasons for quiet mistakes, and the lesson that teaches each kind.

features.py compares counts at the end of two lines. This file looks at the moves themselves: a bishop in front of
its own pawn, a pawn move on the edge, a lost opposition, a passed pawn that gets further. Every check is plain
geometry, so each sentence is true on the board, even if other reasons may matter as well.
"""
import chess

CENTRE = (chess.D4, chess.E4, chess.D5, chess.E5)

EDGE = (0, 7)
STRONG = ("Fork", "Skewer", "Pin", "Discovered attack", "Threat")  # what makes the opponent's answer strong


def side(color):
    return "White" if color else "Black"


def pieces_left(board):
    return chess.popcount(board.occupied & ~board.kings & ~board.pawns)


def few(board):
    """An endgame, by the same rule as the report and the chart."""
    return pieces_left(board) <= 6


def at_home(board, color):
    return chess.popcount((board.knights | board.bishops) & board.occupied_co[color] & (chess.BB_RANK_1 if color else chess.BB_RANK_8))


def height(sq, color):
    """How far a pawn has come: 1 at the start, 6 just before promotion."""
    return chess.square_rank(sq) if color else 7 - chess.square_rank(sq)


def passed(board, color):
    from .motifs import is_passed  # here, because motifs needs explain, which needs this file
    return [s for s in board.pieces(chess.PAWN, color) if is_passed(board, s)]


def furthest(board, color):
    return max(((height(s, color), s) for s in passed(board, color)), default=(0, None))


def to_centre(sq):
    return min(chess.square_distance(sq, c) for c in CENTRE)


def opposed(board):
    """The kings face each other with one square between them."""
    a, b = board.king(True), board.king(False)
    return chess.square_distance(a, b) == 2 and (chess.square_file(a) == chess.square_file(b) or chess.square_rank(a) == chess.square_rank(b))


def end_of(board, line):
    b = board.copy(stack=False)
    for move in line:
        b.push(move)
    return b


def early(before, move, best):
    """Opening habits. -> [(weight, theme, title ending, sentence)]"""
    me, kind, good = before.turn, before.piece_type_at(move.from_square), before.piece_type_at(best.from_square)
    out, waiting = [], at_home(before, me)
    file, home = chess.square_file(move.to_square), 1 if me else 6
    quiet = not before.is_capture(move) and not before.is_check()
    develops = lambda m, k: k in (chess.KNIGHT, chess.BISHOP) and height(m.from_square, me) == 0 and height(m.to_square, me) > 0
    here = chess.square_name(move.to_square)
    if quiet and kind in (chess.KNIGHT, chess.BISHOP, chess.QUEEN) and file in (3, 4):
        pawn = chess.square(file, home)
        if height(move.to_square, me) == 2 and before.piece_at(pawn) == chess.Piece(chess.PAWN, me):
            out.append((3.3, "Development", "blocks its own pawn",
                        f"The {chess.piece_name(kind)} on {here} stands in front of the pawn on {chess.square_name(pawn)} and holds it back."))
    king = before.king(me)
    if kind == chess.PAWN and chess.square_file(move.from_square) == 5 and height(move.from_square, me) == 1 \
            and king == (chess.E1 if me else chess.E8) and not (good == chess.PAWN and chess.square_file(best.from_square) == 5):
        out.append((3.3, "King safety", "weakens the king",
                    f"Moving the f-pawn opens a diagonal to the king on {chess.square_name(king)}."))
    if quiet and kind == chess.QUEEN and good != chess.QUEEN and height(move.to_square, me) >= 2 and before.fullmove_number <= 8 and waiting >= 3:
        out.append((3.1, "Development", "brings the queen out too early", "The queen comes out early, where it can be chased with tempo."))
    if quiet and kind == chess.PAWN and file in EDGE and waiting >= 2 and not (good == chess.PAWN and chess.square_file(best.to_square) in EDGE):
        out.append((3.0, "Development", "loses time in development",
                    f"A pawn move on the edge brings no piece into the game, and {waiting} knights and bishops are still at home."))
    if good == chess.PAWN and best.to_square in CENTRE and not before.is_capture(best) and not (kind == chess.PAWN and move.to_square in CENTRE):
        out.append((2.7, "Centre control", "leaves the centre alone", f"{before.san(best)} would put a pawn in the centre. This move leaves that chance unused."))
    elif good == chess.PAWN and not before.is_capture(best):
        hit = [s for s in end_of(before, [best]).attacks(best.to_square) if s in CENTRE and before.piece_at(s) == chess.Piece(chess.PAWN, not me)]
        if hit:
            out.append((2.6, "Centre control", "leaves the centre alone", f"{before.san(best)} would attack the pawn on {chess.square_name(hit[0])} in the centre."))
    if kind == chess.BISHOP and before.piece_type_at(move.to_square) == chess.KNIGHT and good != chess.BISHOP and len(before.pieces(chess.BISHOP, me)) == 2:
        out.append((2.3, "Piece activity", "gives a bishop for a knight", "It trades a bishop for a knight without need. Two bishops together cover squares of both colours."))
    if develops(best, good) and quiet and not develops(move, kind) and not before.is_castling(move):
        out.append((2.5, "Development", "loses time in development", f"{before.san(best)} would bring out a new piece. This move does not."))
    return out


def late(before, move, best, bad, good):
    """Endgame rules. `bad` and `good` are the positions after both lines."""
    me, other = before.turn, not before.turn
    kind, better = before.piece_type_at(move.from_square), before.piece_type_at(best.from_square)
    who, out, san = side(me), [], before.san(best)
    queen = before.pieces(chess.QUEEN, other)
    if not pieces_left(before) and better == chess.KING and opposed(end_of(before, [best])) and not opposed(end_of(before, [move])):
        out.append((5, "King activity", "loses the opposition", f"After {san} the kings would face each other, and {side(other)}'s king would have to step aside."))
    if better == chess.ROOK:
        spot = end_of(before, [best])
        for pawn in passed(spot, True) + passed(spot, False):
            color = spot.color_at(pawn)
            behind = lambda s: chess.square_file(s) == chess.square_file(pawn) and height(s, color) < height(pawn, color)
            if height(pawn, color) >= 3 and behind(best.to_square) and not behind(best.from_square) and pawn in spot.attacks(best.to_square) \
                    and not (kind == chess.ROOK and behind(move.to_square)):
                out.append((3.6, "Passed pawn", "mishandles a passed pawn", f"{san} would put the rook behind the passed pawn on {chess.square_name(pawn)}, where it works best."))
                break
    (mine, _), (hoped, square) = furthest(bad, me), furthest(good, me)
    if hoped >= 4 and hoped > mine:
        out.append((2.4 + 0.5 * (hoped - mine), "Passed pawn", "mishandles a passed pawn",
                    f"In the better line {who}'s passed pawn stands on {chess.square_name(square)}, closer to promotion than here."))
    (theirs, square), (held, _) = furthest(bad, other), furthest(good, other)
    if theirs >= 4 and theirs > held:
        out.append((2.4 + 0.5 * (theirs - held), "Passed pawn", "helps the enemy pawn",
                    f"{side(other)}'s passed pawn gets to {chess.square_name(square)}, closer to promotion than in the better line."))
    if not queen:
        gain = to_centre(before.king(me)) - to_centre(best.to_square) if better == chess.KING else 0
        if gain > 0 and (kind != chess.KING or to_centre(move.to_square) >= to_centre(before.king(me))):
            out.append((2.6, "King activity", "leaves the king out of play", f"{san} would bring the king towards the centre. In an endgame the king is a strong piece."))
        elif to_centre(bad.king(me)) - to_centre(good.king(me)) >= 2:
            out.append((2.3, "King activity", "leaves the king out of play", f"{who}'s king ends up farther from the centre than in the better line."))
    return out


SHELTER = "It moves a pawn that was sheltering the king."


def shelter(before, move):
    """Whether this pawn stood in front of its king, who is at home on one of the wings."""
    king, home = before.king(before.turn), 0 if before.turn else 7
    return (before.piece_type_at(move.from_square) == chess.PAWN and king is not None and chess.square_rank(king) == home
            and abs(chess.square_file(move.from_square) - chess.square_file(king)) <= 1 and chess.square_file(king) in (0, 1, 2, 6, 7)
            and abs(chess.square_rank(move.from_square) - home) <= 2)


def danger(board, color):
    """How many enemy pieces reach the squares next to this king."""
    hits = set()
    for sq in board.attacks(board.king(color)):
        hits |= {s for s in board.attackers(not color, sq) if board.piece_type_at(s) not in (chess.PAWN, chess.KING)}
    return len(hits)


def reasons(before, played, best):
    """Reasons from the moves themselves, for `compare` to rank with the others."""
    size, me, out = min(len(played), len(best)), before.turn, []
    bad, good = end_of(before, played[:size]), end_of(before, best[:size])
    if not few(before) and before.pieces(chess.QUEEN, not me) and shelter(before, played[0]):
        after = end_of(before, played[:1])
        if after.gives_check(played[1]) and not end_of(before, best[:1]).gives_check(best[1]):
            out.append((4.5, "King safety", "weakens the king", f"{SHELTER} The answer is {after.san(played[1])}."))
    if not few(before) and before.fullmove_number <= 12:
        out += early(before, played[0], best[0])
    if few(before):
        out += late(before, played[0], best[0], bad, good)
    if not few(before) and before.pieces(chess.QUEEN, not me) and bad.pieces(chess.QUEEN, not me) and not good.pieces(chess.QUEEN, not me) and not good.pieces(chess.QUEEN, me) \
            and bad.king(me) is not None and danger(bad, me) > danger(good, me):
        out.append((3.1, "King safety", "lets the king come under fire",
                    f"In the better line the queens come off the board. Here {side(not me)} keeps the queen and can go after the king."))
    if size >= 4:
        count = lambda b: len(b.pieces(chess.PAWN, me)) - len(b.pieces(chess.PAWN, not me))
        same = all(len(bad.pieces(k, c)) == len(good.pieces(k, c)) for k in range(2, 6) for c in (True, False))
        if same and count(good) > count(bad) and not any(end_of(before, x[:size - 1]).is_capture(x[size - 1]) for x in (played, best)):
            out.append((3.4, "Lost material", "costs a pawn in the long run", f"{(size + 1) // 2} moves later {side(me)} has fewer pawns than in the better line."))
    return out


def together(board, squares):
    """'the queen on a6 and the knight on b4', the strongest first and three at most."""
    from .explain import VALUE, at
    names = [at(board, s) for s in sorted(squares, key=lambda s: (-VALUE[board.piece_type_at(s)], s))[:3]]
    return " and ".join(names)


def castles_on(before, line):
    """The move number on which the player castles in this line."""
    b = before.copy(stack=False)
    for move in line:
        if b.turn == before.turn and b.is_castling(move):
            return b.fullmove_number
        b.push(move)


TIMES = {1: "once", 2: "twice"}


def often(n):
    return TIMES.get(n, f"{n} times")


def gains(board, color):
    """The most `color` could win with one capture if it were their move."""
    from .motifs import exchange
    b = board.copy(stack=False)
    b.turn, b.ep_square = color, None
    return max((exchange(b, s) for s in chess.SquareSet(b.occupied_co[not color] & ~b.kings)), default=0)


def new_threat(before, move, best, reply):
    """`threat`, unless the better move would have allowed the same one without an answer to it."""
    after, good = end_of(before, [move]), end_of(before, [best])
    found = threat(after, reply)
    if found and reply in good.legal_moves and (same := threat(good, reply)) and same[0] >= found[0] and gains(good, before.turn) <= same[0]:
        return None
    return found


def threat(after, reply):
    """What the opponent's answer threatens that was not possible before it: mate, or winning something.

    Found by letting the opponent move twice in a row. -> (points, near the king, sentence) or None"""
    from .explain import VALUE, at
    from .motifs import exchange
    enemy, me = after.turn, not after.turn
    there = after.copy(stack=False)
    there.push(reply)
    if there.is_check() or there.is_game_over():
        return None  # no quiet threat: the check itself is the point
    if after.is_capture(reply) and exchange(there, reply.to_square):
        return None  # it is simply taken back
    again = there.copy(stack=False)
    again.turn, again.ep_square = enemy, None
    if again.status() != chess.STATUS_VALID:
        return None
    san, who, king = after.san(reply), side(enemy), there.king(me)
    for move in again.legal_moves:
        b = again.copy(stack=False)
        b.push(move)
        if b.is_checkmate():
            old = after.copy(stack=False)
            if move in old.legal_moves:
                old.push(move)
                if old.is_checkmate():
                    continue
            return 100, True, f"The answer is {san}, and it threatens mate with {again.san(move)}."
    best = None
    for sq in chess.SquareSet(there.occupied_co[me] & ~there.kings):
        gain = exchange(again, sq)
        if gain < 1 or gain <= exchange(after, sq):
            continue
        close = there.piece_type_at(sq) == chess.PAWN and chess.square_distance(sq, king) <= 2
        if best is None or (gain, close) > best[:2]:
            best = gain, close, sq
    if not best:
        return None
    gain, close, sq = best
    hits, guards = len(there.attackers(enemy, sq)), len(there.attackers(me, sq))
    beside = f", close to {side(me)}'s king" if close and king is not None and not few(there) else ""
    cheap = min((there.piece_type_at(s) for s in there.attackers(enemy, sq)), key=VALUE.get)
    odds = (f"A {chess.piece_name(cheap)} is worth less, so defending does not help." if guards and VALUE[cheap] < VALUE[there.piece_type_at(sq)] else
            f"It is attacked {often(hits)} and " + (f"defended {often(guards)}." if guards else "not defended."))
    return gain, bool(beside), f"The answer is {san}. {who} now wants to take {at(there, sq)}{beside}. {odds}"


def strong_reply(after, reply):
    """What makes the opponent's answer strong, if anything does. -> (theme, title ending, sentence) or None"""
    from .motifs import motifs
    found = {m["tag"]: m["text"] for m in motifs(after, reply, "best")}
    tag = next((t for t in STRONG if t in found), None)
    return ("Strong reply", "allows a strong reply", f"The answer is {after.san(reply)}. {found[tag]}") if tag else None


# The lesson that teaches each kind of mistake. A pair is (in the first ten moves, later); endgames come first.
LESSON = {
    "Fork": "middle/fork", "Pin": "middle/lines", "Skewer": "middle/lines", "Discovered attack": "middle/discovered",
    "Removed defender": "middle/defender", "Hanging piece": "middle/scan", "Unequal trade": "middle/count", "Lost material": "middle/count",
    "Trapped piece": "middle/trapped", "Strong reply": "middle/scan", "Missed tactic": "middle/scan", "Promotion": "ending/passed", "Passed pawn": "ending/passed",
    "King activity": "ending/active", "King safety": ("opening/king", "middle/king"), "Allowed mate": "middle/king", "Missed mate": "middle/king",
    "Lost initiative": "middle/king", "Development": "opening/develop", "Centre control": ("opening/centre", "middle/break"),
    "Piece activity": "middle/worst", "Pawn structure": "middle/weak", "Positional": ("opening/after", "middle/plan"),
}


def back_rank(before, move, line):
    """A mate on the first row, by a rook or queen, against a king behind its own pawns."""
    b = end_of(before, [move, *line])
    if not b.is_checkmate():
        return False
    king, to = b.king(b.turn), (line or [move])[-1].to_square
    return chess.square_rank(king) == (0 if b.turn else 7) == chess.square_rank(to) and b.piece_type_at(to) in (chess.ROOK, chess.QUEEN)


def study(before, theme, idea, ending, mates=()):
    """The id of the lesson worth reading after this mistake."""
    key = idea if theme == "Missed tactic" and idea else theme
    if ending == "loses the opposition":
        return "ending/opposition"
    if ending == "brings the queen out too early":
        return "opening/queen"
    if key in ("Allowed mate", "Missed mate") and any(back_rank(before, *m) for m in mates):
        return "middle/back"
    if key == "Positional" and few(before):
        return "ending/active"
    found = LESSON[key]
    return found if isinstance(found, str) else found[before.fullmove_number > 10]
