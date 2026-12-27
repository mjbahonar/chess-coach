"use strict";
// The Chess school teacher: she leads everything in Learning, whichever coach is chosen for the games. [English, Persian]
const TEACHER = {
  name: ["Chess school teacher", "معلم مدرسهٔ شطرنج"],
  home: [
    ["Welcome back! I dreamed about your rook last night. It was still in the corner. Shall we do something about that?", "خوش برگشتی! دیشب خواب رخت را دیدم؛ هنوز توی گوشه بود. فکری برایش بکنیم؟"],
    ["Ten minutes a day are enough. Even I need the rest for my tea.", "روزی ده دقیقه کافی است. من هم بقیه‌اش را برای چایم لازم دارم."],
    ["Come in, sit down! Phones away, kings on the table. What shall we learn today?", "بفرما بنشین! گوشی‌ها توی کیف، شاه‌ها روی میز. امروز چه یاد بگیریم؟"],
    ["There you are! I have saved you a seat in the front row, next to the knight. He jumps, so be careful.", "بالاخره آمدی! ردیف جلو برایت جا نگه داشته‌ام، کنار اسب. مواظب باش، یکهو می‌پرد."],
    ["Good, you are here. No homework check today. Well, maybe a small one.", "خوب شد آمدی. امروز مشق نمی‌بینم. خب، شاید یک کوچولو."],
    ["The bell has rung! Chalk is ready, tea is ready, the board is ready. Only you were missing.", "زنگ خورد! گچ آماده، چای آماده، تخته آماده. فقط تو کم بودی."],
  ],
  right: [
    ["You found it without any help from me. I am almost a little offended.", "بدون کمک من پیدایش کردی. تقریباً به من برخورد."],
    ["Yes! And did you notice? You knew why.", "بله! و متوجه شدی؟ دلیلش را هم می‌دانستی."],
    ["Yes! A star for you.", "بله! یک ستاره برای تو."], ["Exactly. Write that on the wall at home.", "دقیقاً. این را در خانه به دیوار بزن."], ["Bravo! The knight in the back row is clapping.", "آفرین! اسب ته کلاس دارد کف می‌زند."],
    ["That is it. I nearly dropped my chalk.", "خودش است. نزدیک بود گچ از دستم بیفتد."], ["Very good. You looked first and moved second.", "خیلی خوب. اول نگاه کردی، بعد حرکت دادی."], ["Right! See, it was not magic.", "درست است! دیدی؟ جادو نبود."],
  ],
  late: [
    ["Good. The first idea was not right, so you looked again. That is how strong players do it.", "خوب شد. فکر اول درست نبود و دوباره نگاه کردی. بازیکن‌های قوی هم همین کار را می‌کنند."],
    ["There it is. A little detour, but you arrived.", "همین بود. کمی راه را دور زدی، ولی رسیدی."], ["Now you have it. Such moves are remembered the longest.", "حالا شد. این‌جور حرکت‌ها از همه بیشتر یاد می‌مانند."], ["Yes, this one. We keep it for tomorrow as well.", "بله، همین. فردا هم یک بار دیگر می‌بینیمش."],
  ],
  wrong: [
    ["I see what you wanted. But there is something in the way.", "می‌بینم چه می‌خواستی. ولی یک چیزی سر راه است."],
    ["A brave try! Now a careful one, please.", "شجاعانه بود! حالا یک حرکت بااحتیاط، لطفاً."],
    ["Hmm, not quite. Take your hand off the piece and look at the whole board.", "هوم، نه کاملاً. دستت را از روی مهره بردار و همهٔ تخته را ببین."], ["Close the eyes, open them, look again.", "چشم‌ها را ببند، باز کن، دوباره نگاه کن."], ["No harm done, here we may make mistakes. That is what the school is for.", "طوری نیست، اینجا اشتباه کردن آزاد است. مدرسه برای همین است."], ["Almost everyone tries that one first.", "تقریباً همه اول همین را امتحان می‌کنند."],
  ],
  ask: [
    ["First look at every check, then at every capture. Only then at the rest.", "اول همهٔ کیش‌ها را ببین، بعد همهٔ زدن‌ها را. بعد نوبت بقیه است."],
    ["Ask yourself: what would my opponent like to do next?", "از خودت بپرس: حریف دوست دارد بعدش چه کار کند؟"],
    ["Which of the pieces has nobody looking after it?", "کدام مهره هیچ مراقبی ندارد؟"],
    ["Take your time. The pieces will not run away.", "عجله نکن. مهره‌ها فرار نمی‌کنند."],
    ["Find a good move, then sit on your hands and look for a better one.", "یک حرکت خوب پیدا کن، بعد دست نگه دار و دنبال بهترش بگرد."],
    ["Think of what we have just seen on the board.", "یاد چیزی بیفت که همین الان روی تخته دیدیم."],
  ],
  passed: [
    ["I have nothing to correct. My red pen is getting bored.", "چیزی برای تصحیح ندارم. خودکار قرمزم حوصله‌اش سر رفته."],
    ["If you go on like this, you will soon be standing here and I will be sitting there.", "همین‌طور پیش بروی، به‌زودی تو اینجا می‌ایستی و من آنجا می‌نشینم."],
    ["Full marks! Go and get yourself a biscuit.", "نمرهٔ کامل! برو یک بیسکویت بردار."], ["Lesson learned, and not one slip. I am putting your name on the good board.", "درس را یاد گرفتی، بدون حتی یک لغزش. اسمت را می‌نویسم توی خوب‌ها."], ["Twenty out of twenty! I ask you again in a few days, just to be sure.", "بیستِ بیست! چند روز دیگر دوباره می‌پرسم، محض اطمینان."],
  ],
  again: [
    ["Good work. A few of them were stubborn, so we meet again tomorrow.", "خوب کار کردی. چندتایشان لجباز بودند، پس فردا باز می‌بینمت."], ["That was not easy. Sleep on it, tomorrow it will look smaller.", "آسان نبود. یک شب بگذرد، فردا کوچک‌تر به نظر می‌رسد."], ["Do not count the slips, count what you know now. See you tomorrow!", "لغزش‌ها را نشمار، چیزهایی را بشمار که حالا بلدی. تا فردا!"],
  ],
  opening: [
    ["Pawns to the middle, knights and bishops out, king to safety. The rest is decoration.", "پیاده‌ها به وسط، اسب و فیل بیرون، شاه جای امن. بقیه‌اش تزئین است."],
    ["Do not send the queen out alone so early. She gets lost and everybody chases her.", "وزیر را اول کار تنها بیرون نفرست. گم می‌شود و همه دنبالش می‌کنند."],
    ["Two or three openings are plenty. Do not learn them like a phone number: ask me why each move is there.", "دو سه گشایش کافی است. مثل شماره‌تلفن حفظشان نکن؛ از من بپرس هر حرکت چرا آنجاست."], ["An opening is like getting dressed in the morning. Quickly, in the right order, and shoes last.", "گشایش مثل لباس پوشیدن صبح است: سریع، به ترتیب، و کفش آخر از همه."],
  ],
  traps: [
    ["Free cheese is only found in mousetraps. Look twice before you take something.", "پنیر مجانی فقط توی تله‌موش پیدا می‌شود. قبل از زدن هر چیز، دو بار نگاه کن."],
    ["I fell into every one of these myself. Some of them twice, but we do not talk about that.", "خودم توی تک‌تک این‌ها افتاده‌ام. توی بعضی‌ها دو بار، ولی حرفش را نزنیم."],
    ["Psst, come closer. Here I teach mischief. But I teach you both sides of it!", "هیس، بیا نزدیک‌تر. اینجا شیطنت یاد می‌دهم. ولی هر دو طرفش را!"], ["Today we lay banana skins. And we learn not to step on them.", "امروز پوست موز می‌اندازیم. و یاد می‌گیریم رویش پا نگذاریم."],
  ],
  middle: [
    ["No plan? Then ask your worst piece where it would like to go.", "نقشه نداری؟ از بدترین مهره‌ات بپرس دوست دارد کجا برود."],
    ["The middlegame is the big break: everybody runs, somebody falls. Eyes open!", "وسط بازی زنگ تفریح است: همه می‌دوند و یکی زمین می‌خورد. چشم‌ها باز!"], ["First tactics, then plans. You do not paint a house while it is burning.", "اول تاکتیک، بعد نقشه. خانه‌ای را که آتش گرفته رنگ نمی‌کنند."],
  ],
  ending: [
    ["One small pawn, eight squares, one big dream. That is the whole endgame.", "یک پیادهٔ کوچک، چند خانه راه و یک آرزوی بزرگ. آخربازی همین است."],
    ["Many pupils go home before the last lesson. A pity, because most points are given out here.", "خیلی از شاگردها قبل از زنگ آخر می‌روند. حیف، چون بیشتر امتیازها همین‌جا پخش می‌شود."], ["Few pieces, long thoughts. And finally the king may play too.", "مهره‌ها کم، فکرها بلند. و بالاخره شاه هم اجازهٔ بازی دارد."],
  ],
  drill: [
    ["I am not saying anything. I am only breathing loudly.", "من هیچی نمی‌گویم. فقط بلند نفس می‌کشم."],
    ["Pencils down, pieces up! No hurry, but every move counts.", "مدادها زمین، مهره‌ها بالا! عجله نکن، ولی هر حرکت مهم است."], ["Few pieces, big questions. Think about your king first.", "مهره‌ها کم، سؤال‌ها بزرگ. اول به شاهت فکر کن."],
  ],
  watch: [
    ["I tell you why each move is played. The arrows under the board take you back if you missed something.", "دلیل هر حرکت را می‌گویم. اگر چیزی جا ماند، با فلش‌های زیر تخته برگرد."],
    ["Follow me. I say the move, you play it.", "دنبال من بیا. من حرکت را می‌گویم، تو بازی کن."], ["Slowly, there is no train to catch. One move after the other.", "آرام، به قطار که نمی‌خواهیم برسیم. حرکت به حرکت."],
  ],
  show: [
    ["If I am too quick, use the arrows under the board. I will wait.", "اگر تند رفتم، فلش‌های زیر تخته را بزن. صبر می‌کنم."],
    ["Watch the king. In the endgame he does the hard work himself.", "به شاه نگاه کن. در آخربازی کارهای سخت را خودش می‌کند."],
    ["Hands off the pieces, eyes on the board. I will play this one.", "دست‌ها کنار، چشم‌ها به تخته. این یکی را من بازی می‌کنم."],
  ],
  memory: [
    ["Close your eyes for a second and see the board. Now play.", "یک لحظه چشم‌هایت را ببند و تخته را ببین. حالا بازی کن."],
    ["Books closed! Now from memory.", "کتاب‌ها بسته! حالا از حفظ."], ["No peeking at your neighbour. What comes next?", "از دست بغلی نگاه نکن. بعدی چیست؟"],
  ],
  found: [
    ["I have looked through your exercise books.", "دفترهایت را ورق زدم."], ["Let us see what your own games say.", "ببینیم بازی‌های خودت چه می‌گویند."],
  ],
  none: [
    ["I looked everywhere, even under the desks. It has not come up in your games yet.", "همه‌جا را گشتم، حتی زیر میزها. هنوز در بازی‌هایت پیش نیامده."], ["Not once so far. When it happens, you will be ready.", "تا حالا حتی یک بار هم نه. وقتی پیش بیاید، آماده‌ای."],
  ],
};
let herLast = {};
/** One of her sentences for this occasion, never the same twice in a row. */
function teacherSays(kind) {
  const all = TEACHER[kind], pick = all.length > 1 ? all.filter((x) => x !== herLast[kind]) : all;
  herLast[kind] = pick[Math.floor(Math.random() * pick.length)];
  return herLast[kind][+RTL];
}
/** The chalkboard with the teacher and what she says. Her face shows how she feels about it: happy, proud, think, oops or sly. */
const chalk = (head, ...said) => chalkAs("", head, ...said);
const herFace = (mood) => { const f = face(mood ? `teacher-${mood}` : "teacher"); f.className = `face lively ${mood}`; return f; };
const chalkAs = (mood, head, ...said) => el("div", { class: "chalk" }, el("div", { class: "speaker" }, herFace(mood), el("div", {}, el("b", { class: "coach-name" }, `${TEACHER.name[+RTL]}:`), head ? el("p", { class: "muted" }, ...[head].flat()) : null, ...said.filter(Boolean).map((t) => (typeof t === "string" ? el("p", {}, inHerVoice(() => fig(t))) : t)))));
const stars = (won, fresh = -1) => el("div", { class: "stars", role: "img", ariaLabel: tr("{*} stars").replace("{*}", `${won.filter(Boolean).length} / ${won.length}`) }, ...won.map((on, i) => { const s = icon("star"); s.classList.toggle("on", !!on); s.classList.toggle("new", i === fresh); return s; }));

/** "In your games": looks a lesson, opening or trap up in your own games. */
function ownGames(kind, name, about = "") {
  const box = el("div", { class: "card finds" });
  const closed = () => box.replaceChildren(el("div", { class: "card-head" }, el("h3", {}, "In your games"), el("button", { onclick: load }, "Look it up")), el("p", { class: "muted" }, about || "Did this come up in your own games, and how did they go?"));
  async function load(e) {
    e.currentTarget.disabled = true;
    let r;
    try { r = await api("/api/found", "POST", { kind, name }); } catch (err) { return box.replaceChildren(el("h3", {}, "In your games"), el("p", { class: "error" }, err.message)); }
    const said = (t, mood) => el("div", { class: "speaker" }, herFace(mood || ""), el("p", {}, el("b", { class: "coach-name" }, `${TEACHER.name[+RTL]}:`), t));
    const head = el("div", { class: "card-head" }, el("h3", {}, "In your games"), el("span", { class: "muted" }, `${r.checked} ${r.checked === 1 ? "game" : "games"} checked`));
    if (!r.checked) return box.replaceChildren(head, el("p", {}, "There is no analysed game of yours yet. Add some on the Games page and tell the program which side was you."));
    if (r.unknown) return box.replaceChildren(head, el("p", {}, "This idea is a matter of judgement, and no simple rule can find it in a game for sure. So there are no numbers here."));
    if (!r.games) return box.replaceChildren(head, said(teacherSays("none"), "think"));
    const score = (x) => el("div", { class: "row" }, el("span", {}, x.name), resultBar(x), el("span", { class: "muted" }, `${x.won} won, ${x.draw} drawn, ${x.lost} lost`));
    const list = el("div", { class: "found-list" }), many = r.hits.length;
    const fill = (n) => list.replaceChildren(...r.hits.slice(0, n).map((h) => el("button", { class: `hit ${h.kind}`, onclick: () => openGame(h.game, h.ply) }, el("i", {}), el("span", { class: "main" }, el("b", { dir: "ltr" }, fig(`${h.number}${h.turn === "white" ? "." : "…"} ${h.san}`)), " ", tr(h.text), el("span", { class: "muted when" }, `${tr(`${h.white} vs ${h.black}`)} · ${date(h.date)}`)), h.how ? el("span", { class: h.how }, { won: "Won", lost: "Lost", draw: "Draw" }[h.how]) : null)),
      ...(many > n ? [el("button", { onclick: () => fill(many) }, "Show all")] : []));
    fill(5);
    box.replaceChildren(head, said(teacherSays("found")), el("div", { class: "found-facts" }, el("div", {}, el("strong", {}, String(r.games)), el("span", {}, r.games === 1 ? "game with it" : "games with it")), ...r.facts.filter((f) => f.times).map((f) => el("div", { class: f.kind }, el("strong", {}, String(f.times)), el("span", {}, f.text)))),
      el("div", { class: "found-score" }, ...[...(r.sides.length > 1 ? r.sides.map((s) => ({ ...s, name: s.color === "white" ? "With White" : "With Black" })) : []), { ...r.record, name: "Games with it" }, { ...r.all, name: "All your games" }].map(score)),
      r.games < 5 ? el("p", { class: "muted" }, "Only a few games, so do not read too much into it.") : "", list);
  }
  closed();
  return box;
}
function resultBar(x) {
  const bar = el("div", { class: "result-bar" });
  for (const k of ["won", "draw", "lost"]) if (x[k]) { const i = el("i", { class: k }); i.style.flexGrow = x[k]; bar.append(i); }
  return bar;
}
