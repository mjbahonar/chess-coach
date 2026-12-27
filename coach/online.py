"""Games of anyone on Lichess or chess.com: one by its link, or the latest ones of a player."""
import re

from . import chesscom, engine, lichess, report

SITES = {"lichess": lichess, "chesscom": chesscom}


def by_link(text):
    """The PGN behind a pasted link to a game, or None when the text holds no link of its own.

    The apps share a link with words around it. A PGN has links in its headers, so text with tags or moves is left alone."""
    text = text.strip()
    if len(text) > 1000 or "[" in text or re.search(r"(^|\s)1\.", text):
        return None
    links = re.findall(r"(?:https?://)?(?:[\w-]+\.)?(?:lichess\.org|chess\.com)/\S+", text)
    if not links:
        return None
    for link in links:
        for site in SITES.values():
            if site.GAME.fullmatch(link):
                return site.fetch(link, 1)[0]
    raise ValueError("That link does not lead to a game on Lichess or chess.com.")


def latest(site, source, count):
    """-> {user, games}: the newest games of a player, each with its final position. Nothing is saved."""
    if site not in SITES:
        raise ValueError("Choose Lichess or chess.com.")
    if type(count) is not int:
        count = 12
    count = max(1, min(100, count))
    text, user = SITES[site].fetch(str(source or ""), count)
    out = []
    for game in engine.read_games(text, skip_bad=True)[:count]:  # Lichess may send a few more than asked
        h, end = game.headers, game.end().board()
        out.append({"white": h.get("White", "?"), "black": h.get("Black", "?"), "result": h.get("Result", "*"), "date": h.get("Date", ""),
                    "ratings": [h.get("WhiteElo", ""), h.get("BlackElo", "")], "speed": report.speed(h.get("TimeControl")), "moves": (len(end.move_stack) + 1) // 2,
                    "fen": end.fen(), "last": end.peek().uci() if end.move_stack else "", "pgn": str(game)})
    return {"user": user, "games": out}
