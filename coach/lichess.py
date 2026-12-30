"""Downloads public games from Lichess. The only part of the app that uses the internet."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from http.client import HTTPException

GAME = re.compile(r"(?:https?://)?(?:www\.)?lichess\.org/(?:game/)?([A-Za-z0-9]{8})(?:[A-Za-z0-9]{4})?(?:/(?:white|black))?/?(?:[?#].*)?")
USER = re.compile(r"(?:(?:https?://)?(?:www\.)?lichess\.org/@/|@)?([A-Za-z0-9_-]{2,30})(?:/.*)?")
STANDARD = "ultraBullet,bullet,blitz,rapid,classical,correspondence"


def fetch(source, count):
    """-> (pgn text, username or None). `source` is a username or a game link."""
    source = source.strip()
    options = {"clocks": "true", "evals": "false", "opening": "true"}
    user = None
    if m := GAME.fullmatch(source):
        path = f"game/export/{m[1]}"
    elif m := USER.fullmatch(source):
        user = m[1]
        path = f"api/games/user/{user}"
        options |= {"max": max(1, min(1000, count)), "perfType": STANDARD, "finished": "true"}
    else:
        raise ValueError("Enter a Lichess username or a link to a Lichess game.")
    text = ask(path, options, bool(user))
    if not text.strip():
        raise ValueError("No standard games found for this player." if user else "That game is empty.")
    return text, user


def total(user):
    """How many standard games a player has on Lichess."""
    m = USER.fullmatch(user.strip())
    if not m:
        raise ValueError("Enter a Lichess username or a link to a Lichess game.")
    try:
        found = json.loads(ask(f"api/user/{m[1]}", {}, True, kind="application/json"))
    except json.JSONDecodeError:
        raise ValueError("Could not reach Lichess. Check your internet connection.") from None
    return sum(v.get("games", 0) for k, v in found.get("perfs", {}).items() if k in STANDARD.split(",") and isinstance(v, dict)), m[1]


def with_clocks(ids):
    """The PGN of these games, with clock times."""
    return ask("api/games/export/_ids", {"clocks": "true", "evals": "false", "opening": "true"}, False, ",".join(ids).encode())


def ask(path, options, user, body=None, kind="application/x-chess-pgn"):
    request = urllib.request.Request(
        f"https://lichess.org/{path}?{urllib.parse.urlencode(options)}", data=body,
        headers={"Accept": kind, "User-Agent": "chess-coach"} | ({"Content-Type": "text/plain"} if body else {}))
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError("Lichess has no such player." if user else "Lichess has no such game.") from None
        if exc.code == 429:
            raise ValueError("Lichess asks us to slow down. Try again in a minute.") from None
        raise ValueError(f"Lichess answered with an error ({exc.code}). Try again later.") from None
    except (OSError, HTTPException):  # no connection, or one that broke off
        raise ValueError("Could not reach Lichess. Check your internet connection.") from None
