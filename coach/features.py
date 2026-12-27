"""Explains positional mistakes by comparing where two lines lead.

The factors are the classic imbalances used by chess teachers: king safety, development,
piece activity, pawn structure, centre and open files. Each sentence states counts taken
from the final positions of the played line and the better line.
"""
import chess

from .reasons import castles_on, few, reasons, together

MINORS = (chess.KNIGHT, chess.BISHOP)
CENTRE = (chess.D4, chess.E4, chess.D5, chess.E5)


def side(color):
    return "White" if color else "Black"


def count(n, word, plural=None):
    return f"{n} {word if n == 1 else plural or word + 's'}"


def play(board, line):
    b = board.copy(stack=False)
    castled = {True: False, False: False}
    for move in line:
        if b.is_castling(move):
            castled[b.turn] = True
        b.push(move)
    return b, castled


def measure(b, color):
    enemy = not color
    own, pawns = b.occupied_co[color], b.pieces(chess.PAWN, color)
    king = b.king(color)
    ring = chess.SquareSet(chess.BB_KING_ATTACKS[king] | chess.BB_SQUARES[king])
    raiders = set()
    for sq in ring:
        raiders |= set(b.attackers(enemy, sq))
    raiders = {s for s in raiders if b.piece_type_at(s) not in (chess.PAWN, chess.KING)}
    enemy_pawn_hits = chess.SquareSet()
    for sq in b.pieces(chess.PAWN, enemy):
        enemy_pawn_hits |= b.attacks(sq)
    reach = 0
    for kind in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
        for sq in b.pieces(kind, color):
            reach += len(b.attacks(sq) - chess.SquareSet(own) - enemy_pawn_hits)
    files = [chess.square_file(s) for s in pawns]
    isolated = [s for s in pawns if not {chess.square_file(s) - 1, chess.square_file(s) + 1} & set(files)]
    home = chess.SquareSet(chess.BB_RANK_1 if color else chess.BB_RANK_8)
    waiting = [s for kind in MINORS for s in b.pieces(kind, color) if s in home]
    rooks = [s for s in b.pieces(chess.ROOK, color) if chess.square_file(s) not in files]
    return {"raiders": len(raiders), "names": raiders, "reach": reach, "isolated": isolated,
            "doubled": sorted({chess.FILE_NAMES[f] for f in files if files.count(f) > 1}),
            "waiting": len(waiting), "rooks": len(rooks),
            "centre": sum(len(b.attackers(color, s)) + 2 * (b.piece_type_at(s) == chess.PAWN and b.color_at(s) == color)
                          for s in CENTRE)}


def compare(before, played, best):
    """-> [(theme, title ending, sentence)] with the clearest differences first.

    `played` and `best` are move lists starting from `before`.
    """
    size = min(len(played), len(best))
    if size < 3:
        return []
    me = before.turn
    bad, bad_castled = play(before, played[:size])
    good, good_castled = play(before, best[:size])
    if bad.king(me) is None or bad.is_game_over() or good.is_game_over():
        return []
    a, b = measure(bad, me), measure(good, me)            # mine: here, better line
    x, y = measure(bad, not me), measure(good, not me)    # opponent's
    who, other = side(me), side(not me)
    found = []

    def add(weight, theme, ending, text):
        found.append((weight, theme, ending, text))

    if good_castled[me] and not bad_castled[me] and before.king(me) in (chess.E1, chess.E8):
        add(3.2, "King safety", "leaves the king in the centre",
            f"In the better line {who} castles on move {castles_on(before, best[:size])}, "
            "while here the king is still in the middle.")
    ending = few(before)
    hunted = lambda color: not ending or before.pieces(chess.QUEEN, not color)  # without queens few kings are in danger
    extra = a["raiders"] - b["raiders"]
    if hunted(me) and extra >= 1 and a["raiders"] >= 2:
        add(1.5 * extra + (a["raiders"] >= 3), "King safety", "lets the king come under fire",
            f"A few moves later {together(bad, a['names'])} aim at the squares around {who}'s king. "
            + (f"In the better line only {together(good, b['names'])} {'does' if b['raiders'] == 1 else 'do'}." if b["raiders"] else "In the better line no enemy piece does."))
    eased = y["raiders"] - x["raiders"]
    if hunted(not me) and eased >= 1 and y["raiders"] >= 2:
        add(1.3 * eased, "Lost initiative", "lets the attack fade",
            f"In the better line {count(y['raiders'], 'piece')} of {who} would aim at {other}'s king. "
            + (f"Here it is only {x['raiders']}." if x["raiders"] else "Here there is none."))
    if before.fullmove_number <= 14:
        behind = (a["waiting"] - b["waiting"]) + (y["waiting"] - x["waiting"])
        if behind >= 1:
            mine = a["waiting"] - b["waiting"]
            text = (f"{who} still has {count(a['waiting'], 'knight or bishop', 'knights and bishops')} on the back rank, "
                    f"against {b['waiting']} in the better line." if mine > 0 else
                    f"{other} gets to develop freely: {count(x['waiting'], 'minor piece')} left at home, "
                    f"against {y['waiting']} in the better line.")
            add(1.6 * behind, "Development", "loses time in development", text)
    drop = (b["reach"] - a["reach"]) + (x["reach"] - y["reach"])
    if drop >= 8:
        mine, theirs = b["reach"] - a["reach"], x["reach"] - y["reach"]
        text = (f"{who}'s pieces become more passive: they reach {a['reach']} safe squares, "
                f"against {b['reach']} in the better line." if mine >= theirs else
                f"{other}'s pieces become more active: they reach {x['reach']} safe squares, "
                f"against {y['reach']} in the better line.")
        add(drop / 7, "Piece activity", "gives up piece activity", text)
    weak = [s for s in a["isolated"] if s not in b["isolated"]]
    if len(a["isolated"]) > len(b["isolated"]) and weak:
        add(1.4, "Pawn structure", "damages the pawn structure",
            f"{who} is left with an isolated pawn on {chess.square_name(weak[0])}: "
            "no neighbouring pawn can ever defend it.")
    doubled = [f for f in a["doubled"] if f not in b["doubled"]]
    if len(a["doubled"]) > len(b["doubled"]):
        add(1.2, "Pawn structure", "damages the pawn structure",
            f"{who} gets doubled pawns on the {doubled[0]}-file, which cannot protect each other.")
    centre = (b["centre"] - a["centre"]) + (x["centre"] - y["centre"])
    if centre >= 4 and not ending:
        add(centre / 3.2, "Centre control", "gives up the centre",
            f"{other} gets the better grip on the four central squares (d4, e4, d5, e5). "
            f"The better line keeps {who}'s pawns and pieces fighting for them.")
    if y["rooks"] <= x["rooks"] - 1 or b["rooks"] >= a["rooks"] + 1:
        text = (f"The better line puts a {who} rook on a file without {who} pawns, where it can work. Here it stays blocked."
                if b["rooks"] > a["rooks"] else
                f"{other} gets a rook onto a file with no {other} pawns in its way.")
        add(1.1, "Piece activity", "leaves the rooks less active", text)

    found += reasons(before, played, best)
    found.sort(key=lambda f: -f[0])
    seen, out = set(), []
    for _, theme, ending, text in found:
        if theme not in seen:
            seen.add(theme)
            out.append((theme, ending, text))
    if found and found[0][0] < 1.15:  # too thin for a headline; mention it without blaming it
        return [("Positional", "", out[0][2])]
    return out[:3]
