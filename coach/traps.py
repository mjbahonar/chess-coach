"""Opening traps for both sides: learned move by move, asked from memory, and practised from the victim's side too.

`bad` is the move that falls into the trap and `guard` the move where the victim is asked for something better (both count from 1).
`safe` holds the good moves there, checked with Stockfish. `sound` is False when the trap costs you something if it is seen through."""
from datetime import date
from itertools import zip_longest

import chess

from .practice import describe


def trap(key, color, level, name, moves, bad, how, avoid, safe, sound=True, guard=None):
    return {"id": key, "color": color, "level": level, "name": name, "moves": moves, "bad": bad, "guard": guard or bad, "how": how, "avoid": avoid, "safe": safe, "sound": sound}


TRAPS = [
    trap("scholar", "white", "Easy", ("Scholar's Mate", "مات ناپلئونی"), "e4 e5 Bc4 Nc6 Qh5 Nf6 Qxf7#", 6,
        ("Bishop and queen both aim at f7, which only the king protects. If Black just attacks the queen, she takes on f7 with mate.", "فیل و وزیر هر دو به f7 نگاه می‌کنند، جایی که فقط شاه از آن دفاع می‌کند. اگر سیاه فقط به وزیر حمله کند، وزیر در f7 مات می‌کند."),
        ("Stop the mate first: g6 or Qe7. After that White's early queen is only a target.", "اول جلوی مات را بگیر: g6 یا Qe7. بعد از آن وزیرِ زودهنگام سفید فقط هدف حمله است."), "g6 Qe7 Qf6 Nh6", sound=False),
    trap("legal", "white", "Medium", ("Légal's Mate", "مات لگال"), "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#", 10,
        ("The knight on f3 looks pinned to the queen, but it moves anyway. If Black takes the queen, three small pieces give mate.", "اسب f3 به نظر آچمز وزیر است، ولی با این حال حرکت می‌کند. اگر سیاه وزیر را بزند، سه مهرهٔ سبک مات می‌کنند."),
        ("A free queen is a reason to stop and look. Take the knight with dxe5 and Black has lost only a pawn.", "وزیر مجانی یعنی صبر کن و نگاه کن. اسب را با dxe5 بزن؛ این‌طوری سیاه فقط یک پیاده داده است."), "dxe5 Be6"),
    trap("fried-liver", "white", "Medium", ("Fried Liver Attack", "حملهٔ جگر سرخ‌شده"), "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7 Kxf7 Qf3+ Ke6 Nc3", 10,
        ("White gives a knight on f7 to pull the king into the open. The king must guard d5 himself, in the middle of the board.", "سفید در f7 اسبش را می‌دهد تا شاه را بیرون بکشد. شاه باید خودش وسط صفحه از d5 دفاع کند."),
        ("Do not take back on d5. Na5 attacks the bishop, and b5 is good as well.", "در d5 پس نگیر. Na5 به فیل حمله می‌کند و b5 هم خوب است."), "Na5 b5 Nb4 Nd4"),
    trap("petrov", "white", "Easy", ("The copycat trap", "تلهٔ مقلد"), "e4 e5 Nf3 Nf6 Nxe5 Nxe4 Qe2 Nf6 Nc6+ Be7 Nxd8", 8,
        ("Black copies White's moves. Then the e-file opens, and a knight move gives check from the queen and attacks Black's queen.", "سیاه حرکت‌های سفید را تقلید می‌کند. بعد ستون e باز می‌شود و حرکت اسب، هم کیش وزیر را باز می‌کند و هم به وزیر سیاه حمله می‌کند."),
        ("Leave the knight and play Qe7, so the queens face each other. Better still: on move three, chase the white knight with d6 first.", "به اسب دست نزن و Qe7 بزن تا وزیرها روبه‌روی هم باشند. از آن بهتر: در حرکت سوم اول با d6 اسب سفید را بران."), "Qe7"),
    trap("caro-mate", "white", "Medium", ("Smothered mate in the Caro-Kann", "مات خفه در کاروکان"), "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nd7 Qe2 Ngf6 Nd6#", 10,
        ("The queen on e2 pins the pawn on e7, so nobody can take the knight on d6. The king is shut in by his own pieces.", "وزیر در e2 پیادهٔ e7 را آچمز می‌کند، پس کسی نمی‌تواند اسب d6 را بزند. شاه بین مهره‌های خودش گیر افتاده است."),
        ("Ask what the strange queen move wants. Take the other knight to f6, Ndf6, and the king has room.", "بپرس این حرکت عجیب وزیر چه می‌خواهد. اسب دیگر را به f6 ببر، Ndf6، تا شاه جا داشته باشد."), "Ndf6 Qc7 Nb6 e6 Qa5+"),
    trap("french-d4", "white", "Medium", ("The d4 pawn in the French", "پیادهٔ d4 در دفاع فرانسوی"), "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Bd3 cxd4 cxd4 Nxd4 Nxd4 Qxd4 Bb5+ Kd8 Qxd4", 14,
        ("The pawn on d4 looks free. When the black queen lands there, the bishop gives check and opens White's queen on her.", "پیادهٔ d4 مجانی به نظر می‌رسد. وقتی وزیر سیاه آنجا می‌رسد، فیل کیش می‌دهد و راه وزیر سفید به او باز می‌شود."),
        ("Play Bd7 first. It takes the check away, and then d4 is really attacked.", "اول Bd7 بزن. این حرکت کیش را از بین می‌برد و بعد d4 واقعاً زیر حمله است."), "Bd7"),
    trap("qga-pawn", "white", "Medium", ("Holding the gambit pawn", "نگه داشتن پیادهٔ گامبی"), "d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+", 10,
        ("Black wants to keep the pawn on c4. White opens the long diagonal, and the queen attacks the rook in the corner.", "سیاه می‌خواهد پیادهٔ c4 را نگه دارد. سفید قطر بزرگ را باز می‌کند و وزیر به رخ گوشه حمله می‌کند."),
        ("Give the pawn back and develop: e5, e6 or Nf6. The mistake began with b5.", "پیاده را پس بده و مهره بیرون بیاور: e5 یا e6 یا Nf6. اشتباه از b5 شروع شد."), "Nf6 e6 c5 a6 Nd7 e5 g6 Nc6 Bf5 h6 Bd7 Be6 a5 c6", guard=6),
    trap("damiano", "white", "Easy", ("Punish 2…f6", "تنبیه 2…f6"), "e4 e5 Nf3 f6 Nxe5 fxe5 Qh5+ g6 Qxe5+ Qe7 Qxh8", 6,
        ("The f-pawn opened the way to the king. White gives a knight, and the queen comes back with check and attacks the rook.", "پیادهٔ f راه شاه را باز کرده. سفید یک اسب می‌دهد و وزیر با کیش برمی‌گردد و به رخ حمله می‌کند."),
        ("Defend e5 with Nc6 on move two. If f6 is already played, answer with Qe7 instead of taking the knight.", "در حرکت دوم با Nc6 از e5 دفاع کن. اگر f6 را زده‌ای، به‌جای زدن اسب Qe7 بازی کن."), "Qe7 Ne7 Nh6"),
    trap("dutch", "white", "Medium", ("Chasing the bishop in the Dutch", "تعقیب فیل در دفاع هلندی"), "d4 f5 Bg5 h6 Bh4 g5 Bg3 f4 e3 fxg3 Qh5#", 8,
        ("Every pawn move that chases the bishop opens the king. In the end the queen reaches h5 and nothing can stand in between.", "هر حرکت پیاده که فیل را دنبال می‌کند، دور شاه را بازتر می‌کند. آخرش وزیر به h5 می‌رسد و هیچ مهره‌ای نمی‌تواند سر راهش بیاید."),
        ("Stop chasing and develop: Nf6 or Bg7.", "دنبال کردن را بس کن و مهره بیرون بیاور: Nf6 یا Bg7."), "Bg7 c5 d6 Nf6 Nc6 e6 d5 c6 h5 a6 Rh7 Na6"),
    trap("dutch-queen", "white", "Medium", ("Queen sacrifice in the Dutch", "قربانی وزیر در دفاع هلندی"), "d4 f5 Bg5 h6 Bh4 g5 Bg3 f4 e3 h5 Bd3 Rh6 Qxh5+ Rxh5 Bg6#", 12,
        ("Black stops the queen from reaching h5 and guards g6 with the rook. White gives the queen to pull that rook away, and the bishop mates on g6.", "سیاه نمی‌گذارد وزیر به h5 برسد و با رخ از g6 دفاع می‌کند. سفید وزیرش را می‌دهد تا رخ کنار برود، و فیل در g6 مات می‌کند."),
        ("The rook on h6 cannot guard h5 and g6 at once. Give the king a square with d6, d5 or e6.", "رخ h6 نمی‌تواند هم‌زمان از h5 و g6 دفاع کند. با d6 یا d5 یا e6 برای شاه جا باز کن."), "d6 d5 e6"),
    trap("owen", "white", "Hard", ("The greedy bishop on g2", "فیل طمعکار در g2"), "e4 b6 d4 Bb7 Bd3 f5 exf5 Bxg2 Qh5+ g6 fxg6 Nf6 gxh7+ Nxh5 Bg6#", 12,
        ("Black attacks the rook on h1 and White lets him. The pawns break open the king's side, and a pawn and a bishop finish the game.", "سیاه به رخ h1 حمله می‌کند و سفید اهمیت نمی‌دهد. پیاده‌ها جناح شاه را باز می‌کنند و یک پیاده و یک فیل کار را تمام می‌کنند."),
        ("Now only Bg7 gives the king air. Better not to open the king with f5 at all.", "حالا فقط Bg7 به شاه جا می‌دهد. بهتر است اصلاً با f5 دور شاه را باز نکنی."), "Bg7"),
    trap("fool", "black", "Easy", ("Fool's Mate", "مات احمقانه"), "f3 e5 g4 Qh4#", 3,
        ("White opened the line to the king with two pawn moves. The fastest mate there is.", "سفید با دو حرکت پیاده راه شاهش را باز کرد. سریع‌ترین مات ممکن همین است."),
        ("Leave the f- and g-pawns at home at the start. Now e4 or Nc3 is still fine.", "اول بازی به پیاده‌های f و g دست نزن. اینجا هنوز e4 یا Nc3 خوب است."), "e3 Nc3 e4 c3 Nh3 a3 b3 g3 d3 d4 c4 a4 Na3"),
    trap("shilling", "black", "Medium", ("Blackburne Shilling Gambit", "گامبی شیلینگ بلک‌برن"), "e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#", 7,
        ("The pawn on e5 is bait. The queen attacks the knight and g2 at once, and the knight gives a smothered mate.", "پیادهٔ e5 طعمه است. وزیر هم‌زمان به اسب و g2 حمله می‌کند و اسب مات خفه می‌دهد."),
        ("Do not touch e5. Take on d4 or castle, and White is simply better.", "به e5 دست نزن. در d4 بزن یا قلعه برو؛ سفید به‌سادگی بهتر است."), "Nxd4 O-O Nc3 Bb3 a4 a3 c3 d3 h3", sound=False),
    trap("elephant", "black", "Medium", ("Elephant Trap", "تلهٔ فیل"), "d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5 Nxd5 Bxd8 Bb4+ Qd2 Bxd2+ Kxd2 Kxd8", 11,
        ("The knight on f6 seems pinned, so d5 looks free. Black takes anyway, gives the queen and wins her back with a bishop check.", "اسب f6 آچمز به نظر می‌رسد، پس d5 مجانی دیده می‌شود. سیاه با این حال می‌زند، وزیر را می‌دهد و با کیش فیل پسش می‌گیرد."),
        ("Leave d5 alone and go on with e3 or Nf3.", "به d5 کاری نداشته باش و با e3 یا Nf3 ادامه بده."), "Nf3 e3 Qc2 a3 Rc1 Bh4 Bf4 Qc1 Qd2 Qb3 Qa4 f3 Qd3 Qb1"),
    trap("lasker", "black", "Hard", ("Lasker Trap", "تلهٔ لاسکر"), "d4 d5 c4 e5 dxe5 d4 e3 Bb4+ Bd2 dxe3 Bxb4 exf2+ Ke2 fxg1=N+", 11,
        ("A black pawn runs to the last rank on move seven. It becomes a knight, not a queen, because that gives check.", "یک پیادهٔ سیاه در حرکت هفتم به ردیف آخر می‌رسد. اسب می‌شود نه وزیر، چون اسب کیش می‌دهد."),
        ("Take the pawn with fxe3 and leave the bishop. Nf3 on move four avoids it all.", "پیاده را با fxe3 بزن و کاری به فیل نداشته باش. اگر در حرکت چهارم Nf3 بزنی، اصلاً به اینجا نمی‌رسد."), "fxe3", sound=False),
    trap("fritz", "black", "Hard", ("Fritz Trap against the Fried Liver", "تلهٔ فریتس در برابر جگر سرخ‌شده"), "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nd4 d6 Qxd6 Nxf7 Qc6 Nxh8 Qxg2 Rf1 Qe4+ Be2 Nf3#", 13,
        ("The knight on d4 waits. When White forks queen and rook on f7, the queen goes to c6 and attacks c4 and g2 together. It ends in a smothered mate.", "اسب d4 منتظر است. وقتی سفید در f7 به وزیر و رخ چنگال می‌زند، وزیر به c6 می‌رود و هم‌زمان به c4 و g2 حمله می‌کند. آخرش مات خفه است."),
        ("Do not grab on f7 with the knight. Castle, play d3, or give a check with the bishop on f7.", "با اسب در f7 نزن. قلعه برو، d3 بزن، یا با فیل در f7 کیش بده."), "O-O d3 Bxf7+ c3 f3"),
    trap("fishing-pole", "black", "Medium", ("Fishing Pole", "چوب ماهیگیری"), "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Ng4 h3 h5 hxg4 hxg4 Ne1 Qh4 f3 g3", 11,
        ("The knight on g4 is the bait. When White takes it, the h-file opens for the rook and the queen, straight to the king.", "اسب g4 طعمه است. وقتی سفید آن را بزند، ستون h برای رخ و وزیر باز می‌شود، درست به سمت شاه."),
        ("Do not take the knight. Open the centre with d4, or play d3 or c3.", "اسب را نزن. مرکز را با d4 باز کن، یا d3 یا c3 بزن."), "d4 c3 Ba4 d3 Na3 a4 Nc3 Bc4 Qe2 a3 Be2 Qe1", sound=False),
    trap("noah", "black", "Hard", ("Noah's Ark Trap", "تلهٔ کشتی نوح"), "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 d6 d4 b5 Bb3 Nxd4 Nxd4 exd4 Qxd4 c5 Qd5 Be6 Qc6+ Bd7 Qd5 c4", 15,
        ("Black's pawns move forward and attack the queen. Every step takes a square away, until the bishop on b3 is shut in.", "پیاده‌های سیاه جلو می‌آیند و به وزیر حمله می‌کنند. هر قدم یک خانه کم می‌کند تا فیل b3 زندانی شود."),
        ("Do not hurry to take back on d4. Play c3 first, so the bishop has a way out to c2.", "برای پس گرفتن d4 عجله نکن. اول c3 بزن تا فیل راه فرار به c2 داشته باشد."), "c3 a4 Bd5 O-O Bf4 Qf3 h3 Qd3 a3"),
    trap("siberian", "black", "Medium", ("Siberian Trap", "تلهٔ سیبری"), "e4 c5 d4 cxd4 c3 dxc3 Nxc3 Nc6 Nf3 e6 Bc4 Qc7 O-O Nf6 Qe2 Ng4 h3 Nd4", 17,
        ("Black's queen looks at h2, where only the knight on f3 stops mate. The second knight attacks that defender and the queen.", "وزیر سیاه به h2 نگاه می‌کند و فقط اسب f3 جلوی مات را گرفته. اسب دوم به همین مدافع و به وزیر حمله می‌کند."),
        ("Do not chase the knight with h3. Rd1 or Nb5 is fine.", "اسب را با h3 نران. Rd1 یا Nb5 خوب است."), "Rd1 Nb5 Nd5 Qd1 Qd3 e5"),
    trap("budapest", "black", "Medium", ("Smothered mate in the Budapest", "مات خفه در گامبی بوداپست"), "d4 Nf6 c4 e5 dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nbd2 Qe7 a3 Ngxe5 axb4 Nd3#", 15,
        ("Black leaves the bishop hanging. If White takes it, the knight jumps to d3: the pawn on e2 is pinned and the king has no square.", "سیاه فیلش را زیر ضرب رها می‌کند. اگر سفید آن را بزند، اسب به d3 می‌پرد: پیادهٔ e2 آچمز است و شاه خانه‌ای ندارد."),
        ("Before taking a free piece, look at the checks. Nxe5 or e3 keeps White safe.", "قبل از زدن مهرهٔ مجانی، کیش‌ها را ببین. با Nxe5 یا e3 سفید امن می‌ماند."), "e3 Nxe5 Qc2 Qb3 Bxe5 e4 Qb1 Be3"),
    trap("englund", "black", "Medium", ("Englund Gambit trap", "تلهٔ گامبی انگلوند"), "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#", 11,
        ("White attacks the queen with the wrong piece. The bishop on c3 gets pinned, and the queen mates on the first rank.", "سفید با مهرهٔ اشتباه به وزیر حمله می‌کند. فیل c3 آچمز می‌شود و وزیر در ردیف اول مات می‌کند."),
        ("Play Nc3. It develops a piece, and the black queen is in trouble.", "Nc3 بزن. یک مهره بیرون می‌آید و وزیر سیاه به دردسر می‌افتد."), "Nc3", sound=False),
    trap("stafford", "black", "Medium", ("Stafford Gambit trap", "تلهٔ گامبی استافورد"), "e4 e5 Nf3 Nf6 Nxe5 Nc6 Nxc6 dxc6 d3 Bc5 Bg5 Nxe4 Bxd8 Bxf2+ Ke2 Bg4#", 11,
        ("White thinks the knight on f6 is pinned. It moves, White takes the queen, and two bishops and a knight give mate.", "سفید فکر می‌کند اسب f6 آچمز است. اسب حرکت می‌کند، سفید وزیر را می‌زند و دو فیل و یک اسب مات می‌کنند."),
        ("Play Be2 quietly. White is a pawn up and safe.", "آرام Be2 بزن. سفید یک پیاده جلوست و امن است."), "Be2 h3 f3", sound=False),
    trap("from", "black", "Easy", ("From's Gambit mate", "مات در گامبی فروم"), "f4 e5 fxe5 d6 exd6 Bxd6 Nc3 Qh4+ g3 Qxg3+ hxg3 Bxg3#", 7,
        ("With the f-pawn gone, the way to the king is open. Black gives the queen, and the bishop mates.", "پیادهٔ f رفته و راه شاه باز است. سیاه وزیرش را می‌دهد و فیل مات می‌کند."),
        ("Play Nf3 at once. It guards h4.", "فوراً Nf3 بزن. این اسب از h4 محافظت می‌کند."), "Nf3 d3", sound=False),
]
BY_ID = {t["id"]: t for t in TRAPS}


def find(trap_id):
    if trap_id not in BY_ID:
        raise ValueError("That trap is not in the list.")
    return BY_ID[trap_id]


def line(t):
    board = chess.Board()
    for san in t["moves"].split():
        board.push_san(san)
    return [m.uci() for m in board.move_stack]


def stand(t, ply):
    """The position before this move of the trap, with the moves that led there."""
    board = chess.Board()
    for san in t["moves"].split()[:ply - 1]:
        board.push_san(san)
    return board


def overview(store, say):
    rows, now, out = {r["key"]: r for r in store.all("SELECT * FROM drills WHERE key LIKE 'trap/%' OR key LIKE 'guard/%'")}, date.today().isoformat(), []
    for t in TRAPS:
        board = stand(t, t["bad"] + 1)
        both = [rows.get(f"{kind}/{t['id']}", {}) for kind in ("trap", "guard")]
        out.append({"id": t["id"], "color": t["color"], "level": t["level"], "name": say(t["name"]), "how": say(t["how"]), "avoid": say(t["avoid"]), "sound": t["sound"],
                    "fen": board.fen(), "last": board.peek().uci(), "moves": line(t), "bad": t["bad"], "san": t["moves"],
                    "spring": {k: both[0].get(k) for k in ("tries", "box", "due")}, "guard": {k: both[1].get(k) for k in ("tries", "box", "due")} | victim(t),
                    "due": sum(bool(r.get("due")) and r["due"] <= now for r in both)})
    return out


def victim(t):
    """The board as the other side sees it, just before the trap closes."""
    board = stand(t, t["guard"])
    return {"fen": board.fen(), "last": board.peek().uci() if board.move_stack else "", "color": "white" if board.turn else "black"}


def after(rows, count=None):
    """The traps to avoid, those you do not know yet first, White's and Black's in turn."""
    known = {r["key"] for r in rows if r["box"]}
    sides = [[t for t in TRAPS if t["color"] == c] for c in ("white", "black")]
    order = [t for pair in zip_longest(*sides) for t in pair if t]
    todo = [t for t in order if f"guard/{t['id']}" not in known]
    return (todo + [t for t in order if t not in todo])[:count]


def walk(t, first, last):
    """The moves of the trap from one ply to another, with the position after each."""
    board, out = stand(t, first), []
    for san in t["moves"].split()[first - 1:last]:
        move = board.push_san(san)
        out.append({"uci": move.uci(), "fen": board.fen()})
    return out


def guard(t, say):
    """The question from the other side: what should the victim have played?

    `lead` is how it came to this, `fall` what happens to those who walk into it."""
    board = stand(t, t["guard"])
    right = {}
    for san in t["safe"].split():
        move, after = board.parse_san(san), board.copy(stack=False)
        after.push(move)
        right[move.uci()] = after.fen()
    wrong = t["moves"].split()[t["guard"] - 1]
    return describe(board) | {"last": board.peek().uci() if board.move_stack else "", "color": "white" if board.turn else "black", "right": right, "then": [],
                              "san": t["safe"].split()[0], "wrong": board.parse_san(wrong).uci(), "why": say(t["avoid"]),
                              "start": chess.STARTING_FEN, "lead": walk(t, 1, t["guard"] - 1), "fall": walk(t, t["guard"], len(t["moves"].split()))}
