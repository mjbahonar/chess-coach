"""Turns engine lines into a plain-language reason for why a move was bad.

Every sentence here is backed by something checked on the board. When no
concrete reason is found, the text says so instead of inventing one.
"""
import chess

from .features import compare
from .lessons import LESSONS
from .reasons import SHELTER, shelter, strong_reply, study, new_threat

VERSION = "9"  # raise this to rewrite the explanations of games already analysed

FAR = 8  # a longer forced mate is no help to a person: say what else changed
VALUE = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
         chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
SLIDERS = (chess.BISHOP, chess.ROOK, chess.QUEEN)


def side(color):
    return "White" if color else "Black"


def name(piece_type):
    return chess.piece_name(piece_type)


def balance(board, pov):
    return sum(v * (len(board.pieces(p, pov)) - len(board.pieces(p, not pov)))
               for p, v in VALUE.items())


def net_material(board, line, pov, limit=10):
    """Material change for `pov` along `line`, read at the last quiet position."""
    b = board.copy(stack=False)
    start = balance(b, pov)
    net = 0
    last_was_capture = False
    for i, move in enumerate(line):
        noisy = b.is_capture(move) or b.is_check() or move.promotion
        if i and not noisy:
            net = balance(b, pov) - start
        if i >= limit:
            return net
        last_was_capture = b.is_capture(move)
        b.push(move)
    if line and not last_was_capture and not b.is_check():
        net = balance(b, pov) - start
    return net


def material_swing(board, line, pov):
    """Like net_material, but a lone pawn only counts if it falls quickly."""
    net = net_material(board, line, pov)
    if abs(net) == 1:
        return net_material(board, line, pov, limit=5)
    return net


def later_victims(board, line, color):
    """Original squares of `color` pieces that get captured along `line`."""
    b = board.copy(stack=False)
    origin = {sq: sq for sq in chess.SquareSet(b.occupied_co[color])}
    lost = []
    for move in line[:9]:
        if b.turn == color:
            if move.from_square in origin:
                origin[move.to_square] = origin.pop(move.from_square)
        elif b.is_capture(move):
            sq = move.to_square
            if b.is_en_passant(move):
                sq = chess.square(chess.square_file(sq), chess.square_rank(move.from_square))
            if sq in origin:
                lost.append(origin.pop(sq))
        b.push(move)
    return lost


def at(board, sq):
    return f"the {name(board.piece_type_at(sq))} on {chess.square_name(sq)}"


def can_recapture(after, sq):
    return any(m.to_square == sq for m in after.legal_moves)


def is_trapped(after, sq):
    """The piece on `sq` (side to move) has no square where it is not attacked."""
    piece = after.piece_at(sq)
    for move in after.legal_moves:
        if move.from_square != sq:
            continue
        target = after.piece_type_at(move.to_square)
        if target and VALUE[target] >= VALUE[piece.piece_type]:
            return False
        nxt = after.copy(stack=False)
        nxt.push(move)
        if not nxt.is_attacked_by(not piece.color, move.to_square):
            return False
    return True


def tactic(board, line, gain, later=False):
    """Name the idea behind line[0], which wins `gain` points. -> (theme, sentence)"""
    key = line[0]
    attacker, victim = board.turn, not board.turn
    san = board.san(key)
    after = board.copy(stack=False)
    after.push(key)
    to = key.to_square
    piece = after.piece_type_at(to)
    lost = [sq for sq in later_victims(after, line[1:], victim) if after.piece_type_at(sq)]
    big = [sq for sq in lost if after.piece_type_at(sq) != chess.PAWN]

    if key.promotion:
        return "Promotion", f"{san} promotes a pawn."

    captured = None
    if board.is_capture(key):
        captured = chess.PAWN if board.is_en_passant(key) else board.piece_type_at(to)
        what = f"{side(victim)}'s {name(captured)} on {chess.square_name(to)}"
        if VALUE[captured] >= gain - 1:
            if not can_recapture(after, to):
                return "Hanging piece", f"{san} takes {what} for free: nothing can recapture."
            if VALUE[captured] - VALUE[piece] >= max(1, gain - 1):
                return "Unequal trade", (f"{san} takes {what} with a less valuable piece "
                                     f"({name(piece)}), so even a recapture loses material.")
            if len(line) > 1 and line[1].to_square != to:
                return "Lost material", (f"{san} takes {what}, and {side(victim)} "
                                         "has no good way to take back.")

    targets = []
    for sq in after.attacks(to):
        p = after.piece_at(sq)
        if not p or p.color != victim or p.piece_type == chess.PAWN:
            continue
        if (p.piece_type == chess.KING or VALUE[p.piece_type] > VALUE[piece]
                or not after.attackers(victim, sq)):
            targets.append(sq)
    if len(targets) >= 2 and any(sq in lost for sq in targets):
        targets.sort(key=lambda s: -(100 if after.piece_type_at(s) == chess.KING
                                     else VALUE[after.piece_type_at(s)]))
        names = " and ".join(at(after, s) for s in targets[:2])
        return "Fork", f"{san} forks {names}; they cannot both be saved."

    for sq in big:
        new = after.attackers(attacker, sq) - board.attackers(attacker, sq)
        new.discard(to)
        if new:
            return "Discovered attack", (f"{san} uncovers an attack from {at(after, min(new))} "
                                         f"on {at(after, sq)}.")

    if piece in SLIDERS:
        for front in after.attacks(to):
            p = after.piece_at(front)
            if not p or p.color != victim or p.piece_type == chess.PAWN:
                continue
            xray = after.copy(stack=False)
            xray.remove_piece_at(front)
            for back in xray.attacks(to) - after.attacks(to):
                q = after.piece_at(back)
                if not q or q.color != victim or q.piece_type == chess.PAWN:
                    continue
                front_worth = 100 if p.piece_type == chess.KING else VALUE[p.piece_type]
                back_worth = 100 if q.piece_type == chess.KING else VALUE[q.piece_type]
                if back in lost and front_worth > back_worth:
                    return "Skewer", (f"{san} attacks {at(after, front)}; when it moves, "
                                      f"{at(after, back)} behind it falls.")
                if front in lost and back_worth > front_worth:
                    return "Pin", (f"{san} pins {at(after, front)} against "
                                   f"{at(after, back)}, and the pinned piece is lost.")

    for sq in big:
        if after.is_pinned(victim, sq):
            return "Pin", (f"{at(after, sq).capitalize()} is pinned to its king, "
                           f"and {san} takes advantage of that.")

    if captured:
        for sq in big:
            if to in board.attackers(victim, sq) and not (len(line) > 1 and line[1].from_square == sq):
                return "Removed defender", (f"{san} removes the {name(captured)} that was "
                                            f"defending {at(after, sq)}.")

    for sq in big:
        if to in after.attackers(attacker, sq):
            if not after.is_check() and is_trapped(after, sq):
                return "Trapped piece", f"{san} traps {at(after, sq)}: it has no safe square."
            return "Lost material", f"{san} attacks {at(after, sq)}, which is lost in the main line."

    # The point may come one move later in the line.
    if not later and len(line) > 2:
        b = after.copy(stack=False)
        reply = b.san(line[1])
        b.push(line[1])
        rest = material_swing(b, line[2:], attacker)
        if rest >= max(1, gain - 1):
            theme, text = tactic(b, line[2:], rest, later=True)
            if theme != "Lost material":
                text = "the" + text[3:] if text.startswith("The ") else text
                return theme, f"After {san} {reply}, {text}"

    if len(lost) == 1 and not captured and abs(VALUE[after.piece_type_at(lost[0])] - gain) <= 1:
        return "Lost material", f"{san} starts a sequence in which {side(victim)} loses {at(after, lost[0])}."
    return "Lost material", f"{san} starts a sequence of moves that wins {amount(gain)}."


def amount(points):
    return {1: "a pawn", 2: "about two pawns' worth of material",
            3: "about a minor piece (3 points)", 4: "about 4 points of material",
            5: "about a rook (5 points)", 9: "about a queen (9 points)"}.get(points, f"about {points} points of material")


def cause(before, move, reply):
    """Why the reply's capture works now: what the played move changed."""
    after = before.copy(stack=False)
    after.push(move)
    if not after.is_capture(reply) or after.is_en_passant(reply):
        return None
    me, sq = before.turn, reply.to_square
    moved = name(before.piece_type_at(move.from_square))
    target = after.piece_type_at(sq)
    a, d = len(after.attackers(not me, sq)), len(after.attackers(me, sq))
    times = ["", "once", "twice"]
    odds = (f" It is attacked {times[a] if a < 3 else f'{a} times'} and "
            f"{'not defended' if d == 0 else 'defended ' + (times[d] if d < 3 else f'{d} times')}.")
    if sq == move.to_square:
        return f"The {name(target)} moved to a square {side(not me)} already controls." + odds
    if move.from_square in before.attackers(me, sq) and move.to_square not in after.attackers(me, sq):
        return f"The {moved} was defending {at(after, sq)}, and this move leaves it." + odds
    if reply.from_square not in before.attackers(not me, sq):
        return f"Moving the {moved} opened the line towards {at(after, sq)}." + odds
    return f"{at(after, sq).capitalize()} was already under attack, and this move does not deal with it." + odds


def standing(win):
    if win >= 85:
        return "winning"
    if win >= 62:
        return "better"
    if win > 38:
        return "roughly equal"
    if win > 15:
        return "worse"
    return "losing"


def observations(before, move):
    """Checkable positional side effects. Facts to look at, not proof of the cause."""
    me = before.turn
    after = before.copy(stack=False)
    after.push(move)
    piece = before.piece_type_at(move.from_square)
    out = []
    if before.has_castling_rights(me) and not after.has_castling_rights(me) and not before.is_castling(move):
        out.append(f"{side(me)} gives up the right to castle.")
    if shelter(before, move):
        out.append(SHELTER)
    if piece == chess.QUEEN and before.fullmove_number <= 8 and chess.square_rank(move.to_square) not in ((0, 1) if me else (6, 7)):
        out.append("The queen comes out early, where it can be chased with tempo.")
    if piece in (chess.KNIGHT, chess.BISHOP) and before.fullmove_number <= 10 and not before.is_capture(move):
        home = chess.BB_RANK_1 if me else chess.BB_RANK_8
        waiting = (before.knights | before.bishops) & before.occupied_co[me] & home
        if not chess.BB_SQUARES[move.from_square] & home and waiting:
            out.append("It moves an already developed piece again while others are still at home.")
    pawns = after.pieces(chess.PAWN, me)
    old = before.pieces(chess.PAWN, me)
    for f in range(8):
        mask = chess.BB_FILES[f]
        if len(pawns & mask) > 1 and len(pawns & mask) > len(old & mask):
            out.append(f"It creates doubled pawns on the {chess.FILE_NAMES[f]}-file.")
    return out


def says_enough(theme):
    """Themes that name the mistake better than 'allows a strong reply' does."""
    return theme in ("Lost material", "Passed pawn", "Development")


def explain(before, move, best_line, reply_line, mate_before, mate_after, win_before, win_after):
    """Mate values and win chances are from the point of view of the player moving."""
    me = before.turn
    after = before.copy(stack=False)
    after.push(move)
    san, best_san = before.san(move), before.san(best_line[0])
    points, idea, ending = [], None, ""
    mate_before, mate_after = (None if m is None or abs(m) > FAR else m for m in (mate_before, mate_after))
    state, now = standing(win_before), standing(win_after)

    played_net = material_swing(before, [move] + reply_line, me)
    best_net = material_swing(before, best_line, me)

    if mate_before is not None and mate_before > 0:
        better = f"{best_san} forces mate in {mate_before}."
    elif best_net >= 1 and best_net > played_net:
        better = f"{best_san} was better. " + tactic(before, best_line, best_net)[1]
    else:
        better = (f"{best_san} was better, although {side(me)} is still {state}."
                  if state in ("worse", "losing") else
                  f"{best_san} was better: it keeps {side(me)} {state}." if state != "roughly equal" else
                  f"{best_san} was better and keeps the game roughly equal.")

    if mate_after is not None and mate_after < 0 and reply_line:
        theme = "Allowed mate"
        title = f"{san} allows a forced mate"
        text = f"{side(not me)} now has mate in {-mate_after}, starting with {after.san(reply_line[0])}."
    elif mate_before is not None and mate_before > 0 and not (mate_after and mate_after > 0):
        theme = "Missed mate"
        title = f"{san} misses a forced mate"
        text = f"{side(me)} had mate in {mate_before}, starting with {best_san}."
    elif played_net <= -1 and best_net > played_net and reply_line:
        theme, how = tactic(after, reply_line, -played_net)
        title = f"{san} loses {amount(-played_net)}"
        text = how
        why = cause(before, move, reply_line[0])
        if why:
            points.append(why)
    elif best_net >= 1 and best_net > played_net:
        idea, how = tactic(before, best_line, best_net)
        theme = "Missed tactic"
        title = f"{san} misses a chance to win {amount(best_net)}"
        text = how
        better = f"{best_san} was the move to find."
    else:
        theme = "Positional"
        ending = "weakens the position"
        text = "No material is lost in the next few moves, but the other plan was stronger."
        found = compare(before, [move] + reply_line, best_line)
        if found and found[0][1]:
            theme, ending, text = found.pop(0)
        elif reply_line and reply_line[0] != (best_line[1:] or [None])[0] and (strong := strong_reply(after, reply_line[0])):
            theme, ending, text = strong
        elif state == now == "winning":
            ending, text = "makes the win slower", f"{side(me)} is still winning, but the better move gets there faster."
        elif state == now == "losing":
            ending, text = "makes the defence harder", f"{side(me)} was already losing, and this makes it easier for {side(not me)}."
        elif found:
            text = found.pop(0)[2]
        title = f"{san} {ending}"
        points += [r[2] for r in found] + [t for t in observations(before, move) if t not in text]
        # The opponent's answer shows best what went wrong, so it comes first when it is a real threat.
        if reply_line and theme != "Strong reply" and (danger := new_threat(before, move, best_line[0], reply_line[0])):
            gain, close, sentence = danger
            if gain >= 2 or close and theme == "King safety" or theme == "Positional":
                if theme != "King safety" and not says_enough(theme):
                    theme, ending = "Strong reply", "allows a strong reply"
                    title = f"{san} {ending}"
                points.insert(0, text)
                text = sentence
            else:
                points.insert(0, sentence)

    if state != now:
        points.append(f"{side(me)} goes from {state} to {now}.")
    what, habit = LESSONS[idea or theme]
    if theme == "Missed tactic":
        habit = "On every turn, go through your own checks, captures and threats before you look at quiet moves."
        if idea == "Lost material":  # says nothing more than the theme does
            idea, what = None, "A forced sequence can win material even when no single move takes it at once."
    return {"theme": theme, "idea": idea, "title": title, "text": text, "points": list(dict.fromkeys(p for p in points if p != text)), "better": better,
            "study": study(before, theme, idea, ending, ((move, reply_line), (best_line[0], best_line[1:]))),
            "lesson": what, "habit": habit, "chance": [round(win_before), round(win_after)]}
