"""Names what one game was: its opening, the kind of middlegame and endgame, the traps and the ideas from the lessons.

Everything here is recognised on the board by a fixed rule, for White and for Black. What no rule can recognise is left out."""
from collections import Counter

import chess

from . import found, library, report, traps

W, B = chess.WHITE, chess.BLACK
Q, R, BISHOP, N, P = chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT, chess.PAWN
# Lessons whose rule names an idea on the board, with what it says about the side that had it.
IDEAS = {
    "opening/gambit": "", "opening/f7": "took on this square", "opening/lead": "was ahead in development", "opening/queen": "brought the queen out early",
    "middle/fork": "attacked two things at once", "middle/lines": "used a pin or a skewer", "middle/discovered": "opened a line with a double threat", "middle/smother": "gave this mate",
    "middle/files": "had a rook on an open file", "middle/outpost": "had a knight on an outpost",
    "ending/opposition": "", "ending/square": "", "ending/edge": "", "ending/lucena": "", "ending/queenpawn": "", "ending/wrong": "", "ending/stalemate": "",
}
RULES = {"opening/gambit": found.gambit, "opening/f7": found.f7, "opening/lead": found.lead, "opening/queen": found.queen,
         "middle/fork": found.labelled("Fork"), "middle/lines": found.labelled("Pin", "Skewer"), "middle/discovered": found.labelled("Discovered attack", "Discovered check", "Double check"),
         "middle/smother": found.last_mate(found.shut_in), "middle/files": found.files, "middle/outpost": found.outpost,
         "ending/opposition": found.opposition, "ending/square": found.race, "ending/edge": found.edge, "ending/lucena": found.rook_pawn,
         "ending/queenpawn": found.queen_pawn, "ending/wrong": found.wrong, "ending/stalemate": found.stalemate}


# ---------- the kind of middlegame ----------

def pawns(b, color, *files):
    return [s for s in b.pieces(P, color) if chess.square_file(s) in files]


def opposite_castling(b):
    w, k = b.king(W), b.king(B)
    f, g = chess.square_file(w), chess.square_file(k)
    return bool(b.queens) and chess.square_rank(w) == 0 and chess.square_rank(k) == 7 and (f <= 2 and g >= 6 or g <= 2 and f >= 6)


def isolated(b):
    """One side has a queen's pawn with no neighbours, and the other side has no pawn on that file."""
    return any(len(pawns(b, c, 3)) == 1 and not pawns(b, c, 2, 4) and not pawns(b, not c, 3) for c in (W, B))


def closed(b):
    """On the d-file and on the e-file a white pawn stands right in front of a black one."""
    return all(any(b.piece_at(s + 8) == chess.Piece(P, B) for s in pawns(b, W, f) if s < 56) for f in (3, 4))


MIDDLE = [
    ("Kings on opposite sides", "Both sides can push pawns at the enemy king. The faster attack usually wins.", "middle/storm", opposite_castling),
    ("Middlegame without queens", "The kings are safer, so small advantages and active pieces count more.", "", lambda b: not b.queens),
    ("Closed centre", "The centre pawns block each other. Play on the side where your pawns point, and look for a pawn break.", "middle/break", closed),
    ("Isolated queen's pawn", "The side with the pawn gets active pieces. The other side blocks the pawn and trades pieces.", "middle/weak", isolated),
    ("Open centre", "No pawns on the d-file and e-file. Lines are open, so active pieces and a safe king count most.", "middle/files", lambda b: not pawns(b, W, 3, 4) and not pawns(b, B, 3, 4)),
]
MIXED = ("Centre not settled yet", "Pawns can still trade or push past each other in the centre. Watch what every pawn move there opens.", "middle/plan")


def middlegame(boards, a, z):
    """The first kind on the list that lasts for at least a third of the middlegame."""
    for name, about, study, test in MIDDLE:
        there = [i for i in range(a, z) if test(boards[i])]
        if len(there) >= max(4, (z - a) / 3):
            return {"name": name, "about": about, "study": study, "ply": there[0]}
    return {"name": MIXED[0], "about": MIXED[1], "study": MIXED[2], "ply": a}


# ---------- the kind of endgame ----------

def endgame_kind(b):
    c = found.count(b)
    n = {p: (c[p, W], c[p, B]) for p in (Q, R, BISHOP, N)}
    kinds = {p for p in n if sum(n[p])}
    if not kinds:
        return ("Pawn endgame", "Only kings and pawns are left. The king becomes a strong piece, and every tempo counts.", "ending/square")
    if kinds == {R}:
        if all(n[R]):
            return ("Rook endgame", "The most common endgame. An active rook is often worth more than a pawn.", "ending/rook")
        return ("Rook against pawns", "Stop the pawns with the help of the king.", "")
    if kinds == {Q}:
        return ("Queen endgame", "A pawn close to promotion counts more than the number of pawns. Watch out for endless checks.", "") if all(n[Q]) else ("Queen against pawns", "The queen usually wins, unless a pawn is about to promote.", "ending/queenpawn")
    if kinds == {BISHOP} and n[BISHOP] == (1, 1):
        if found.opposite_bishops(b):
            return ("Bishops of opposite colours", "Often a draw, even with an extra pawn or two.", "ending/opposite")
        return ("Bishops of the same colour", "Pawns that stand on the colour of the bishops are weak.", "")
    if kinds == {N} and n[N] == (1, 1):
        return ("Knight endgame", "Much like a pawn endgame: an outside passed pawn is very strong.", "")
    minor = {c: n[BISHOP][i] + n[N][i] for i, c in enumerate((W, B))}
    if kinds <= {BISHOP, N}:
        if minor[W] == minor[B] == 1:
            return ("Bishop against knight", "The bishop likes pawns on both sides of the board, the knight a blocked position on one side.", "")
        return ("Bishops and knights", "Trade pieces when you are ahead, keep them when you are behind.", "")
    if kinds <= {R, BISHOP, N}:
        return ("Rooks with bishops or knights", "Activity first: bring the king closer and find an open file for the rook.", "ending/active")
    return ("Endgame with queens and other pieces", "The king is not safe yet, so mating threats still count.", "ending/active")


def endgame(boards, a, z):
    """The kind that was on the board for the longest time."""
    kinds = [endgame_kind(boards[i]) for i in range(a, z)]
    name, about, study = Counter(kinds).most_common(1)[0][0]
    return {"name": name, "about": about, "study": study, "ply": a + kinds.index((name, about, study))}


# ---------- one game ----------

def bounds(boards):
    """Where the middlegame and the endgame begin, as on the chart."""
    at = [report.phase(b.fen(), b.fullmove_number) for b in boards[:-1]]
    n = len(at)
    end = at.index("Endgame") if "Endgame" in at else n
    return min(at.index("Middlegame") if "Middlegame" in at else end, end), end


def opening(g, header):
    if g.standard:
        named = found.opening_names()
        for i in range(min(len(g.moves), 40), 0, -1):
            if g.boards[i].epd() in named:
                family, name = named[g.boards[i].epd()]
                return {"name": f"{family}: {name}" if name else family, "family": family, "ply": i, "about": "", "study": ""}
    if header and header != "?":
        return {"name": header, "family": "", "ply": 0, "about": "", "study": ""}
    return None


def identify(row, say=lambda pair: pair[0]):
    """`say` picks the language of a trap's name."""
    white, black = (found.Game(row | {"side": s}) for s in ("white", "black"))
    boards, n = white.boards, len(white.moves)
    if not n:
        return {"phases": [], "traps": [], "ideas": []}
    middle, end = bounds(boards)
    phases = []
    if first := opening(white, row.get("opening")):
        phases.append(first | {"phase": "Opening"})
    # a stretch of two moves or less has no character of its own
    if end - middle > 4:
        phases.append(middlegame(boards, middle, end) | {"phase": "Middlegame"})
    if n - end > 4:
        phases.append(endgame(boards, end, n + 1) | {"phase": "Endgame"})
    met = []
    for t in traps.TRAPS:
        for i, kind in found.trap_rule(t)(white):
            victim = "black" if t["color"] == "white" else "white"
            met.append({"id": t["id"], "name": say(t["name"]), "ply": i + 1, "color": victim, "fell": kind != "seen"})
    ideas = []
    for study, rule in RULES.items():
        sides = {}
        for color, g in (("white", white), ("black", black)):
            hits = [i + 1 for i, kind in rule(g) if IDEAS[study] == "" or kind != "bad"]
            if hits:
                sides[color] = hits
        if not IDEAS[study]:  # about the position, so it belongs to both
            if sides:
                ideas.append({"study": study, "color": "", "text": "", "plies": sorted(set(sum(sides.values(), [])))})
        else:
            ideas += [{"study": study, "color": c, "text": IDEAS[study], "plies": hits} for c, hits in sides.items()]
    return {"phases": phases, "traps": met, "ideas": sorted(ideas, key=lambda x: x["plies"][0])}
