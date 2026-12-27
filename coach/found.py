"""How often a lesson, an opening or a trap came up in your own games, and how those games went.

Lessons about a tactic or a mistake are read from the analysis. Lessons about a kind of position (castling, open files, rook endgames)
are recognised on the board. What no simple rule can recognise is said to be so, never guessed."""
import io
import json

import chess
import chess.pgn

from . import ideas, library, openings, report, traps

W, B = chess.WHITE, chess.BLACK
MINOR = {W: (chess.B1, chess.G1, chess.C1, chess.F1), B: (chess.B8, chess.G8, chess.C8, chess.F8)}
SHOWN = 30  # examples sent to the page


class Game:
    """One analysed game, prepared once: the board after every move and your side."""

    def __init__(self, row):
        parsed = chess.pgn.read_game(io.StringIO(row["pgn"]))
        self.id, self.me = row["id"], row["side"] == "white"
        self.info = {"game": row["id"], "white": row["white"], "black": row["black"], "date": row["date"]}
        self.how = report.outcome(row["side"], row["result"])
        self.moves, board = list(parsed.mainline_moves()), parsed.board()
        self.standard = board.fen() == chess.STARTING_FEN
        self.boards, self.sans = [board.copy(stack=False)], []
        for m in self.moves:
            self.sans.append(board.san(m))
            board.push(m)
            self.boards.append(board.copy(stack=False))
        self.plies = json.loads(row["analysis"])["plies"] if row["analysis"] else []

    def mine(self, i):
        return self.boards[i].turn == self.me

    def hit(self, i, kind):
        """`i` counts moves from 0; the page counts from 1."""
        b = self.boards[i]
        return self.info | {"ply": i + 1, "san": self.sans[i], "number": b.fullmove_number, "turn": "white" if b.turn else "black", "kind": kind, "how": self.how}


_games = {}


def games(store):
    out, seen = [], set()
    for r in store.all("SELECT id, key, side, result, LENGTH(analysis) size FROM games WHERE side IN ('white','black') AND status='done' ORDER BY date DESC, id DESC"):
        key = (str(store.path), r["id"], r["key"], r["side"], r["result"], r["size"])
        seen.add(key)
        game = _games.get(key)
        if not game:
            rows = store.all("SELECT * FROM games WHERE id=?", (r["id"],))
            if not rows:  # deleted meanwhile
                continue
            game = _games[key] = Game(rows[0])
        out.append(game)
    for key in [k for k in list(_games) if k not in seen]:  # two pages may ask at the same time
        _games.pop(key, None)
    return [g for g in out if g.moves]


def count(board):
    """Pieces on the board without kings: {(type, color): number}"""
    return {(p, c): len(board.pieces(p, c)) for p in range(1, 6) for c in (W, B)}


# ---------- each rule looks at one game and gives [(move index, "good" | "bad" | "seen")] ----------

def first(g, test, kind="seen", start=0, stop=None):
    """The first moment when the board after a move passes the test."""
    for i in range(start, min(len(g.moves), stop or len(g.moves))):
        if test(g.boards[i + 1]):
            return [(i, kind)]
    return []


def until(number):
    return number * 2


def centre(g):
    pair = (chess.D4, chess.E4) if g.me else (chess.D5, chess.E5)
    return first(g, lambda b: all(b.piece_at(s) == chess.Piece(chess.PAWN, g.me) for s in pair), "good", stop=until(12))


def develop(g):
    left = set(MINOR[g.me])
    for i in range(min(len(g.moves), until(12))):
        left -= {g.moves[i].from_square, g.moves[i].to_square}
        if not left:
            return [(i, "good")]
    return [(until(12) - 1, "bad")] if len(g.moves) >= until(12) else []


def castle(g):
    for i, m in enumerate(g.moves):
        if g.mine(i) and g.boards[i].is_castling(m):
            return [(i, "good" if i < until(12) else "seen")]
    return [(until(15) - 1, "bad")] if len(g.moves) >= until(15) else []


def queen(g):
    for i in range(min(len(g.moves), until(5))):
        if g.mine(i) and g.boards[i].piece_type_at(g.moves[i].from_square) == chess.QUEEN and not g.boards[i].is_capture(g.moves[i]):
            return [(i, "seen")]
    return []


def f7(g):
    for i in range(min(len(g.moves), until(12))):
        b, m = g.boards[i], g.moves[i]
        if m.to_square == (chess.F7 if b.turn else chess.F2) and b.is_capture(m) and b.piece_type_at(m.from_square) != chess.KING:
            return [(i, "good" if g.mine(i) else "bad")]
    return []


def lead(g):
    """At least two more of your bishops and knights are out than theirs after the opening."""
    out = {W: set(), B: set()}
    for i in range(min(len(g.moves), until(9))):
        c = g.boards[i].turn
        if g.moves[i].from_square in MINOR[c]:
            out[c].add(g.moves[i].from_square)
        if i >= 8 and len(out[g.me]) - len(out[not g.me]) >= 2:
            return [(i, "seen")]
    return []


GAMBITS = [ideas.stand(x).epd() for x in ("e4 e5 f4", "d4 d5 c4", "e4 e5 d4 exd4 c3", "e4 c5 d4 cxd4 c3", "e4 c5 b4", "e4 e5 Nf3 Nc6 Bc4 Bc5 b4", "e4 e5 Nf3 Nc6 d4 exd4 Bc4", "e4 e5 Nf3 Nc6 d4 exd4 c3", "d4 d5 e4",
                                           "d4 Nf6 c4 e5", "d4 e5", "e4 d5 exd5 Nf6 c4 e6", "e4 e5 Nf3 d5", "e4 e5 Nf3 f5", "d4 Nf6 c4 c5 d5 b5", "d4 d5 c4 e5", "e4 e5 Nf3 Nc6 Bc4 Nd4", "e4 e5 Nf3 Nf6 Nxe5 Nc6", "f4 e5")]


def gambit(g):
    return first(g, lambda b: b.epd() in GAMBITS, stop=until(6)) if g.standard else []


def by_study(*names):
    """Your own mistakes that belong to this lesson."""
    return lambda g: [(i, "bad") for i, p in enumerate(g.plies) if g.mine(i) and "why" in p and p["why"].get("study") in names]


def threat(g):
    """Early mistakes that simply gave something away."""
    return [(i, "bad") for i, p in enumerate(g.plies[:until(12)]) if g.mine(i) and "why" in p and p["why"]["theme"] in ("Hanging piece", "Lost material", "Trapped piece", "Strong reply", "Allowed mate")]


def shut_in(b):
    """Mate by a knight, with the king's own pieces around him."""
    king = b.king(b.turn)
    return b.is_checkmate() and all(b.piece_type_at(s) == chess.KNIGHT for s in b.checkers()) and all(b.color_at(s) == b.turn for s in chess.SquareSet(chess.BB_KING_ATTACKS[king]))


def last_mate(test):
    return lambda g: [(len(g.moves) - 1, "good" if g.mine(len(g.moves) - 1) else "bad")] if test(g.boards[-1]) else []


def labelled(*names):
    """Your good moves that carry one of these labels. Uses the same labels as the review page."""
    def rule(g):
        out = []
        for i, p in enumerate(g.plies):
            if g.mine(i) and p["cls"] in ("best", "good", "excellent", "great", "brilliant") and any(m["tag"] in names for m in labels(g)[i]):
                out.append((i, "good"))
        return out
    return rule




def labels(g):
    if not hasattr(g, "labels"):
        from .motifs import motifs
        found, taken = [], None
        for i, p in enumerate(g.plies):
            b, m = g.boards[i], g.moves[i]
            found.append(motifs(b, m, p["cls"], taken == m.to_square) if g.mine(i) else [])
            taken = m.to_square if b.is_capture(m) else None
        g.labels = found  # only when complete: another page may be reading it
    return g.labels


def both(*rules):
    return lambda g: sorted({hit for rule in rules for hit in rule(g)})


def storm(g):
    def apart(b):
        w, k = (chess.square_file(b.king(c)) for c in (W, B))
        return chess.square_rank(b.king(W)) == 0 and chess.square_rank(b.king(B)) == 7 and (w <= 2 and k >= 6 or k <= 2 and w >= 6) and bool(b.queens)
    return first(g, apart)


def files(g):
    """Your rook or queen's rook stands on a file without pawns while the game is still in the middlegame."""
    def there(b):
        return b.queens and any(not any(b.piece_type_at(chess.square(chess.square_file(r), y)) == chess.PAWN for y in range(8)) for r in b.pieces(chess.ROOK, g.me))
    return first(g, there, "good", start=16)


def outpost(g):
    """Your knight in the other half, protected by a pawn, where no enemy pawn can ever attack it."""
    def there(b):
        for s in b.pieces(chess.KNIGHT, g.me):
            f, y = chess.square_file(s), chess.square_rank(s)
            if not (4 <= y <= 5 if g.me else 2 <= y <= 3) or not b.attackers(g.me, s) & b.pieces(chess.PAWN, g.me):
                continue
            ahead = range(y + 1, 8) if g.me else range(0, y)
            if not any(b.piece_at(chess.square(x, r)) == chess.Piece(chess.PAWN, not g.me) for x in (f - 1, f + 1) if 0 <= x < 8 for r in ahead):
                return True
        return False
    return first(g, there, "good", start=16)


def ahead(g):
    """You were clearly winning: did you win?"""
    for i, p in enumerate(g.plies):
        if (p["win"] if g.me else 100 - p["win"]) >= 85:
            return [(i, "good" if g.how == "won" else "bad")]
    return []



def kinds(b):
    c = count(b)
    return c, sum(c[p, x] for p in (2, 3, 4, 5) for x in (W, B))


def pawn_ending(b):
    c, pieces = kinds(b)
    return pieces == 0 and c[1, W] + c[1, B] > 0


def opposition(g):
    def facing(b):
        w, k = b.king(W), b.king(B)
        return pawn_ending(b) and chess.square_file(w) == chess.square_file(k) and abs(chess.square_rank(w) - chess.square_rank(k)) == 2
    return first(g, facing)


def passed(b, me):
    for s in b.pieces(chess.PAWN, me):
        f, y = chess.square_file(s), chess.square_rank(s)
        if not any(b.piece_at(chess.square(x, r)) == chess.Piece(chess.PAWN, not me) for x in (f - 1, f, f + 1) if 0 <= x < 8 for r in (range(y + 1, 8) if me else range(0, y))):
            return True
    return False


def race(g):
    return first(g, lambda b: pawn_ending(b) and (passed(b, W) or passed(b, B)))


def edge(g):
    return first(g, lambda b: pawn_ending(b) and all(chess.square_file(s) in (0, 7) for s in chess.SquareSet(b.pawns)))


def opposite_bishops(b):
    c, pieces = kinds(b)
    if pieces != 2 or c[3, W] != 1 or c[3, B] != 1:
        return False
    w, k = b.pieces(chess.BISHOP, W).pop(), b.pieces(chess.BISHOP, B).pop()
    return bool(chess.BB_LIGHT_SQUARES & chess.BB_SQUARES[w]) != bool(chess.BB_LIGHT_SQUARES & chess.BB_SQUARES[k])


def opposite(g):
    return first(g, opposite_bishops)


def rooks(g):
    def only(b):
        c, pieces = kinds(b)
        return pieces and pieces == c[4, W] + c[4, B] and c[4, W] and c[4, B]
    return first(g, only)


def rook_pawn(g):
    """Rook and one pawn against a rook, the endgame of Lucena and Philidor."""
    def only(b):
        c, pieces = kinds(b)
        return pieces == 2 and c[4, W] == c[4, B] == 1 and c[1, W] + c[1, B] == 1
    return first(g, only)


def queen_pawn(g):
    def only(b):
        c, pieces = kinds(b)
        side = W if c[5, W] else B
        return pieces == 1 and c[5, side] == 1 and not c[1, side] and c[1, not side] == 1 and any(chess.square_rank(s) == (1 if side else 6) for s in b.pieces(chess.PAWN, not side))
    return first(g, only)


def wrong(g):
    def only(b):
        c, pieces = kinds(b)
        side = W if c[3, W] else B
        pawns = list(b.pieces(chess.PAWN, side))
        if pieces != 1 or c[3, side] != 1 or c[1, not side] or not pawns or len({chess.square_file(s) for s in pawns}) != 1 or chess.square_file(pawns[0]) not in (0, 7):
            return False
        corner, bishop = chess.square(chess.square_file(pawns[0]), 7 if side else 0), b.pieces(chess.BISHOP, side).pop()
        return bool(chess.BB_LIGHT_SQUARES & chess.BB_SQUARES[corner]) != bool(chess.BB_LIGHT_SQUARES & chess.BB_SQUARES[bishop])
    return first(g, only)


def stalemate(g):
    return [(len(g.moves) - 1, "bad" if g.mine(len(g.moves) - 1) else "seen")] if g.boards[-1].is_stalemate() else []


def any_trap(g):
    return [hit for t in traps.TRAPS for hit in trap_rule(t)(g)][:1]


# What each lesson is looked up by, and what "good", "bad" and "seen" mean there.
SLIP, DID = "Your mistakes of this kind", "You used it"
RULES = {
    "opening/centre": (both(centre, by_study("opening/centre")), {"good": "You had two pawns in the centre", "bad": SLIP}),
    "opening/develop": (develop, {"good": "Bishops and knights out by move 12", "bad": "Someone still at home on move 12"}),
    "opening/king": (both(by_study("opening/king")), {"bad": SLIP}),
    "opening/castle": (castle, {"good": "Castled by move 12", "seen": "Castled later", "bad": "Not castled by move 15"}),
    "opening/queen": (both(queen, by_study("opening/queen")), {"seen": "Your queen went out in the first 5 moves", "bad": SLIP}),
    "opening/f7": (f7, {"good": "You took on this square", "bad": "Your opponent took on this square"}),
    "opening/threat": (threat, {"bad": "Something given away in the first 12 moves"}),
    "opening/lead": (lead, {"seen": "You were ahead in development"}),
    "opening/gambit": (gambit, {"seen": "A gambit was played"}),
    "opening/traps": (any_trap, {"good": "Your opponent fell into a trap", "bad": "You fell into a trap", "seen": "A trap was avoided"}),
    "opening/after": (by_study("opening/after"), {"bad": SLIP}),
    "middle/scan": (by_study("middle/scan"), {"bad": SLIP}),
    "middle/count": (by_study("middle/count"), {"bad": SLIP}),
    "middle/fork": (both(labelled("Fork"), by_study("middle/fork")), {"good": DID, "bad": SLIP}),
    "middle/lines": (both(labelled("Pin", "Skewer"), by_study("middle/lines")), {"good": DID, "bad": SLIP}),
    "middle/discovered": (both(labelled("Discovered attack", "Discovered check", "Double check"), by_study("middle/discovered")), {"good": DID, "bad": SLIP}),
    "middle/defender": (by_study("middle/defender"), {"bad": SLIP}),
    "middle/trapped": (by_study("middle/trapped"), {"bad": SLIP}),
    "middle/smother": (last_mate(shut_in), {"good": "You gave this mate", "bad": "You were mated like this"}),
    "middle/king": (by_study("middle/king"), {"bad": SLIP}),
    "middle/storm": (storm, {"seen": "Kings castled on different sides"}),
    "middle/back": (by_study("middle/back"), {"bad": SLIP}),
    "middle/files": (files, {"good": "Your rook stood on an open file"}),
    "middle/outpost": (outpost, {"good": "Your knight had an outpost"}),
    "middle/worst": (by_study("middle/worst"), {"bad": SLIP}),
    "middle/break": (by_study("middle/break"), {"bad": SLIP}),
    "middle/weak": (by_study("middle/weak"), {"bad": SLIP}),
    "middle/ahead": (ahead, {"good": "Clearly winning, and won", "bad": "Clearly winning, but not won"}),
    "middle/plan": (by_study("middle/plan"), {"bad": SLIP}),
    "ending/active": (by_study("ending/active"), {"bad": SLIP}),
    "ending/opposition": (both(opposition, by_study("ending/opposition")), {"seen": "The kings stood face to face", "bad": SLIP}),
    "ending/square": (race, {"seen": "A pawn endgame with a passed pawn"}),
    "ending/edge": (edge, {"seen": "A pawn endgame with only edge pawns"}),
    "ending/opposite": (opposite, {"seen": "You had this endgame"}),
    "ending/rook": (rooks, {"seen": "You had a rook endgame"}),
    "ending/passed": (by_study("ending/passed"), {"bad": SLIP}),
    "ending/lucena": (rook_pawn, {"seen": "Rook and pawn against rook"}),
    "ending/philidor": (rook_pawn, {"seen": "Rook and pawn against rook"}),
    "ending/queenpawn": (queen_pawn, {"seen": "You had this endgame"}),
    "ending/wrong": (wrong, {"seen": "You had this endgame"}),
    "ending/stalemate": (stalemate, {"bad": "You gave stalemate", "seen": "Your opponent gave stalemate"}),
}


# ---------- traps and openings ----------

def trap_rule(t):
    before, wrong_move = traps.stand(t, t["bad"]).epd(), traps.stand(t, t["bad"] + 1).peek().uci()
    setter = t["color"] == "white"

    def rule(g):
        if not g.standard:
            return []
        for i in range(min(len(g.moves), t["bad"] + 6)):
            if g.boards[i].epd() == before:
                fell = g.moves[i].uci() == wrong_move
                return [(i, ("good" if g.me == setter else "bad") if fell else "seen")]
        return []
    return rule


def trap(store, trap_id):
    words = {"good": "Your opponent fell into it", "bad": "You fell into it", "seen": "It was avoided"}
    return tell(store, trap_rule(traps.find(trap_id)), words)


def course(store, opening_id):
    opening = next((o for o in openings.catalogue(store) if o["id"] == opening_id), None)
    if not opening:
        raise ValueError("That line no longer exists.")

    def rule(g):
        if not g.standard:
            return []
        f = openings.follow(opening, {"side": "white" if g.me else "black", "moves": [m.uci() for m in g.moves[:openings.MAX_OWN]], "id": g.id, **{k: g.info[k] for k in ("white", "black", "date")}})
        if not f:
            return []
        if not f["ply"]:
            return [(min(len(g.moves), 12) - 1, "good")]
        return [(f["ply"] - 1, "bad" if f["you"] else "seen")]
    return tell(store, rule, {"good": "You stayed in the lines", "bad": "You left the lines first", "seen": "Your opponent left the lines first"})


_names = {}


def opening_names():
    """{position: (opening, variation)}; empty when the opening collection has not been downloaded."""
    if not library.about():
        return {}
    stamp = library.path().stat().st_mtime
    if _names.get("stamp") != stamp:
        _names.update(stamp=stamp, at={chess.Board(r["fen"]).epd(): (r["family"], r["name"]) for r in library.ask("SELECT fen, family, name FROM names")})
    return _names["at"]


def family(store, name):
    """Games whose last named position belongs to this opening."""
    at = {epd: names[0] for epd, names in opening_names().items()}
    if name not in at.values():
        raise ValueError("That opening is not in the list.")

    def rule(g):
        if not g.standard:
            return []
        last = next((i for i in range(min(len(g.moves), 40) - 1, -1, -1) if g.boards[i + 1].epd() in at), None)
        return [(last, "seen")] if last is not None and at[g.boards[last + 1].epd()] == name else []
    return tell(store, rule, {"seen": "You played this opening"})


# ---------- the answer ----------

def tell(store, rule, words):
    all_games, hits = games(store), []
    met = []
    for g in all_games:
        found = rule(g)
        if found:
            met.append(g)
            hits += [g.hit(i, kind) for i, kind in found]
    sides = [{"color": c} | report.record([{"how": g.how} for g in met if g.me == (c == "white")]) for c in ("white", "black")]
    facts = [{"kind": k, "text": text, "times": sum(h["kind"] == k for h in hits), "games": len({h["game"] for h in hits if h["kind"] == k})} for k, text in words.items()]
    return {"checked": len(all_games), "games": len(met), "facts": facts, "record": report.record([{"how": g.how} for g in met]), "all": report.record([{"how": g.how} for g in all_games]), "sides": [s for s in sides if s["games"]],
            "hits": [h | {"text": words[h["kind"]]} for h in hits[:SHOWN]], "more": max(0, len(hits) - SHOWN)}


def look(store, kind, name):
    if kind == "trap":
        return trap(store, name)
    if kind == "opening":
        return course(store, name)
    if kind == "family":
        return family(store, name)
    if kind == "idea":
        ideas.find(*(name.split("/", 1) + [""])[:2])
        if name not in RULES:
            return {"checked": len(games(store)), "unknown": True}
        return tell(store, *RULES[name])
    raise ValueError("That lesson is not in the list.")
