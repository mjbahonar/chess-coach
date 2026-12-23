"""The guided lessons for the three parts of the game, and what to do after each opening. Every text is a pair: English, Persian.

A lesson has steps (position, moves, text, arrows) and questions (position, right moves, task, reason, how it goes on).
A position is a FEN or the moves that lead to it; "" carries on from the step before. The tests check every move."""


def lesson(part, key, level, name, about, themes, steps, quiz, remember):
    return {"id": key, "part": part, "level": level, "name": name, "about": about, "themes": themes, "steps": steps, "quiz": quiz, "remember": remember}


ITALIAN = "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6"
KID = "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5 O-O Nc6 d5 Ne7 Ne1 Nd7 Nd3"

LESSONS = [
    # ---------- opening ----------
    lesson("opening", "centre", "Easy", ("Take the centre", "مرکز را بگیر"),
        ("A pawn on e4 or d4 gives your pieces room and takes squares from the other side.", "پیاده در e4 یا d4 به مهره‌هایت جا می‌دهد و خانه‌ها را از حریف می‌گیرد."), ["opening"], [
        ("", "e4", ("One move, two gains: the pawn controls d5 and f5, and the queen and bishop can come out.", "یک حرکت و دو فایده: پیاده d5 و f5 را زیر نظر می‌گیرد و راه وزیر و فیل باز می‌شود."), "e4d5 e4f5"),
        ("", "e5", ("Black does the same. Now d4 and f4 are guarded as well.", "سیاه هم همین کار را می‌کند. حالا d4 و f4 هم زیر نظرند."), "e5d4 e5f4"),
        ("", "Nf3", ("A good second move does something in the centre too. The knight comes out and attacks the pawn on e5.", "حرکت دوم خوب هم به مرکز کار دارد. اسب بیرون می‌آید و به پیادهٔ e5 حمله می‌کند."), "f3e5 f3d4"),
        ("e4 a6", "d4", ("If Black makes a move at the side of the board, take the whole centre. White already stands better.", "اگر سیاه در کنار صفحه بازی کند، تمام مرکز را بگیر. سفید از همین حالا بهتر است."), "d4e5 d4c5 e4d5 e4f5"),
        ], [
        ("e4 e5 Nf3 Nc6 Bc4 h6", "O-O d3 c3 d4 Nc3", ("Black wasted a move with h6. Make a move that helps your centre or your development.", "سیاه با h6 یک حرکت هدر داد. حرکتی بزن که به مرکز یا گسترشت کمک کند."), ("Good. While Black moves a pawn at the side, you get one step ahead.", "خوب بود. سیاه پیادهٔ کناری را تکان می‌دهد و تو یک قدم جلو می‌افتی."), ""),
        ("d4 a6", "e4 c4", ("Black made a move at the side. Take more of the centre with a pawn.", "سیاه در کنار صفحه بازی کرد. با یک پیاده سهم بیشتری از مرکز بگیر."), ("Two pawns side by side in the centre control the most squares.", "دو پیادهٔ کنار هم در مرکز بیشترین خانه‌ها را می‌گیرند."), ""),
        ], ("Before a move with a side pawn, ask: does it do more than a move in the centre?", "قبل از حرکت پیادهٔ کناری بپرس: از یک حرکت در مرکز مفیدتر است؟")),
    lesson("opening", "develop", "Easy", ("Every move a new piece", "هر حرکت، یک مهرهٔ تازه"),
        ("The side with more pieces in play usually attacks first.", "طرفی که مهره‌های بیشتری در بازی دارد معمولاً زودتر حمله می‌کند."), ["opening"], [
        ("", "e4 e5 Nf3 Nc6", ("Knights usually come out first, because their best squares are easy to find: f3 and c3 for White, f6 and c6 for Black.", "اسب‌ها معمولاً اول بیرون می‌آیند، چون خانهٔ خوبشان معلوم است: f3 و c3 برای سفید، f6 و c6 برای سیاه."), "g1f3 b8c6"),
        ("", "Bc4 Bc5", ("Then the bishops, to a line where they see something. This one looks at f7, that one at f2.", "بعد نوبت فیل‌هاست، روی خطی که هدفی ببینند. این یکی به f7 نگاه می‌کند و آن یکی به f2."), "c4f7 c5f2"),
        ("", "O-O Nf6", ("Castling is development too: the king is safe and the rook comes towards the centre.", "قلعه هم گسترش است: شاه امن می‌شود و رخ به مرکز نزدیک می‌شود."), "f1e1"),
        ("", "d3 d6", ("Both sides opened the way for the last bishop. Nobody moved the same piece twice.", "هر دو طرف راه فیل آخر را باز کردند. هیچ‌کس یک مهره را دو بار حرکت نداد."), "c1g5 c8g4"),
        ], [
        ("e4 e5 Nf3", "Nc6", ("The knight attacks e5. Defend the pawn with a new piece on its natural square.", "اسب به e5 حمله کرده. با یک مهرهٔ تازه در خانهٔ طبیعی‌اش از پیاده دفاع کن."), ("One move, two jobs: the pawn is defended and a piece is out.", "یک حرکت و دو کار: هم از پیاده دفاع شد و هم یک مهره بیرون آمد."), ""),
        ("e4 e5 Nf3 Nc6 Bc4 Bc5 d3 Nf6", "O-O Nc3 c3", ("White to move. Continue in the spirit of the lesson: castle, bring out a piece or prepare d4.", "نوبت سفید است. طبق درس ادامه بده: قلعه برو، یک مهره بیرون بیاور یا d4 را آماده کن."), ("Good. No piece has moved twice and the king is nearly home.", "خوب بود. هیچ مهره‌ای دو بار حرکت نکرده و شاه تقریباً امن است."), ""),
        ], ("Do not move a piece twice in the opening unless you win something or must save it.", "در شروع بازی یک مهره را دو بار حرکت نده، مگر چیزی ببری یا مجبور باشی نجاتش بدهی.")),
    lesson("opening", "king", "Easy", ("Get the king off the open file", "شاه را از ستون باز دور کن"),
        ("When the e-file opens, an uncastled king is in danger. Many quick losses start like this.", "وقتی ستون e باز می‌شود، شاهی که قلعه نرفته در خطر است. خیلی از باخت‌های سریع همین‌طور شروع می‌شوند."), ["discoveredAttack", "exposedKing"], [
        ("e4 e5 Nf3 Nf6 Nxe5", "Nxe4", ("Black takes back at once. It looks fair, but both kings are still on the e-file.", "سیاه فوراً پس می‌گیرد. منصفانه به نظر می‌رسد، ولی هر دو شاه هنوز روی ستون e هستند."), "e4e1"),
        ("", "Qe2", ("The queen attacks the knight, and behind it stands the king.", "وزیر به اسب حمله می‌کند و پشت آن شاه ایستاده."), "e2e4 e2e8"),
        ("", "Nf6", ("The natural move is the mistake. The black king is now in line with the white queen.", "حرکت طبیعی همان اشتباه است. حالا شاه سیاه درست روبه‌روی وزیر سفید است."), "e2e8"),
        ("", "Nc6+", ("The knight moves away with a check from the queen, and attacks the black queen at the same time.", "اسب کنار می‌رود و وزیر کیش می‌دهد. همان اسب هم‌زمان به وزیر سیاه حمله کرده."), "e2e8 c6d8"),
        ], [
        ("e4 e5 Nf3 Nf6 Nxe5 Nxe4 Qe2 Nf6", "Nc6+", ("Now find it yourself. White to move.", "حالا خودت پیدایش کن. نوبت سفید است."), ("Black must answer the check, and then the queen is gone.", "سیاه باید جواب کیش را بدهد و بعد وزیرش از دست می‌رود."), "Be7 Nxd8"),
        ("e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4", "Bb4+", ("Black to move. The bishop is attacked. Save it so that White has no time to push the centre pawns.", "نوبت سیاه است. به فیل حمله شده. طوری نجاتش بده که سفید وقت نکند پیاده‌های مرکز را جلو ببرد."), ("The check wins time. A bishop that simply steps back would let White push d5 and e5.", "کیش وقت می‌خرد. اگر فیل فقط عقب برود، سفید d5 و e5 را جلو می‌برد."), ""),
        ], ("If the centre can open soon, castle first and grab pawns later.", "اگر مرکز ممکن است زود باز شود، اول قلعه برو و بعد دنبال پیاده باش.")),
    lesson("opening", "queen", "Easy", ("The queen should wait", "وزیر باید صبر کند"),
        ("An early queen gets chased, and every chase gives the other side a free move.", "وزیری که زود بیرون بیاید فراری می‌شود و هر بار حریف یک حرکت مجانی می‌گیرد."), ["opening", "trappedPiece"], [
        ("e4 d5 exd5 Qxd5", "Nc3", ("The knight comes out and attacks the queen. Black must spend a move on her again.", "اسب بیرون می‌آید و به وزیر حمله می‌کند. سیاه باید باز یک حرکت خرج وزیر کند."), "c3d5"),
        ("e4 e5 Qh5", "Nc6", ("The queen attacks e5, so Black defends it with a developing move.", "وزیر به e5 حمله کرده، پس سیاه با یک حرکت گسترشی از آن دفاع می‌کند."), "h5e5 c6e5"),
        ("", "Bc4", ("Now White threatens mate on f7. Always look at what the last move threatens.", "حالا سفید تهدید می‌کند در f7 مات کند. همیشه ببین آخرین حرکت چه تهدیدی دارد."), "h5f7 c4f7"),
        ("", "g6 Qf3 Nf6", ("Black stops the threat twice, each time with a useful move. White's queen stands where the knight belongs.", "سیاه دو بار جلوی تهدید را می‌گیرد، هر بار با حرکتی مفید. وزیر سفید جای اسب را گرفته."), "f3f7 f6e4"),
        ], [
        ("e4 e5 Qh5 Nc6 Bc4", "g6 Qe7 Qf6", ("Black to move. White threatens mate in one. Stop it.", "نوبت سیاه است. سفید تهدید می‌کند با یک حرکت مات کند. جلویش را بگیر."), ("The mate on f7 is stopped. Best is g6, because it also attacks the queen.", "جلوی مات در f7 گرفته شد. بهترین حرکت g6 است، چون به وزیر هم حمله می‌کند."), ""),
        ("e4 e5 Qh5 Nc6 Bc4 Nf6", "Qxf7#", ("Black missed the threat. Finish the game.", "سیاه تهدید را ندید. بازی را تمام کن."), ("That is the Scholar's Mate. The bishop protects the queen, so the king cannot take her.", "این مات ناپلئونی است. فیل از وزیر حمایت می‌کند و شاه نمی‌تواند آن را بزند."), ""),
        ], ("Bring the queen out when your small pieces are developed and she cannot be chased.", "وزیر را وقتی بیرون بیاور که مهره‌های سبک گسترش یافته‌اند و کسی نمی‌تواند دنبالش کند.")),
    lesson("opening", "f7", "Medium", ("The weak square f7", "خانهٔ ضعیف f7"),
        ("Before castling, only the king protects f7 (and f2 for White). That is why so many attacks go there.", "قبل از قلعه فقط شاه از f7 دفاع می‌کند (و برای سفید f2). برای همین خیلی از حمله‌ها به آنجا می‌روند."), ["attackingF2F7", "opening"], [
        ("e4 e5 Nf3 Nc6 Bc4 Nf6", "Ng5", ("Bishop and knight attack f7 together. One defender is not enough.", "فیل و اسب با هم به f7 حمله می‌کنند. یک مدافع کافی نیست."), "c4f7 g5f7"),
        ("", "d5", ("The best answer: the pawn closes the bishop's line and opens Black's own game.", "بهترین جواب: پیاده خط فیل را می‌بندد و بازی خود سیاه را باز می‌کند."), "d5c4"),
        ("", "exd5 Na5", ("Now Black attacks the bishop. He gives a pawn and gets quick development for it.", "حالا سیاه به فیل حمله می‌کند. یک پیاده می‌دهد و در عوض سریع گسترش پیدا می‌کند."), "a5c4"),
        ("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5", "Nxf7 Kxf7 Qf3+", ("Taking back with the knight allows the Fried Liver Attack. The king is pulled out, and the knight on d5 is attacked twice.", "پس گرفتن با اسب راه حملهٔ «جگر سرخ‌شده» را باز می‌کند. شاه بیرون کشیده می‌شود و به اسب d5 دو بار حمله شده."), "f3f7 f3d5 c4d5"),
        ("", "Ke6 Nc3", ("The king must hold the knight himself in the middle of the board. That is very hard to defend.", "شاه باید وسط صفحه خودش از اسب دفاع کند. دفاع از این پوزیشن خیلی سخت است."), "c3d5 c4d5 f3d5"),
        ], [
        ("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5", "d5", ("Black to move. Close the bishop's line to f7.", "نوبت سیاه است. خط فیل به f7 را ببند."), ("The pawn blocks the bishop and hits it at the same time.", "پیاده جلوی فیل را می‌گیرد و هم‌زمان به آن حمله می‌کند."), "exd5 Na5"),
        ("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5", "Nxf7 d4", ("White to move. Pull the king out.", "نوبت سفید است. شاه را بیرون بکش."), ("After the king takes, Qf3+ attacks king and knight.", "بعد از زدن شاه، Qf3+ به شاه و اسب حمله می‌کند."), "Kxf7 Qf3+"),
        ], ("Count the attackers and defenders of f7 and f2 on every move until both kings have castled.", "تا وقتی هر دو شاه قلعه نرفته‌اند، در هر حرکت مهاجم‌ها و مدافع‌های f7 و f2 را بشمار.")),
    lesson("opening", "traps", "Medium", ("Two traps worth knowing", "دو تله که باید بلد باشی"),
        ("In both, a pinned knight moves anyway. A pin on the queen is not a chain.", "در هر دو، اسب آچمز حرکت می‌کند. آچمز به وزیر، مهره را کاملاً نمی‌بندد."), ["pin", "opening"], [
        ("e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6", "Nxe5", ("Legal's trap. The knight ignores the pin, because taking the queen loses by force.", "تلهٔ لگال. اسب آچمز را نادیده می‌گیرد، چون زدن وزیر به باخت اجباری می‌رسد."), "g4d1 c4f7"),
        ("", "Bxd1 Bxf7+ Ke7 Nd5#", ("Three small pieces give mate. If Black takes the knight instead of the queen, White takes the bishop on g4 and is a pawn up.", "سه مهرهٔ سبک مات می‌کنند. اگر سیاه به‌جای وزیر اسب را بزند، سفید فیل g4 را می‌زند و یک پیاده جلوست."), "f7e8 d5e7 e5d7"),
        ("d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5", "Nxd5", ("The Elephant Trap. White thinks the knight on f6 cannot move, because the queen stands behind it.", "تلهٔ فیل. سفید فکر می‌کند اسب f6 نمی‌تواند تکان بخورد، چون وزیر پشتش است."), "g5d8"),
        ("", "Nxd5 Bxd8 Bb4+", ("The check forces White to give the queen back.", "کیش سفید را مجبور می‌کند وزیر را پس بدهد."), "b4e1"),
        ("", "Qd2 Bxd2+ Kxd2 Kxd8", ("Black ends up a whole piece ahead.", "سیاه در پایان یک مهرهٔ کامل جلوست."), ""),
        ], [
        ("e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1", "Bxf7+", ("Black took the queen. Force mate in two.", "سیاه وزیر را زد. در دو حرکت مات کن."), ("The king has only e7, and there the other knight gives mate.", "شاه فقط e7 را دارد و آنجا اسب دیگر مات می‌کند."), "Ke7 Nd5#"),
        ("d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5", "Nxd5", ("Black to move. Is the knight on f6 really pinned?", "نوبت سیاه است. اسب f6 واقعاً آچمز است؟"), ("After Bxd8 the check on b4 wins the queen back, and a piece stays behind.", "بعد از Bxd8، کیش در b4 وزیر را پس می‌گیرد و یک مهره هم می‌ماند."), "Bxd8 Bb4+"),
        ], ("When a pinned piece moves with a check or a bigger threat, the pin may not count.", "وقتی مهرهٔ آچمز با کیش یا تهدید بزرگ‌تر حرکت کند، شاید آچمز دیگر مهم نباشد.")),
    lesson("opening", "after", "Medium", ("When the opening is over", "وقتی شروع بازی تمام می‌شود"),
        ("The opening ends when your pieces are out and your king is safe. Then you need a plan.", "شروع بازی وقتی تمام است که مهره‌هایت بیرون و شاهت امن باشد. بعد از آن نقشه لازم داری."), ["opening", "middlegame"], [
        (ITALIAN, "", ("Go through a short list. Is the king safe? Yes, both have castled.", "یک فهرست کوتاه را مرور کن. شاه امن است؟ بله، هر دو قلعه رفته‌اند."), ""),
        ("", "", ("Are all pieces out? No: the knight on b1 and the bishop on c1 still stand at home.", "همهٔ مهره‌ها بیرون‌اند؟ نه: اسب b1 و فیل c1 هنوز سر جای اولشان هستند."), "b1d2 c1e3"),
        ("", "", ("Which pawn can open the game? Here it is d4, prepared by c3 and the rook on e1.", "کدام پیاده می‌تواند بازی را باز کند؟ اینجا d4 است که با c3 و رخ e1 آماده شده."), "d3d4 c3d4"),
        ("", "Nbd2", ("So White first brings the last knight. From d2 it goes to f1 and g3, close to the king.", "پس سفید اول اسب آخر را می‌آورد. از d2 به f1 و g3 می‌رود، نزدیک شاه حریف."), "d2f1 f1g3 g3f5"),
        ], [
        (ITALIAN, "Nbd2 Bb3 d4 h3 a4 Bg5 b4", ("White to move. Choose a move from the list: bring the last knight, or play one of the useful pawn moves.", "نوبت سفید است. از روی فهرست انتخاب کن: اسب آخر را بیاور یا یک حرکت پیادهٔ مفید بزن."), ("Fine. Each of these moves has a reason you can say in one sentence.", "خوب است. دلیل هر کدام از این حرکت‌ها را می‌شود در یک جمله گفت."), ""),
        ], ("King safe, pieces out, rooks connected: only then start an attack.", "شاه امن، مهره‌ها بیرون، رخ‌ها به هم وصل: تازه آن وقت حمله را شروع کن.")),

    # ---------- middlegame ----------
    lesson("middle", "scan", "Easy", ("Checks, captures, threats", "کیش، زدن، تهدید"),
        ("Three questions before every move. They find most tactics, for you and against you.", "سه سؤال قبل از هر حرکت. بیشتر تاکتیک‌ها با همین‌ها پیدا می‌شوند، هم به نفع تو و هم علیه تو."), ["hangingPiece", "mateIn1"], [
        ("4rk2/1b3p2/p3pNp1/4qnQp/2P5/1P6/5PPP/2R3K1 w - - 4 37", "", ("White to move. First list every check: Nd7+, Nh7+ and Qh6+.", "نوبت سفید است. اول همهٔ کیش‌ها را بشمار: Nd7+، Nh7+ و Qh6+."), "f6d7 f6h7 g5h6"),
        ("", "", ("Now look at each one again. After Nd7+ the knight attacks something else too.", "حالا دوباره به هر کدام نگاه کن. بعد از Nd7+ اسب به چیز دیگری هم حمله می‌کند."), "d7f8 d7e5"),
        ("", "Nd7+ Kg7 Nxe5", ("The king had to move, so the queen fell. Without the list, this check is easy to overlook.", "شاه مجبور بود حرکت کند و وزیر افتاد. بدون آن فهرست، این کیش راحت از چشم می‌افتد."), ""),
        ], [
        ("2Q2r1k/1Q4pq/5p1p/1P6/8/8/6PP/q3rR1K w - - 0 42", "Qxf8+", ("White to move. Start with the checks.", "نوبت سفید است. از کیش‌ها شروع کن."), ("Black can only block on g8, and then the other queen gives mate.", "سیاه فقط می‌تواند در g8 جلوی کیش را بگیرد و بعد وزیر دیگر مات می‌کند."), "Qg8 Qbxg7#"),
        ("r3k2r/1b1p1pp1/p2qp3/1pp2P2/3NP1p1/P1NP2P1/BPP5/R2Q1RK1 b kq - 0 16", "Qxg3#", ("Black to move. Look at the captures near the king.", "نوبت سیاه است. به زدن‌های نزدیک شاه نگاه کن."), ("Mate. The rook on h8 and the pawn on g4 take away the last squares.", "مات. رخ h8 و پیادهٔ g4 آخرین خانه‌ها را می‌گیرند."), ""),
        ], ("Ask it twice: once for your move, and once for the answer to it.", "دو بار بپرس: یک بار برای حرکت خودت و یک بار برای جواب حریف.")),
    lesson("middle", "fork", "Easy", ("Double attack", "حملهٔ دوگانه"),
        ("One move attacks two things. The other side can save only one.", "یک حرکت به دو چیز حمله می‌کند. حریف فقط یکی را می‌تواند نجات بدهد."), ["fork"], [
        ("r2q1rk1/4ppbp/p1p2np1/8/1B2PP2/3Q3P/PPP3P1/3NRRK1 b - - 0 15", "", ("Look for loose pieces first. The white bishop on b4 has no protector.", "اول دنبال مهره‌های بی‌دفاع بگرد. فیل سفید در b4 مدافعی ندارد."), "b4b4"),
        ("", "Qb6+", ("The queen gives check on the long diagonal and looks at b4 at the same time.", "وزیر از قطر بلند کیش می‌دهد و هم‌زمان به b4 نگاه می‌کند."), "b6g1 b6b4"),
        ("", "Kh2 Qxb4", ("White saves the king and loses the bishop.", "سفید شاه را نجات می‌دهد و فیل را از دست می‌دهد."), ""),
        ], [
        ("r4rk1/pp3ppp/6n1/2pB1b1q/3p1PN1/P2P1Q1P/1PPB2K1/R3R3 b - - 9 22", "Nh4+", ("Black to move. Which knight move attacks king and queen?", "نوبت سیاه است. کدام حرکت اسب به شاه و وزیر حمله می‌کند؟"), ("The king must move and the queen on f3 is lost.", "شاه باید حرکت کند و وزیر f3 از دست می‌رود."), "Kh2 Nxf3+"),
        ("r3r3/4n1p1/p1pkn1pp/1pNpN3/3P4/P3PP2/1P4PR/2K4R w - - 1 30", "Nf7+", ("White to move. The knight on e6 has one defender. Chase it away with check.", "نوبت سفید است. اسب e6 یک مدافع دارد. با کیش دورش کن."), ("The king guarded e6. After it moves, the knight there is free.", "شاه از e6 دفاع می‌کرد. بعد از حرکتش، اسب آنجا بی‌دفاع است."), "Kc7 Nxe6+"),
        ], ("Loose pieces lose. Before you attack, look for undefended pieces on both sides.", "مهرهٔ بی‌دفاع از دست می‌رود. قبل از حمله، مهره‌های بی‌دفاع هر دو طرف را پیدا کن.")),
    lesson("middle", "lines", "Medium", ("Pin and skewer", "آچمز و سیخ"),
        ("Two pieces on one line: attack the first, and the second is in trouble.", "دو مهره روی یک خط: به اولی حمله کن و دومی گرفتار می‌شود."), ["pin", "skewer"], [
        ("r2qk2r/1b1pbpp1/pp2pn1p/8/3QP3/2N2P2/PPP1BBPP/2KR3R b kq - 2 12", "", ("White's queen and bishop stand on the same diagonal, one behind the other.", "وزیر و فیل سفید روی یک قطرند، یکی پشت دیگری."), "d4f2"),
        ("", "Bc5", ("A skewer: the valuable piece stands in front and must step aside.", "سیخ: مهرهٔ باارزش جلو ایستاده و باید کنار برود."), "c5d4 d4f2"),
        ("", "Qd3 Bxf2", ("The queen is saved, the bishop is not.", "وزیر نجات پیدا کرد، فیل نه."), ""),
        ("r1b2rk1/pp3ppp/3q1n2/4Q3/8/1NP2N2/PP3PPP/R3K2R b KQ - 0 16", "Re8", ("A pin: the queen on e5 stands in front of her own king. She cannot leave the file.", "آچمز: وزیر e5 جلوی شاه خودش ایستاده و نمی‌تواند از ستون بیرون برود."), "e8e5 e5e1"),
        ("", "Qxe8+ Nxe8", ("White gets only a rook for the queen.", "سفید در برابر وزیر فقط یک رخ می‌گیرد."), ""),
        ], [
        ("rq1n4/2p3kp/1p4p1/p3Q3/2P1P1Pb/PP1P1N1P/6B1/R5K1 b - - 0 28", "Bf6", ("Black to move. Queen and rook stand on one diagonal. Use it.", "نوبت سیاه است. وزیر و رخ روی یک قطرند. از آن استفاده کن."), ("The queen steps away and the rook on a1 is lost.", "وزیر کنار می‌رود و رخ a1 از دست می‌رود."), "Qe8 Bxa1"),
        ("5r2/p1r5/Qnpkqnp1/3pp1B1/7P/4P3/PPR2PP1/1KR5 w - - 5 30", "Qa3+", ("White to move. King and rook stand on one diagonal. Find the check.", "نوبت سفید است. شاه و رخ روی یک قطرند. کیش را پیدا کن."), ("A skewer with check: the king moves and the rook on f8 is lost.", "سیخ با کیش: شاه حرکت می‌کند و رخ f8 از دست می‌رود."), "Kd7 Qxf8"),
        ], ("When two pieces stand on one line, ask whether a bishop, rook or queen can reach that line.", "وقتی دو مهره روی یک خط‌اند، بپرس آیا فیل، رخ یا وزیری به آن خط می‌رسد؟")),
    lesson("middle", "discovered", "Medium", ("Discovered attack", "حملهٔ برخاست"),
        ("A piece moves away and opens the line of the piece behind it. Two threats in one move.", "مهره‌ای کنار می‌رود و خط مهرهٔ پشتش باز می‌شود. دو تهدید در یک حرکت."), ["discoveredAttack"], [
        ("r1b2rk1/pp3pp1/7p/3pP3/2pb4/2P5/PqBQ1PPP/R3R1K1 w - - 0 18", "", ("The queens look at each other along the second row. Only the bishop on c2 stands between them.", "دو وزیر در ردیف دوم روبه‌روی هم‌اند. فقط فیل c2 بینشان است."), "d2b2"),
        ("", "Bh7+", ("The bishop leaves with check, so Black has no time to save the queen.", "فیل با کیش کنار می‌رود و سیاه وقت ندارد وزیر را نجات بدهد."), "h7g8 d2b2"),
        ("", "Kxh7 Qxb2", ("A bishop for a queen. The check mattered, not the bishop.", "یک فیل در برابر وزیر. مهم کیش بود، نه خود فیل."), ""),
        ], [
        ("r1b2rk1/4bppp/2p5/p3p3/2N3P1/pPqB1Q1P/2P2P2/1RK4R w - - 0 24", "Bxh7+", ("White to move. The same idea on the third row.", "نوبت سفید است. همان ایده در ردیف سوم."), ("The bishop leaves the row with check and the queen on c3 falls.", "فیل با کیش از ردیف کنار می‌رود و وزیر c3 می‌افتد."), "Kxh7 Qxc3"),
        ("r1bq1r1k/pp1p1Bp1/1bnP2np/2p1P3/5B2/2PQ1NP1/PP1N3P/R4RK1 b - - 0 15", "c4+", ("Black to move. Which pawn hides a check, and what can it attack?", "نوبت سیاه است. کدام پیاده جلوی یک کیش را گرفته و به چه چیزی می‌تواند حمله کند؟"), ("The bishop on b6 gives check and the pawn attacks the queen.", "فیل b6 کیش می‌دهد و پیاده به وزیر حمله می‌کند."), "Kh1 cxd3"),
        ], ("If your own piece blocks your bishop, rook or queen, ask where it could go with a check.", "اگر مهرهٔ خودت جلوی فیل، رخ یا وزیرت را گرفته، بپرس کجا می‌تواند با کیش برود.")),
    lesson("middle", "defender", "Medium", ("Remove the defender", "مدافع را بردار"),
        ("When a piece guards something important, take it or pull it away.", "وقتی مهره‌ای از چیز مهمی نگهبانی می‌کند، آن را بزن یا دورش کن."), ["capturingDefender", "deflection"], [
        ("r2q1rk1/ppp1bpp1/5n1p/3P2B1/2B2Rb1/8/PP1Q2PP/RN4K1 w - - 0 16", "", ("White attacks the bishop on g4, but the knight on f6 protects it.", "سفید به فیل g4 حمله کرده، ولی اسب f6 از آن دفاع می‌کند."), "f4g4 f6g4"),
        ("", "Bxf6", ("First take the defender.", "اول مدافع را بزن."), "g5f6"),
        ("", "Bxf6 Rxg4", ("Black takes back, and the bishop on g4 has no protector any more.", "سیاه پس می‌گیرد و فیل g4 دیگر مدافعی ندارد."), ""),
        ("6k1/2qb2pp/2p5/2PpbN1Q/1R2p3/4P2P/1R3PP1/r4NK1 b - - 0 27", "Bh2+ Kh1 Rxf1#", ("Pulling away works too. The king guarded f1; the check drives it off, and then the rook gives mate.", "دور کردن هم جواب می‌دهد. شاه از f1 دفاع می‌کرد؛ کیش دورش می‌کند و بعد رخ مات می‌کند."), "h2g1"),
        ], [
        ("5rk1/pp3p2/2b3rq/4P3/P1Pp1Q2/3P4/5RPP/3BR2K b - - 5 28", "Bxg2+", ("Black to move. The rook on f2 protects the white queen. Pull it away.", "نوبت سیاه است. رخ f2 از وزیر سفید دفاع می‌کند. دورش کن."), ("The rook has to take, and the queen on f4 is alone.", "رخ مجبور است بزند و وزیر f4 تنها می‌ماند."), "Rxg2 Qxf4"),
        ("8/p3R1pr/5pk1/2N2p2/3P2n1/1P3PP1/PB6/3q1QK1 b - - 2 34", "Rh1+", ("Black to move. Only the king protects the queen on f1. Pull it away.", "نوبت سیاه است. فقط شاه از وزیر f1 دفاع می‌کند. دورش کن."), ("The king must take the rook, and then the queen gives mate.", "شاه مجبور است رخ را بزند و بعد وزیر مات می‌کند."), "Kxh1 Qxf1#"),
        ], ("If a target is protected once, do not give up. Look at the protector.", "اگر از هدف یک بار دفاع شده، رها نکن. به مدافعش نگاه کن.")),
    lesson("middle", "king", "Medium", ("Attack on the king", "حمله به شاه"),
        ("An attack needs more pieces near the king than the other side has defenders there.", "حمله وقتی جواب می‌دهد که کنار شاه مهاجم‌های تو از مدافع‌ها بیشتر باشند."), ["kingsideAttack", "exposedKing"], [
        ("rnbq1rk1/pp1nbppp/4p3/2ppP3/3P3P/2NB1N2/PPP2PP1/R1BQK2R w KQ - 0 8", "", ("Count. White has bishop, knight, queen and the h-pawn ready. Black's knight has left f6, so h7 is weak.", "بشمار. فیل، اسب، وزیر و پیادهٔ h سفید آماده‌اند. اسب سیاه f6 را ترک کرده، پس h7 ضعیف است."), "d3h7 f3g5 d1h5"),
        ("", "Bxh7+ Kxh7 Ng5+", ("The Greek gift: the bishop opens the king, the knight comes with check.", "هدیهٔ یونانی: فیل پناهگاه شاه را باز می‌کند و اسب با کیش می‌آید."), "g5h7 d1h5"),
        ("", "Kg8 Qh5", ("Now mate on h7 is threatened, and the only real defender is far away.", "حالا تهدید مات در h7 هست و مدافع واقعی دور است."), "h5h7 g5h7"),
        ("", "Bxg5 hxg5", ("If Black takes the knight, the h-file opens. That is why the pawn stood on h4.", "اگر سیاه اسب را بزند، ستون h باز می‌شود. برای همین پیاده در h4 بود."), "h1h8 h5h7"),
        ], [
        ("rnbq1rk1/pp1nbppp/4p3/2ppP3/3P3P/2NB1N2/PPP2PP1/R1BQK2R w KQ - 0 8", "Bxh7+", ("White to move. Open the king.", "نوبت سفید است. پناهگاه شاه را باز کن."), ("Check, then the knight and the queen follow with tempo.", "اول کیش، بعد اسب و وزیر پشت سر هم با تهدید می‌آیند."), "Kxh7 Ng5+"),
        ("r1b3k1/1p3r1p/p2p1qp1/5pN1/1nP4Q/1P1p2P1/P2R1P1P/2K1R3 w - - 0 22", "Re8+", ("White to move. h7 is protected by the rook. Bring one more attacker with check.", "نوبت سفید است. رخ از h7 دفاع می‌کند. یک مهاجم دیگر را با کیش بیاور."), ("The rook on f7 cannot do everything: the king goes to g7 and the queen mates on h7.", "رخ f7 به همه کار نمی‌رسد: شاه به g7 می‌رود و وزیر در h7 مات می‌کند."), "Kg7 Qxh7#"),
        ("2kr3r/1pp5/4p1p1/R2pPn2/Q2n1Pp1/8/P4B1P/5RK1 b - - 0 21", "Nf3+", ("Black to move. Knight and rook work together. Start with a check.", "نوبت سیاه است. اسب و رخ با هم کار می‌کنند. با کیش شروع کن."), ("The king goes to the corner and the rook gives mate on h2.", "شاه به گوشه می‌رود و رخ در h2 مات می‌کند."), "Kh1 Rxh2#"),
        ], ("Three attackers against one or two defenders is a good sign. One queen alone is not an attack.", "سه مهاجم در برابر یک یا دو مدافع نشانهٔ خوبی است. وزیر تنها حمله نیست.")),
    lesson("middle", "storm", "Medium", ("Kings on opposite sides", "قلعه در دو طرف مختلف"),
        ("When the kings castle on different sides, both players attack with pawns. The faster one wins.", "وقتی شاه‌ها در دو طرف مختلف قلعه می‌روند، هر دو با پیاده حمله می‌کنند. هر که سریع‌تر باشد می‌برد."), ["kingsideAttack", "queensideAttack"], [
        ("r2q1rk1/pp1bppbp/2np1np1/8/3NP2P/2N1BP2/PPPQ2P1/2KR1B1R w - - 0 11", "", ("White's king is on c1, so the pawns on g2 and h4 are free to run. They do not protect him.", "شاه سفید در c1 است، پس پیاده‌های g2 و h4 آزادند جلو بروند. آن‌ها محافظ شاه نیستند."), "h4h5 g2g4"),
        ("", "g4", ("The goal is to open a line in front of the black king, usually the h-file.", "هدف باز کردن خطی جلوی شاه سیاه است، معمولاً ستون h."), "h4h5 h5g6 h1h8"),
        ("", "Rc8 h5", ("Black attacks on the c-file. White does not lose time and pushes on.", "سیاه از ستون c حمله می‌کند. سفید وقت تلف نمی‌کند و جلو می‌رود."), "h5g6 c8c3"),
        ("", "Nxd4 Bxd4", ("Do not start with quiet moves now. Every move must attack or stop a real threat.", "حالا وقت حرکت آرام نیست. هر حرکت باید حمله کند یا جلوی تهدید واقعی را بگیرد."), "h5g6 d2h6"),
        ], [
        ("r2q1rk1/pp1bppbp/2np1np1/8/3NP2P/2N1BP2/PPPQ2P1/2KR1B1R w - - 0 11", "g4 h5", ("White to move. Send a pawn towards the black king.", "نوبت سفید است. یک پیاده را به سمت شاه سیاه بفرست."), ("The pawns are the hammer. The rook on h1 waits behind them.", "پیاده‌ها چکش‌اند. رخ h1 پشتشان منتظر است."), ""),
        ], ("Before castling to the other side, count whose pawns arrive first.", "قبل از قلعه رفتن در طرف مقابل، بشمار پیاده‌های چه کسی زودتر می‌رسند.")),
    lesson("middle", "back", "Easy", ("The weak back rank", "ردیف آخر ضعیف"),
        ("A king behind his own three pawns can be mated by one rook.", "شاهی که پشت سه پیادهٔ خودش است با یک رخ مات می‌شود."), ["backRankMate"], [
        ("4r1k1/1pQb1pp1/3p4/3P1n1p/P1P3q1/1B4B1/1P3PPP/3R2K1 b - - 0 28", "", ("The white king has no free square. Only the rook on d1 guards the first row.", "شاه سفید خانهٔ آزاد ندارد. فقط رخ d1 از ردیف اول محافظت می‌کند."), "d1e1 e8e1"),
        ("", "Qxd1+ Bxd1 Re1#", ("Black gives the queen for that rook, and the other rook gives mate.", "سیاه وزیر را در برابر آن رخ می‌دهد و رخ دیگر مات می‌کند."), "e1g1"),
        ("3r2k1/pp3ppp/8/8/8/1P6/P1R2PPP/6K1 w - - 0 1", "h3", ("The cure costs one quiet move: a pawn steps up and the king can breathe.", "درمانش یک حرکت آرام است: یک پیاده جلو می‌رود و شاه نفس می‌کشد."), "g1h2"),
        ], [
        ("4r1k1/p3rppp/1p3q2/1Qp2b2/P1Pp4/5B1P/1P3PP1/4RRK1 w - - 5 22", "Qxe8+", ("White to move. Who guards the last row?", "نوبت سفید است. چه کسی از ردیف آخر محافظت می‌کند؟"), ("Queen for rook, and the white rook gives mate on e8.", "وزیر در برابر رخ، و رخ سفید در e8 مات می‌کند."), "Rxe8 Rxe8#"),
        ("r4rk1/1p4pp/p3np2/2BR4/2Pp1q2/1P1Q4/P5PP/RN5K b - - 0 23", "Qc1+", ("Black to move. The rook on a1 is shut in by its own knight.", "نوبت سیاه است. رخ a1 پشت اسب خودش گیر افتاده."), ("The first row is empty enough for the queen. She mates on d1.", "ردیف اول برای وزیر به اندازهٔ کافی خالی است. در d1 مات می‌کند."), "Qd1 Qxd1#"),
        ], ("When the rooks leave the last row, give your king a window.", "وقتی رخ‌ها از ردیف آخر بیرون می‌روند، برای شاهت یک پنجره باز کن.")),
    lesson("middle", "files", "Medium", ("Open files and the seventh row", "ستون باز و ردیف هفتم"),
        ("Rooks need open files. The target is the seventh row, where the pawns stand.", "رخ به ستون باز نیاز دارد. هدف ردیف هفتم است که پیاده‌ها آنجا هستند."), ["rookEndgame", "middlegame"], [
        ("r4rk1/pp3ppp/2p1pn2/8/8/2N1P3/PPP2PPP/R4RK1 w - - 0 15", "", ("The d-file has no pawns. Whoever puts a rook there first controls it.", "ستون d پیاده ندارد. هر که اول رخ بگذارد، صاحب آن است."), "d1d8"),
        ("", "Rfd1 Rfd8", ("Both want the file. White does not have to trade: the second rook can come behind the first.", "هر دو این ستون را می‌خواهند. سفید مجبور نیست معاوضه کند: رخ دوم می‌تواند پشت اولی بیاید."), "a1d1 d1d8"),
        ("r4rk1/pp3ppp/4p3/8/8/4P3/PP3PPP/2R2RK1 w - - 0 20", "Rc7", ("Here White owns the c-file and enters on the seventh row. The rook attacks b7 and ties Black down.", "اینجا ستون c مال سفید است و رخ وارد ردیف هفتم می‌شود. به b7 حمله می‌کند و سیاه را گرفتار نگه می‌دارد."), "c7b7 c7f7"),
        ], [
        ("r4rk1/pp3ppp/2p1pn2/8/8/2N1P3/PPP2PPP/R4RK1 w - - 0 15", "Rfd1 Rad1", ("White to move. Which file belongs to a rook?", "نوبت سفید است. کدام ستون جای رخ است؟"), ("The only open file. Usually the rook that does less work goes there.", "تنها ستون باز. معمولاً رخی می‌رود که کار کمتری دارد."), ""),
        ("r4rk1/pp3ppp/4p3/8/8/4P3/PP3PPP/2R2RK1 w - - 0 20", "Rc7", ("White to move. Use the open file.", "نوبت سفید است. از ستون باز استفاده کن."), ("The pawns on b7 and a7 cannot protect each other, so Black must guard them with pieces.", "پیاده‌های b7 و a7 نمی‌توانند از هم دفاع کنند، پس سیاه باید با مهره مراقبشان باشد."), ""),
        ], ("If a rook has nothing to do, look for a file without your own pawn.", "اگر رخی بیکار است، دنبال ستونی بگرد که پیادهٔ خودت در آن نباشد.")),
    lesson("middle", "outpost", "Medium", ("An outpost for the knight", "پایگاه برای اسب"),
        ("An outpost is a square in the other camp that no enemy pawn can attack.", "پایگاه خانه‌ای در زمین حریف است که هیچ پیادهٔ حریف نمی‌تواند به آن حمله کند."), ["middlegame", "quietMove"], [
        ("r2q1rk1/pp1nbppp/3p4/4p3/4P3/1BN5/PPP2PPP/R2Q1RK1 w - - 0 12", "", ("Black has no pawn on the c-file, and the e-pawn has already passed. So nothing can chase a knight from d5.", "سیاه در ستون c پیاده ندارد و پیادهٔ e هم رد شده. پس هیچ پیاده‌ای نمی‌تواند اسب را از d5 دور کند."), "c3d5"),
        ("", "Nd5", ("From here the knight looks at c7, e7 and f6, and it cannot be driven away.", "اسب از اینجا به c7، e7 و f6 نگاه می‌کند و نمی‌شود دورش کرد."), "d5c7 d5e7 d5f6"),
        ("", "Nf6 Qe2 Nxd5 Bxd5", ("If Black trades the knight, the bishop takes its place. The square stays in White's hands.", "اگر سیاه اسب را معاوضه کند، فیل جایش را می‌گیرد. خانه در دست سفید می‌ماند."), "d5b7 d5f7"),
        ], [
        ("r2q1rk1/ppp2ppp/1bn5/4p3/4P3/3P4/PP1NBPPP/R2Q1RK1 b - - 0 12", "Nd4", ("Now from the other side. Black to move: where does the knight belong?", "حالا از طرف دیگر. نوبت سیاه است: جای اسب کجاست؟"), ("No white pawn can ever attack d4.", "هیچ پیادهٔ سفیدی هرگز نمی‌تواند به d4 حمله کند."), ""),
        ], ("Look for squares next to pawns that have already gone past. They stay weak for the whole game.", "دنبال خانه‌هایی بگرد که پیاده‌های کنارشان رد شده‌اند. آن خانه‌ها تا آخر بازی ضعیف می‌مانند.")),
    lesson("middle", "worst", "Medium", ("Improve your worst piece", "بدترین مهره‌ات را بهتر کن"),
        ("No tactic, no clear plan? Find the piece that does least and give it a job.", "نه تاکتیکی هست و نه نقشهٔ روشنی؟ مهره‌ای را که کمترین کار را می‌کند پیدا کن و به آن کار بده."), ["quietMove", "middlegame"], [
        (ITALIAN, "", ("White's bishops, rook and king knight all work. The knight on b1 does nothing yet.", "فیل‌ها، رخ و اسب جناح شاه سفید کار می‌کنند. اسب b1 هنوز هیچ کاری نمی‌کند."), "b1b1"),
        ("", "Nbd2 Ba7 Nf1", ("It takes three moves, but the centre is quiet, so there is time.", "سه حرکت طول می‌کشد، ولی مرکز آرام است و وقت هست."), "f1g3 g3f5"),
        ("", "Be6 Bxe6 fxe6 Ng3", ("Now the knight looks at f5 and h5, near the black king.", "حالا اسب به f5 و h5 نگاه می‌کند، نزدیک شاه سیاه."), "g3f5 g3h5"),
        ], [
        (ITALIAN, "Nbd2", ("White to move. Start the journey of the piece that does least.", "نوبت سفید است. سفر مهره‌ای را شروع کن که کمترین کار را می‌کند."), ("From d2 the way leads over f1 to g3.", "از d2 راه از f1 به g3 می‌رسد."), ""),
        ("r1bq1rk1/2pnbppp/1p2p3/p2pP3/3P4/2P2N2/PP1NBPPP/R2Q1RK1 b - - 0 12", "Ba6", ("Black to move. The bishop on c8 is shut in by its own pawns. Trade it.", "نوبت سیاه است. فیل c8 پشت پیاده‌های خودش حبس شده. معاوضه‌اش کن."), ("A bad bishop for a good one: the trade itself is the gain.", "فیل بد در برابر فیل خوب: خود معاوضه سود است."), ""),
        ], ("If you do not know what to play, ask each piece: what do you do here?", "اگر نمی‌دانی چه بازی کنی، از هر مهره بپرس: تو اینجا چه کار می‌کنی؟")),
    lesson("middle", "break", "Hard", ("Pawn breaks", "شکستن زنجیرهٔ پیاده"),
        ("When the pawns are locked, a pawn move against the chain opens lines for your pieces.", "وقتی پیاده‌ها قفل شده‌اند، حرکت یک پیاده علیه زنجیره برای مهره‌هایت خط باز می‌کند."), ["middlegame", "advancedPawn"], [
        ("e4 e6 d4 d5 e5", "", ("White's chain runs from d4 to e5. The front is strong, the base is weak.", "زنجیرهٔ سفید از d4 به e5 می‌رود. جلویش قوی است و پایه‌اش ضعیف."), "d4e5"),
        ("", "c5", ("So attack the base: c5 hits d4.", "پس به پایه حمله کن: c5 به d4 ضربه می‌زند."), "c5d4"),
        ("", "c3 Nc6 Nf3 Qb6", ("Three black pieces look at d4. White must spend his time on defending it.", "سه مهرهٔ سیاه به d4 نگاه می‌کنند. سفید باید وقتش را صرف دفاع از آن کند."), "c5d4 c6d4 b6d4"),
        (KID, "", ("Now the other way round. White's chain points to the queenside, so Black plays on the kingside.", "حالا برعکس. زنجیرهٔ سفید به جناح وزیر اشاره می‌کند، پس سیاه در جناح شاه بازی می‌کند."), "c4d5 f7f5"),
        ("", "f5", ("The knight stepped back to d7 only to free this pawn. It hits e4, the head of White's centre.", "اسب فقط برای باز کردن راه این پیاده به d7 رفت. به e4 ضربه می‌زند که سر مرکز سفید است."), "f5e4"),
        ], [
        ("e4 e6 d4 d5 e5", "c5", ("Black to move. Attack the base of the chain.", "نوبت سیاه است. به پایهٔ زنجیره حمله کن."), ("Without c5 Black would slowly be squeezed.", "بدون c5 سیاه کم‌کم خفه می‌شود."), ""),
        (KID, "f5", ("Black to move. Play the break that this position is built for.", "نوبت سیاه است. شکستنی را بازی کن که این پوزیشن برایش ساخته شده."), ("Now the rook on f8 and the bishop on c8 get to work.", "حالا رخ f8 و فیل c8 وارد کار می‌شوند."), ""),
        ], ("Play on the side where your pawn chain points.", "در جناحی بازی کن که زنجیرهٔ پیاده‌ات به آن اشاره می‌کند.")),
    lesson("middle", "weak", "Hard", ("Weak pawns", "پیاده‌های ضعیف"),
        ("A pawn that no other pawn can protect ties pieces to its defence.", "پیاده‌ای که پیادهٔ دیگری از آن دفاع نمی‌کند، مهره‌ها را گرفتار دفاع می‌کند."), ["middlegame", "quietMove"], [
        ("r2q1rk1/pp3ppp/2n1bn2/3p4/8/2N1PN2/PP2BPPP/R2Q1RK1 w - - 0 14", "", ("The pawn on d5 is isolated: Black has no pawn on the c-file or the e-file.", "پیادهٔ d5 منزوی است: سیاه در ستون c و e پیاده ندارد."), "d5d5"),
        ("", "Nd4", ("First stop it. A knight in front of the pawn stands well and cannot be chased by a pawn.", "اول متوقفش کن. اسب جلوی پیاده جای خوبی دارد و هیچ پیاده‌ای دورش نمی‌کند."), "d4d5"),
        ("", "Nxd4 Qxd4", ("Trades help you. With fewer pieces the weak pawn gets weaker, because it cannot attack any more.", "معاوضه به نفع توست. با مهرهٔ کمتر، پیادهٔ ضعیف ضعیف‌تر می‌شود، چون دیگر حمله‌ای پشتش نیست."), "d4d5"),
        ("", "Qa5 Rfd1 Rfd8", ("Then attack it with rook, queen and knight. Black's pieces can only watch over it.", "بعد با رخ، وزیر و اسب حمله کن. مهره‌های سیاه فقط می‌توانند مراقبش باشند."), "d4d5 c3d5"),
        ], [
        ("r2q1rk1/pp3ppp/2n1bn2/3p4/8/2N1PN2/PP2BPPP/R2Q1RK1 w - - 0 14", "Nd4", ("White to move. Stop the isolated pawn with a knight.", "نوبت سفید است. پیادهٔ منزوی را با اسب متوقف کن."), ("The square in front of an isolated pawn belongs to a knight.", "خانهٔ جلوی پیادهٔ منزوی جای اسب است."), ""),
        ], ("Stop the weak pawn, trade the small pieces, then attack it.", "پیادهٔ ضعیف را متوقف کن، مهره‌های سبک را معاوضه کن و بعد حمله کن.")),
    lesson("middle", "ahead", "Easy", ("Winning a won game", "بازی برده را ببر"),
        ("Ahead in material? Trade pieces, keep pawns, and take no risks.", "مهرهٔ بیشتری داری؟ مهره‌ها را معاوضه کن، پیاده‌ها را نگه دار و ریسک نکن."), ["middlegame", "defensiveMove"], [
        ("r3r1k1/pp1q1ppp/2p2n2/8/3Q4/2N1BN2/PPP2PPP/R4RK1 w - - 0 15", "", ("White has two extra pieces, but with queens on the board a slip can still cost the game.", "سفید دو مهره بیشتر دارد، ولی تا وزیرها هستند یک لغزش هنوز می‌تواند بازی را ببازد."), "d4d7"),
        ("", "Qxd7 Nxd7", ("Without queens there is no quick attack against the white king.", "بدون وزیرها دیگر حملهٔ سریعی به شاه سفید نیست."), ""),
        ("", "Rfe1 Nf6 Bd4", ("Every trade makes the extra pieces count more. Three against two is more than eight against seven.", "هر معاوضه مهره‌های اضافه را مهم‌تر می‌کند. سه در برابر دو از هشت در برابر هفت بیشتر است."), "e1e8 d4f6"),
        ], [
        ("r3r1k1/pp1q1ppp/2p2n2/8/3Q4/2N1BN2/PPP2PPP/R4RK1 w - - 0 15", "Qxd7", ("White to move. Make the win simple.", "نوبت سفید است. برد را ساده کن."), ("The most dangerous black piece is gone.", "خطرناک‌ترین مهرهٔ سیاه رفت."), "Nxd7"),
        ], ("Behind? Do the opposite: keep the pieces, trade pawns, and make it complicated.", "عقبی؟ برعکس عمل کن: مهره‌ها را نگه دار، پیاده‌ها را معاوضه کن و بازی را پیچیده کن.")),
    lesson("middle", "plan", "Hard", ("How to make a plan", "چطور نقشه بکشی"),
        ("A plan is not ten moves of calculation. It is one clear goal for the next few moves.", "نقشه یعنی یک هدف روشن برای چند حرکت بعدی، نه محاسبهٔ ده حرکت."), ["middlegame", "quietMove"], [
        ("d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6 cxd5 Nxd5 Bxe7 Qxe7 Nxd5 exd5", "", ("Question 1: is a king in danger, or something hanging? No. So there is time for a plan.", "سؤال ۱: شاهی در خطر است یا چیزی بی‌دفاع مانده؟ نه. پس وقت نقشه کشیدن هست."), ""),
        ("", "", ("Question 2: what is weak? The pawn on c7 stands on a half-open file. It can become a target.", "سؤال ۲: چه چیزی ضعیف است؟ پیادهٔ c7 روی ستون نیمه‌باز است و می‌تواند هدف شود."), "c1c7"),
        ("", "Rc1", ("Question 3: which piece can work on that? The rook. So the goal is: pressure on the c-file.", "سؤال ۳: کدام مهره می‌تواند روی آن کار کند؟ رخ. پس هدف این است: فشار در ستون c."), "c1c7"),
        ("", "Be6 Qa4 c5", ("Question 4: what does the other side want? Black answers with c5. Every plan needs a look at his plan.", "سؤال ۴: حریف چه می‌خواهد؟ سیاه با c5 جواب می‌دهد. هر نقشه‌ای باید نقشهٔ حریف را هم ببیند."), "c5d4"),
        ("", "Qa3", ("The queen pins the pawn on c5 against the black queen. The goal stayed the same, only the target moved.", "وزیر پیادهٔ c5 را به وزیر سیاه آچمز می‌کند. هدف همان ماند، فقط نشانه جابه‌جا شد."), "a3c5 a3e7 c1c5"),
        ], [
        ("d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6 cxd5 Nxd5 Bxe7 Qxe7 Nxd5 exd5", "Rc1 Qc2 Qa4 Qb3", ("White to move. Put pressure on the c-file or the pawns there.", "نوبت سفید است. روی ستون c یا پیاده‌های آنجا فشار بگذار."), ("A move with a goal. Now you know what the next ones are for.", "حرکتی با هدف. حالا می‌دانی حرکت‌های بعدی برای چه هستند."), ""),
        ], ("Danger, weakness, my piece, his plan. Four questions, then the move.", "خطر، ضعف، مهرهٔ من، نقشهٔ حریف. چهار سؤال و بعد حرکت.")),

    # ---------- endgame ----------
    lesson("ending", "opposition", "Easy", ("The opposition", "اپوزیسیون"),
        ("The kings stand opposite each other. Whoever has to move must give way.", "شاه‌ها روبه‌روی هم‌اند. هر که نوبتش باشد باید راه بدهد."), ["pawnEndgame"], [
        ("8/8/4k3/8/4K3/8/4P3/8 w - - 0 1", "", ("One square lies between the kings, and it is White's move. If only the kings could move, White would have to give way.", "بین شاه‌ها یک خانه فاصله است و نوبت سفید است. اگر فقط شاه‌ها حرکت داشتند، سفید باید راه می‌داد."), "e4e6"),
        ("", "e3", ("But he has a spare pawn move. Now Black has to move and his king must step aside.", "ولی یک حرکت ذخیره با پیاده دارد. حالا نوبت سیاه است و شاهش باید کنار برود."), "e2e3"),
        ("", "Kd6 Kf5", ("White goes round on the other side. The king leads, the pawn follows.", "سفید از طرف دیگر دور می‌زند. شاه جلو می‌رود و پیاده پشتش."), "f5f6"),
        ("", "Ke7 Ke5", ("Opposition again, and Black must move once more. The king reaches the sixth row and the pawn queens.", "باز هم اپوزیسیون و باز نوبت سیاه است. شاه به ردیف ششم می‌رسد و پیاده وزیر می‌شود."), "e5e7"),
        ], [
        ("8/8/4k3/8/4K3/8/4P3/8 w - - 0 1", "e3", ("White to move. Keep your king where he is and hand the turn to Black.", "نوبت سفید است. شاه را سر جایش نگه دار و نوبت را به سیاه بده."), ("The spare move hands the turn to Black.", "حرکت ذخیره نوبت را به سیاه می‌دهد."), ""),
        ("8/4k3/4P3/4K3/8/8/8/8 b - - 0 1", "Ke8", ("Black to move and draw. Where does the king go?", "نوبت سیاه است و مساوی می‌کند. شاه کجا برود؟"), ("Straight back. When the white king steps forward, you step opposite him.", "مستقیم عقب. وقتی شاه سفید جلو بیاید، روبه‌رویش می‌ایستی."), "Kd6 Kd8"),
        ("8/4k3/4P3/8/4K3/8/8/8 b - - 0 1", "Kxe6", ("Black to move. Sometimes it is simpler.", "نوبت سیاه است. گاهی کار ساده‌تر است."), ("The pawn was not protected. Look at captures even in a quiet endgame.", "پیاده بی‌دفاع بود. حتی در آخر بازی آرام هم به زدن‌ها نگاه کن."), ""),
        ], ("Keep a spare pawn move. It decides who has to give way.", "یک حرکت ذخیره با پیاده نگه دار. همان تعیین می‌کند چه کسی راه بدهد.")),
    lesson("ending", "square", "Easy", ("The square of the pawn", "مربع پیاده"),
        ("No counting needed: if the king can step into the square, he catches the pawn.", "شمردن لازم نیست: اگر شاه بتواند وارد مربع شود، پیاده را می‌گیرد."), ["pawnEndgame", "advancedPawn"], [
        ("8/8/8/P7/4k3/8/8/K7 b - - 0 1", "", ("Draw a line from the pawn to its queening square, a8. Then make a square of the same size: a5, a8, d8, d5.", "از پیاده تا خانهٔ وزیر شدنش، a8، خط بکش. بعد مربعی به همان اندازه بساز: a5، a8، d8، d5."), "a5a8 a8d8 d8d5 d5a5"),
        ("", "Kd5", ("Black moves into the square. That is enough.", "سیاه وارد مربع می‌شود. همین کافی است."), "e4d5"),
        ("", "a6 Kc6 a7 Kb7", ("With every step the square gets smaller, and the king stays inside.", "با هر قدم مربع کوچک‌تر می‌شود و شاه داخلش می‌ماند."), "b7a7"),
        ], [
        ("8/8/8/P7/4k3/8/8/K7 b - - 0 1", "Kd5", ("Black to move. Catch the pawn.", "نوبت سیاه است. پیاده را بگیر."), ("Only d5 is inside the square.", "فقط d5 داخل مربع است."), ""),
        ("8/8/8/5k2/P7/8/8/K7 w - - 0 1", "a5", ("White to move. Can the pawn run alone?", "نوبت سفید است. پیاده می‌تواند تنها بدود؟"), ("Yes. After a5 the black king stands outside the square.", "بله. بعد از a5 شاه سیاه بیرون مربع است."), ""),
        ], ("A pawn on its first square may jump two steps. Then draw the square from the third row.", "پیاده در خانهٔ اولش دو خانه می‌پرد. پس مربع را از ردیف سوم بکش.")),
    lesson("ending", "lucena", "Hard", ("Build a bridge (Lucena)", "پل بساز (لوسنا)"),
        ("The most important win with rook and pawn. Your king stands in front of the pawn and needs a way out.", "مهم‌ترین برد رخ و پیاده. شاهت جلوی پیاده است و راه خروج می‌خواهد."), ["rookEndgame"], [
        ("1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1", "Rd1+", ("Step one: drive the black king one file away.", "قدم اول: شاه سیاه را یک ستون دور کن."), "d1d8"),
        ("", "Ke7 Rd4", ("Step two: the rook goes to the fourth row. This is the pillar of the bridge.", "قدم دوم: رخ به ردیف چهارم می‌رود. این پایهٔ پل است."), "d4b4"),
        ("", "Ra1 Kc7 Rc1+ Kb6 Rb1+", ("Step three: the king walks out. Black can only give checks from behind.", "قدم سوم: شاه بیرون می‌آید. سیاه فقط می‌تواند از پشت کیش بدهد."), "b1b6"),
        ("", "Kc6 Rc1+ Kb5 Rb1+", ("The king comes towards his rook, step by step.", "شاه قدم‌به‌قدم به طرف رخ خودش می‌آید."), "b5d4"),
        ("", "Rb4", ("Step four: the rook blocks the check. The bridge is built and the pawn queens.", "قدم چهارم: رخ جلوی کیش را می‌گیرد. پل ساخته شد و پیاده وزیر می‌شود."), "b1b4 b7b8"),
        ], [
        ("1K6/1P2k3/8/8/8/8/r7/3R4 w - - 0 1", "Rd4 Rd5", ("White to move. Prepare the bridge.", "نوبت سفید است. پل را آماده کن."), ("From the fourth row the rook can later block the checks. The fifth row works here too.", "رخ از ردیف چهارم بعداً می‌تواند جلوی کیش‌ها را بگیرد. اینجا ردیف پنجم هم جواب می‌دهد."), ""),
        ("8/1P2k3/8/1K6/3R4/8/8/1r6 w - - 0 1", "Rb4", ("White to move. Close the bridge.", "نوبت سفید است. پل را ببند."), ("No more checks. The pawn cannot be stopped.", "دیگر کیشی نیست. پیاده را نمی‌شود متوقف کرد."), ""),
        ], ("King out, rook on the fourth row, block the check.", "شاه بیرون، رخ در ردیف چهارم، جلوی کیش را بگیر.")),
    lesson("ending", "philidor", "Hard", ("The third-row defence (Philidor)", "دفاع ردیف سوم (فیلیدور)"),
        ("A pawn down with rooks on the board is often a draw, if the rook stands on the right row.", "با یک پیادهٔ کمتر و رخ روی صفحه، بازی خیلی وقت‌ها مساوی است؛ به شرطی که رخ در ردیف درست باشد."), ["rookEndgame", "defensiveMove"], [
        ("4k3/R7/8/3KP3/8/7r/8/8 b - - 0 1", "", ("The black king stands in front of the pawn. Good. Now the white king must not come forward.", "شاه سیاه جلوی پیاده است. خوب است. حالا شاه سفید نباید جلو بیاید."), "d5d6 d5e6"),
        ("", "Rh6", ("The rook takes the row in front of the pawn. The white king cannot cross it.", "رخ ردیف جلوی پیاده را می‌گیرد. شاه سفید نمی‌تواند از آن رد شود."), "h6d6 h6e6"),
        ("", "e6 Rh1", ("The pawn steps up, so the king has lost his shelter. Now the rook goes far away.", "پیاده جلو رفت و پناه شاه از بین رفت. حالا رخ خیلی دور می‌رود."), "h6h1"),
        ("", "Kd6 Rd1+", ("Checks from behind, again and again. The king has nowhere to hide.", "کیش از پشت، بارها و بارها. شاه جایی برای پنهان شدن ندارد."), "d1d6"),
        ], [
        ("4k3/R7/8/3KP3/8/7r/8/8 b - - 0 1", "Rh6", ("Black to move. Put the rook on the row the white king wants to cross.", "نوبت سیاه است. رخ را در ردیفی بگذار که شاه سفید می‌خواهد از آن رد شود."), ("That is the Philidor position.", "این پوزیشن فیلیدور است."), ""),
        ("4k3/R7/4P2r/3K4/8/8/8/8 b - - 0 1", "Rh1 Rh2 Rh3 Rh4", ("Black to move. The pawn has stepped up and the king threatens to come to d6. What now?", "نوبت سیاه است. پیاده جلو آمده و شاه می‌خواهد به d6 بیاید. حالا چه؟"), ("Back, so that the checks come from a distance. The further the better.", "به عقب، تا کیش‌ها از دور بیایند. هر چه دورتر، بهتر."), ""),
        ], ("Wait on the row until the pawn moves. Then go behind and give checks.", "در آن ردیف صبر کن تا پیاده حرکت کند. بعد برو پشت و کیش بده.")),
    lesson("ending", "active", "Easy", ("The king becomes a fighter", "شاه جنگجو می‌شود"),
        ("Once the queens are gone, the king is a strong piece. Bring him to the centre.", "وقتی وزیرها رفتند، شاه مهرهٔ قوی‌ای است. او را به مرکز بیاور."), ["pawnEndgame", "endgame"], [
        ("6k1/pp3ppp/8/3p4/3P4/8/PP3PPP/6K1 w - - 0 1", "Kf1 Kf8 Ke2 Ke7", ("Both kings hurry to the middle. Nobody can give mate here, so there is nothing to fear.", "هر دو شاه به وسط می‌دوند. اینجا کسی نمی‌تواند مات کند، پس ترسی نیست."), "e2d3 e7d6"),
        ("", "Kd3 Kd6", ("From here each king guards his own pawns and looks at the other side's.", "از اینجا هر شاه مراقب پیاده‌های خودش است و به پیاده‌های حریف نگاه می‌کند."), "d3c3 d6c6"),
        ("8/5pk1/6p1/1P5p/7P/5KP1/5P2/8 w - - 0 1", "", ("An outside passed pawn is a decoy. The black king must run to it.", "پیادهٔ آزاد دور یک طعمه است. شاه سیاه مجبور است دنبالش بدود."), "b5b8 g7b7"),
        ("", "Ke4 Kf6 Kd5 Ke7 Kc6", ("Here the white king simply escorts the pawn. The black king comes too late.", "اینجا شاه سفید خودش پیاده را همراهی می‌کند. شاه سیاه دیر می‌رسد."), "c6b7 b5b8"),
        ], [
        ("6k1/pp3ppp/8/3p4/3P4/8/PP3PPP/6K1 w - - 0 1", "Kf1", ("White to move. Bring the king towards the centre.", "نوبت سفید است. شاه را به طرف مرکز بیاور."), ("In an endgame a king in the corner is a piece you do not use.", "در آخر بازی شاه گوشه‌نشین مهره‌ای است که استفاده نمی‌کنی."), ""),
        ("8/5pk1/6p1/1P5p/7P/5KP1/5P2/8 w - - 0 1", "Ke4 b6 Kf4", ("White to move. Win with the outside pawn.", "نوبت سفید است. با پیادهٔ دور ببر."), ("The pawn and the king go together.", "پیاده و شاه با هم می‌روند."), ""),
        ], ("Ask after every queen trade: where should my king go now?", "بعد از هر معاوضهٔ وزیر بپرس: حالا شاهم کجا برود؟")),
    lesson("ending", "passed", "Medium", ("Rooks belong behind passed pawns", "رخ باید پشت پیادهٔ آزاد باشد"),
        ("Behind the pawn, the rook gets stronger with every step. In front of it, weaker.", "رخ پشت پیاده با هر قدم قوی‌تر می‌شود و جلوی آن ضعیف‌تر."), ["rookEndgame", "advancedPawn"], [
        ("3r2k1/5ppp/8/8/P7/8/5PPP/1R4K1 w - - 0 1", "Ra1", ("The rook goes behind the pawn. Now the way to a8 has a motor.", "رخ پشت پیاده می‌رود. حالا راه a8 موتور دارد."), "a1a4 a4a8"),
        ("", "Ra8 a5 Kf8 a6", ("Black must stand in front. With every step his rook has less room.", "سیاه باید جلویش بایستد. با هر قدم رخش جای کمتری دارد."), "a1a6 a8a7"),
        ("", "Ke7 Kf1 Kd6 Ke2", ("The black rook cannot move without losing the pawn's square. So the white king is free to help.", "رخ سیاه نمی‌تواند تکان بخورد، چون راه پیاده باز می‌شود. پس شاه سفید آزاد است کمک کند."), "e2d3"),
        ], [
        ("3r2k1/5ppp/8/8/P7/8/5PPP/1R4K1 w - - 0 1", "Ra1 a5", ("White to move. Help the pawn.", "نوبت سفید است. به پیاده کمک کن."), ("Best is the rook behind the pawn, but a quick pawn is good too.", "بهترین کار رخ پشت پیاده است، ولی پیادهٔ سریع هم خوب است."), ""),
        ], ("The same rule helps the defender: put your rook behind his pawn too.", "همین قاعده به مدافع هم کمک می‌کند: رخت را پشت پیادهٔ او بگذار.")),
    lesson("ending", "wrong", "Medium", ("The wrong bishop", "فیل اشتباه"),
        ("Bishop and rook pawn are only a draw if the bishop cannot guard the corner where the pawn queens.", "اگر فیل نتواند گوشه‌ای را که پیاده آنجا وزیر می‌شود بگیرد، فیل و پیادهٔ کناری فقط مساوی می‌کنند."), ["bishopEndgame", "endgame"], [
        ("8/2k5/8/P1K5/8/4B3/8/8 b - - 0 1", "", ("The pawn queens on a8, a light square. The bishop runs on dark squares.", "پیاده در a8 وزیر می‌شود که خانهٔ روشن است. فیل روی خانه‌های تیره حرکت می‌کند."), "a5a8 e3a7"),
        ("", "Kb7", ("The black king goes to the corner. Nothing in the world can chase him out.", "شاه سیاه به گوشه می‌رود. هیچ چیز نمی‌تواند بیرونش کند."), "b7a8"),
        ("", "Kb5 Ka8 Kb6 Kb8 a6 Ka8", ("White has an extra bishop and pawn, and it is still a draw. If he pushes on, it is stalemate.", "سفید یک فیل و یک پیاده بیشتر دارد و باز هم مساوی است. اگر جلو برود، پات می‌شود."), "a6a7"),
        ], [
        ("8/2k5/8/P1K5/8/4B3/8/8 b - - 0 1", "Kb7 Kb8 Kc8", ("Black to move. Save the draw.", "نوبت سیاه است. مساوی را نجات بده."), ("The corner is the goal. Any other move lets White shut the king out.", "هدف گوشه است. هر حرکت دیگری به سفید اجازه می‌دهد راه شاه را ببندد."), ""),
        ], ("Before you trade into bishop and pawn, check the colour of the queening square.", "قبل از رسیدن به فیل و پیاده، رنگ خانهٔ وزیر شدن را نگاه کن.")),
]

# After the opening: (your goal, where the pieces go, what to look out for)
PLANS = {
    "italian": [("Goal: prepare d4 with c3 and Re1, and open the centre when your pieces are ready.", "هدف: d4 را با c3 و Re1 آماده کن و وقتی مهره‌هایت آماده‌اند مرکز را باز کن."),
                ("Pieces: the knight from b1 goes to d2, f1 and g3. The bishop often steps back to b3.", "مهره‌ها: اسب b1 به d2، f1 و g3 می‌رود. فیل معمولاً به b3 برمی‌گردد."),
                ("Look out: Black wants d5. If he gets it for free, he stands well.", "مراقب باش: سیاه d5 را می‌خواهد. اگر مجانی به آن برسد، خوب ایستاده.")],
    "scotch": [("Goal: use the open centre. Get your pieces out faster than Black.", "هدف: از مرکز باز استفاده کن. مهره‌هایت را زودتر از سیاه بیرون بیاور."),
               ("Pieces: bishop to c4 or e3, castle, rook to e1.", "مهره‌ها: فیل به c4 یا e3، قلعه، رخ به e1."),
               ("Look out: the knight on d4 needs protection. Count its defenders after every move.", "مراقب باش: اسب d4 دفاع می‌خواهد. بعد از هر حرکت مدافع‌هایش را بشمار.")],
    "vienna": [("Goal: play f4 and open the f-file for the rook.", "هدف: f4 را بازی کن و ستون f را برای رخ باز کن."),
               ("Pieces: knight to f3, bishop to c4 or d3, castle short.", "مهره‌ها: اسب به f3، فیل به c4 یا d3، قلعهٔ کوچک."),
               ("Look out: after f4 your king is a little open. Watch the check on h4.", "مراقب باش: بعد از f4 شاهت کمی باز است. حواست به کیش در h4 باشد.")],
    "london": [("Goal: put a knight on e5 and attack on the kingside, or play e4 when it is ready.", "هدف: اسبی در e5 بگذار و در جناح شاه حمله کن، یا وقتی آماده شد e4 را بازی کن."),
               ("Pieces: bishop to d3, knights to d2 and f3, castle short.", "مهره‌ها: فیل به d3، اسب‌ها به d2 و f3، قلعهٔ کوچک."),
               ("Look out: the pawn on b2 has no protector when Black plays Qb6.", "مراقب باش: وقتی سیاه Qb6 بازی کند، پیادهٔ b2 مدافعی ندارد.")],
    "queens-gambit": [("Goal: pressure on the c-file, or the centre push e4.", "هدف: فشار در ستون c یا پیشروی e4 در مرکز."),
                      ("Pieces: rook to c1, bishop to d3, queen to c2.", "مهره‌ها: رخ به c1، فیل به d3، وزیر به c2."),
                      ("Look out: after dxc4 do not hurry to win the pawn back. Develop, and it usually comes back.", "مراقب باش: بعد از dxc4 برای پس گرفتن پیاده عجله نکن. گسترش بده؛ معمولاً خودش برمی‌گردد.")],
    "vs-scandinavian": [("Goal: use your lead in development. Keep the centre pawn on d4.", "هدف: از جلو بودن در گسترش استفاده کن. پیادهٔ مرکز را در d4 نگه دار."),
                        ("Pieces: bishop to c4, knight to f3, then castle. Bd2 threatens to move the knight and hit the queen on a5.", "مهره‌ها: فیل به c4، اسب به f3 و بعد قلعه. Bd2 تهدید می‌کند اسب کنار برود و به وزیر a5 حمله شود."),
                        ("Look out: Black is solid after c6 and e6. Do not attack too early.", "مراقب باش: سیاه بعد از c6 و e6 محکم است. زود حمله نکن.")],
    "vs-sicilian": [("Goal: attack on the kingside before Black gets going on the c-file.", "هدف: قبل از اینکه سیاه در ستون c راه بیفتد، در جناح شاه حمله کن."),
                    ("Pieces: bishop to e3, queen to d2, or a quiet Be2 and castling short.", "مهره‌ها: فیل به e3، وزیر به d2، یا Be2 آرام و قلعهٔ کوچک."),
                    ("Look out: do not trade on c6 without a reason. It gives Black a pawn for the centre.", "مراقب باش: بی‌دلیل در c6 معاوضه نکن. به سیاه یک پیاده برای مرکز می‌دهد.")],
    "vs-french": [("Goal: hold d4 and e5, then play on the kingside, where you have space.", "هدف: d4 و e5 را نگه دار و بعد در جناح شاه بازی کن که جای بیشتری داری."),
                  ("Pieces: knight to f3, bishop to e2 or d3, castle short.", "مهره‌ها: اسب به f3، فیل به e2 یا d3، قلعهٔ کوچک."),
                  ("Look out: with the bishop on d3 the pawn on d4 can hang, because the queen no longer protects it.", "مراقب باش: وقتی فیل در d3 است پیادهٔ d4 ممکن است بیفتد، چون وزیر دیگر از آن دفاع نمی‌کند.")],
    "vs-caro": [("Goal: keep the space from e5, and play c4 when you are ready.", "هدف: فضایی را که e5 می‌دهد نگه دار و وقتی آماده بودی c4 را بازی کن."),
                ("Pieces: knight to f3, bishop to e2, castle. The other knight goes to d2 and b3.", "مهره‌ها: اسب به f3، فیل به e2، قلعه. اسب دیگر به d2 و b3 می‌رود."),
                ("Look out: Black's break is c5. Be ready to answer it with dxc5 or c3.", "مراقب باش: شکستن سیاه c5 است. آماده باش با dxc5 یا c3 جواب بدهی.")],
    "e5": [("Goal: equal share of the centre, and later the push d5.", "هدف: سهم برابر از مرکز و بعد پیشروی d5."),
           ("Pieces: knights to c6 and f6, bishop to c5 or e7, castle early.", "مهره‌ها: اسب‌ها به c6 و f6، فیل به c5 یا e7، قلعهٔ زود."),
           ("Look out: f7 is weak until you castle. Watch Ng5 and queen moves to h5 or b3.", "مراقب باش: f7 تا قبل از قلعه ضعیف است. حواست به Ng5 و رفتن وزیر به h5 یا b3 باشد.")],
    "caro-kann": [("Goal: play c5 at the right moment to attack White's centre.", "هدف: c5 را در وقت مناسب بازی کن و به مرکز سفید حمله کن."),
                  ("Pieces: bishop to f5 before e6, knight to d7, the other knight to e7 or f6.", "مهره‌ها: فیل به f5 قبل از e6، اسب به d7، اسب دیگر به e7 یا f6."),
                  ("Look out: White may chase your bishop with h4 and g4. Keep h6 or h5 ready.", "مراقب باش: سفید ممکن است با h4 و g4 دنبال فیلت بیاید. h6 یا h5 را آماده داشته باش.")],
    "french": [("Goal: break up White's centre with c5, and later f6.", "هدف: مرکز سفید را با c5 و بعد f6 بشکن."),
               ("Pieces: knight to c6, queen to b6, the other knight over e7 or h6 to f5.", "مهره‌ها: اسب به c6، وزیر به b6، اسب دیگر از e7 یا h6 به f5."),
               ("Look out: the bishop on c8 is your problem piece. Try to trade it with b6 and Ba6.", "مراقب باش: فیل c8 مهرهٔ مشکل‌دارت است. سعی کن با b6 و Ba6 معاوضه‌اش کنی.")],
    "sicilian": [("Goal: play on the half-open c-file and the queenside with b5.", "هدف: در ستون نیمه‌باز c و با b5 در جناح وزیر بازی کن."),
                 ("Pieces: rook to c8, queen to c7, bishop to e7 or g7.", "مهره‌ها: رخ به c8، وزیر به c7، فیل به e7 یا g7."),
                 ("Look out: you are a little behind in development. Castle before you attack.", "مراقب باش: در گسترش کمی عقبی. قبل از حمله قلعه برو.")],
    "qgd": [("Goal: free your game with c5, or with dxc4 followed by e5.", "هدف: بازی‌ات را با c5 آزاد کن، یا با dxc4 و بعد e5."),
            ("Pieces: bishop to b7 after b6, knight to d7, rook to c8.", "مهره‌ها: فیل بعد از b6 به b7، اسب به d7، رخ به c8."),
            ("Look out: in the Exchange, White attacks with b4 and b5. Then look for play on the e-file.", "مراقب باش: در شاخهٔ تعویضی سفید با b4 و b5 حمله می‌کند. آن وقت در ستون e دنبال بازی باش.")],
    "kings-indian": [("Goal: after White closes the centre with d5, attack his king with f5 and g5.", "هدف: وقتی سفید مرکز را با d5 بست، با f5 و g5 به شاهش حمله کن."),
                     ("Pieces: knight from c6 to e7 and g6, the other knight steps back to free the f-pawn.", "مهره‌ها: اسب c6 به e7 و g6، اسب دیگر عقب می‌رود تا راه پیادهٔ f باز شود."),
                     ("Look out: White is faster on the queenside with c5. Do not wait too long.", "مراقب باش: سفید در جناح وزیر با c5 سریع‌تر است. زیاد صبر نکن.")],
}
