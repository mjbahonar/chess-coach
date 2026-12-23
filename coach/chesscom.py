"""Downloads a player's finished games from chess.com's public API. No account or password needed."""
import json
import re
import urllib.error

from . import downloads

USER = re.compile(r"(?:(?:https?://)?(?:www\.)?chess\.com/(?:[a-z]{2}/)?member/|@)?([A-Za-z0-9_-]{2,30})/?")
MONTH = re.compile(r"https://api\.chess\.com/pub/player/[^/]+/games/\d{4}/\d{2}")


def get(url):
    try:
        with downloads.ask(url) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 410):
            raise ValueError("chess.com has no such player.") from None
        if exc.code == 429:
            raise ValueError("chess.com asks us to slow down. Try again in a minute.") from None
        raise ValueError(f"chess.com answered with an error ({exc.code}). Try again later.") from None
    except (OSError, ValueError):
        raise ValueError("Could not reach chess.com. Check your internet connection.") from None


def total(user):
    """About how many games a player has: rated ones, by the site's own count."""
    m = USER.fullmatch(user.strip())
    if not m:
        raise ValueError("Enter a chess.com username.")
    stats = get(f"https://api.chess.com/pub/player/{m[1].lower()}/stats")
    return sum(sum(v["record"].get(k, 0) for k in ("win", "loss", "draw")) for n, v in stats.items() if n in ("chess_bullet", "chess_blitz", "chess_rapid", "chess_daily") and "record" in v), m[1]


def fetch(source, count):
    """-> (pgn text, username). The newest games come first; chess variants are left out."""
    m = USER.fullmatch(source.strip())
    if not m:
        raise ValueError("Enter a chess.com username.")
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
