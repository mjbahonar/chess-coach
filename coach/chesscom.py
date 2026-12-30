"""Downloads a player's finished games from chess.com's public API. No account or password needed."""
import json
import re
import urllib.error
from http.client import HTTPException

import chess
import chess.pgn

from . import downloads

USER = re.compile(r"(?:(?:https?://)?(?:www\.)?chess\.com/(?:[a-z]{2}/)?member/|@)?([A-Za-z0-9_-]{2,30})/?")
GAME = re.compile(r"(?:https?://)?(?:www\.)?chess\.com/(?:[a-z]{2}(?:-[A-Z]{2})?/)?(?:analysis/)?(?:(live|daily)/game|game/(live|daily)|game)/(\d{3,20})(?:[/?#].*)?")
SQUARES = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?{~}(^)[_]@#$,./&-*++="
MONTH = re.compile(r"https://api\.chess\.com/pub/player/[^/]+/games/\d{4}/\d{2}")


def get(url, missing="chess.com has no such player."):
    try:
        with downloads.ask(url) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 410):
            raise ValueError(missing) from None
        if exc.code == 429:
            raise ValueError("chess.com asks us to slow down. Try again in a minute.") from None
        raise ValueError(f"chess.com answered with an error ({exc.code}). Try again later.") from None
    except (OSError, HTTPException, ValueError):
        raise ValueError("Could not reach chess.com. Check your internet connection.") from None


def total(user):
    """About how many games a player has: rated ones, by the site's own count."""
    m = USER.fullmatch(user.strip())
    if not m:
        raise ValueError("Enter a chess.com username.")
    stats = get(f"https://api.chess.com/pub/player/{m[1].lower()}/stats")
    return sum(sum(v["record"].get(k, 0) for k in ("win", "loss", "draw")) for n, v in stats.items() if n in ("chess_bullet", "chess_blitz", "chess_rapid", "chess_daily") and "record" in v), m[1]


def moves_of(text, board):
    """The moves in chess.com's own short form: two characters for each, the squares it leaves and reaches."""
    for a, b in zip(text[::2], text[1::2]):
        start, end, piece = SQUARES.index(a), SQUARES.index(b), None
        if end > 63:  # a promotion: which piece, and straight on or to one side
            piece = (chess.QUEEN, chess.KNIGHT, chess.ROOK, chess.BISHOP)[(end - 64) // 3]
            end = start + (8 if start > 31 else -8) + (end - 64) % 3 - 1
        move = chess.Move(start, end, piece)
        if move not in board.legal_moves:
            raise ValueError("bad move")
        board.push(move)
        yield move


def one(link):
    """The PGN of a single game, from its link."""
    m = GAME.fullmatch(link.strip())
    if not m:
        raise ValueError("Enter a chess.com username or a link to a chess.com game.")
    kinds, found = [m[1] or m[2]] if m[1] or m[2] else ["live", "daily"], None
    for kind in kinds:
        try:
            found = get(f"https://www.chess.com/callback/{kind}/game/{m[3]}", "chess.com has no such game.")
            break
        except ValueError as exc:
            if kind == kinds[-1] or "no such game" not in str(exc):
                raise
    try:
        data, game = found["game"], chess.pgn.Game()
        heads = {k: str(v) for k, v in data["pgnHeaders"].items() if v not in (None, "")}
        if data.get("type", "chess") != "chess":
            raise ValueError("That game is a chess variant; only standard chess is supported.")
        fen = heads.pop("FEN", chess.STARTING_FEN)
        heads.pop("SetUp", None)
        for k, v in heads.items():
            game.headers[k] = v
        if fen != chess.STARTING_FEN:
            game.setup(fen)
        game.headers["Link"] = f"https://www.chess.com/game/{'daily' if data.get('isLiveGame') is False else 'live'}/{m[3]}"
        node, clocks = game, [int(t) for t in str(data.get("moveTimestamps") or "").split(",") if t.isdigit()] if data.get("isLiveGame") else []
        for i, move in enumerate(moves_of(data["moveList"], game.board())):
            node = node.add_variation(move)
            if i < len(clocks):
                node.set_clock(clocks[i] / 10)
    except ValueError as exc:
        if "variant" in str(exc):
            raise
        raise ValueError("chess.com sent a game that could not be read. Paste its PGN instead.") from None
    except (KeyError, TypeError, AttributeError):
        raise ValueError("chess.com sent a game that could not be read. Paste its PGN instead.") from None
    return str(game)


def fetch(source, count):
    """-> (pgn text, username or None). `source` is a username or a game link.

    The newest games come first; chess variants are left out."""
    if GAME.fullmatch(source.strip()):
        return one(source), None
    m = USER.fullmatch(source.strip())
    if not m:
        raise ValueError("Enter a chess.com username or a link to a chess.com game.")
    user, count, found = m[1], max(1, min(1000, count)), []
    months = get(f"https://api.chess.com/pub/player/{user.lower()}/games/archives").get("archives", [])
    for month in reversed(months):  # one file per month, oldest game first
        if not MONTH.fullmatch(month):
            continue
        games = get(month).get("games", [])
        found += [g["pgn"] for g in reversed(games) if g.get("rules") == "chess" and g.get("pgn")]
        if len(found) >= count:
            break
    if not found:
        raise ValueError("No standard games found for this player.")
    return "\n\n".join(found[:count]), user
