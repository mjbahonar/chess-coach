"""Games against Stockfish. The page sends the whole game each time, so nothing can get out of step."""
import io
import math
import random
import re
from datetime import date

import chess
import chess.engine
import chess.pgn

from . import engine as eng
from .motifs import label, motifs

# name -> what the engine is told. A number is Stockfish's own Elo setting; it starts at 1320,
# so the two easiest levels pick a weaker move on purpose ("spread" = how freely, in winning chances).
LEVELS = {"Beginner": {"spread": 14}, "Casual": {"spread": 5}, "1320": {"elo": 1320}, "1500": {"elo": 1500},
          "1700": {"elo": 1700}, "2000": {"elo": 2000}, "2400": {"elo": 2400}, "Full strength": {}}
PAIR = "Two players"  # the "level" of a game between two people at one board
ENDS = {chess.Termination.CHECKMATE: "Checkmate", chess.Termination.STALEMATE: "Stalemate",
        chess.Termination.INSUFFICIENT_MATERIAL: "Draw: not enough pieces to win",
        chess.Termination.THREEFOLD_REPETITION: "Draw: the position came up three times",
        chess.Termination.FIFTY_MOVES: "Draw: 50 moves without a capture or pawn move",
        chess.Termination.SEVENTYFIVE_MOVES: "Draw", chess.Termination.FIVEFOLD_REPETITION: "Draw"}
MAX_PLIES = 1000
OPENINGS = {"Italian Game": "e4 e5 Nf3 Nc6 Bc4", "Ruy Lopez": "e4 e5 Nf3 Nc6 Bb5", "Scotch Game": "e4 e5 Nf3 Nc6 d4",
            "Sicilian Defence": "e4 c5", "French Defence": "e4 e6 d4 d5", "Caro-Kann Defence": "e4 c6 d4 d5",
            "Scandinavian Defence": "e4 d5", "Queen's Gambit": "d4 d5 c4", "London System": "d4 d5 Bf4",
            "King's Indian Defence": "d4 Nf6 c4 g6 Nc3 Bg7", "English Opening": "c4"}
ENDGAMES = {"Queen against king": "8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "Rook against king": "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
            "Two bishops against king": "8/8/8/4k3/8/8/8/2B1KB2 w - - 0 1",
            "Pawn against king": "8/8/4k3/8/4K3/8/4P3/8 w - - 0 1",
            "Rook and pawn (Lucena)": "1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1"}


def starts():
    """Openings as moves, endgames as positions."""
    out = []
    for name, line in OPENINGS.items():
        board = chess.Board()
        for san in line.split():
            board.push_san(san)
        out.append({"name": name, "group": "Openings", "fen": "", "moves": [m.uci() for m in board.move_stack]})
    return out + [{"name": n, "group": "Endgames to win", "fen": f, "moves": []} for n, f in ENDGAMES.items()]


def read_clock(clock):
    """{white, black, inc} in seconds, or None for a game without a clock."""
    if not isinstance(clock, dict):
        return None
    try:
        out = {k: round(float(clock[k]), 1) for k in ("white", "black", "inc")}
    except (KeyError, TypeError, ValueError, OverflowError):
        raise ValueError("That clock cannot be used.") from None
    if not all(-1 <= v <= 36000 for v in out.values()):
        raise ValueError("That clock cannot be used.")
    return out


def out_of_time(board, loser):
    """The result when `loser` runs out of time. A lone king cannot win on time."""
    white_lost = loser == "white"
    if board.has_insufficient_material(not white_lost):
        return {"result": "1/2-1/2", "text": "Draw: time ran out, but there are not enough pieces to win"}
    return {"result": "0-1" if white_lost else "1-0", "text": f"{loser.capitalize()} ran out of time"}


def evals(start, moves, first, before):
    """Evaluations from position number `first` on (0 is the start), a few at a time."""
    board = setup(start, moves)
    if type(first) is not int or not 0 <= first <= len(board.move_stack):
        raise ValueError("That game cannot be played.")
    before = float(before) if type(before) in (int, float) else None
    boards, at = [], board.root()
    for i, move in enumerate([None, *board.move_stack]):
        if move:
            at.push(move)
        if first <= i < first + 12:
            boards.append(at.copy(stack=False))
    return eng.standings(boards, before)


def comment(start, moves, number):
    """Stockfish's view of move `number` of the game (1 is the first), in words."""
    board = setup(start, moves)
    if type(number) is not int or not 1 <= number <= len(board.move_stack):
        raise ValueError("That game cannot be played.")
    while len(board.move_stack) > number:
        board.pop()
    move = board.pop()
    ply = eng.comment(board, move)
    win = 100 - ply["win"] if ply["color"] == "black" else ply["win"]
    label(board, ply, last_capture(board), win < 30)
    return ply


def last_capture(board):
    """The square of the capture that was just made, if the last move was one."""
    if not board.move_stack:
        return None
    before = board.copy()
    move = before.pop()
    return move.to_square if before.is_capture(move) else None


def answer(board):
    """What the last move does, in words."""
    before = board.copy()
    move = before.pop()
    return motifs(before, move, "good", last_capture(before) == move.to_square)


def read_times(times, count):
    """Seconds spent on each move, or None when they do not fit the game."""
    if not isinstance(times, list) or len(times) != count:
        return None
    if not all(type(t) in (int, float) and 0 <= t < 360000 for t in times):
        return None
    return [round(t, 1) for t in times]


def hint(board):
    if board.is_game_over():
        raise ValueError("The game is over.")
    move = eng.best_move(board)
    return {"uci": move.uci(), "san": board.san(move)}


def impossible(board):
    """Why this position cannot be played, in words."""
    kings, pawns, pieces = ([chess.popcount(kind & board.occupied_co[c]) for c in (chess.WHITE, chess.BLACK)] for kind in (board.kings, board.pawns, board.occupied))
    for wrong, text in ((not kings[0], "White needs a king."), (not kings[1], "Black needs a king."), (max(kings) > 1, "Each side can have only one king."),
                        (board.pawns & chess.BB_BACKRANKS, "Pawns cannot stand on the first or the last rank."),
                        (max(pawns) > 8, "A side can have at most 8 pawns."), (max(pieces) > 16, "A side can have at most 16 pieces."),
                        (board.was_into_check(), "The side that is not to move is in check. Change whose move it is."),
                        (board.castling_rights != board.clean_castling_rights(), "Castling needs the king and the rook on their first squares."),
                        (len(board.checkers()) > 2, "The king is in check from too many pieces at once.")):
        if wrong:
            return text
    return "That position is not possible."


def ended_by_players(board, resigned):
    """A game between two people that they ended themselves: 1 the side to move resigned, 2 they agreed on a draw."""
    if resigned == 2:
        return {"result": "1/2-1/2", "text": "Draw agreed"}
    return {"result": "0-1" if board.turn else "1-0", "text": f"{'White' if board.turn else 'Black'} resigned"}


def read_names(names):
    """The names of two people at one board; without a name, the colour."""
    names = names if isinstance(names, dict) else {}
    return {c: " ".join(str(names.get(c) or "").split())[:40] or c.capitalize() for c in ("white", "black")}


def setup(start, moves):
    try:
        board = chess.Board(start or chess.STARTING_FEN)
    except ValueError:
        raise ValueError("That position is not possible.") from None
    if not board.is_valid():
        raise ValueError(impossible(board))
    if not isinstance(moves, list) or len(moves) > MAX_PLIES:
        raise ValueError("That game cannot be played.")
    for uci in moves:
        move = chess.Move.from_uci(str(uci))
        if move not in board.legal_moves:
            raise ValueError("That move is not possible here.")
        board.push(move)
    return board


def read_position(text):
    """A pasted FEN or PGN as {start, moves}, and for a PGN with names also {game}: who played, and its text."""
    text, about = text.strip(), {}
    if re.fullmatch(r"[pnbrqkPNBRQK1-8/]+( [wb]( \S+){0,4})?", text):
        parts = text.split(" ")
        board = setup(" ".join(parts + ["w", "-", "-", "0", "1"][len(parts) - 1:]), [])
    else:
        try:
            game = eng.read_games(text)[0]
            board, h = game.end().board(), game.headers
            if {h.get("White", "?"), h.get("Black", "?")} - {"?", ""}:
                about = {"game": {"white": h.get("White", "?"), "black": h.get("Black", "?"), "result": h.get("Result", "*"), "date": h.get("Date", ""), "pgn": str(game)}}
        except ValueError:
            raise ValueError("This is not a position (FEN) or a game (PGN).") from None
        if len(board.move_stack) > MAX_PLIES:
            raise ValueError("That game cannot be played.")
    start = board.root().fen()
    return {"start": "" if start == chess.STARTING_FEN else start, "moves": [m.uci() for m in board.move_stack]} | about


def state(board):
    end = board.outcome(claim_draw=True)
    root, sans = board.root(), []
    for move in board.move_stack:
        sans.append({"san": root.san(move), "color": "white" if root.turn else "black", "number": root.fullmove_number})
        root.push(move)
        sans[-1]["fen"] = root.fen()
    return {"fen": board.fen(), "root": board.root().fen(), "last": board.peek().uci() if board.move_stack else "", "sans": sans,
            "did": answer(board) if board.move_stack else [],
            "moves": [m.uci() for m in board.move_stack], "turn": "white" if board.turn else "black",
            "legal": [] if end else [m.uci() for m in board.legal_moves],
            "over": {"result": end.result(), "text": ENDS.get(end.termination, "Game over")} if end else None}


def weaker_move(infos, sign, spread):
    """A move chosen by chance: the more it gives away, the less likely it is."""
    options = [(i["pv"][0], eng.win_percent(i["score"].white().score(mate_score=1000) * sign)) for i in infos if i.get("pv")]
    top = max(w for _, w in options)
    return random.choices([m for m, _ in options], [math.exp((w - top) / spread) for _, w in options])[0]


def reply(board, level):
    how = LEVELS.get(level)
    if how is None:
        raise ValueError("Choose a level.")
    with eng.open_engine() as engine:
        if "spread" in how:
            infos = engine.analyse(board, chess.engine.Limit(depth=6), multipv=min(12, board.legal_moves.count()))
            return weaker_move(infos, 1 if board.turn else -1, how["spread"])
        if "elo" in how:
            option = engine.options.get("UCI_Elo")
            if option:
                engine.configure({"UCI_LimitStrength": True, "UCI_Elo": max(option.min, min(option.max, how["elo"]))})
        return engine.play(board, chess.engine.Limit(time=0.5)).move


def pgn(board, color, level, player, result, times=None, names=None):
    game = chess.pgn.Game.from_board(board)
    white = color == "white"
    machine = f"Stockfish ({level})"
    game.headers.update({"Event": "Game against Stockfish", "Site": "Chess Coach", "Date": date.today().strftime("%Y.%m.%d"),
                         "White": player if white else machine, "Black": machine if white else player, "Result": result})
    if names:
        game.headers.update({"Event": "Game for two", "White": names["white"], "Black": names["black"]})
    for node, spent in zip(game.mainline(), times or []):
        node.set_emt(spent)
    return chess.pgn.read_game(io.StringIO(str(game)))
