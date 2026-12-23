"use strict";
// Persian texts. The app is written in English; tr() turns each text into Persian when that language is chosen.
// Fixed texts are looked up in FA. Sentences with moves, pieces or numbers in them match a line of FA_SENTENCES:
// {s} move, {c} side, {k} piece, {p} "the knight on f3", {q} square, {f} file, {n} number, {m} how often,
// {a} amount of material, {t} who is better, {e} evaluation, {x} a name, {*} more text to translate. [s] is optional.
// $1 is the first of these in Persian, $1~ the same before a following word.
const RTL = document.documentElement.dir === "rtl";
const FA = {
  // lessons
  "Remember:": "یادت بماند:",
  "Learn the ideas": "یاد گرفتن ایده‌ها",
  "Lessons": "درس‌ها",
  "Back to the middlegame": "برگشت به وسط بازی",
  "First tactics, then plans. Each lesson shows an idea on the board, asks you about it, and comes back after a few days.": "اول تاکتیک، بعد نقشه. هر درس یک ایده را روی تخته نشان می‌دهد، درباره‌اش می‌پرسد و چند روز بعد دوباره می‌آید.",
  "Open {*}": "باز کردن {*}",
  "To the questions": "برو به سؤال‌ها",
  "Next question": "سؤال بعدی",
  "Previous step": "قدم قبلی",
  "Skip to the questions": "مستقیم به سؤال‌ها",
  "Ask me again": "دوباره بپرس",
  "See the lesson again": "دوباره دیدن درس",
  "Finished": "تمام شد",
  "Step {*}": "قدم {*}",
  "Question {*}": "سؤال {*}",
  "This lesson comes back tomorrow": "این درس فردا دوباره می‌آید",
  "Lesson learned": "درس را یاد گرفتی",
  "What this is about": "این درس دربارهٔ چیست",
  "Puzzles on this idea": "پازل‌های این ایده",
  "Lichess puzzles at your level.": "پازل‌های Lichess در سطح خودت.",
  "Not this one either. The marked piece has the answer.": "این هم نه. جواب با مهره‌ای است که مشخص شده.",
  "Perhaps playable, but the lesson is after something else. Look again.": "شاید بد نباشد، ولی درس دنبال چیز دیگری است. دوباره نگاه کن.",
  "After the opening": "بعد از شروع بازی",
  "Drills": "تمرین‌ها",
  "That lesson is not in the list.": "این درس در فهرست نیست.",
  "Pawn against the queen: hold the draw": "پیاده در برابر وزیر: نگه داشتن مساوی",
  "With a rook or bishop pawn one step from queening, stalemate can save you.": "با پیادهٔ ستون رخ یا فیل که یک قدم تا وزیر شدن دارد، پات می‌تواند نجاتت بدهد.",
  "Stay next to your pawn, so that it threatens to queen on every move.": "کنار پیاده‌ات بمان تا در هر حرکت تهدید وزیر شدن داشته باشد.",
  "Bishop pawn: when the queen checks, go to the corner. If she takes the pawn, it is stalemate.": "پیادهٔ ستون فیل: وقتی وزیر کیش داد، به گوشه برو. اگر پیاده را بزند، پات می‌شود.",
  "Rook pawn: in the corner in front of your pawn you have no moves left, so the white king gets no time to come.": "پیادهٔ ستون رخ: در گوشهٔ جلوی پیاده حرکتی برایت نمی‌ماند، پس شاه سفید وقت نمی‌کند نزدیک شود.",
  "The wrong bishop: hold the draw": "فیل اشتباه: نگه داشتن مساوی",
  "A rook pawn and a bishop that cannot reach the queening square: run to the corner.": "پیادهٔ کناری و فیلی که به خانهٔ وزیر شدن نمی‌رسد: به گوشه بدو.",
  "Check the colour: the bishop must not control the corner where the pawn queens.": "رنگ را نگاه کن: فیل نباید گوشه‌ای را که پیاده آنجا وزیر می‌شود زیر نظر داشته باشد.",
  "Go to that corner by the shortest way.": "از کوتاه‌ترین راه به آن گوشه برو.",
  "Once you are there, step back and forth next to it. Nobody can drive you out.": "وقتی رسیدی، همان‌جا رفت و برگشت کن. کسی نمی‌تواند بیرونت کند.",
  "Knight against a pawn: hold the draw": "اسب در برابر پیاده: نگه داشتن مساوی",
  "The knight can stop a pawn alone, but it must find the right squares.": "اسب به‌تنهایی می‌تواند پیاده را متوقف کند، ولی باید خانهٔ درست را پیدا کند.",
  "Look for a square from which the knight controls the next step of the pawn.": "خانه‌ای پیدا کن که اسب از آنجا قدم بعدی پیاده را زیر نظر بگیرد.",
  "If you cannot reach the pawn directly, look for a check that brings the knight closer.": "اگر مستقیم به پیاده نمی‌رسی، دنبال کیشی بگرد که اسب را نزدیک‌تر کند.",
  "Giving the knight for the pawn is a draw. Do it when you can.": "دادن اسب در برابر پیاده یعنی مساوی. هر وقت شد همین کار را بکن.",
  "Bishop against rook: hold the draw": "فیل در برابر رخ: نگه داشتن مساوی",
  "Without pawns the rook usually cannot win. The king needs the right corner.": "بدون پیاده، رخ معمولاً نمی‌تواند ببرد. شاه باید گوشهٔ درست را انتخاب کند.",
  "If you are pushed to the edge, go to a corner of the colour your bishop cannot reach.": "اگر به لبه رانده شدی، به گوشه‌ای برو که رنگش را فیلت نمی‌تواند بگیرد.",
  "Answer a check on the last row with the bishop. In the right corner, if the rook just waits, it is stalemate.": "جواب کیش در ردیف آخر را با فیل بده. در گوشهٔ درست، اگر رخ فقط صبر کند، پات می‌شود.",
  "Keep the bishop where no check can attack it and the king together.": "فیل را جایی بگذار که یک کیش نتواند هم‌زمان به شاه و فیل حمله کند.",
  "Knight against rook: hold the draw": "اسب در برابر رخ: نگه داشتن مساوی",
  "King and knight must stay together. Alone, the knight gets caught.": "شاه و اسب باید کنار هم بمانند. اسب تنها گیر می‌افتد.",
  "Keep the knight next to your king.": "اسب را کنار شاهت نگه دار.",
  "Stay away from the corner: there the knight has too few squares.": "از گوشه دور بمان: آنجا اسب خانهٔ کافی ندارد.",
  "A knight's check often wins the time you need.": "کیش اسب خیلی وقت‌ها همان وقتی را که لازم داری می‌خرد.",
  "attacking f2 f7": "حمله به f2 و f7",
  "Attacking f2 f7": "حمله به f2 و f7",
  // the way back, report card
  "Back": "برگشت", "Back to the games": "برگشت به بازی‌ها", "Back to the board": "برگشت به تخته", "Back to the mistakes": "برگشت به اشتباهات", "Back to Practice": "برگشت به تمرین", "Back to Play": "برگشت به بازی با Stockfish", "Back to the report card": "برگشت به کارنامه", "Back to Settings": "برگشت به تنظیمات", "Back to where you were": "برگشت به جای قبلی", "Clear filters": "پاک کردن فیلترها",
  // finer grades, analysis after a game
  "Brilliant": "درخشان", "Great": "عالی", "Best": "بهترین", "Excellent": "خیلی خوب", "Good": "خوب", "Book": "کتابی", "Brilliant move": "حرکت درخشان", "Great move": "حرکت عالی", "Excellent move": "حرکت خیلی خوب", "Book move": "حرکت کتابی", "Missed chances": "فرصت‌سوزی", "✕ Miss": "✕ فرصت ازدست‌رفته",
  "A sound sacrifice, and clearly better than any other move.": "یک قربانی درست که از هر حرکت دیگری به‌وضوح بهتر است.", "The one good move: everything else was much worse.": "تنها حرکت خوب: بقیهٔ حرکت‌ها خیلی بدتر بودند.", "The move Stockfish would play.": "همان حرکتی که Stockfish بازی می‌کند.",
  "Almost as good as the best move.": "تقریباً به خوبی بهترین حرکت.", "A fine move, though there was a slightly better one.": "حرکت خوبی است، ولی کمی بهترش هم بود.", "A known opening move.": "حرکت شناخته‌شدهٔ گشایش.",
  "Gave away 5 to 10 points of winning chance.": "۵ تا ۱۰ درصد از شانس برد را از دست داد.", "Gave away 10 to 15 points of winning chance.": "۱۰ تا ۱۵ درصد از شانس برد را از دست داد.", "Gave away more than 15 points of winning chance.": "بیشتر از ۱۵ درصد از شانس برد را از دست داد.",
  "The opponent slipped, and the answer did not use it. These are also counted as mistakes or blunders.": "حریف اشتباه کرد و از آن استفاده نشد. این‌ها جزو اشتباه‌ها یا بلاندرها هم شمرده شده‌اند.", "Your opponent slipped, and this move did not use it.": "حریف اشتباه کرد و این حرکت از آن استفاده نکرد.",
  "Analyse this game": "تحلیل این بازی", "Analysing your game…": "در حال تحلیل بازی‌ات…", "The analysis was stopped.": "تحلیل متوقف شد.", "Analysis": "تحلیل", "Your accuracy": "دقت تو", "Go through the game": "مرور بازی", "Show my biggest mistake": "بزرگ‌ترین اشتباهم",
  "W": "ب", "L": "خ",
  // report card, all openings, endgames, sync
  "Report card": "کارنامه", "Game length": "نوع زمان", "Both": "هر دو", "Computer": "کامپیوتر", "Period": "بازهٔ زمانی", "30 days": "۳۰ روز", "3 months": "۳ ماه", "12 months": "۱۲ ماه", "Bullet": "بولت", "Blitz": "بلیتس", "Rapid": "رپید",
  "Correspondence": "مکاتبه‌ای", "Overview": "خلاصه", "Results": "نتیجه‌ها", "Thinking time": "زمان فکر", "Causes": "علت اشتباه‌ها",
  "None of your games says which side you played. Choose it in Review.": "در هیچ بازی معلوم نیست کدام طرف بودی. در صفحهٔ مرور انتخابش کن.",
  "No games match this choice. Get your games on the Games page.": "هیچ بازی‌ای با این انتخاب جور نیست. از صفحهٔ بازی‌ها، بازی‌هایت را بگیر.", "None of these games is analysed yet.": "هیچ‌کدام از این بازی‌ها هنوز تحلیل نشده.",
  "Points": "امتیاز", "Last game": "آخرین بازی", "The newest is last.": "تازه‌ترین بازی آخر است.", "Latest mistakes": "آخرین اشتباه‌ها", "By game length": "بر اساس نوع زمان", "By opponent": "بر اساس حریف",
  "How your games end": "بازی‌هایت چطور تمام می‌شوند", "Games you won": "بازی‌هایی که بردی", "Games you lost": "بازی‌هایی که باختی", "Resignation": "تسلیم", "Out of time": "تمام شدن وقت", "Left the game": "ترک بازی",
  "These games do not name their opening.": "نام گشایش در این بازی‌ها ثبت نشده.", "These games have no clock times.": "زمان حرکت‌ها در این بازی‌ها ثبت نشده.", "Short courses": "دوره‌های کوتاه", "All openings": "همهٔ گشایش‌ها",
  "Not downloaded yet": "هنوز دانلود نشده", "Every named opening, about 3,800 lines, and how often people of each rating play each move.": "همهٔ گشایش‌های نام‌دار، حدود ۳۸۰۰ ادامه، و اینکه بازیکنان هر ریتینگ هر حرکت را چقدر بازی می‌کنند.",
  "Show all": "نمایش همه", "Find an opening": "پیدا کردن گشایش",
  "The most played ones come first. You can learn and play each of them as White or as Black.": "پربازی‌ترین‌ها اول می‌آیند. هر کدام را می‌توانی با سفید یا سیاه یاد بگیری و بازی کنی.", "Learn as White": "با سفید",
  "Learn as Black": "با سیاه", "Learn the next line": "یاد گرفتن ادامهٔ بعدی", "Play it against Stockfish": "بازی با Stockfish", "Play it": "بازی کن",
  "Reading the games. This takes a moment.": "در حال خواندن بازی‌ها. حدود یک دقیقه طول می‌کشد.", "About 80 MB, from Lichess. It keeps only a small file.": "حدود ۸۰ مگابایت از Lichess. فقط یک فایل کوچک می‌ماند.",
  "About 40 MB, from Lichess.": "حدود ۴۰ مگابایت از Lichess.", "What people play here": "مردم اینجا چه بازی می‌کنند", "Download the openings in Settings to see it.": "برای دیدنش، گشایش‌ها را از تنظیمات دانلود کن.",
  "Rating of the players": "ریتینگ بازیکنان", "All ratings": "همهٔ ریتینگ‌ها", "Under 1000": "زیر ۱۰۰۰", "1000 to 1400": "۱۰۰۰ تا ۱۴۰۰", "1400 to 1800": "۱۴۰۰ تا ۱۸۰۰", "1800 to 2200": "۱۸۰۰ تا ۲۲۰۰", "Over 2200": "بالای ۲۲۰۰",
  "Too few games reached this position.": "بازی‌های کمی به این پوزیشن رسیده‌اند.", "Rating of the players in \"What people play here\"": "ریتینگ بازیکنان در «مردم اینجا چه بازی می‌کنند»",
  "The named opening ends earlier. After it come the moves strong players choose most often.": "خود گشایش زودتر تمام می‌شود. بعد از آن، حرکت‌هایی می‌آیند که بازیکنان قوی بیشتر انتخاب می‌کنند.", "Endgames": "آخربازی‌ها",
  "Each one has a short lesson, a demonstration and drills. The tables know the exact result of every position, so every move is judged correctly.": "هر کدام یک درس کوتاه، یک نمایش و تمرین دارد. جدول‌ها نتیجهٔ دقیق هر پوزیشن را می‌دانند، پس هر حرکت دقیق داوری می‌شود.",
  "The drills need the endgame tables": "تمرین‌ها به جدول‌های آخربازی نیاز دارند", "Endgames you let slip": "آخربازی‌هایی که از دستت رفت", "Try it again": "دوباره بازی‌اش کن", "Back to the endgames": "برگشت به آخربازی‌ها",
  "How it works": "روش کار", "Show me how": "نشانم بده", "Give checkmate": "مات کن", "Win: queen the pawn or win a piece": "ببر: پیاده را وزیر کن یا مهرهٔ حریف را بگیر", "Hold the draw": "مساوی را نگه دار",
  "Watch how it is done": "ببین چطور انجام می‌شود", "You held the draw": "مساوی را نگه داشتی", "Well done, that is a win": "آفرین، این برد است", "It took too long: a draw": "خیلی طول کشید: مساوی",
  "Do not lose for 12 moves.": "دوازده حرکت دوام بیاور و نباز.", "With help or a slip on the way, so it comes back tomorrow.": "با کمک یا اشتباه تمام شد، پس فردا دوباره می‌آید.", "Now let me try": "حالا خودم",
  "Next position": "پوزیشن بعدی", "Pause": "مکث", "Another position": "یک پوزیشن دیگر", "Easy": "آسان", "Medium": "متوسط", "Hard": "سخت", "Very hard": "خیلی سخت", "Download the endgame tables first.": "اول جدول‌های آخربازی را دانلود کن.",
  "No table covers this position.": "هیچ جدولی این پوزیشن را ندارد.", "That endgame is not in the list.": "این آخربازی در فهرست نیست.", "That opening is not in the list.": "این گشایش در فهرست نیست.", "Browse openings": "دیدن گشایش‌ها",
  "Get newer games": "گرفتن بازی‌های تازه‌تر", "Endgame tables": "جدول‌های آخربازی", "The exact result of the positions in the endgame drills.": "نتیجهٔ دقیق پوزیشن‌های تمرین آخربازی.", "Open the endgames": "باز کردن آخربازی‌ها",
  "All endgames with up to five pieces": "همهٔ آخربازی‌ها تا پنج مهره", "Only needed to find more slips in the endgames of your own games.": "فقط برای پیدا کردن اشتباه‌های بیشتر در آخربازی‌های خودت لازم است.",
  "About 950 MB more, from Lichess.": "حدود ۹۵۰ مگابایت دیگر از Lichess.", "How many games": "چند بازی", "Last 300": "۳۰۰ بازی آخر", "Up to 1000": "تا ۱۰۰۰ بازی", "Analyse them right away": "همان موقع تحلیل شوند",
  "Sync now": "همگام‌سازی دوباره", "How many are there?": "چند بازی دارم؟", "Mate with two rooks": "مات با دو رخ",
  "The rooks drive the king to the edge on their own, one row at a time.": "دو رخ به‌تنهایی شاه را ردیف به ردیف تا لبهٔ تخته می‌برند.",
  "One rook holds a row, so the king cannot come back over it.": "یک رخ ردیفی را می‌بندد تا شاه نتواند از آن برگردد.",
  "The other rook gives check on the next row and pushes the king one row further.": "رخ دیگر در ردیف بعدی کیش می‌دهد و شاه را یک ردیف عقب می‌برد.",
  "If the king attacks a rook, move that rook far to the other side on the same row.": "اگر شاه به رخی حمله کرد، آن رخ را در همان ردیف به آن سر تخته ببر.", "Mate with the queen": "مات با وزیر",
  "The queen makes the box around the king smaller; your king comes to help.": "وزیر جعبهٔ دور شاه را کوچک می‌کند و شاه خودت به کمک می‌آید.",
  "Put the queen a knight's move away from the king. Then copy his steps.": "وزیر را به فاصلهٔ یک حرکت اسب از شاه بگذار. بعد قدم‌هایش را تقلید کن.",
  "When the king is on the edge, stop moving the queen and bring your own king.": "وقتی شاه به لبه رسید، وزیر را نگه دار و شاه خودت را بیاور.",
  "Watch out for stalemate: the king must always have a free square until you give mate.": "مراقب پات باش: تا لحظهٔ مات، شاه باید همیشه یک خانهٔ آزاد داشته باشد.", "Mate with the rook": "مات با رخ",
  "The rook cuts off part of the board, and the two kings do the rest.": "رخ بخشی از تخته را می‌بندد و بقیه‌اش کار دو شاه است.",
  "Cut the king off with the rook, so that he has only one side of the board.": "با رخ راه شاه را ببند تا فقط یک طرف تخته را داشته باشد.",
  "Bring your king opposite his king. Then a check with the rook pushes him one row back.": "شاهت را روبه‌روی شاه او بیاور. آن وقت کیش رخ او را یک ردیف عقب می‌برد.",
  "If the kings are not opposite each other, make a waiting move with the rook.": "اگر شاه‌ها روبه‌روی هم نیستند، با رخ یک حرکت انتظاری بکن.", "Mate with two bishops": "مات با دو فیل",
  "Side by side, the bishops build a wall. The mate comes in a corner.": "دو فیل کنار هم یک دیوار می‌سازند. مات در گوشه انجام می‌شود.",
  "Keep the bishops next to each other. Together they cover two neighbouring diagonals.": "فیل‌ها را کنار هم نگه دار. با هم دو قطر همسایه را می‌بندند.",
  "Bring your king close: the bishops cannot do it alone.": "شاهت را نزدیک بیاور؛ فیل‌ها تنها از پسش برنمی‌آیند.", "Drive the king into a corner. Any corner will do.": "شاه را به گوشه ببر. هر گوشه‌ای خوب است.",
  "Mate with bishop and knight": "مات با فیل و اسب", "The hardest basic mate. It works only in a corner of the bishop's colour.": "سخت‌ترین مات پایه. فقط در گوشهٔ هم‌رنگ فیل می‌شود.",
  "Drive the king to the edge with all three pieces. He will run to the wrong corner.": "با هر سه مهره شاه را به لبه ببر. او به گوشهٔ اشتباه فرار می‌کند.",
  "Push him along the edge to a corner of the bishop's colour.": "او را از کنار لبه به گوشهٔ هم‌رنگ فیل ببر.", "The knight guards the squares the bishop cannot reach.": "اسب خانه‌هایی را می‌گیرد که فیل به آن‌ها نمی‌رسد.",
  "You have 50 moves, so no hurry, but no wasted moves either.": "۵۰ حرکت وقت داری؛ عجله لازم نیست، ولی حرکت هم هدر نده.", "King and pawn: win": "شاه و پیاده: برد",
  "Whether the pawn queens depends on the kings. The king goes first, the pawn follows.": "وزیر شدن پیاده به جای شاه‌ها بستگی دارد. اول شاه جلو می‌رود، بعد پیاده.",
  "Bring your king in front of the pawn, not behind it.": "شاهت را جلوی پیاده بیاور، نه پشتش.",
  "Opposition: the kings stand opposite each other with one square between them. The side that must move has to give way.": "اپوزیسیون: دو شاه با یک خانه فاصله روبه‌روی هم‌اند. طرفی که نوبتش است باید راه بدهد.",
  "With your king on the sixth row in front of the pawn, you always win, except with a rook pawn.": "اگر شاهت در ردیف ششم و جلوی پیاده باشد، همیشه می‌بری؛ جز با پیادهٔ کنار تخته.",
  "King and pawn: hold the draw": "شاه و پیاده: نگه داشتن مساوی", "One king can stop king and pawn if he stands in the right place.": "یک شاه تنها، اگر جای درستی بایستد، جلوی شاه و پیاده را می‌گیرد.",
  "Stay in front of the pawn.": "جلوی پیاده بمان.", "If you must step back, go straight back, so that you can step opposite the white king next.": "اگر باید عقب بروی، مستقیم عقب برو تا بعد بتوانی روبه‌روی شاه سفید بایستی.",
  "Against a rook pawn, reach the corner in front of it and it is a draw.": "مقابل پیادهٔ کنار تخته، به گوشهٔ جلویش برس تا مساوی شود.", "Pawn against pawn": "پیاده مقابل پیاده",
  "Every move counts: run, stop the other pawn, or do both at once.": "هر حرکت مهم است: بدو، پیادهٔ حریف را نگه دار، یا هر دو را با هم انجام بده.",
  "Count first: how many moves does each pawn need to queen?": "اول بشمار: هر پیاده چند حرکت تا وزیر شدن دارد؟",
  "Queening with check, or controlling the other queening square, decides many races.": "وزیر شدن با کیش، یا گرفتن خانهٔ وزیر شدن حریف، خیلی از مسابقه‌ها را تعیین می‌کند.",
  "A king walking diagonally can chase a pawn and help his own at the same time.": "شاهی که قطری راه می‌رود می‌تواند هم دنبال پیادهٔ حریف باشد و هم به پیادهٔ خودش کمک کند.", "Queen against a far pawn": "وزیر مقابل پیادهٔ پیش‌رفته",
  "The pawn is one step from queening. Checks win time for your king.": "پیاده یک قدم تا وزیر شدن دارد. کیش‌ها برای شاهت وقت می‌خرند.",
  "Give checks until the king has to stand in front of his own pawn.": "آن‌قدر کیش بده تا شاه مجبور شود جلوی پیادهٔ خودش بایستد.",
  "Each time that happens, bring your king one step closer.": "هر بار که این شد، شاهت را یک قدم نزدیک‌تر بیاور.",
  "Against a rook or bishop pawn, stalemate can save the other side. Then your king must already be near.": "مقابل پیادهٔ ستون رخ یا فیل، پات می‌تواند حریف را نجات دهد. آن وقت شاهت باید از قبل نزدیک باشد.",
  "Rook against a pawn": "رخ مقابل پیاده", "The rook alone cannot always stop the pawn. The king has to help.": "رخ تنها همیشه نمی‌تواند پیاده را نگه دارد. شاه باید کمک کند.",
  "Bring your king towards the pawn at once.": "شاهت را فوری به طرف پیاده ببر.", "Cut the other king off from his pawn with the rook on the row in between.": "با رخ در ردیف میانی، شاه حریف را از پیاده‌اش جدا کن.",
  "A rook behind or in front of the pawn holds it while your king comes.": "رخ پشت یا جلوی پیاده آن را نگه می‌دارد تا شاهت برسد.", "Queen against rook": "وزیر مقابل رخ",
  "The queen wins, but only by separating king and rook.": "وزیر می‌برد، ولی فقط با جدا کردن شاه و رخ.", "Bring your king close; the queen alone makes no progress.": "شاهت را نزدیک بیاور؛ وزیر تنها پیشرفتی نمی‌کند.",
  "Drive the king to the edge. There he and his rook run out of good moves.": "شاه را به لبه ببر. آنجا او و رخش حرکت خوب کم می‌آورند.",
  "When king and rook are apart, look for a check that attacks both.": "وقتی شاه و رخ از هم دورند، دنبال کیشی بگرد که به هر دو حمله کند.", "Rook and pawn: win": "رخ و پیاده: برد",
  "The most common endgame of all. The winning plan is to build a bridge (Lucena).": "رایج‌ترین آخربازی. نقشهٔ برد، ساختن پل است (لوسنا).",
  "Get your king in front of the pawn, on the queening square.": "شاهت را جلوی پیاده، روی خانهٔ وزیر شدن، ببر.", "Drive the other king one more file away with a rook check.": "با کیش رخ، شاه حریف را یک ستون دورتر کن.",
  "Build the bridge: put the rook on the fourth row, step out with the king, and block the checks with the rook.": "پل بساز: رخ را به ردیف چهارم ببر، با شاه بیرون بیا و کیش‌ها را با رخ ببند.",
  "Rook and pawn: hold the draw": "رخ و پیاده: نگه داشتن مساوی", "A pawn down and still a draw, if you know where the rook belongs (Philidor).": "یک پیاده عقبی ولی مساوی است، اگر جای درست رخ را بدانی (فیلیدور).",
  "Keep your king in front of the pawn.": "شاهت را جلوی پیاده نگه دار.",
  "Keep the rook on the sixth row (from White's side) so that the white king cannot come forward.": "رخ را در ردیف ششم (از دید سفید) نگه دار تا شاه سفید نتواند جلو بیاید.",
  "As soon as the pawn steps to the sixth row, go far back with the rook and give checks from behind.": "همین که پیاده به ردیف ششم رفت، رخ را دور ببر و از پشت کیش بده.", "King's Pawn Game": "بازی پیادهٔ شاه",
  "Queen's Pawn Game": "بازی پیادهٔ وزیر", "King's Knight Opening": "گشایش اسب شاه", "Sicilian Defense": "دفاع سیسیلی", "Scandinavian Defense": "دفاع اسکاندیناوی", "Caro-Kann Defense": "دفاع کاروکان", "French Defense": "دفاع فرانسوی",
  "Indian Defense": "دفاع هندی", "Zukertort Opening": "گشایش زوکرتورت", "Bishop's Opening": "گشایش فیل", "Pirc Defense": "دفاع پیرتس", "Queen's Gambit Accepted": "گامبی وزیر پذیرفته", "Philidor Defense": "دفاع فیلیدور",
  "Four Knights Game": "بازی چهار اسب", "Three Knights Opening": "گشایش سه اسب", "Petrov's Defense": "دفاع پتروف", "Slav Defense": "دفاع اسلاو", "Modern Defense": "دفاع مدرن", "Alekhine Defense": "دفاع آلخین", "King's Gambit": "گامبی شاه",
  "King's Gambit Accepted": "گامبی شاه پذیرفته", "King's Gambit Declined": "گامبی شاه ردشده", "King's Indian Defense": "دفاع هندی شاه", "Nimzo-Indian Defense": "دفاع نیمزو هندی", "Queen's Indian Defense": "دفاع هندی وزیر",
  "Grünfeld Defense": "دفاع گرونفلد", "Dutch Defense": "دفاع هلندی", "Benoni Defense": "دفاع بنونی", "Catalan Opening": "گشایش کاتالان", "Center Game": "بازی مرکز", "Bird Opening": "گشایش برد", "Ponziani Opening": "گشایش پونزیانی",
  "Nimzo-Larsen Attack": "حملهٔ نیمزو لارسن", "Tarrasch Defense": "دفاع تاراش", "Trompowsky Attack": "حملهٔ ترومپوفسکی",
  // analysis board, report and openings
  "This is not a position (FEN) or a game (PGN).": "این نه پوزیشن (FEN) است و نه بازی (PGN).",
  "Board": "تخته", "Analysis board": "تختهٔ تحلیل", "Remove this move": "حذف این حرکت", "New board": "تختهٔ تازه", "Keep as an opening line": "نگه داشتن به‌عنوان گشایش", "Name of the opening": "نام گشایش", "You play": "طرف تو",
  "Save the line": "ذخیرهٔ این ادامه", "Open a position or a game": "باز کردن پوزیشن یا بازی", "FEN or PGN": "FEN یا PGN", "Paste a position (FEN) or a game (PGN)": "پوزیشن (FEN) یا بازی (PGN) را اینجا بچسبان",
  "Try other moves": "امتحان حرکت‌های دیگر", "Try any move": "هر حرکتی را امتحان کن",
  "Move the pieces of both sides. Stockfish tells you what it thinks of each move, and why.": "مهره‌های هر دو طرف را خودت حرکت بده. Stockfish می‌گوید هر حرکت خوب بود یا نه، و چرا.",
  "Stockfish is looking at this move…": "Stockfish دارد این حرکت را بررسی می‌کند…", "Best moves here": "بهترین حرکت‌ها در این پوزیشن", "Click a move to play the line up to there.": "روی هر حرکت کلیک کن تا ادامه تا همان‌جا بازی شود.",
  "Other moves tried here": "حرکت‌های دیگری که اینجا امتحان کردی", "Evaluation": "ارزیابی", "Back to the puzzle": "برگشت به پازل", "Back to the openings": "برگشت به گشایش‌ها",
  "Saved. Find it under Practice, Openings.": "ذخیره شد. در تمرین، بخش گشایش‌ها پیدایش می‌کنی.", "Report": "کارنامه", "The big picture": "تصویر کلی", "All games": "همهٔ بازی‌ها", "Last 20": "۲۰ بازی آخر",
  "None of your analysed games says which side you played. Choose it in Review.": "در هیچ‌کدام از بازی‌های تحلیل‌شده معلوم نیست کدام طرف بودی. در صفحهٔ مرور انتخابش کن.",
  "Analyse a few games and the big picture appears here.": "چند بازی را تحلیل کن تا تصویر کلی اینجا بیاید.",
  "This rests on few games. With 30 or more it becomes much more reliable.": "این گزارش روی بازی‌های کمی حساب شده. با ۳۰ بازی یا بیشتر خیلی قابل‌اعتمادتر می‌شود.", "Work on this first": "اول روی این کار کن",
  "Practise this": "همین را تمرین کن", "See these mistakes": "دیدن این اشتباه‌ها", "What stands out": "چیزهایی که به چشم می‌آید", "Accuracy, game by game": "دقت، بازی به بازی",
  "Mistakes and blunders by phase": "اشتباه و بلاندر در هر مرحلهٔ بازی", "Mistakes and blunders by thinking time": "اشتباه و بلاندر بر اساس زمان فکر", "Without the first five moves.": "بدون پنج حرکت اول.",
  "What costs you the most": "چه چیزی بیشتر به ضررت تمام می‌شود", "Longer bar: more winning chances lost.": "نوار بلندتر یعنی شانس برد بیشتری از دست رفته.", "By side": "بر اساس رنگ", "By opening": "بر اساس گشایش",
  "Practise openings": "تمرین گشایش", "Opening": "شروع بازی", "Middlegame": "وسط بازی", "Endgame": "آخر بازی", "No moves": "بدون حرکت", "Under 5 seconds": "زیر ۵ ثانیه", "5 to 15 seconds": "۵ تا ۱۵ ثانیه",
  "15 to 30 seconds": "۱۵ تا ۳۰ ثانیه", "Over 30 seconds": "بیشتر از ۳۰ ثانیه", "One game": "یک بازی", "Average of the last five": "میانگین پنج بازی آخر", "New": "تازه", "Due today": "نوبتش امروز است", "You know this": "یاد گرفته‌ای",
  "Comes back tomorrow": "فردا دوباره می‌آید", "Learn a few short lines by playing them. Two or three openings are enough to begin with.": "چند ادامهٔ کوتاه را با بازی کردن یاد بگیر. برای شروع، دو سه گشایش کافی است.",
  "Your openings": "گشایش‌های تو", "With White": "با سفید", "With Black": "با سیاه", "Where your games left your lines": "بازی‌هایت کجا از گشایش‌هایت خارج شدند", "Learn the line": "یاد گرفتن این ادامه",
  "None of your games so far.": "فعلاً هیچ‌کدام از بازی‌ها.", "Practise all its lines": "تمرین همهٔ ادامه‌ها", "Remove from my openings": "حذف از گشایش‌های من", "Add to my openings": "افزودن به گشایش‌های من", "Lines": "ادامه‌ها",
  "Learn": "یاد بگیر", "Open on the analysis board": "باز کردن روی تختهٔ تحلیل", "Delete this line?": "این ادامه حذف شود؟", "That is not the move of this line. Try again.": "این حرکتِ این گشایش نیست. دوباره امتحان کن.",
  "Now from memory": "حالا از حفظ", "This line comes back tomorrow": "این ادامه فردا دوباره می‌آید", "Line learned": "این ادامه را یاد گرفتی", "Play it from memory": "از حفظ بازی کن", "Ask me": "از من بپرس", "Next line": "ادامهٔ بعدی",
  "I know it, ask me": "بلدم، از من بپرس", "The line so far": "حرکت‌ها تا اینجا", "That line no longer exists.": "این ادامه دیگر وجود ندارد.", "Give the opening a name.": "برای گشایش یک نام بنویس.",
  "Choose a side.": "یک طرف را انتخاب کن.", "A line must start from the usual starting position.": "ادامه باید از چیدمان معمولی شروع بازی باشد.", "You already have this line.": "این ادامه را از قبل داری.",
  "Quick development, with the bishop aiming at f7.": "گسترش سریع، با فیلی که خانهٔ f7 را نشانه می‌گیرد.", "Opens the centre at once and gives the pieces free lines.": "مرکز را زود باز می‌کند و راه مهره‌ها را آزاد می‌کند.",
  "The knight supports the centre, and the f-pawn attacks it.": "اسب از مرکز پشتیبانی می‌کند و پیادهٔ f به آن حمله می‌کند.",
  "A solid setup you can play against almost everything.": "یک چیدمان محکم که تقریباً جلوی همه‌چیز می‌شود بازی کرد.", "Offers a side pawn to win the centre.": "یک پیادهٔ کناری را پیشنهاد می‌دهد تا مرکز را بگیرد.",
  "Take the pawn, then develop while chasing the queen.": "پیاده را بزن، بعد با حمله به وزیر مهره‌هایت را بیرون بیاور.", "Open the centre with d4 and use the lead in development.": "مرکز را با d4 باز کن و از جلو بودن در گسترش استفاده کن.",
  "Push to e5 to gain space, then hold the d4 pawn.": "پیاده را به e5 ببر تا فضا بگیری، بعد پیادهٔ d4 را نگه دار.", "Push to e5 to gain space and develop calmly behind it.": "پیاده را به e5 ببر تا فضا بگیری و پشت آن آرام گسترش بده.",
  "Take your share of the centre and develop naturally.": "سهم خودت از مرکز را بگیر و مهره‌ها را طبیعی بیرون بیاور.", "A solid centre, and the light-squared bishop gets out first.": "مرکز محکم، و فیل خانه‌سفید زودتر بیرون می‌آید.",
  "Let White build a centre, then attack it with c5.": "بگذار سفید مرکز بسازد، بعد با c5 به آن حمله کن.", "Fight for d4 from the side and keep the game unbalanced.": "از کنار برای خانهٔ d4 بجنگ و بازی را نامتقارن نگه دار.",
  "Hold the d5 pawn, castle early, then free the game with c5.": "پیادهٔ d5 را نگه دار، زود قلعه برو، بعد با c5 بازی را باز کن.", "Castle first, then strike at the centre with e5.": "اول قلعه برو، بعد با e5 به مرکز ضربه بزن.",
  "Vienna Game": "بازی وینی", "Against the Scandinavian": "مقابل اسکاندیناوی", "Against the Sicilian": "مقابل سیسیلی", "Against the French": "مقابل فرانسوی", "Against the Caro-Kann": "مقابل کاروکان", "1…e5 against 1 e4": "جواب e5 به e4",
  "Queen's Gambit Declined": "گامبی وزیر ردشده", "Quiet main line": "ادامهٔ اصلی آرام", "Two Knights": "دو اسب", "Against Philidor's 2…d6": "مقابل فیلیدور (d6)", "Against Petrov's 2…Nf6": "مقابل پتروف (Nf6)",
  "Classical 4…Bc5": "کلاسیک (Bc5)", "Mieses 4…Nf6": "میزس (Nf6)", "Early trade 4…Nxd4": "تعویض زود (Nxd4)", "Vienna Gambit": "گامبی وینی", "Gambit taken": "گامبی پذیرفته", "Against 2…Nc6": "مقابل Nc6", "Against 2…d6": "مقابل d6",
  "Main setup": "چیدمان اصلی", "Early queen to b6": "وزیر زود به b6", "Against the King's Indian setup": "مقابل چیدمان هندی شاه", "Declined": "ردشده", "Slav": "اسلاو", "Accepted": "پذیرفته", "Queen to a5": "وزیر به a5",
  "Queen to d6": "وزیر به d6", "Queen back to d8": "برگشت وزیر به d8", "Check on e6": "کیش در e6", "Knight first": "اول اسب", "Najdorf": "نایدورف", "Accelerated Dragon": "دراگون شتاب‌یافته", "Kan": "کان", "Queen to b6": "وزیر به b6",
  "Bishop to d7": "فیل به d7", "Bishop to f5": "فیل به f5", "Early c5": "c5 زودهنگام", "Against the Italian": "مقابل ایتالیایی", "Against the Ruy Lopez": "مقابل روی لوپز", "Against the Scotch": "مقابل اسکاتلندی",
  "Against the Four Knights": "مقابل چهار اسب", "Against the King's Gambit": "مقابل گامبی شاه", "Against an early queen": "مقابل وزیر زودهنگام", "Against 2 Bc4": "مقابل Bc4", "Advance": "پیشروی", "Classical": "کلاسیک", "Exchange": "تعویض",
  "Tarrasch": "تاراش", "Against 2 c3": "مقابل c3", "Closed": "بسته", "Main line": "ادامهٔ اصلی", "Against the London": "مقابل لندن", "Fianchetto": "فیانکتو",
  // menus and pages
  "Games": "بازی‌ها", "Review": "مرور", "Mistakes": "اشتباهات", "Practice": "تمرین", "Play": "بازی", "Settings": "تنظیمات", "Main": "اصلی",
  "Stop analysis": "توقف تحلیل", "Add games": "افزودن بازی", "From Lichess and chess.com": "از Lichess و chess.com", "Get new games": "گرفتن بازی‌های جدید", "From PGN": "از PGN",
  "Paste a PGN or a Lichess game link, or drop a .pgn file": "PGN یا لینک بازی Lichess را بچسبان، یا فایل pgn را اینجا رها کن", "Choose a file": "انتخاب فایل",
  "You played": "طرف تو", "Detect my name": "خودت نام مرا پیدا کن", "White": "سفید", "Black": "سیاه", "Neither, review both sides": "هیچ‌کدام، هر دو طرف را مرور کن",
  "Analyse": "تحلیل کن", "Your games": "بازی‌های تو", "Play from here": "ادامهٔ بازی از اینجا", "Game on Lichess": "بازی در Lichess", "Save annotated PGN": "ذخیرهٔ PGN با توضیح",
  "Review both sides": "مرور هر دو طرف", "Previous move of this line": "حرکت قبلی این ادامه", "Next move of this line": "حرکت بعدی این ادامه",
  "No more mistakes after this move": "بعد از این حرکت اشتباهی نیست", "No mistakes before this move": "قبل از این حرکت اشتباهی نیست", "In a suggested line: move by move": "داخل یک ادامه: حرکت به حرکت", "Leave the suggested line": "بیرون آمدن از ادامه", "Start": "شروع", "End": "پایان",
  "Previous (Left)": "قبلی (کلید چپ)", "Previous move": "حرکت قبلی", "Next (Right)": "بعدی (کلید راست)", "Next move": "حرکت بعدی", "Flip board (F)": "چرخاندن تخته (F)", "Flip board": "چرخاندن تخته",
  "Next mistake": "اشتباه بعدی", "Next mistake (Down)": "اشتباه بعدی (کلید پایین)", "Severity": "شدت", "All": "همه", "Show learned ones": "یادگرفته‌ها را هم نشان بده", "By cause": "بر اساس علت",
  "Appearance": "ظاهر", "Light": "روشن", "Dark": "تیره", "Language": "زبان", "Analysis depth": "عمق تحلیل", "Piece movement": "حرکت مهره‌ها", "Sounds": "صداها", "On": "روشن", "Off": "خاموش", "Sounds on": "صدا روشن شد", "Sounds off": "صدا خاموش شد",
  "Copy position (FEN)": "کپی پوزیشن (FEN)", "Position copied": "پوزیشن کپی شد", "The position could not be copied": "پوزیشن کپی نشد", "Pieces taken": "مهره‌های زده‌شده", "Rematch": "یک دست دیگر",
  "Looking back": "نگاه به حرکت‌های قبلی", "Roughly equal": "تقریباً برابر", "Working out who is ahead…": "در حال حساب کردن برتری…", "Winning chances through the game": "شانس برد در طول بازی", "Smooth": "روان", "Smooth and slow": "روان و آهسته", "No animation": "بدون انیمیشن", "No moves yet.": "هنوز حرکتی نشده.", "Moves": "حرکت‌ها", "Quick": "سریع", "Normal": "معمولی", "Deep (about 4 times slower)": "عمیق (حدود ۴ برابر کندتر)",
  "Your games online": "بازی‌های آنلاین تو", "Lichess username": "نام کاربری Lichess", "chess.com username": "نام کاربری chess.com", "Game on chess.com": "بازی در chess.com", "Games to get": "تعداد بازی‌ها", "Last 5": "۵ بازی آخر", "Last 10": "۱۰ بازی آخر", "Last 25": "۲۵ بازی آخر", "Last 50": "۵۰ بازی آخر", "Last 100": "۱۰۰ بازی آخر",
  "Get games now": "گرفتن بازی‌ها", "Files on this computer": "فایل‌های این کامپیوتر", "Close": "بستن",
  // games
  "No games yet. Get your games from Lichess, or paste a PGN from any site.": "هنوز بازی‌ای نداری. بازی‌هایت را از Lichess بگیر یا PGN هر سایتی را بچسبان.",
  "won": "برنده", "you": "تو", "You": "تو", "Stop": "توقف", "Analysing": "در حال تحلیل", "Waiting": "در صف", "Stopped": "متوقف شد", "Analysis failed": "تحلیل انجام نشد", "Try again": "دوباره امتحان کن", "Delete": "حذف",
  "Already in your list.": "این بازی از قبل در فهرستت هست.", "Game added.": "بازی اضافه شد.", "Getting games from Lichess…": "در حال گرفتن بازی‌ها از Lichess…", "Getting games from chess.com…": "در حال گرفتن بازی‌ها از chess.com…", "Getting games from Lichess and chess.com…": "در حال گرفتن بازی‌ها از Lichess و chess.com…",
  "No new games; you already have these.": "بازی جدیدی نیست؛ این‌ها را از قبل داری.", "Enter your username on Lichess or chess.com first.": "اول نام کاربری‌ات در Lichess یا chess.com را وارد کن.",
  "Stockfish was not found. Open Settings to download it.": "Stockfish پیدا نشد. از تنظیمات دانلودش کن.",
  // history and small extras
  "History": "تاریخچه", "Puzzles": "پازل‌ها", "Your puzzles": "پازل‌های تو", "Against": "حریف", "People": "آدم‌ها", "Result": "نتیجه", "Show": "نمایش", "You lost": "باختی", "Not finished": "ناتمام", "Solved": "حل‌شده", "Missed": "حل‌نشده", "Today": "امروز", "Yesterday": "دیروز", "No date": "بدون تاریخ", "Won": "برد", "Lost": "باخت", "Draws": "مساوی", "Right": "درست", "Time": "زمان",
  "No game matches these filters.": "هیچ بازی‌ای با این فیلترها جور نیست.", "Games you play or add appear here.": "بازی‌هایی که می‌کنی یا اضافه می‌کنی اینجا می‌آیند.", "Puzzles you solve appear here.": "پازل‌هایی که حل می‌کنی اینجا می‌آیند.", "Continue the game": "ادامهٔ بازی", "Replay": "دوباره دیدن", "Remove this game from the history?": "این بازی از تاریخچه پاک شود؟", "Saved and being analysed": "ذخیره شد و دارد تحلیل می‌شود", "Show older ones": "نمایش قدیمی‌ترها", "Solve it again": "دوباره حل کن", "Its game was deleted": "بازی‌اش حذف شده", "Back to History": "برگشت به تاریخچه", "The other game is kept in History": "بازی قبلی در تاریخچه ماند",
  "Find a player": "پیدا کردن بازیکن", "With a star": "ستاره‌دار", "Star this game": "ستاره بده", "Remove the star": "برداشتن ستاره", "Play through the game (Space)": "پخش خودکار بازی (Space)", "Play through the game": "پخش خودکار بازی", "Copy the result": "کپی نتیجه", "Copied. Paste it anywhere.": "کپی شد. هر جا خواستی بچسبان.", "Text and link": "متن و لینک", "Copy as text": "کپی به‌صورت متن", "Text copied": "متن کپی شد",
  "Keyboard shortcuts": "کلیدهای میان‌بر", "Everywhere": "همه‌جا", "Open a page of the menu": "باز کردن صفحه‌های منو", "Show this list": "نمایش همین فهرست", "One move back or forward": "یک حرکت عقب یا جلو", "Mistake before or after": "اشتباه قبلی یا بعدی", "Start or end": "شروع یا پایان", "Play through the game by itself": "پخش خودکار بازی", "Next puzzle": "پازل بعدی",
  // sharing and puzzle modes
  "Share": "اشتراک‌گذاری", "Game": "بازی", "This position": "همین پوزیشن", "Other apps": "برنامه‌های دیگر", "Copy PGN": "کپی PGN", "PGN copied": "PGN کپی شد", "Save PGN file": "ذخیرهٔ فایل PGN", "Copy PGN with explanations": "کپی PGN با توضیح", "Save PGN with explanations": "ذخیرهٔ PGN با توضیح", "Copy a short summary": "کپی خلاصهٔ کوتاه", "Summary copied": "خلاصه کپی شد",
  "Copy link to the game": "کپی لینک بازی", "Copy link to this position": "کپی لینک این پوزیشن", "Copy link to the puzzle": "کپی لینک پازل", "Link copied": "لینک کپی شد", "Copy picture": "کپی عکس تخته", "Picture copied": "عکس کپی شد", "Save picture": "ذخیرهٔ عکس تخته", "Send with an app": "فرستادن با برنامهٔ دیگر", "That could not be copied": "کپی نشد", "That did not work here": "اینجا کار نکرد",
  "Puzzle modes": "حالت‌های پازل", "Other modes": "حالت‌های دیگر", "Storm": "طوفان (Storm)", "Streak": "پشت سر هم (Streak)", "Racer": "مسابقه (Racer)", "Checkmates": "فقط مات", "Solve as many puzzles as you can. They start easy and get harder.": "تا می‌توانی پازل حل کن. از آسان شروع می‌شود و سخت‌تر می‌شود.",
  "3 minutes. Right moves in a row give extra time, a miss costs 10 seconds.": "۳ دقیقه. حرکت‌های درست پشت سر هم وقت اضافه می‌دهد و هر اشتباه ۱۰ ثانیه کم می‌کند.", "No clock. The first miss ends it. You may skip one puzzle.": "بدون ساعت. با اولین اشتباه تمام می‌شود. از یک پازل می‌توانی رد شوی.", "90 seconds against three cars. Right moves drive you forward, in a row even faster.": "۹۰ ثانیه با سه ماشین دیگر. با حرکت درست جلو می‌روی و پشت سر هم تندتر.",
  "Three misses end it.": "با سه اشتباه تمام می‌شود.", "3 minutes, only checkmates. Three misses end it.": "۳ دقیقه، فقط مات. با سه اشتباه تمام می‌شود.", "Take your time. Three misses end it.": "عجله نکن. با سه اشتباه تمام می‌شود.", "In a row": "پشت سر هم", "Skip this one": "رد شدن از این", "Slow car": "ماشین کند", "Steady car": "ماشین معمولی", "Fast car": "ماشین تند", "Your best run": "رکورد خودت",
  // drawing on the board, time, comments
  "Draw on the board (or drag with the right mouse button)": "کشیدن روی تخته (یا کشیدن با دکمهٔ راست موس)", "Draw on the board": "کشیدن روی تخته", "Red": "قرمز", "Green": "سبز", "Blue": "آبی", "Yellow": "زرد", "Erase drawings": "پاک کردن فلش‌ها",
  "Drag to draw an arrow, click a square to circle it": "برای فلش بکش، برای دایره روی خانه کلیک کن", "No limit, just count the time": "بدون محدودیت، فقط شمردن زمان", "1 min": "۱ دقیقه", "30 min": "۳۰ دقیقه", "Time used": "زمان مصرف‌شده", "Time left": "زمان مانده", "Time in the real game: until this move / whole game": "زمان واقعی بازی: تا این حرکت / کل بازی", "Time on this puzzle": "زمان این پازل",
  "Comment on my moves": "حرکت‌هایم را تفسیر کن", "Stockfish is looking at your move…": "Stockfish دارد حرکتت را بررسی می‌کند…", "Your move could not be looked at.": "حرکتت بررسی نشد.", "Stockfish's answer": "جواب Stockfish",
  "Your coach": "مربی تو", "Change coach": "عوض کردن مربی", "Seconds per solved puzzle": "ثانیه برای هر پازل حل‌شده",
  // review
  "Accuracy": "دقت", "Best moves": "بهترین حرکت‌ها", "Inaccuracies": "بی‌دقتی‌ها", "Blunders": "بلاندرها", "Inaccuracy": "بی‌دقتی", "Mistake": "اشتباه", "Blunder": "بلاندر", "Best move": "بهترین حرکت", "Good move": "حرکت خوب",
  "Open a game from the Games tab to review it.": "برای مرور، یک بازی را از بخش «بازی‌ها» باز کن.", "No mistakes found": "اشتباهی پیدا نشد",
  "Use Next mistake or the down arrow key to go through them.": "با دکمهٔ «اشتباه بعدی» یا کلید پایین یکی‌یکی ببینشان.", "Step through the game with the arrow keys.": "با کلیدهای جهت‌دار در بازی جلو و عقب برو.",
  "Back to the game": "برگشت به بازی", "What happens next": "بعدش چه می‌شود", "Better move": "حرکت بهتر", "How it continues": "ادامه‌اش", "Remember": "یادت باشد", "What the played move does": "حرکت بازی‌شده چه می‌کند",
  "Practise this mistake": "تمرین این اشتباه", "Your note": "یادداشت تو", "Open this position on Lichess": "باز کردن این پوزیشن در Lichess", "Winning chances fell from ": "شانس برد از ", " to ": " به ",
  // mistakes
  "All mistakes": "همهٔ اشتباهات", "Nothing matches these filters.": "با این فیلترها چیزی پیدا نشد.", "Mistakes from your analysed games are collected here.": "اشتباهات بازی‌های تحلیل‌شده اینجا جمع می‌شوند.", "Practise": "تمرین", "Learned": "یاد گرفتم",
  // practice
  "Due for review": "نوبت مرور", "My own mistakes": "اشتباهات خودم", "Lichess puzzles like your mistakes": "پازل‌های Lichess شبیه اشتباهات تو", "Mixed": "ترکیبی", "Browse all puzzles": "دیدن همهٔ پازل‌ها",
  "Puzzles come from the file on this computer.": "پازل‌ها از فایل روی همین کامپیوتر می‌آیند.", "To practise offline, download the puzzle file in Settings.": "برای تمرین بدون اینترنت، فایل پازل‌ها را از تنظیمات دانلود کن.",
  "Puzzles come from Lichess over the internet.": "پازل‌ها از اینترنت (Lichess) می‌آیند.", "Getting puzzles…": "در حال گرفتن پازل‌ها…", "You play White": "تو سفیدی", "You play Black": "تو سیاهی",
  "Right.": "درست است.", "Right, at the first try.": "درست، در اولین تلاش.", "Keep going.": "ادامه بده.", "Right, that is checkmate too.": "درست، این هم مات است.", "Not this move.": "این حرکت نه.", "Try again.": "دوباره امتحان کن.",
  "That is the move from the game.": "این همان حرکتی است که در بازی کردی.", "Look for something better.": "دنبال حرکت بهتری بگرد.", "Checking your move with Stockfish…": "Stockfish دارد حرکتت را بررسی می‌کند…", "Move the marked piece.": "مهرهٔ علامت‌خورده را حرکت بده.",
  "Next": "بعدی", "Finish": "پایان", "Find a better move": "حرکت بهتری پیدا کن", "Find the best move": "بهترین حرکت را پیدا کن", "Hint": "راهنمایی", "Show solution": "نمایش جواب", "Play on against Stockfish": "ادامهٔ بازی با Stockfish",
  "Open in the game": "باز کردن در بازی", "Solution": "جواب", "Open on Lichess": "باز کردن در Lichess", "All puzzles": "همهٔ پازل‌ها", "Theme": "موضوع", "Rating": "ریتینگ", "Around my level": "نزدیک سطح من", "Show others": "پازل‌های دیگر", "all themes": "همهٔ موضوع‌ها",
  "24 random puzzles from the file on this computer.": "۲۴ پازل تصادفی از فایل روی همین کامپیوتر.", "Click one to solve it.": "برای حل، روی یکی کلیک کن.", "Puzzles from Lichess.": "پازل‌هایی از Lichess.", "solved": "حل شد", "missed": "حل نشد",
  "Solved at the first try": "در اولین تلاش حل شد", "This one comes back tomorrow": "این یکی فردا دوباره می‌آید", "Back to all puzzles": "برگشت به همهٔ پازل‌ها", "Nothing to review right now.": "الان چیزی برای مرور نیست.", "Pick a theme on the left.": "یک موضوع از فهرست انتخاب کن.",
  "The ones you missed come back tomorrow, under Due for review.": "آن‌هایی که حل نشد، فردا در «نوبت مرور» دوباره می‌آیند.", "Well done.": "آفرین.", "Continue": "ادامه", "Puzzle of the day": "پازل روز", "There is a new puzzle of the day tomorrow.": "فردا پازل روز تازه‌ای می‌آید.",
  "Timed run": "مسابقه با زمان", "Your progress": "پیشرفت تو", "Solve as many puzzles as you can.": "هر چه می‌توانی پازل حل کن.", "They start easy and get harder.": "از آسان شروع می‌شوند و سخت‌تر می‌شوند.", "Three misses end the run.": "با سه اشتباه تمام می‌شود.",
  "3 minutes": "۳ دقیقه", "5 minutes": "۵ دقیقه", "No clock": "بدون ساعت", "Not played yet": "هنوز بازی نشده", "Solved": "حل‌شده", "Misses": "اشتباه", "Puzzle rating": "ریتینگ پازل", "End the run": "پایان دادن",
  "A new record!": "رکورد تازه!", "Play again": "دوباره", "Other times": "زمان‌های دیگر", "You missed these.": "این‌ها را حل نکردی.", "They come back tomorrow; click one to solve it now.": "فردا دوباره می‌آیند؛ برای حل همین حالا روی یکی کلیک کن.",
  "Level": "سطح", "Days in a row": "روز پشت سر هم", "Best in 3 minutes": "رکورد ۳ دقیقه", "Best in 5 minutes": "رکورد ۵ دقیقه", "Last 14 days: solved in green, missed in red": "۱۴ روز گذشته: سبز حل‌شده، قرمز حل‌نشده", "By theme, weakest first": "بر اساس موضوع، از ضعیف‌ترین",
  "Solve a few puzzles and your themes appear here.": "چند پازل حل کن تا موضوع‌ها اینجا بیایند.",
  // play
  "Play Stockfish": "بازی با Stockfish", "Your side": "طرف تو", "Random": "تصادفی", "New game": "بازی جدید", "Start from": "شروع از", "Normal position": "چیدمان معمولی", "My own position": "پوزیشن دلخواه", "Openings": "گشایش‌ها", "Endgames to win": "آخربازی‌های بردنی",
  "Position (FEN)": "پوزیشن (FEN)", "Paste a position (FEN)": "پوزیشن (FEN) را بچسبان", "Clock": "ساعت", "3 min + 2 sec": "۳ دقیقه + ۲ ثانیه", "5 min + 3 sec": "۵ دقیقه + ۳ ثانیه", "10 min": "۱۰ دقیقه", "15 min + 10 sec": "۱۵ دقیقه + ۱۰ ثانیه",
  "Warn me before a bad move": "قبل از حرکت بد خبرم کن", "Show who is ahead": "نشان بده کدام طرف جلوتر است", "Beginner and Casual make mistakes on purpose.": "سطح‌های مبتدی و آسان عمداً اشتباه می‌کنند.", "The numbers are Stockfish's own rating setting.": "عددها ریتینگی است که خود Stockfish تنظیم می‌کند.",
  "Go to the first one. Click again for the next.": "برو به اولین مورد. برای بعدی دوباره کلیک کن.", "Go to the longest think": "برو به طولانی‌ترین فکر", "Time spent on each move": "زمان هر حرکت", "{*} sec": "{*} ثانیه", "The longest think": "طولانی‌ترین فکر", "Better:": "بهتر بود:", "Show it on the board": "روی تخته نشان بده",
  "Arrows for Stockfish's best moves": "فلش بهترین حرکت‌های Stockfish", "How many arrows": "تعداد فلش‌ها", "Only the best move": "فقط بهترین حرکت", "The best 2 moves": "دو حرکت برتر", "The best 3 moves": "سه حرکت برتر",
  "Stockfish is looking at this position…": "Stockfish دارد این پوزیشن را بررسی می‌کند…", "You can also move the pieces of both sides, and Stockfish tells you what it thinks of each move.": "می‌توانی مهره‌های هر دو طرف را هم حرکت بدهی تا Stockfish دربارهٔ هر حرکت نظر بدهد.",
  "Yellow, with the left button": "زرد، با دکمهٔ چپ", "Drag to draw an arrow, click a square to circle it. Ctrl, Alt or both together change the colour.": "برای فلش بکش، برای دایره روی خانه کلیک کن. Ctrl و Alt، یا هر دو با هم، رنگ را عوض می‌کنند.",
  "{*} won": "{*} برد", "{*} to move": "نوبت {*} است", "Does {*} resign?": "{*} تسلیم می‌شود؟", "Two players": "دو نفر", "Opponent": "حریف", "Player with White": "بازیکن سفید", "Player with Black": "بازیکن سیاه", "Set up a position": "چیدن مهره‌ها", "Edit this position": "تغییر این پوزیشن", "Turn the board after each move": "بعد از هر حرکت تخته بچرخد", "Two people take turns at this board. Hints and comments work for both sides.": "دو نفر پشت همین تخته نوبتی بازی می‌کنند. راهنمایی و تفسیر برای هر دو طرف کار می‌کند.", "Choose your opponent, then start a new game.": "حریف را انتخاب کن و بازی جدید را شروع کن.", "Agree on a draw": "توافق بر تساوی", "Do both players agree on a draw?": "هر دو بازیکن با تساوی موافق‌اند؟", "Draw agreed": "تساوی با توافق", "White resigned": "سفید تسلیم شد", "Black resigned": "سیاه تسلیم شد", "White won": "سفید برد", "Black won": "سیاه برد", "White to move": "نوبت سفید است", "Black to move": "نوبت سیاه است", "vs": "مقابل", "Drag pieces onto the board, or choose one and click squares. Drag a piece off the board, or right-click it, to remove it.": "مهره‌ها را روی تخته بکش، یا یکی را انتخاب کن و روی خانه‌ها کلیک کن. برای برداشتن مهره، آن را بیرون تخته بکش یا رویش راست‌کلیک کن.", "Starting position": "چیدمان شروع", "Empty board": "تختهٔ خالی", "Whose move is it?": "نوبت کیست؟", "Castling still allowed": "قلعه هنوز مجاز است", "Position as text (FEN)": "متن پوزیشن (FEN)", "Analyse this position": "این پوزیشن را تحلیل کن", "Play it with two players": "بازی دونفره از اینجا", "Undo (Ctrl+Z)": "یک قدم عقب (Ctrl+Z)", "Undo": "یک قدم عقب", "Move pieces": "جابه‌جا کردن مهره‌ها", "Remove pieces": "برداشتن مهره‌ها", "Checking the position…": "در حال بررسی پوزیشن…", "This position can be played.": "این پوزیشن قابل بازی است.", "This is not a position (FEN)": "این متن یک پوزیشن (FEN) نیست", "Back to the editor": "برگشت به چیدن مهره‌ها", "White needs a king.": "سفید شاه ندارد.", "Black needs a king.": "سیاه شاه ندارد.", "Each side can have only one king.": "هر طرف فقط یک شاه می‌تواند داشته باشد.", "Pawns cannot stand on the first or the last rank.": "پیاده نمی‌تواند روی ردیف اول یا آخر باشد.", "A side can have at most 8 pawns.": "هر طرف حداکثر ۸ پیاده می‌تواند داشته باشد.", "A side can have at most 16 pieces.": "هر طرف حداکثر ۱۶ مهره می‌تواند داشته باشد.", "The side that is not to move is in check. Change whose move it is.": "طرفی که نوبتش نیست کیش است. نوبت را عوض کن.", "Castling needs the king and the rook on their first squares.": "برای قلعه، شاه و رخ باید سر جای اولشان باشند.", "The king is in check from too many pieces at once.": "شاه هم‌زمان از مهره‌های زیادی کیش شده است.", "Drawing with the right mouse button": "کشیدن با دکمهٔ راست موس", "Here there is none.": "اینجا هیچ مهره‌ای این کار را نمی‌کند.", "White king": "شاه سفید", "White queen": "وزیر سفید", "White rook": "رخ سفید", "White bishop": "فیل سفید", "White knight": "اسب سفید", "White pawn": "پیاده سفید", "Black king": "شاه سیاه", "Black queen": "وزیر سیاه", "Black rook": "رخ سیاه", "Black bishop": "فیل سیاه", "Black knight": "اسب سیاه", "Black pawn": "پیاده سیاه",
  "Beginner": "مبتدی", "Casual": "آسان", "Full strength": "قدرت کامل", "Italian Game": "ایتالیایی", "Ruy Lopez": "اسپانیایی (روی لوپز)", "Scotch Game": "اسکاتلندی", "Sicilian Defence": "دفاع سیسیلی", "French Defence": "دفاع فرانسوی", "Caro-Kann Defence": "دفاع کاروکان",
  "Scandinavian Defence": "دفاع اسکاندیناوی", "Queen's Gambit": "گامبی وزیر", "London System": "سیستم لندن", "King's Indian Defence": "دفاع هندی شاه", "English Opening": "انگلیسی",
  "Queen against king": "وزیر در برابر شاه", "Rook against king": "رخ در برابر شاه", "Two bishops against king": "دو فیل در برابر شاه", "Pawn against king": "پیاده در برابر شاه", "Rook and pawn (Lucena)": "رخ و پیاده (لوسنا)",
  "Choose a level and a side, then start a new game.": "سطح و طرفت را انتخاب کن و بازی جدید را شروع کن.", "Stop the current game and start a new one?": "بازی فعلی رها شود و بازی جدید شروع شود؟",
  "You have an unfinished game against Stockfish.": "یک بازی نیمه‌تمام با Stockfish داری.", "Leave it and play this position?": "رهایش می‌کنی و این پوزیشن را بازی می‌کنی؟", "Setting up…": "در حال آماده‌سازی…",
  "You won": "بردی", "Stockfish won": "Stockfish برد", "Draw": "مساوی", "Your move": "نوبت توست", "Stockfish is thinking…": "Stockfish دارد فکر می‌کند…", "Checking your move…": "در حال بررسی حرکتت…", "Are you sure?": "مطمئنی؟",
  "Choose another move": "حرکت دیگری می‌کنم", "Play it anyway": "همین را بازی کن", "You resigned.": "تسلیم شدی.", "Take back": "پس گرفتن", "Flip": "چرخاندن", "Resign": "تسلیم", "Resign this game?": "تسلیم می‌شوی؟", "Save and analyse": "ذخیره و تحلیل", "Show the move": "نمایش حرکت",
  "Saved.": "ذخیره شد.", "You will find it under Games when the analysis is done.": "بعد از تحلیل، در «بازی‌ها» پیدایش می‌کنی.", "Checkmate": "مات", "Stalemate": "پات", "Game over": "پایان بازی", "Queen": "وزیر", "Rook": "رخ", "Bishop": "فیل", "Knight": "اسب",
  "king": "شاه", "queen": "وزیر", "rook": "رخ", "bishop": "فیل", "knight": "اسب", "pawn": "پیاده",
  "Draw: not enough pieces to win": "مساوی: مهرهٔ کافی برای برد نمانده", "Draw: the position came up three times": "مساوی: پوزیشن سه بار تکرار شد", "Draw: 50 moves without a capture or pawn move": "مساوی: ۵۰ حرکت بدون زدن مهره یا حرکت پیاده",
  "Draw: time ran out, but there are not enough pieces to win": "مساوی: وقت تمام شد، ولی مهرهٔ کافی برای برد نمانده",
  // settings
  "The chess engine that finds your mistakes.": "موتور شطرنجی که اشتباهاتت را پیدا می‌کند.", "About 80 MB, from the official Stockfish page on GitHub.": "حدود ۸۰ مگابایت، از صفحهٔ رسمی Stockfish در GitHub.", "This file does not start": "این فایل اجرا نمی‌شود",
  "Lichess puzzles": "پازل‌های Lichess", "About 6 million puzzles with rating and theme.": "حدود ۶ میلیون پازل با ریتینگ و موضوع.", "About 300 MB, from database.lichess.org.": "حدود ۳۰۰ مگابایت، از database.lichess.org.",
  "File": "فایل", "Size": "حجم", "Changed": "تغییر", "Show in folder": "نمایش در پوشه", "Database": "دیتابیس", "Other databases": "دیتابیس‌های دیگر", "Use this": "استفاده از این", "Change database": "عوض کردن دیتابیس", "New, empty database": "دیتابیس تازه و خالی",
  "Name": "نام", "Create": "بساز", "Database somewhere else": "دیتابیس در جای دیگر", "Open": "باز کن", "Downloading": "در حال دانلود", "Downloaded": "دانلود شده", "Not downloaded": "دانلود نشده", "Starting": "در حال شروع", "Cancel": "لغو", "Download": "دانلود", "Browse puzzles": "دیدن پازل‌ها",
  // kinds of mistakes and moves
  "This move leaves that chance unused.": "این حرکت از آن فرصت استفاده نمی‌کند.",
  "This move does not.": "این حرکت چنین کاری نمی‌کند.",
  "It trades a bishop for a knight without need.": "بدون نیاز، یک فیل را با اسب عوض می‌کند.",
  "Two bishops together cover squares of both colours.": "دو فیل با هم خانه‌های هر دو رنگ را پوشش می‌دهند.",
  "In an endgame the king is a strong piece.": "در آخربازی شاه یک مهرهٔ قوی است.",
  "With few pieces left the king is no longer in danger. It attacks pawns and leads its own forward.": "وقتی مهره‌های کمی مانده‌اند، شاه دیگر در خطر نیست. به پیاده‌ها حمله می‌کند و پیاده‌های خودی را جلو می‌برد.",
  "When the queens are gone, ask first whether your king can come closer to the centre or the pawns.": "وقتی وزیرها رفته‌اند، اول بپرس شاهت می‌تواند به مرکز یا پیاده‌ها نزدیک‌تر شود یا نه.",
  "A pawn that no enemy pawn can stop ties up the other side's pieces.": "پیاده‌ای که هیچ پیادهٔ حریف نمی‌تواند جلویش را بگیرد، مهره‌های حریف را درگیر خودش می‌کند.",
  "In an endgame, look at the passed pawns first: push your own, and stop the enemy's early.": "در آخربازی اول پیاده‌های آزاد را ببین: مال خودت را جلو ببر و مال حریف را زود متوقف کن.",
  "A quiet move is only as good as the answer it allows.": "ارزش یک حرکت آرام به جوابی است که به حریف اجازه می‌دهد.",
  "Before you let go of the piece, find your opponent's best answer and see whether you like it.": "قبل از رها کردن مهره، بهترین جواب حریف را پیدا کن و ببین از آن راضی هستی یا نه.",
  "King activity": "فعالیت شاه",
  "Strong reply": "جواب قوی حریف",
  "Today's practice": "تمرین امروز",
  "Back to today's practice": "برگشت به تمرین امروز",
  "Done for today. Tomorrow there is a new plan.": "تمرین امروز تمام شد. فردا برنامهٔ تازه‌ای هست.",
  "Your weak spot now:": "نقطهٔ ضعف الانت:",
  "You missed these before, and today they are due.": "این‌ها را قبلاً اشتباه زدی و امروز وقت مرورشان است.",
  "This is where your games lose the most.": "در بازی‌هایت از همین‌جا بیشترین ضرر را می‌کنی.",
  "A good place to begin.": "برای شروع خوب است.",
  "First your own mistakes, then puzzles on the same idea.": "اول اشتباه‌های خودت، بعد پازل‌هایی با همان ایده.",
  "5 puzzles": "5 پازل",
  "Again": "دوباره",
  "Done": "انجام شد",
  "Play a game": "یک بازی بکن",
  "Lesson:": "درس:",
  "Hanging piece": "مهرهٔ بی‌دفاع", "Unequal trade": "تعویض نابرابر", "Lost material": "از دست دادن مهره", "Fork": "چنگال", "Pin": "آچمز", "Skewer": "سیخ", "Discovered attack": "حملهٔ برخاست", "Trapped piece": "مهرهٔ گیرافتاده", "Removed defender": "حذف مدافع",
  "Promotion": "ارتقای پیاده", "Allowed mate": "اجازهٔ مات", "Missed mate": "ندیدن مات", "Missed tactic": "تاکتیک ازدست‌رفته", "King safety": "امنیت شاه", "Lost initiative": "از دست دادن ابتکار", "Development": "گسترش", "Piece activity": "فعالیت مهره‌ها", "Pawn structure": "ساختار پیاده", "Centre control": "کنترل مرکز", "Positional": "پوزیشنی",
  "Check": "کیش", "Double check": "کیش دوبل", "Discovered check": "کیش برخاست", "Left hanging": "بی‌دفاع ماند", "Threat": "تهدید", "Sacrifice": "قربانی", "Defence": "دفاع", "Escape": "فرار", "Wins material": "برد مهره", "Passed pawn": "پیادهٔ آزاد", "Recapture": "پس زدن", "Trade": "تعویض", "En passant": "آنپاسان",
  "Castling": "قلعه", "Centre": "مرکز", "Answers check": "پاسخ به کیش", "Quiet move": "حرکت آرام",
  // Lichess puzzle themes
  "advanced pawn": "پیادهٔ پیش‌رفته", "advantage": "برتری", "anastasia mate": "مات آناستازیا", "arabian mate": "مات عربی", "attacking f2f7": "حمله به f2 یا f7", "attraction": "جذب", "back rank mate": "مات ردیف آخر", "balestra mate": "مات بالسترا", "bishop endgame": "آخربازی فیل", "blind swine mate": "مات دو رخ در ردیف هفتم",
  "boden mate": "مات بودن", "capturing defender": "زدن مدافع", "castling": "قلعه", "clearance": "باز کردن راه", "collinear move": "حرکت روی همان خط", "corner mate": "مات گوشه", "crushing": "برتری قاطع", "defensive move": "حرکت دفاعی", "deflection": "منحرف کردن مدافع", "discovered attack": "حملهٔ برخاست", "discovered check": "کیش برخاست",
  "double bishop mate": "مات دو فیل", "double check": "کیش دوبل", "dovetail mate": "مات دم‌چلچله", "endgame": "آخربازی", "en passant": "آنپاسان", "epaulette mate": "مات سردوشی", "equality": "برابری", "exposed king": "شاه بی‌پناه", "fork": "چنگال", "hanging piece": "مهرهٔ بی‌دفاع", "hook mate": "مات قلاب", "interference": "قطع ارتباط", "intermezzo": "حرکت میانی",
  "kill box mate": "مات جعبه", "kingside attack": "حمله به جناح شاه", "knight endgame": "آخربازی اسب", "long": "سه‌حرکتی", "master": "بازی استادان", "master vs master": "استاد برابر استاد", "mate": "مات", "mate in 1": "مات در ۱ حرکت", "mate in 2": "مات در ۲ حرکت", "mate in 3": "مات در ۳ حرکت", "mate in 4": "مات در ۴ حرکت", "mate in 5": "مات در ۵ حرکت یا بیشتر",
  "middlegame": "میان‌بازی", "morphys mate": "مات مورفی", "one move": "یک‌حرکتی", "opening": "گشایش", "opera mate": "مات اپرا", "pawn endgame": "آخربازی پیاده", "pillsburys mate": "مات پیلزبری", "pin": "آچمز", "promotion": "ارتقای پیاده", "queen endgame": "آخربازی وزیر", "queen rook endgame": "آخربازی وزیر و رخ", "queenside attack": "حمله به جناح وزیر",
  "quiet move": "حرکت آرام", "rook endgame": "آخربازی رخ", "sacrifice": "قربانی", "short": "دوحرکتی", "skewer": "سیخ", "smothered mate": "مات خفگی", "super gm": "بازی ابراستادبزرگ‌ها", "swallowstail mate": "مات دم‌پرستو", "trapped piece": "مهرهٔ گیرافتاده", "triangle mate": "مات مثلثی", "under promotion": "ارتقا به مهرهٔ کم‌ارزش‌تر",
  "very long": "چهارحرکتی یا بیشتر", "vukovic mate": "مات ووکوویچ", "x ray attack": "حملهٔ پشت مهره", "zugzwang": "تسوگ‌تسوانگ",
  // one idea and one habit per kind of mistake
  "A piece hangs when it is attacked and not defended enough.": "مهره وقتی بی‌دفاع است که به آن حمله شده و دفاع کافی ندارد.", "Before letting go of a piece, ask: what can my opponent capture now?": "قبل از رها کردن مهره از خودت بپرس: حریف حالا چه چیزی را می‌تواند بزند؟",
  "Being defended is not enough when the attacker is worth less than the piece.": "وقتی مهاجم از مهرهٔ تو کم‌ارزش‌تر است، داشتن مدافع کافی نیست.", "Compare values, not just the number of defenders: a pawn gladly takes a protected knight.": "فقط مدافع‌ها را نشمار، ارزش‌ها را هم مقایسه کن: پیاده با کمال میل اسبِ دفاع‌شده را می‌زند.",
  "The material falls after a few forced moves, not at once.": "مهره نه فوری، بلکه بعد از چند حرکت اجباری از دست می‌رود.", "Look at every check, capture and threat your opponent has, and follow each one two moves deep.": "همهٔ کیش‌ها، زدن‌ها و تهدیدهای حریف را ببین و هر کدام را دو حرکت جلو ببر.",
  "One piece attacks two targets, and only one of them can be saved.": "یک مهره به دو هدف حمله می‌کند و فقط یکی را می‌شود نجات داد.", "Look for squares where an enemy knight, pawn or queen would touch two of your pieces.": "دنبال خانه‌هایی بگرد که اسب، پیاده یا وزیر حریف از آنجا به دو مهرهٔ تو حمله می‌کند.",
  "A pinned piece cannot move without exposing something more valuable behind it.": "مهرهٔ آچمز اگر حرکت کند، مهرهٔ باارزش‌تر پشتش بی‌پناه می‌شود.", "When your king or queen shares a line with your own piece, expect a bishop, rook or queen there.": "وقتی شاه یا وزیرت با مهرهٔ خودت روی یک خط است، منتظر فیل، رخ یا وزیر حریف روی آن خط باش.",
  "A valuable piece is attacked and has to step aside, exposing the piece behind it.": "به مهرهٔ باارزش حمله می‌شود و باید کنار برود؛ آن وقت مهرهٔ پشتش بی‌پناه می‌ماند.", "Avoid lining up your king or queen with another piece on an open line.": "شاه یا وزیرت را با مهرهٔ دیگری روی یک خط باز نگذار.",
  "One piece moves away and opens the line of the piece behind it.": "یک مهره کنار می‌رود و راه مهرهٔ پشتش را باز می‌کند.", "Check what stands behind an enemy piece, not only what the piece itself attacks.": "فقط نبین مهرهٔ حریف به چه حمله می‌کند؛ ببین پشتش چه ایستاده.",
  "A piece without a safe square is lost even if it is only attacked later.": "مهره‌ای که خانهٔ امن ندارد از دست رفته است، حتی اگر بعداً به آن حمله شود.", "Before sending a piece forward, make sure it has a way back.": "قبل از جلو فرستادن مهره، مطمئن شو راه برگشت دارد.",
  "When a defender is captured or chased away, whatever it guarded falls.": "وقتی مدافع زده یا رانده شود، چیزی که از آن دفاع می‌کرد از دست می‌رود.", "Notice pieces that rely on a single defender.": "حواست به مهره‌هایی باشد که فقط یک مدافع دارند.", "They are the first targets.": "آن‌ها اولین هدف‌اند.",
  "A pawn close to the last rank is worth far more than one point.": "پیادهٔ نزدیک ردیف آخر خیلی بیشتر از یک امتیاز می‌ارزد.", "Stop passed pawns early, by putting a piece on the square in front of them.": "پیادهٔ آزاد را زود متوقف کن: مهره‌ای را در خانهٔ جلویش بگذار.",
  "The king had too few escape squares or defenders.": "شاه خانهٔ فرار یا مدافع کافی نداشت.", "Before each move, look at every check your opponent can give, even the ones that seem silly.": "قبل از هر حرکت همهٔ کیش‌های حریف را ببین، حتی آن‌هایی که بی‌معنی به نظر می‌رسند.",
  "A forced mate beats winning any amount of material.": "مات اجباری از بردن هر مقدار مهره بهتر است.", "When the enemy king is exposed, calculate every check first, then captures.": "وقتی شاه حریف بی‌پناه است، اول همهٔ کیش‌ها را حساب کن، بعد زدن‌ها را.",
  "An exposed king makes every enemy threat stronger.": "شاه بی‌پناه هر تهدید حریف را قوی‌تر می‌کند.", "Castle early, and be careful with the pawns in front of your king.": "زود قلعه برو و مراقب پیاده‌های جلوی شاهت باش.",
  "An attack needs constant threats.": "حمله به تهدید پشت سر هم نیاز دارد.", "One slow move lets the defender regroup.": "یک حرکت کند به مدافع فرصت می‌دهد خودش را جمع کند.", "When you are attacking, prefer moves that bring another piece or make a threat.": "وقتی حمله می‌کنی، حرکتی را ترجیح بده که مهرهٔ تازه‌ای بیاورد یا تهدیدی بسازد.",
  "In the opening, the side with more pieces in play usually gets the first threats.": "در شروع بازی، طرفی که مهره‌های بیشتری به میدان آورده معمولاً زودتر تهدید می‌سازد.", "Until all knights and bishops are out, ask whether this move brings a new piece into the game.": "تا وقتی همهٔ اسب‌ها و فیل‌ها بیرون نیامده‌اند، بپرس: این حرکت مهرهٔ تازه‌ای وارد بازی می‌کند؟",
  "A piece is worth as much as the squares it can use.": "ارزش مهره به خانه‌هایی است که می‌تواند از آن‌ها استفاده کند.", "Find your worst-placed piece and look for a move that improves it.": "بدجاترین مهره‌ات را پیدا کن و دنبال حرکتی باش که جایش را بهتر کند.",
  "Pawn moves cannot be taken back, so pawn weaknesses last.": "پیاده به عقب برنمی‌گردد، پس ضعف پیاده‌ها ماندگار است.", "Before a pawn move or a trade, look at which pawns will be left without a neighbour.": "قبل از حرکت پیاده یا تعویض، ببین کدام پیاده‌ها بی‌همسایه می‌مانند.",
  "Pieces near the centre reach both sides of the board.": "مهره‌های نزدیک مرکز به هر دو طرف تخته می‌رسند.", "Keep a pawn on or aimed at the central squares, and think twice before trading it.": "پیاده‌ای در خانه‌های مرکزی یا رو به آن‌ها نگه دار و قبل از تعویضش دو بار فکر کن.",
  "Nothing is lost at once, but the other plan was stronger.": "چیزی فوری از دست نمی‌رود، ولی نقشهٔ دیگر قوی‌تر بود.", "Play both lines on the board and compare what your pieces do at the end.": "هر دو ادامه را روی تخته جلو ببر و مقایسه کن که مهره‌هایت آخرش چه می‌کنند.",
  "On every turn, go through your own checks, captures and threats before you look at quiet moves.": "در هر نوبت، قبل از حرکت‌های آرام، کیش‌ها، زدن‌ها و تهدیدهای خودت را مرور کن.", "A forced sequence can win material even when no single move takes it at once.": "یک رشته حرکت اجباری می‌تواند مهره ببرد، حتی اگر هیچ حرکتی به‌تنهایی این کار را نکند.",
  // explanations without variables
  "No material is lost in the next few moves, but the other plan was stronger.": "در چند حرکت بعد مهره‌ای از دست نمی‌رود، ولی نقشهٔ دیگر قوی‌تر بود.", "It moves a pawn that was sheltering the king.": "پیاده‌ای را حرکت می‌دهد که پناه شاه بود.",
  "The queen comes out early, where it can be chased with tempo.": "وزیر زود بیرون می‌آید و حریف می‌تواند با دنبال کردنش وقت بخرد.", "It moves an already developed piece again while others are still at home.": "مهره‌ای را که قبلاً بیرون آمده دوباره حرکت می‌دهد، در حالی که بقیه هنوز سر جایشان‌اند.",
  "Here the king is still in the middle.": "اینجا شاه هنوز وسط است.", "Here it stays blocked.": "اینجا بسته می‌ماند.", "The king is attacked and has no way out.": "به شاه حمله شده و راه فراری ندارد.", "Two pieces give check at once, so the king must move.": "دو مهره هم‌زمان کیش می‌دهند، پس شاه باید حرکت کند.",
  "Takes a pawn that just moved two squares.": "پیاده‌ای را می‌زند که همین حالا دو خانه جلو آمد.", "Brings the king to safety and a rook into play.": "شاه را به جای امن می‌برد و رخ را وارد بازی می‌کند.", "No enemy pawn can stop this pawn any more.": "دیگر هیچ پیادهٔ حریف نمی‌تواند این پیاده را متوقف کند.", "Takes space in the centre.": "در مرکز فضا می‌گیرد.",
  "Gives the king an escape square.": "برای شاه خانهٔ فرار می‌سازد.", "The king walks towards the centre.": "شاه به طرف مرکز می‌رود.",
  "The king steps away.": "شاه کنار می‌رود.", "Captures to stop the check.": "با زدن مهره کیش را رفع می‌کند.",
  // messages from the server
  "Chess Coach is not running.": "Chess Coach روشن نیست.", "Start it again with start.bat.": "دوباره start.bat را اجرا کن.", "Something went wrong.": "مشکلی پیش آمد.", "That file is too large (10 MB at most).": "این فایل خیلی بزرگ است (حداکثر ۱۰ مگابایت).",
  "Enter a Lichess username or a link to a Lichess game.": "نام کاربری Lichess یا لینک یک بازی را وارد کن.", "Lichess has no such player.": "چنین بازیکنی در Lichess نیست.", "Lichess has no such game.": "چنین بازی‌ای در Lichess نیست.", "Lichess asks us to slow down.": "Lichess می‌گوید کمی صبر کنیم.", "Try again in a minute.": "یک دقیقهٔ دیگر امتحان کن.",
  "Enter a chess.com username.": "نام کاربری chess.com را وارد کن.", "chess.com has no such player.": "چنین بازیکنی در chess.com نیست.", "chess.com asks us to slow down.": "سایت chess.com می‌گوید کمی صبر کنیم.", "Could not reach chess.com.": "به chess.com وصل نشد.",
  "chess.com does not share single games by link. Enter your chess.com username in Settings, or paste the PGN.": "سایت chess.com بازی را با لینک نمی‌دهد. نام کاربری chess.com را در تنظیمات وارد کن یا PGN را بچسبان.",
  "Could not reach Lichess.": "به Lichess وصل نشد.", "Check your internet connection.": "اینترنتت را چک کن.", "Try again later.": "بعداً دوباره امتحان کن.", "No standard games found for this player.": "بازی معمولی‌ای از این بازیکن پیدا نشد.", "That game is empty.": "این بازی خالی است.",
  "No game found.": "بازی‌ای پیدا نشد.", "Paste the PGN text of a game.": "متن PGN یک بازی را بچسبان.", "Paste the full PGN, including the move list.": "PGN کامل را همراه حرکت‌ها بچسبان.", "Could not get the daily puzzle.": "پازل روز گرفته نشد.", "Could not get puzzles from Lichess.": "پازل‌ها از Lichess گرفته نشد.",
  "Check your internet connection, or download the puzzle file in Settings.": "اینترنتت را چک کن یا فایل پازل‌ها را از تنظیمات دانلود کن.", "Lichess has no new puzzles on this theme right now.": "Lichess الان پازل تازه‌ای در این موضوع ندارد.", "That puzzle is no longer listed.": "این پازل دیگر در فهرست نیست.", "Load the list again.": "فهرست را دوباره باز کن.",
  "That mistake no longer exists.": "این اشتباه دیگر وجود ندارد.", "That game no longer exists.": "این بازی دیگر وجود ندارد.", "That file no longer exists.": "این فایل دیگر وجود ندارد.", "That move is not possible here.": "این حرکت اینجا ممکن نیست.", "That position is not possible.": "این پوزیشن ممکن نیست.", "That game cannot be played.": "این بازی را نمی‌شود ادامه داد.",
  "The game is over.": "بازی تمام شده.", "Play a move first.": "اول یک حرکت بکن.", "There is no file at that address.": "در این آدرس فایلی نیست.", "That file is not a Chess Coach database.": "این فایل دیتابیس Chess Coach نیست.", "Use only letters, numbers, spaces and dashes in the name.": "در نام فقط از حرف، عدد، فاصله و خط تیره استفاده کن.",
  "Windows does not allow that name.": "ویندوز این نام را قبول نمی‌کند.", "A database with that name already exists.": "دیتابیسی با این نام از قبل هست.", "The current analysis is still finishing.": "تحلیل فعلی هنوز تمام نشده.", "Try again in a moment.": "چند لحظهٔ دیگر امتحان کن.",
};
const FA_SENTENCES = [
  ["{p} stands in front of {p} and holds it back.", "$1 جلوی $2 ایستاده و راهش را بسته است."],
  ["Moving the f-pawn opens a diagonal to the king on {q}.", "حرکت پیادهٔ ستون f یک قطر را به‌سوی شاه $1 باز می‌کند."],
  ["A pawn move on the edge brings no piece into the game, and {n} knights and bishops are still at home.", "حرکت پیادهٔ کناری هیچ مهره‌ای را وارد بازی نمی‌کند و هنوز $1 اسب و فیل در خانهٔ اول‌اند."],
  ["{s} would put a pawn in the centre.", "$1 یک پیاده در مرکز می‌گذاشت."],
  ["{s} would attack {p} in the centre.", "$1 در مرکز به $2 حمله می‌کرد."],
  ["{s} would bring out a new piece.", "$1 یک مهرهٔ تازه را وارد بازی می‌کرد."],
  ["After {s} the kings would face each other, and {c}'s king would have to step aside.", "بعد از $1 دو شاه روبه‌روی هم می‌ایستادند و شاه $2 باید کنار می‌رفت."],
  ["{s} would put the rook behind {p}, where it works best.", "$1 رخ را پشت $2 می‌برد که بهترین جای آن است."],
  ["In the better line {c}'s passed pawn stands on {q}, closer to promotion than here.", "در ادامهٔ بهتر، پیادهٔ آزاد $1 در $2 می‌ایستد و به وزیر شدن نزدیک‌تر است."],
  ["{c}'s passed pawn gets to {q}, closer to promotion than in the better line.", "پیادهٔ آزاد $1 به $2 می‌رسد و از ادامهٔ بهتر به وزیر شدن نزدیک‌تر است."],
  ["{s} would bring the king towards the centre.", "$1 شاه را به مرکز نزدیک می‌کرد."],
  ["{c}'s king ends up farther from the centre than in the better line.", "شاه $1 در آخر از ادامهٔ بهتر دورتر از مرکز می‌ماند."],
  ["{n} moves later {c} has fewer pawns than in the better line.", "بعد از $1 حرکت، $2 پیادهٔ کمتری از ادامهٔ بهتر دارد."],
  ["The answer is {s}.", "جواب حریف $1 است."],
  ["{c} is still winning, but the better move gets there faster.", "$1 هنوز برنده است، ولی حرکت بهتر زودتر به نتیجه می‌رسد."],
  ["{c} was already losing, and this makes it easier for {c}.", "$1 از قبل در حال باخت بود و این حرکت کار $2 را راحت‌تر می‌کند."],
  ["{s} blocks its own pawn", "$1 راه پیادهٔ خودی را می‌بندد"],
  ["{s} weakens the king", "$1 شاه را ضعیف می‌کند"],
  ["{s} brings the queen out too early", "$1 وزیر را خیلی زود بیرون می‌آورد"],
  ["{s} leaves the centre alone", "$1 مرکز را رها می‌کند"],
  ["{s} gives a bishop for a knight", "$1 یک فیل را با اسب عوض می‌کند"],
  ["{s} loses the opposition", "$1 اپوزیسیون را از دست می‌دهد"],
  ["{s} mishandles a passed pawn", "$1 از پیادهٔ آزاد درست استفاده نمی‌کند"],
  ["{s} helps the enemy pawn", "$1 به پیادهٔ حریف کمک می‌کند"],
  ["{s} leaves the king out of play", "$1 شاه را بیرون از بازی نگه می‌دارد"],
  ["{s} costs a pawn in the long run", "$1 کمی بعد به قیمت یک پیاده تمام می‌شود"],
  ["{s} allows a strong reply", "$1 اجازهٔ یک جواب قوی را می‌دهد"],
  ["{s} makes the win slower", "$1 برد را دیرتر می‌کند"],
  ["{s} makes the defence harder", "$1 دفاع را سخت‌تر می‌کند"],
  ["About {n} minutes, chosen from your own games.", "حدود $1 دقیقه، بر اساس بازی‌های خودت."],
  ["About {n} minutes to begin with.", "حدود $1 دقیقه برای شروع."],
  ["Repeat {n} puzzle[s]", "مرور $1 پازل"],
  ["{n} of your own positions and 5 puzzles", "$1 پوزیشن خودت و 5 پازل"],
  // report card, all openings, endgames, sync
  ["Since {d}: {x}", "از ⁦$1⁩: ⁦$2⁩"],
  ["Accuracy and mistakes rest on {n} analysed game[s]. With 30 or more it becomes much more reliable.", "دقت و اشتباه‌ها روی $1 بازی تحلیل‌شده حساب شده‌اند. با ۳۰ بازی یا بیشتر خیلی قابل‌اعتمادتر می‌شوند."],
  ["Analyse the other {n} game[s]", "تحلیل $1 بازی دیگر"],
  ["About {n} min", "حدود $1 دقیقه"],
  ["About {n} h {n} min", "حدود $1 ساعت و $2 دقیقه"],
  ["From {n} of {n} games", "از $1 بازی از $2 بازی"],
  ["{n} won, {n} drawn, {n} lost", "$1 برد، $2 مساوی، $3 باخت"],
  ["{n} won", "$1 برد"],
  ["{n} drawn", "$1 مساوی"], ["Since {d}: ", "از ⁦$1⁩: "],
  ["{n} draw", "$1 مساوی"],
  ["{n} lost", "$1 باخت"],
  ["Last {n} games", "$1 بازی آخر"],
  ["{n} openings", "$1 گشایش"],
  ["{n} line[s]", "$1 ادامه"],
  ["{n} line[s], {n} learned", "$1 ادامه، $2 یاد گرفته"],
  ["Learn the next {n} lines", "یاد گرفتن $1 ادامهٔ بعدی"],
  ["{n} games. Bars: White wins, draws, Black wins.", "$1 بازی. نوارها: برد سفید، مساوی، برد سیاه."],
  ["{n} lines, {n} games", "$1 ادامه، $2 بازی"],
  ["{n} files", "$1 فایل"],
  ["Repeat {n} due endgame[s]", "تکرار $1 آخربازی که نوبتشان است"],
  ["{s} is stalemate: a draw.", "$1 پات می‌کند: مساوی."],
  ["{s} gives the win away. It is a draw now.", "$1 برد را از دست می‌دهد. حالا مساوی است."],
  ["{s} loses.", "$1 می‌بازد."],
  ["Best is {s}.", "بهترین حرکت $1 است."],
  ["Mate in {n} with best play.", "با بهترین بازی، مات در $1 حرکت."],
  ["{n} move[s] to the next step with best play.", "با بهترین بازی، $1 حرکت تا قدم بعدی."],
  ["{N}{s} turned a win into a draw.", "$1$2 برد را به مساوی تبدیل کرد."],
  ["{N}{s} turned a win into a loss.", "$1$2 برد را به باخت تبدیل کرد."],
  ["{N}{s} turned a draw into a loss.", "$1$2 مساوی را به باخت تبدیل کرد."],
  ["Lichess: {n} games there, {n} here", "Lichess: $1 بازی آنجا، $2 بازی اینجا"],
  ["chess.com: {n} games there, {n} here", "chess.com: $1 بازی آنجا، $2 بازی اینجا"],
  // report and openings
  ["It happened {n} times and took {n}% of all the winning chances your mistakes cost you.", "$1 بار پیش آمده و $2٪ از کل شانس بردی را که با اشتباه‌ها از دست دادی، گرفته است."],
  ["{n} game[s] [are][is] left out: your side is not known.", "$1 بازی حساب نشد: معلوم نیست کدام طرف بودی."],
  ["{n} in 100 moves ({n} played)", "$1 تا در ۱۰۰ حرکت (از $2 حرکت)"],
  ["{n} time[s]", "$1 بار"],
  ["Most mistakes per move come in the {w}: {n} in 100 moves, against {n} in the {w}.", "بیشترین اشتباه در $1 است: $2 تا در ۱۰۰ حرکت، در برابر $3 تا در $4."],
  ["Haste costs you: {n} in 100 moves played within 5 seconds are mistakes, against {n} in 100 slower ones.", "عجله به ضررت است: از هر ۱۰۰ حرکتی که زیر ۵ ثانیه بازی کردی $1 تا اشتباه بوده، در برابر $2 تا در حرکت‌های آرام‌تر."],
  ["Haste is not the problem: {n} in 100 moves played within 5 seconds are mistakes, against {n} in 100 slower ones. You often think longest where it is hardest.", "مشکل از عجله نیست: از هر ۱۰۰ حرکت زیر ۵ ثانیه $1 تا اشتباه بوده، در برابر $2 تا در حرکت‌های آرام‌تر. معمولاً جاهای سخت‌تر را بیشتر فکر می‌کنی."],
  ["You play more accurately as {c}: {n}% against {n}%.", "با $1 دقیق‌تر بازی می‌کنی: $2٪ در برابر $3٪."],
  ["Your accuracy went up: from {n}% in the first half of these games to {n}% in the second.", "دقتت بهتر شده: از $1٪ در نیمهٔ اول این بازی‌ها به $2٪ در نیمهٔ دوم."],
  ["Your accuracy went down: from {n}% in the first half of these games to {n}% in the second.", "دقتت پایین آمده: از $1٪ در نیمهٔ اول این بازی‌ها به $2٪ در نیمهٔ دوم."],
  ["{n} of {n} lessons learned", "$1 از $2 درس یاد گرفته شد"],
  ["Repeat {n} due lesson[s]", "تکرار $1 درسی که نوبتشان است"],
  ["My own mistakes here ({n})", "اشتباه‌های خودم در این بخش ($1)"],
  ["{n} of {n} lines learned", "$1 از $2 ادامه یاد گرفته شد"],
  ["In {n} of your games", "در $1 بازی تو"],
  ["Repeat {n} due line[s]", "تکرار $1 ادامه‌ای که نوبتشان است"],
  ["You played {N}{s}, the line has {x}.", "تو $1$2 زدی، ولی در این گشایش $3 است."],
  ["Your opponent left the line with {N}{s}.", "حریف با $1$2 از گشایش خارج شد."],
  ["The line plays {s}.", "حرکت این گشایش $1 است."],
  ["Play {s}.", "$1 را بازی کن."],
  ["Line {n}", "ادامهٔ $1"],
  ["A line needs {n} to {n} moves.", "هر ادامه باید $1 تا $2 حرکت داشته باشد."],
  // composite texts
  ["Analysing {x} vs {x}, {n} more waiting", "در حال تحلیل $1 مقابل $2، $3 بازی دیگر در صف"], ["Analysing {x} vs {x}", "در حال تحلیل $1 مقابل $2"], ["{n} waiting", "$1 بازی در صف"],
  ["{x} vs {x} could not be shown.", "$1 مقابل $2 نمایش داده نشد."], ["Delete {x} vs {x}, with its saved mistakes and notes?", "بازی $1 مقابل $2 با اشتباهات و یادداشت‌هایش حذف شود؟"], ["Delete {x} vs {x}", "حذف $1 مقابل $2"], ["Review {x} vs {x}", "مرور $1 مقابل $2"],
  ["{n} move[s]", "$1 حرکت"], ["{n} game[s]", "$1 بازی"], ["{n} points", "$1 امتیاز"], ["{x} (you)", "$1 (تو)"], ["{x}: accuracy", "دقت $1"], ["{n} inaccuracy", "$1 بی‌دقتی"], ["{n} inaccuracies", "$1 بی‌دقتی"], ["{n} mistake[s]", "$1 اشتباه"], ["{n} blunder[s]", "$1 بلاندر"],
  ["{n} games added.", "$1 بازی اضافه شد."], ["{n} new game[s] added.", "$1 بازی جدید اضافه شد."], ["{n}% accuracy", "دقت $1%"], ["{n} moment[s] to look at", "$1 لحظه برای بررسی"], ["Evaluation {e} → {e}", "ارزیابی از $1 به $2"], ["Evaluation {e}", "ارزیابی $1"],
  ["Show more ({n} left)", "نمایش بیشتر ($1 تای دیگر)"], ["{x} played this · {x} vs {x} {d}", "بازی $1 · $2 مقابل $3 · $4"], ["{x} played this · {x} vs {x} ", "بازی $1 · $2 مقابل $3"], ["{x} played {N}{s} here, against {x}.", "$1 اینجا مقابل $4 حرکت $2$3 را بازی کرد."],
  ["Open {*}", "باز کردن: $1"], ["Your level: {n}. {n} of {n} solved.", "سطح تو: $1. از $3 پازل $2 تا حل شده."], ["Your level: {n}", "سطح تو: $1"], ["Rating {n}", "ریتینگ $1"], ["About {n}", "حدود $1"], ["Solve puzzle rated {n}", "حل پازل با ریتینگ $1"],
  ["Why {s} was wrong", "چرا $1 غلط بود"], ["After {s}", "بعد از $1"], ["{s} is good too, but there is something even stronger.", "$1 هم خوب است، ولی حرکت قوی‌تری هم هست."], ["{s} is not good enough here.", "$1 اینجا به اندازهٔ کافی خوب نیست."], ["Right: {s} is good too.", "درست: $1 هم خوب است."], ["Stockfish's first choice is {s}.", "انتخاب اول Stockfish حرکت $1 است."],
  ["{n} of {n} right at the first try", "$1 از $2 در اولین تلاش درست"], ["{n} of {n}", "$1 از $2"], ["Best: {n}", "رکورد: $1"], ["{n} solved", "$1 پازل حل شد"], ["{d}: {n} of {n} solved", "$1: $2 از $3 حل شد"], ["Best move: {s}", "بهترین حرکت: $1"], ["{c} is slightly better", "$1 کمی بهتر است"], ["{c} is clearly better", "$1 به‌وضوح بهتر است"], ["{c} is winning", "$1 برنده است"], ["White's winning chances: {n}%", "شانس برد سفید: $1%"],
  ["Stockfish, {*}", "Stockfish، $1"], ["Bonus: +{n} seconds", "جایزه: +$1 ثانیه"], ["Bonus: +{n}", "جایزه: +$1"], ["You finished first, with {n} points", "اول شدی، با $1 امتیاز"], ["You finished second, with {n} points", "دوم شدی، با $1 امتیاز"], ["You finished third, with {n} points", "سوم شدی، با $1 امتیاز"], ["You finished last, with {n} points", "آخر شدی، با $1 امتیاز"], ["Thought for {x}.", "زمان فکر: $1"], ["Solved in {x}.", "در $1 حل شد."], ["Time: {x}", "زمان: $1"], ["{c} ran out of time", "وقت $1 تمام شد"], ["Best move.", "بهترین حرکت."], ["Good move.", "حرکت خوب."], ["The engine slightly prefers {s}.", "موتور $1 را کمی بهتر می‌داند."],
  ["In use: {x}", "در حال استفاده: $1"], ["{n} game[s] and {n} saved mistake[s], with your notes.", "$1 بازی و $2 اشتباه ذخیره‌شده، همراه یادداشت‌هایت."], ["{n} MB of {n} MB", "$1 از $2 مگابایت"], ["{n} KB of {n} MB", "$1 کیلوبایت از $2 مگابایت"], ["{n} MB", "$1 مگابایت"], ["{n} KB", "$1 کیلوبایت"],
  // why the reply works
  ["{s} promotes a pawn.", "$1 پیاده را ارتقا می‌دهد."],
  ["{s} takes {c}'s {k} on {q} for free: nothing can recapture.", "$1 $3~ $2 در $4 را مجانی می‌زند و هیچ مهره‌ای نمی‌تواند پس بزند."],
  ["{s} takes {c}'s {k} on {q} with a less valuable piece ({k}), so even a recapture loses material.", "$1 $3~ $2 در $4 را با مهره‌ای کم‌ارزش‌تر ($5) می‌زند؛ پس حتی با پس زدن هم ضرر می‌ماند."],
  ["{s} takes {c}'s {k} on {q}, and {c} has no good way to take back.", "$1 $3~ $2 در $4 را می‌زند و $5 راه خوبی برای پس زدن ندارد."],
  ["{s} forks {p} and {p}; they cannot both be saved.", "$1 چنگال می‌زند: هم‌زمان به $2 و $3 حمله می‌کند و نمی‌شود هر دو را نجات داد."],
  ["{s} uncovers an attack from {p} on {p}.", "$1 راه حملهٔ $2 به $3 را باز می‌کند."], ["{s} attacks {p}; when it moves, {p} behind it falls.", "$1 به $2 حمله می‌کند؛ وقتی کنار برود، $3 پشت سرش از دست می‌رود."],
  ["{s} pins {p} against {p}, and the pinned piece is lost.", "$1 $2 را جلوی $3 آچمز می‌کند و مهرهٔ آچمز از دست می‌رود."], ["{p} is pinned to its king, and {s} takes advantage of that.", "$1 جلوی شاه خودش آچمز است و $2 از همین استفاده می‌کند."],
  ["{s} removes the {k} that was defending {p}.", "$1 مدافعِ $3 را از بین می‌برد (مدافع: $2)."], ["{s} traps {p}: it has no safe square.", "$1 $2 را گیر می‌اندازد: هیچ خانهٔ امنی ندارد."], ["{s} attacks {p}, which is lost in the main line.", "$1 به $2 حمله می‌کند و این مهره در ادامهٔ اصلی از دست می‌رود."],
  ["After {s} {s}, {*}", "بعد از $1 $2، $3"], ["{s} starts a sequence in which {c} loses {p}.", "$1 شروع یک رشته حرکت است که در آن $2 $3 را از دست می‌دهد."], ["{s} starts a sequence of moves that wins {a}.", "$1 شروع یک رشته حرکت است که $2 می‌برد."],
  ["The {k} moved to a square {c} already controls.", "$1 به خانه‌ای رفت که $2 از قبل زیر نظر دارد."], ["The {k} was defending {p}, and this move leaves it.", "$1 از $2 دفاع می‌کرد و با این حرکت رهایش می‌کند."], ["Moving the {k} opened the line towards {p}.", "حرکت $1 راه رسیدن به $2 را باز کرد."],
  ["{p} was already under attack, and this move does not deal with it.", "به $1 از قبل حمله شده بود و این حرکت فکری به حالش نمی‌کند."], ["It is attacked {m} and not defended.", "$1 مهره به آن حمله می‌کند و هیچ مهره‌ای از آن دفاع نمی‌کند."], ["It is attacked {m} and defended {m}.", "$1 مهره به آن حمله می‌کند و $2 مهره از آن دفاع می‌کند."],
  ["{c} gives up the right to castle.", "$1 حق قلعه رفتن را از دست می‌دهد."], ["It creates doubled pawns on the {f}-file.", "در ستون $1 پیادهٔ دوبله درست می‌کند."],
  ["{s} forces mate in {n}.", "$1 در $2 حرکت مات اجباری می‌دهد."], ["{s} was better.", "$1 بهتر بود."], ["{s} was better, although {c} is still {t}.", "$1 بهتر بود، هرچند $2 باز هم $3 است."], ["{s} was better: it keeps {c} {t}.", "$1 بهتر بود: $2 همچنان $3 می‌ماند."], ["{s} was better and keeps the game roughly equal.", "$1 بهتر بود و بازی را تقریباً برابر نگه می‌دارد."],
  ["{s} was the move to find.", "حرکتی که باید پیدا می‌کردی $1 بود."], ["{c} now has mate in {n}, starting with {s}.", "$1 حالا در $2 حرکت مات می‌کند و با $3 شروع می‌شود."], ["{c} had mate in {n}, starting with {s}.", "$1 در $2 حرکت مات داشت که با $3 شروع می‌شد."], ["{c} goes from {t} to {t}.", "وضعیت $1 از «$2» به «$3» می‌رسد."],
  // titles
  ["{s} allows a forced mate", "$1 اجازهٔ مات اجباری می‌دهد"], ["{s} misses a forced mate", "$1 مات اجباری را نمی‌بیند"], ["{s} loses {a}", "با $1 $2 از دست می‌رود"], ["{s} misses a chance to win {a}", "$1 فرصت بردن $2 را از دست می‌دهد"], ["{s} weakens the position", "$1 موقعیت را ضعیف می‌کند"],
  ["{s} leaves the king in the centre", "$1 شاه را در مرکز رها می‌کند"], ["{s} lets the king come under fire", "$1 شاه را زیر آتش می‌گذارد"], ["{s} lets the attack fade", "$1 حمله را از نفس می‌اندازد"], ["{s} loses time in development", "$1 در گسترش مهره‌ها وقت تلف می‌کند"], ["{s} gives up piece activity", "$1 فعالیت مهره‌ها را کم می‌کند"],
  ["{s} damages the pawn structure", "$1 ساختار پیاده‌ها را خراب می‌کند"], ["{s} gives up the centre", "$1 مرکز را واگذار می‌کند"], ["{s} leaves the rooks less active", "$1 رخ‌ها را کم‌تحرک می‌گذارد"],
  // comparing two lines
  ["In the better line {c} gets castled within {n} move[s].", "در ادامهٔ بهتر، $1 ظرف $2 حرکت قلعه می‌رود."], ["{c}'s king ends up under more pressure: {n} enemy piece[s] aim[s] at the squares around it, against {n} in the better line.", "شاه $1 زیر فشار بیشتری می‌رود: $2 مهرهٔ حریف خانه‌های دورش را نشانه گرفته‌اند، در برابر $3 مهره در ادامهٔ بهتر."],
  ["In the better line {n} piece[s] of {c} would aim at {c}'s king.", "در ادامهٔ بهتر، $1 مهرهٔ $2 شاه $3 را نشانه می‌گرفت."], ["Here it is only {n}.", "اینجا فقط $1 مهره."],
  ["{c} still has {n} knight or bishop on the back rank, against {n} in the better line.", "$1 هنوز $2 اسب یا فیل در ردیف آخر دارد، در برابر $3 در ادامهٔ بهتر."], ["{c} still has {n} knights and bishops on the back rank, against {n} in the better line.", "$1 هنوز $2 اسب و فیل در ردیف آخر دارد، در برابر $3 در ادامهٔ بهتر."],
  ["{c} gets to develop freely: {n} minor piece[s] left at home, against {n} in the better line.", "$1 راحت مهره‌هایش را گسترش می‌دهد: $2 اسب یا فیل در خانه مانده، در برابر $3 در ادامهٔ بهتر."],
  ["{c}'s pieces become more passive: they reach {n} safe squares, against {n} in the better line.", "مهره‌های $1 کم‌تحرک‌تر می‌شوند: به $2 خانهٔ امن می‌رسند، در برابر $3 خانه در ادامهٔ بهتر."], ["{c}'s pieces become more active: they reach {n} safe squares, against {n} in the better line.", "مهره‌های $1 فعال‌تر می‌شوند: به $2 خانهٔ امن می‌رسند، در برابر $3 خانه در ادامهٔ بهتر."],
  ["{c} is left with an isolated pawn on {q}: no neighbouring pawn can ever defend it.", "برای $1 یک پیادهٔ منزوی در $2 می‌ماند: هیچ پیادهٔ کناری دیگر نمی‌تواند از آن دفاع کند."], ["{c} gets doubled pawns on the {f}-file, which cannot protect each other.", "$1 در ستون $2 پیادهٔ دوبله پیدا می‌کند که نمی‌توانند از هم دفاع کنند."],
  ["{c} gets the better grip on the four central squares (d4, e4, d5, e5).", "$1 چهار خانهٔ مرکزی (d4 و e4 و d5 و e5) را بهتر در اختیار می‌گیرد."], ["The better line keeps {c}'s pawns and pieces fighting for them.", "در ادامهٔ بهتر، پیاده‌ها و مهره‌های $1 هم برای آن‌ها می‌جنگند."],
  ["The better line puts a {c} rook on a file without {c} pawns, where it can work.", "در ادامهٔ بهتر، یک رخ $1 به ستونی بدون پیادهٔ $2 می‌رود و آنجا به کار می‌آید."], ["{c} gets a rook onto a file with no {c} pawns in its way.", "$1 رخش را به ستونی می‌برد که پیادهٔ $2 سر راهش نیست."],
  // what a move does
  ["{c} has no legal move, so the game is a draw.", "$1 حرکت مجازی ندارد، پس بازی مساوی است."], ["Moving the {k} uncovers a check from {p}.", "حرکت $1 راه کیش $2 را باز می‌کند."], ["Attacks the king on {q}.", "به شاه در $1 کیش می‌دهد."], ["Attacks {P} at the same time.", "هم‌زمان به $1 حمله می‌کند."], ["Threatens to win {p}.", "تهدید می‌کند $1 را ببرد."],
  ["{p} is pinned to its king and cannot leave the line.", "$1 جلوی شاهش آچمز است و نمی‌تواند از خط بیرون برود."], ["{p} is pinned: if it moves, {p} is lost.", "$1 آچمز است: اگر حرکت کند، $2 از دست می‌رود."], ["Attacks {p}; when it moves, {p} behind it is exposed.", "به $1 حمله می‌کند؛ وقتی کنار برود، $2 پشت سرش بی‌پناه می‌شود."],
  ["Opens the line from {p} to {p}.", "راه $1 به $2 را باز می‌کند."], ["Takes back the {k}.", "$1 را پس می‌زند."], ["Takes the {k}; {n} point[s] up in this exchange.", "$1 را می‌زند؛ در این تعویض $2 امتیاز جلو می‌افتد."], ["Takes the {k} in an even exchange.", "$1 را در تعویضی برابر می‌زند."],
  ["{p} can now be won by {c}.", "حالا $2 می‌تواند $1 را ببرد."], ["Offers {p} for something better.", "$1 را برای چیزی بهتر پیشکش می‌کند."], ["The pawn becomes a {k}.", "پیاده به $1 تبدیل می‌شود."], ["Brings the {k} into the game.", "$1 را وارد بازی می‌کند."], ["The {k} blocks the check.", "$1 جلوی کیش را می‌گیرد."],
  ["Moves the {k} out of danger.", "$1 را از خطر دور می‌کند."], ["Protects {p}, which was under attack.", "از $1 که زیر حمله بود دفاع می‌کند."],
  // what a quiet move does
  ["Blocks the line from {p} to {p}.", "راه $1 به $2 را می‌بندد."], ["Challenges {p}.", "$1 را به چالش می‌کشد."], ["Puts the rook on the open {f}-file.", "رخ را به ستون باز $1 می‌برد."], ["Puts the rook on the half-open {f}-file.", "رخ را به ستون نیمه‌باز $1 می‌برد."],
  ["Adds pressure on {p}.", "به $1 فشار می‌آورد."], ["Supports {p}.", "از $1 پشتیبانی می‌کند."], ["Opens the way for {p}.", "راه را برای $1 باز می‌کند."], ["Takes control of {q} and {q}.", "خانه‌های $1 و $2 را کنترل می‌کند."], ["Takes control of {q}.", "خانهٔ $1 را کنترل می‌کند."],
  ["Improves the {k}: from {q} it reaches {n} squares instead of {n}.", "جای $1 را بهتر می‌کند: از $2 به $3 خانه می‌رسد، به‌جای $4."], ["Brings the {k} back to {q}.", "$1 را به $2 برمی‌گرداند."], ["Moves the {k} to {q}.", "$1 را به $2 می‌برد."],
  // messages from the server
  ["Lichess answered with an error ({n}).", "Lichess با خطای $1 جواب داد."], ["chess.com answered with an error ({n}).", "سایت chess.com با خطای $1 جواب داد."], ["That file has {n} games; import at most {n} at a time.", "این فایل $1 بازی دارد؛ هر بار حداکثر $2 بازی وارد کن."], ["Enter the full address of the file, for example {x}", "آدرس کامل فایل را وارد کن، مثلاً $1"], ["Download failed: {x}", "دانلود انجام نشد: $1"],
  ["The database could not be used: {x}", "دیتابیس قابل استفاده نبود: $1"], ["That database could not be opened: {x}", "این دیتابیس باز نشد: $1"], ["Something went wrong: {x}", "مشکلی پیش آمد: $1"],
  // loose ones, after everything more exact
  ["{x} vs {x}", "$1 مقابل $2"], ["{x} played", "حرکت $1"],
];
const FA_AMOUNT = { "a pawn": "یک پیاده", "about two pawns' worth of material": "حدود دو پیاده", "about a minor piece (3 points)": "حدود یک سوار سبک (۳ امتیاز)", "about a rook (5 points)": "حدود یک رخ (۵ امتیاز)", "about a queen (9 points)": "حدود یک وزیر (۹ امتیاز)" };
const FA_STATE = { winning: "برنده", better: "بهتر", "roughly equal": "تقریباً برابر", worse: "بدتر", losing: "بازنده" };
const SAN = "(?:O-O-O|O-O|[KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=[QRBN])?)[+#]?";
const PIECE = "[Tt]he (?:king|queen|rook|bishop|knight|pawn) on [a-h][1-8]";
const bound = (w) => (w.endsWith("پیاده") ? w + "ٔ" : w); // before a following word: پیادهٔ
const pieceAt = (t) => { const [, k, , q] = t.split(" "); return `${bound(FA[k])} ${q}`; };
const ltr = (t) => `\u2066${t}\u2069`;
const KINDS = {
  s: [SAN], c: ["White|Black", (t) => FA[t]], k: ["king|queen|rook|bishop|knight|pawn", (t) => FA[t]], p: [PIECE, pieceAt],
  P: [`${PIECE}(?: and ${PIECE})*`, (t) => t.split(" and ").map(pieceAt).join(" و ")], q: ["[a-h][1-8]"], f: ["[a-h]"], n: ["\\d+(?:\\.\\d+)?"], N: ["\\d+(?:\\.|…) "], d: ["\\d{4}[-\\d]*"],
  m: ["once|twice|\\d+ times", (t) => ({ once: "یک", twice: "دو" })[t] || parseInt(t, 10)], a: ["a pawn|about [^:;]+", (t) => FA_AMOUNT[t] || t.replace(/about (\d+) points of material/, "حدود $1 امتیاز مهره")],
  w: ["opening|middlegame|endgame", (t) => FA[t[0].toUpperCase() + t.slice(1)]],
  t: ["winning|better|roughly equal|worse|losing", (t) => FA_STATE[t]], e: ["[+-]?\\d+\\.\\d|[+-]?M\\d+|#", ltr], x: [".+?", (t) => t], "*": [".+", (t) => tr(t)],
};
const COACH = Object.hasOwn(COACHES, document.documentElement.dataset.tone) ? document.documentElement.dataset.tone : "easy"; // who explains, see coaches.js
const EASY = COACH !== "exact";
const oneOf = (list) => (Array.isArray(list) ? list[Math.floor(Math.random() * list.length)] : list);
// Later texts replace earlier ones; of the sentences the first match counts.
const VOICE_TEXTS = { exact: [], teen: [...EASY_TEXTS, ...TEEN_TEXTS], easy: [...EASY_TEXTS.map(([from, en, fa]) => [from, en, spoken(fa)]), ...GRUMPY_TEXTS] }[COACH];
const VOICE_SENTENCES = { exact: [], teen: [...TEEN_SENTENCES, ...EASY_SENTENCES], easy: [...GRUMPY_SENTENCES, ...EASY_SENTENCES.map(([from, en, fa]) => [from, en, spoken(fa)])] }[COACH];
const compile = ([from, to]) => {
  const kinds = [];
  const source = from.split(/(\{.\}|\[.+?\])/).map((part) => {
    if (/^\{.\}$/.test(part)) { kinds.push(KINDS[part[1]]); return `(${KINDS[part[1]][0]})`; }
    if (/^\[.+\]$/.test(part)) return `(?:${part.slice(1, -1)})?`;
    return part.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }).join("");
  return [new RegExp(`^${source}$`), kinds, to];
};
const RULES = [...VOICE_SENTENCES.map(([from, , fa]) => [from, fa]), ...FA_SENTENCES].map(compile);
for (const [text, , fa] of VOICE_TEXTS) FA[text] = fa;
const PLAIN = new Map(VOICE_TEXTS), PLAIN_RULES = RTL ? [] : VOICE_SENTENCES.map(compile);
/** Everyday English. Anything without an everyday version stays as it is. */
function plainly(text) {
  if (PLAIN.has(text)) return PLAIN.get(text);
  let m;
  for (const [rule, kinds, to] of PLAIN_RULES) if ((m = rule.exec(text))) {
    const out = oneOf(to).replace(/\$(\d)/g, (_, i) => (kinds[i - 1] === KINDS.p || kinds[i - 1] === KINDS.P ? m[i][0].toLowerCase() + m[i].slice(1) : m[i]));
    return out.startsWith("the ") ? "T" + out.slice(1) : out;
  }
  if ((m = /^After (\S+) (\S+), (.+)$/.exec(text))) return `After ${m[1]} ${m[2]}, ${plainly(m[3])}`;
  if ((m = new RegExp(`^(\\d+(?:\\.|…) )(${SAN} .+)$`).exec(text))) return m[1] + plainly(m[2]);
  const parts = text.split(SENTENCES);
  return parts.length > 1 ? parts.map(plainly).join(" ") : text;
}
const SENTENCES = /(?<=[^\s\d][.?!]|[a-h][1-8][.?!]) (?=[A-Za-z])/;
const seen = new Map(), untranslated = new Set(); // the second one is for checking that nothing was forgotten
/** This text in the chosen language. */
function tr(text) {
  if (!(RTL || EASY) || typeof text !== "string" || !/[A-Za-z]/.test(text) || /[\u0600-\u06ff]/.test(text)) return text;
  if (!seen.has(text)) seen.set(text, RTL ? persian(text) : plainly(text));
  return seen.get(text);
}
function persian(text) {
  const low = text[0].toLowerCase() + text.slice(1);
  if (Object.hasOwn(FA, text)) return FA[text];
  if (Object.hasOwn(FA, low)) return FA[low];
  let m = /^(\?\?|\?!|\?) (.+)$/.exec(text); // a badge
  if (m && FA[m[2]]) return `${FA[m[2]]} ${ltr(m[1])}`;
  for (const [rule, kinds, to] of RULES) if ((m = rule.exec(text)))
    return oneOf(to).replace(/\$(\d)(~?)/g, (_, i, link) => { const t = String(kinds[i - 1][1] ? kinds[i - 1][1](m[i]) : m[i]); return link ? bound(t) : t; });
  if ((m = /^(\d+(?:\.|…) )(.+)$/.exec(text)) && !new RegExp(`^${SAN}$`).test(m[2])) { // "18… c5 loses a pawn": the number stays with its move
    const move = new RegExp(`^${SAN}`).exec(m[2]), rest = tr(m[2]);
    return move ? rest.replace(move[0], () => m[1] + move[0]) : m[1] + rest;
  }
  const parts = text.split(SENTENCES);
  if (parts.length > 1) return parts.map(tr).join(" ");
  if (/[A-Za-z]{3}/.test(text)) untranslated.add(text);
  return text;
}
/** Keep moves readable inside Persian text: 18… ♝xf6+ runs left to right. */
const MOVES = new RegExp(`(?<![A-Za-z0-9])(?:\\d+(?:\\.{1,3}|…) ?)?${SAN}(?:\\?\\?|\\?!|\\?)?(?![A-Za-z0-9])`, "g");
/** +1.1 and -1.1 keep their sign in front. */
const signed = (text) => (RTL ? text.replace(/(?<![\w.\u2066])[+-]\d[\d.]*(?![\w-])/g, "\u2066$&\u2069") : text);
const isolate = (text) => (RTL ? text.replace(MOVES, "\u2066$&\u2069") : text);
if (RTL) { // the texts already in the page
  document.title = "Chess Coach";
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) { const n = walk.currentNode, t = n.data.trim(); if (t && !n.parentElement.closest("script")) n.data = n.data.replace(t, () => tr(t)); }
  document.querySelectorAll("[title], [placeholder], [aria-label]").forEach((n) => ["title", "placeholder", "aria-label"].forEach((a) => { if (n.hasAttribute(a)) n.setAttribute(a, tr(n.getAttribute(a))); }));
}
