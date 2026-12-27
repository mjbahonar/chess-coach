"""Today's practice: about a quarter of an hour, put together from what the app already has.

Repeats that are due, one lesson for the weakest spot, then your own positions of that kind and puzzles like them.
The plan is made once a day and kept, so it does not change while you work through it."""
import json
from datetime import date

from . import ideas, learned
from .ideas_book import LESSONS
from .practice import ANGLES, MIXED, Practice, named

REVIEWS, LEARNED, OWN, PUZZLES = 8, 4, 3, 5
WEIGHT = {"blunder": 3, "mistake": 2, "inaccuracy": 1}
RECENT = 120  # mistakes to look at: an old weakness should not decide today's work
FIRST = ["middle/scan", "opening/develop", "opening/centre", "opening/king", "middle/fork"]  # before there are mistakes to go by


def weak_spots(own):
    """[(lesson id, theme)], the costliest first. Newer games count, learned mistakes do not."""
    total = {}
    for m in sorted(own, key=lambda m: -m["game_id"])[:RECENT]:
        if m["study"]:
            spot = total.setdefault(m["study"], [0, {}])
            spot[0] += WEIGHT[m["cls"]]
            spot[1][m["theme"]] = spot[1].get(m["theme"], 0) + WEIGHT[m["cls"]]
    ranked = sorted(total.items(), key=lambda x: -x[1][0])
    return [(study, max(themes, key=themes.get)) for study, (_, themes) in ranked]


def make(store):
    practice, now = Practice(store), date.today().isoformat()
    spots = weak_spots(practice.own())
    rows = {r["key"][5:]: r for r in store.all("SELECT * FROM drills WHERE key LIKE 'idea/%'")}
    every = [f"{x['part']}/{x['id']}" for x in LESSONS]
    order = [s for s, _ in spots if s in every] + FIRST + every
    waiting = [k for k in order if k in rows and rows[k]["due"] and rows[k]["due"] <= now]
    fresh = [k for k in order if k not in rows]
    lesson = (waiting or fresh or [None])[0]
    theme = next((t for s, t in spots if s == lesson), spots[0][1] if spots else MIXED)
    again = [k for k in learned.due(store) if k != f"idea/{lesson}"][:LEARNED]
    return {"day": now, "learned": again, "review": min(REVIEWS, practice.overview()["due"]), "lesson": lesson, "theme": theme, "done": []}


def plan(store):
    saved = json.loads(store.settings().get("today") or "{}")
    first_games = saved.get("theme") == MIXED and not saved["done"] and weak_spots(Practice(store).own())
    if saved.get("day") != date.today().isoformat() or first_games:  # made before there were games to go by: look again
        saved = make(store)
        store.set_setting("today", json.dumps(saved))
    return saved


def overview(store):
    p, say = plan(store), ideas.words(store)
    practice = Practice(store)
    steps = []
    if p["review"]:
        left = practice.overview()["due"]
        steps.append({"id": "review", "count": p["review"], "minutes": p["review"], "done": "review" in p["done"] or not left})
    if p.get("learned"):  # each answer moves its day on, so what is still due is what is left
        waiting = [k for k in learned.due(store) if k in p["learned"]]
        steps.append({"id": "learned", "count": len(p["learned"]), "keys": waiting or p["learned"], "minutes": 2 * len(waiting), "done": not waiting})
    if p["lesson"]:
        x = ideas.find(*p["lesson"].split("/"))
        steps.append({"id": "lesson", "part": x["part"], "lesson": x["id"], "name": say(x["name"]), "minutes": 4, "done": "lesson" in p["done"]})
    own = len(mine(practice, p))
    steps.append({"id": "practice", "own": own, "minutes": own + PUZZLES, "done": "practice" in p["done"]})
    return {"steps": steps, "minutes": sum(s["minutes"] for s in steps if not s["done"]), "theme": p["theme"] if p["theme"] != MIXED else ""}


def left(store):
    return sum(not s["done"] for s in overview(store)["steps"])


def topic(p):
    """(our name, the Lichess theme) of today's puzzles: like the mistake, or else like the lesson."""
    if p["theme"] in ANGLES:
        return (p["theme"], None) if ANGLES[p["theme"]] != "mix" else (MIXED, None)
    themes = ideas.find(*p["lesson"].split("/"))["themes"] if p["lesson"] else []
    return (named(themes[0]), themes[0]) if themes else (MIXED, None)


def mine(practice, p):
    """Your own positions for today: this kind of mistake first, those not tried yet before the others."""
    rows = practice.rows()
    own = [m for m in practice.own() if (rows.get(practice.key(m)) or {}).get("last") != date.today().isoformat() or "practice" in p["done"]]
    own.sort(key=lambda m: (m["study"] != p["lesson"] and m["theme"] != p["theme"], rows.get(practice.key(m), {}).get("tries") or 0))
    return own[:OWN]


def session(store, step):
    practice, p = Practice(store), plan(store)
    if step == "review":
        return practice.session("due")[:REVIEWS]
    if step != "practice":
        raise ValueError("Unknown kind of practice.")
    items = [x for x in map(practice.own_item, mine(practice, p)) if x]
    try:
        label, angle = topic(p)
        items += practice.puzzles(label, PUZZLES, angle)
    except ValueError:
        if not items:  # without internet your own positions are enough
            raise
    return items


def done(store, step):
    p = plan(store)
    if step not in ("review", "lesson", "practice"):
        raise ValueError("Unknown kind of practice.")
    if step not in p["done"]:
        p["done"].append(step)
        store.set_setting("today", json.dumps(p))


def lesson_done(store, part, lesson_id):
    """A lesson counts wherever it was opened from."""
    if plan(store)["lesson"] == f"{part}/{lesson_id}":
        done(store, "lesson")
