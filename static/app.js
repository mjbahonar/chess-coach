"use strict";
const $ = (s) => document.querySelector(s);
const MARK = { inaccuracy: "?!", mistake: "?", blunder: "??" };
const LABEL = { brilliant: "Brilliant move", great: "Great move", best: "Best move", excellent: "Excellent move", good: "Good move", book: "Book move", inaccuracy: "Inaccuracy", mistake: "Mistake", blunder: "Blunder" };
// The finer grades in the summary of Review, best first: name, sign, what it means
const RANKS = [["brilliant", "Brilliant", "!!", "A sound sacrifice, and clearly better than any other move."], ["great", "Great", "!", "The one good move: everything else was much worse."],
  ["best", "Best", "★", "The move Stockfish would play."], ["excellent", "Excellent", "✓", "Almost as good as the best move."], ["good", "Good", "·", "A fine move, though there was a slightly better one."],
  ["book", "Book", "≡", "A known opening move."], ["inaccuracy", "Inaccuracies", "?!", "Gave away 5 to 10 points of winning chance."], ["mistake", "Mistakes", "?", "Gave away 10 to 15 points of winning chance."],
  ["blunder", "Blunders", "??", "Gave away more than 15 points of winning chance."]];
const PRAISE = { brilliant: "!!", great: "!" };
const rankOf = (p) => p.rank || p.cls;
const missBadge = () => el("span", { class: "badge miss", title: "Your opponent slipped, and this move did not use it." }, "✕ Miss");

// Colour family of each label; see .tag-* in style.css.
const HUE = {
  king: ["Checkmate", "Check", "Double check", "Discovered check", "Allowed mate", "Missed mate"],
  loss: ["Left hanging", "Hanging piece", "Lost material", "Unequal trade", "Trapped piece", "Removed defender"],
  fork: ["Fork", "Threat", "Strong reply"], pin: ["Pin", "Skewer"], line: ["Discovered attack", "Sacrifice", "King safety", "Lost initiative"],
  plan: ["Development", "Piece activity", "Pawn structure", "Centre control", "King activity"],
  gain: ["Defence", "Escape", "Wins material", "Promotion", "Passed pawn", "Missed tactic"],
};
const hueOf = (t) => Object.keys(HUE).find((k) => HUE[k].includes(t)) || "plain";
const badge = (cls) => el("span", { class: `badge ${cls}` }, `${MARK[cls]} ${LABEL[cls]}`);
const chip = (t, extra = {}) => el("span", { class: `chip tag-${hueOf(t)}`, ...extra }, t);

// Thin line icons, drawn on a 24 by 24 grid.
const ICON = {
  king: "M12 3v5M9.5 5h5M6.5 20h11M8 20l-2.5-7a3.5 3.5 0 0 1 6.5-2.5A3.5 3.5 0 0 1 18.5 13L16 20",
  bulb: "M9 18h6M10 21h4M12 3a6 6 0 0 0-3.8 10.600c.8.8 1.300 1.500 1.300 2.400h5c0-.9.5-1.600 1.300-2.400A6 6 0 0 0 12 3z",
  undo: "M9 14L4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3", flag: "M5 21V4h12l-2.500 4.500L17 13H5", chart: "M4 4v16h16M8 15l4-5 3 3 5-7",
  plus: "M12 5v14M5 12h14", play: "M7 4.500v15l12-7.500z", down: "M12 4v11M7 11l5 5 5-5M5 20h14", folder: "M3 6h6l2 2.500h10V19H3z",
  check: "M5 12.500l4.500 4.500L19 7", cross: "M6 6l12 12M18 6L6 18", next: "M5 12h14M13 6l6 6-6 6", back: "M19 12H5M11 6l-6 6 6 6",
  again: "M4 11a8 8 0 0 1 14-4.500L20 9M20 4v5h-5M20 13a8 8 0 0 1-14 4.500L4 15M4 20v-5h5", bin: "M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13M10 11v5M14 11v5",
  clock: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 8v4.500l3 2", target: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z",
  day: "M5 6h14v14H5zM5 10h14M9 3v4M15 3v4", trend: "M4 17l5-5 4 3 7-8M15 7h5v5", grid: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z",
  out: "M14 4h6v6M20 4l-9 9M18 14v6H4V6h6", copy: "M9 9h11v11H9zM5 15H4V4h11v1", stop: "M7 7h10v10H7z", file: "M6 3h8l4 4v14H6zM14 3v4h4",
  sound: "M4 9.500v5h3.500L12 19V5L7.500 9.500zM15.500 9a4 4 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11", mute: "M4 9.500v5h3.500L12 19V5L7.500 9.500zM16 10l4 4M20 10l-4 4",
  bolt: "M13 3L5 13.500h6L10 21l8-10.500h-6z", share: "M12 15V4M8 7.500L12 3.500l4 4M6 11.500H5V20h14v-8.500h-1", link: "M10 14a4 4 0 0 0 5.700 0l3-3A4 4 0 0 0 13 5.300l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3A4 4 0 0 0 11 18.700l1-1", picture: "M4 5h16v14H4zM4 16l5-5 4 4 2.500-2.500L20 17M15 9.500h.01",
  star: "M12 4l2.400 5.200 5.600.6-4.200 3.800 1.200 5.600L12 16.300l-5 2.900 1.200-5.600L4 9.800l5.600-.6z", past: "M4.500 9.500a8 8 0 1 1-.4 4M4 4.500v5h5M12 8v4.500l3 2",
  pen: "M4 20l1-4.500L16 4.500l3.500 3.500L8.500 19zM14 6.500l3.500 3.500",
  eye: "M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM12 9.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z",
  cup: "M8 4h8v6a4 4 0 0 1-8 0zM8 6H4.500a3.500 3.500 0 0 0 4 4.500M16 6h3.500a3.500 3.500 0 0 1-4 4.500M12 14v4M8.500 20h7", even: "M6 9.500h12M6 14.500h12",
  swords: "M5 4l11 11M19 4L8 15M13.5 17.5l4-4M6.5 13.5l4 4M16.5 16.5L20 20M7.5 16.5L4 20",
  board: "M4 4h16v16H4zM12 4v16M4 12h16", people: "M9 5a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM3 19a6 6 0 0 1 12 0M15.500 5.300a3 3 0 0 1 0 5.400M17.500 13.800A6 6 0 0 1 21 19",
  sun: "M12 8a4 4 0 100 8 4 4 0 000-8zM12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400", moon: "M20 14.500A8.500 8.500 0 019.500 4a8.500 8.500 0 1010.500 10.500z", screen: "M3.500 5h17v11h-17zM9 20h6M12 16v4",
  chip: "M7 7h10v10H7zM10 3.500V7M14 3.500V7M10 17v3.500M14 17v3.500M3.500 10H7M3.500 14H7M17 10h3.500M17 14h3.500", hand: "M12 3v18M3 12h18M9.500 5.500L12 3l2.500 2.500M9.500 18.500L12 21l2.500-2.500M5.500 9.500L3 12l2.500 2.500M18.500 9.500L21 12l-2.500 2.500", mark: "M6 3h12v18l-6-4-6 4z",
};
// Buttons and links with one of these words get its icon.
const ICON_OF = {
  swords: ["Middlegame"],
  king: ["Endgames", "Open the endgames"],
  bulb: ["Hint", "What you learned", "Go to Learning"], undo: ["Take back"], flag: ["Resign", "End the run"], share: ["Share"], copy: ["Copy the result"], past: ["History", "Back to History"], chart: ["Analyse", "Analyse this game", "Save and analyse"], play: ["Play it", "Play it against Stockfish", "Now let me try", "Play on against Stockfish", "Play it anyway", "Continue the game", "Replay"],
  down: ["Download"], folder: ["Show in folder", "Open", "Use this"], plus: ["Create", "Add to the Start menu", "Add to the desktop"], check: ["Finish", "Today's practice", "Back to today's practice"], cross: ["Cancel", "Remove from the Start menu", "Remove from the desktop"], next: ["Next", "Next lesson", "Next trap", "Next question", "To the questions", "Continue", "Skip this one"],
  back: ["Back to the endgames", "Back to the middlegame", "Previous step", "Back to the game", "Back to the openings", "Back to the traps", "Back to the trap", "Back to what you learned", "Back to all puzzles", "Choose another move"], again: ["Another position", "Next position", "Sync now", "Get newer games", "Try again", "Play again", "Show others", "Due for review", "Rematch"], bin: ["Delete"],
  bolt: ["Puzzle modes", "Other modes", "Traps", "All traps to avoid"], target: ["Show my biggest mistake", "Practise this", "Practise openings", "Practise all its lines", "Practise", "Practise this mistake", "Mixed"], day: ["Puzzle of the day"], trend: ["Your progress"],
  grid: ["Overview", "Board", "Go through the game", "Browse all puzzles", "Browse puzzles", "Open in the game", "Review", "See these mistakes", "Open on the analysis board"], out: ["Open on Lichess", "Open this position on Lichess"], stop: ["Stop"], eye: ["Look it up", "Show me how", "Learn", "Learn the line", "Show solution", "Show the move"], mark: ["My own mistakes", "Practise my mistakes"], pen: ["Try other moves"], file: ["Openings"],
};
const iconFor = Object.fromEntries(Object.entries(ICON_OF).flatMap(([name, words]) => words.map((w) => [w, name])));
const icon = (name) => svg("svg", { viewBox: "0 0 24 24", class: `icon${["next", "back", "out"].includes(name) ? " turn" : ""}`, "aria-hidden": "true" }, svg("path", { d: ICON[name] }));
document.querySelectorAll("[data-icon]").forEach((n) => { n.prepend(icon(n.dataset.icon)); n.classList.add("with-icon"); });

/** Build an element. Text always goes in as text, never as HTML. */
function el(tag, props = {}, ...kids) {
  const node = document.createElement(tag);
  for (let [k, v] of Object.entries(props)) {
    if (["title", "placeholder", "ariaLabel"].includes(k)) v = tr(v);
    if (k === "class") node.className = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node[k] = v;
  }
  node.append(...kids.flat().filter((k) => k !== null && k !== undefined).map((k) => (typeof k === "string" ? signed(tr(k)) : k)));
  if ((tag === "button" || tag === "a") && iconFor[kids[0]]) { node.prepend(icon(iconFor[kids[0]])); node.classList.add("with-icon"); }
  return node;
}
const face = (id) => el("img", { class: "face", src: `/coaches/${id}.svg`, alt: "" });
const coachName = () => el("b", { class: "coach-name" }, `${COACHES[COACH].name[+RTL]}:`);
const coachButton = () => el("button", { class: "face-button", title: "Change coach", ariaLabel: "Change coach", onclick: () => show("settings") }, face(COACH));
let lastSaid = null;
const said = new WeakMap(), unused = new Map(); // what was said about a move, and the lines still to come
/** Your coach reacts to a move, in words chosen at random from the lists for `kinds`. Drawing the same move again repeats them. */
function speaker(move, ...kinds) {
  if (!said.has(move)) {
    const lists = kinds.map((k) => QUIPS[COACH][k]).filter(Boolean);
    if (!lists.length) return null;
    const list = lists[Math.floor(Math.random() * lists.length)];
    if (!(unused.get(list) || []).length) unused.set(list, list.filter((x) => x !== lastSaid)); // not the same one twice in a row
    const left = unused.get(list);
    lastSaid = left.splice(Math.floor(Math.random() * left.length), 1)[0];
    said.set(move, lastSaid);
  }
  return el("div", { class: "speaker" }, coachButton(), el("p", {}, coachName(), " ", said.get(move)[+RTL]));
}
const praise = (move, rank) => speaker(move, ["best", "excellent"].includes(rank) ? "good" : rank);
const habitLine = (text) => el("p", { class: "habit" }, face(COACH), el("span", {}, coachName(), " ", text));
/** A short message that goes away by itself. */
function toast(text) {
  const box = $("#toast");
  box.textContent = tr(text); box.classList.add("on");
  clearTimeout(box.timer); box.timer = setTimeout(() => box.classList.remove("on"), 1800);
}
const askFirst = (text) => confirm(tr(text)), tell = (text) => alert(tr(text));
const FIGURE = { K: ["♚", "king"], Q: ["♛", "queen"], R: ["♜", "rook"], B: ["♝", "bishop"], N: ["♞", "knight"] };
/** Chess moves in a text, with a picture of the piece instead of its letter: Nf3, Bxe5, e8=Q. */
function fig(text) {
  return isolate(tr(String(text))).split(/(?<![A-Za-z0-9])([KQRBN])(?=[a-h]?[1-8]?x?[a-h][1-8](?![A-Za-z0-9]))|(?<=[a-h][18]=)([QRBN])/).filter(Boolean)
    .map((t) => (FIGURE[t] ? el("span", { class: "fig", role: "img", ariaLabel: FIGURE[t][1] }, FIGURE[t][0]) : t));
}

async function api(path, method = "GET", body) {
  let res;
  try {
    res = await fetch(path, { method, body: body && JSON.stringify(body) });
  } catch {
    throw new Error("Chess Coach is not running. Start it again with start.bat.");
  }
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

// ---------- navigation and theme ----------
// ---------- the way back ----------
// Every page you open is a place in the browser's own history, so its Back button, Alt+Left and the mouse button work
// as well as the ones in the app. A place keeps what was open there: the game, the board, the puzzle, the scrolling.
const trail = []; // by position in the history; after a reload the older ones are missing and are opened anew
let spot = 0, visiting = false;
const OPEN = { review: () => game, play: () => match, lab: () => lab, puzzles: () => run };
const shown = () => document.querySelector(".view.on")?.id;
const scrollers = (view) => [$(`#${view}`), ...document.querySelectorAll(`#${view} > .work, #${view} > .panel, #${view} > .work > .board-col, #${view} > .work > .coach`)];
/** Call before a page changes. What is open once the current step is done becomes the new place. */
function visit() {
  if (visiting) return;
  visiting = true;
  const view = shown();
  if (trail[spot] && view === trail[spot].view) trail[spot].scroll = scrollers(view).map((n) => n.scrollTop);
  setTimeout(notePlace);
}
function notePlace() {
  visiting = false;
  const view = shown(), of = OPEN[view] ? OPEN[view]() : null, now = trail[spot];
  const same = now && now.view === view && (now.fresh || now.of === of || !now.of || (of && of.drill && of.drill === now.of.drill));
  if (same) Object.assign(now, { of, fresh: false });
  else { trail.length = now ? spot + 1 : 0; trail[now ? ++spot : spot] = { view, of }; }
  keepPlace(!same && !!now);
  drawBack();
}
function keepPlace(add) {
  const { view, of } = trail[spot];
  history[add ? "pushState" : "replaceState"]({ at: spot, view, learn: view === "puzzles" && areaOf(of) === "learn", game: view === "review" && of ? of.id : null, ply: view === "review" ? at : 0 }, "");
}
let noting;
/** The move you are at, for after a reload. Not on every step: browsers limit how often this may be written. */
const noteMove = () => { clearTimeout(noting); noting = setTimeout(() => { if (trail[spot] && trail[spot].view === shown()) keepPlace(false); }, 300); };
const BACK = { games: "Back to the games", review: "Back to the game", lab: "Back to the board", editor: "Back to the editor", mistakes: "Back to the mistakes", puzzles: "Back to Practice", play: "Back to Play", history: "Back to History", report: "Back to the report card", settings: "Back to Settings" };
const backName = (p) => (p.view !== "puzzles" || !p.of ? BACK[p.view] : p.of.items.length ? "Back to the puzzle" : areaOf(p.of) === "learn" ? "Back to Learning" : BACK.puzzles);
function drawBack() {
  const before = trail[spot - 1], from = before && ["review", "lab", "puzzles", "editor"].includes(before.view);
  $("#back").disabled = !spot;
  $("#back").title = tr(before ? backName(before) : "Back");
  $("#g-back").hidden = !from;
  if (from) $("#g-back span").textContent = tr(backName(before));
}
$("#back").onclick = $("#g-back").onclick = () => history.back();
/** For a "Back to ..." button: go back if that is where you came from, otherwise open the page. */
const backOr = (test, open) => (trail[spot - 1] && test(trail[spot - 1]) ? history.back() : open());
const toList = (tag, open) => backOr((p) => p.view === "puzzles" && !!p.of && p.of.tag === tag, open);
/** Something was deleted: no place may bring it back. */
const forget = (test) => trail.forEach((p) => { if (p.of && test(p.of, p.view)) p.of = null; });
function reopen({ view, game: id, ply, learn }) {
  if (learn) return openArea("learn");
  if (view === "review" && id) return openGame(id, ply).then(() => { if (shown() !== "review") show("games"); });
  show($(`#${view}.view`) ? view : "games");
}
addEventListener("popstate", (e) => {
  if (!e.state) return;
  if (trail[spot] && shown() === trail[spot].view) trail[spot].scroll = scrollers(shown()).map((n) => n.scrollTop);
  document.querySelectorAll("dialog[open]").forEach((d) => d.close());
  setAuto(false);
  spot = e.state.at;
  const p = trail[spot], of = p && p.of;
  if (!p) { trail[spot] = { view: e.state.view, of: null, fresh: true }; return reopen(e.state); }
  p.fresh = true;
  if (of && p.view === "review" && game !== of) { game = of; ({ at, flipped, line } = of.now); buildReview(); if (!of.known) bringKnown(of.id); }
  if (of && p.view === "play" && match !== of) {
    match = of; of.since = Date.now();
    showChoice(of);
    if (of.busy) talk(); // it was waiting for Stockfish
  }
  if (of && p.view === "lab" && lab !== of) { lab = of; $("#x-board").glided = null; }
  if (of && p.view === "puzzles" && run !== of) {
    if (of.items.length) { clearInterval(rushTimer); run = of; wakeUp(of); drawPractice(); } else if (of.again) { coming = of.chain; of.again(); } else startPractice(of.ask);
  }
  show(p.view);
  scrollBack(p);
});
/** Lists arrive a little later than the page, so try until the old place can be reached or you scroll yourself. */
function scrollBack({ view, scroll }) {
  if (!scroll || !scroll.some(Boolean)) return;
  let live = true;
  const stop = () => { live = false; }, until = Date.now() + 1500;
  ["wheel", "pointerdown", "keydown"].forEach((k) => addEventListener(k, stop, { once: true, passive: true }));
  const step = () => {
    if (!live || shown() !== view) return;
    const nodes = scrollers(view);
    nodes.forEach((n, i) => { n.scrollTop = scroll[i]; });
    if (nodes.some((n, i) => n.scrollTop < scroll[i] - 1) && Date.now() < until) setTimeout(step, 60);
  };
  step();
}
/** On a phone the menu is a row that scrolls: keep the chosen button in it. */
function intoView(row, on) {
  if (!on || row.scrollWidth <= row.clientWidth) return;
  const a = row.getBoundingClientRect(), b = on.getBoundingClientRect();
  if (b.left < a.left || b.right > a.right) row.scrollLeft += b.left + b.width / 2 - a.left - a.width / 2;
}
const railInView = () => intoView($(".rail"), $(".rail [data-view].on"));
function show(view) {
  visit();
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("on", v.id === view));
  document.querySelectorAll(".rail [data-view]").forEach((b) => b.classList.toggle("on", b.dataset.view === (view === "editor" ? "lab" : view)));
  setTimeout(railInView);
  if (view === "games") loadGames();
  if (view === "mistakes") loadMistakes();
  if (view === "review") draw();
  if (view === "settings") { loadSystem(); drawLinks($("#s-links")); }
  if (view === "puzzles") openPractice();
  if (view === "play") openPlay();
  if (view === "history") loadHistory();
  if (view === "report") loadReport();
  if (view === "lab") { drawLab(); if (lab) labThink(lab); }
  if (view === "editor") drawEditor();
}
document.querySelectorAll(".rail [data-view]").forEach((b) => (b.onclick = () => ({ learn: () => openArea("learn"), puzzles: () => openArea("practice") }[b.dataset.view] || (() => show(b.dataset.view)))()));
$("#home").onclick = () => { show("games"); scrollers("games").forEach((n) => { n.scrollTop = 0; }); };
const root = document.documentElement;
const saveSetting = (body) => api("/api/settings", "POST", body).catch(() => {});
/** How the program looks: light or dark, its colours, the board and the pieces. The choices are attributes of <html>, which the style sheet reads. */
const LOOKS = {
  mode: [["system", "System", "screen"], ["light", "Light", "sun"], ["dark", "Dark", "moon"]],
  colour: [["sage", "Sage"], ["blue", "Blue"], ["sand", "Sand"], ["mac", "macOS"]],
  board: [["theme", "Like the theme"], ["sage", "Sage"], ["blue", "Blue"], ["wood", "Wood"], ["grey", "Grey"]],
  pieces: [["staunty", "Staunty"], ["classic", "Classic"], ["modern", "Modern"]],
};
const darkSystem = matchMedia("(prefers-color-scheme: dark)");
const pieceSrc = (set, name) => `/pieces/${set}/${name}.svg`;
function applyLooks(chosen = {}) {
  const now = root.dataset;
  Object.assign(now, chosen);
  now.theme = now.mode === "system" ? (darkSystem.matches ? "dark" : "light") : now.mode;
  document.querySelectorAll('img[src^="/pieces/"]').forEach((i) => { if (!i.closest(".looks")) i.setAttribute("src", i.getAttribute("src").replace(/^\/pieces\/\w+/, `/pieces/${now.pieces}`)); });
  drawLooks();
}
function drawLooks() {
  const now = root.dataset, choose = (key, value) => { applyLooks({ [key]: value }); saveSetting({ [key]: value }); $(`#s-${key} [data-value="${value}"]`).focus(); };
  const button = (key, value, ...inside) => {
    const b = el("button", { type: "button", class: now[key] === value ? "on" : "", onclick: () => choose(key, value) }, ...inside);
    b.dataset.value = value; b.ariaPressed = String(now[key] === value); return b;
  };
  const board = (name, set) => { // two by two squares in the colours of that board
    const s = el("span", { class: "swatch" }, ...["wK", "bN", "bK", "wN"].map((p, i) => el("i", { class: i === 1 || i === 2 ? "dark" : "" }, set ? el("img", { src: pieceSrc(set, p), alt: "" }) : null)));
    s.dataset.board = name === "theme" ? now.colour : name; return s;
  };
  $("#s-mode").replaceChildren(...LOOKS.mode.map(([v, name, sign]) => button("mode", v, icon(sign), el("span", {}, name))));
  $("#s-colour").replaceChildren(...LOOKS.colour.map(([v, name]) => { const s = el("span", { class: "scheme" }, el("i"), el("i"), el("i")); s.dataset.colour = v; return button("colour", v, s, el("span", {}, name)); }));
  $("#s-board").replaceChildren(...LOOKS.board.map(([v, name]) => button("board", v, board(v), el("span", {}, name))));
  $("#s-pieces").replaceChildren(...LOOKS.pieces.map(([v, name]) => button("pieces", v, board(now.board, v), el("span", {}, name))));
}
darkSystem.addEventListener("change", () => applyLooks());

document.querySelectorAll("[data-lang]").forEach((b) => {
  b.classList.toggle("on", b.dataset.lang === (RTL ? "fa" : "en"));
  b.onclick = async () => { await saveSetting({ lang: b.dataset.lang }); location.reload(); };
});

// ---------- games ----------
let timer;
async function loadGames() {
  clearTimeout(timer);
  const box = $("#game-list");
  let games;
  try { games = await api("/api/games"); } catch (e) {
    box.dataset.key = "";
    box.replaceChildren(el("p", { class: "error" }, e.message));
    return;
  }
  allGames = games;
  if (match && match.id) drawResult(match);
  if (game && game.plain) freshAnalysis();
  const running = games.find((g) => g.status === "running"), waiting = games.filter((g) => g.status === "waiting").length;
  $("#working").hidden = !running && !waiting;
  $("#working-text").textContent = tr(running
    ? `Analysing ${running.white} vs ${running.black}${waiting ? `, ${waiting} more waiting` : ""}` : `${waiting} waiting`);
  $("#working-bar").value = running ? running.progress : 0;
  if (running || waiting) timer = setTimeout(loadGames, 1000);
  // Redraw only when something changed, so buttons do not move under the pointer.
  const key = JSON.stringify(games.map((g) => ({ ...g, progress: 0 })));
  if (key === box.dataset.key) return;
  box.dataset.key = key;
  drawGames();
  if ($("#history").classList.contains("on") && past.kind === "games") loadHistory();
}
let allGames = [];
/** How a game ended for you: won, lost, draw, open, or "" when both sides are yours. */
const outcome = (side, result) => (result === "1/2-1/2" ? "draw" : !["1-0", "0-1"].includes(result) ? "open" : side === "both" ? "" : (result === "1-0") === (side === "white") ? "won" : "lost");
function drawGames() {
  const box = $("#game-list"), text = $("#g-find").value.trim().toLowerCase(), pick = $("#g-pick").value;
  const games = allGames.filter((g) => (!text || `${g.white} ${g.black} ${g.event} ${date(g.date)}`.toLowerCase().includes(text)) && (!pick || (pick === "star" ? g.star : pick === "guest" ? g.guest && g.side === "both" : outcome(g.side, g.result) === pick)));
  $("#g-bar").hidden = !allGames.length;
  $("#g-count").textContent = tr(games.length === allGames.length ? `${games.length} ${games.length === 1 ? "game" : "games"}` : `${games.length} of ${allGames.length}`);
  if (allGames.length && !games.length) box.replaceChildren(el("p", { class: "empty" }, "No game matches these filters."));
  else if (!games.length) box.replaceChildren(el("p", { class: "empty" },
    "No games yet. Get your games from Lichess, or paste a PGN from any site."));
  else box.replaceChildren(...games.map((g) => {
    try { return gameCard(g); } catch (e) { // one bad game must not hide the others
      console.error(e);
      return el("p", { class: "error" }, `${g.white} vs ${g.black} could not be shown.`);
    }
  }));
}
$("#g-report").onclick = () => show("report");
$("#g-find").oninput = $("#g-pick").onchange = () => drawGames();
const act = async (path, method, body) => {
  try { await api(path, method, body); } catch (e) { tell(e.message); }
  loadGames();
};
$("#stop-all").onclick = () => act("/api/stop", "POST", {});

/** One tile: the final position, who played, and how it went. */
function gameCard(g) {
  const done = g.status === "done", flip = g.side === "black";
  const who = (color) => el("span", { class: "who" }, el("i", { class: `dot ${color}` }),
    el("b", { class: g.side === color ? "me" : "", title: g.side === color ? `${g[color]} (you)` : g[color] }, g[color]),
    g.result === (color === "white" ? "1-0" : "0-1") ? el("small", { class: "won" }, "won") : null);
  const analyse = (label) => el("button", { onclick: () => act(`/api/games/${g.id}`, "POST", { level: $("#level").value }) }, label);
  const stop = () => el("button", { onclick: () => act(`/api/games/${g.id}`, "POST", { stop: true }) }, "Stop");
  // A game can be opened without an analysis too; the row under the names says how far that is.
  const picture = el("button", { class: "open", ariaLabel: `${done ? "Review" : "Look at"} ${g.white} vs ${g.black}`, onclick: () => openGame(g.id) },
    el("div", { class: "mini" }, ...squares(g.fen, { last: g.uci, flip })));
  const state = done ? null : el("div", { class: "state" }, ...({
    running: () => [el("span", {}, "Analysing"), stop()], waiting: () => [el("span", {}, "Waiting"), stop()], stopped: () => [el("span", {}, "Not analysed"), analyse("Analyse")],
  }[g.status] || (() => [el("span", { class: "error" }, g.error || "Analysis failed"), analyse("Try again")]))());
  const sides = g.side === "both" ? ["white", "black"] : [g.side];
  const counts = (s) => {
    const x = g.summary[s];
    return x.accuracy === null ? null : el("div", { class: "counts" }, el("span", { title: `${g[s]}: accuracy` }, `${Math.round(x.accuracy)}%`),
      ...Object.keys(MARK).filter((c) => x[c]).map((c) => el("span", { class: `badge ${c}`, title: `${x[c]} ${plural(c, x[c])}` }, `${MARK[c]} ${x[c]}`)));
  };
  return el("article", { class: "tile" }, picture, who(flip ? "black" : "white"), who(flip ? "white" : "black"),
    ...(done ? sides.map(counts) : [state]),
    el("div", { class: "foot muted" }, el("span", {}, date(g.date)),
      el("button", { class: `small star${g.star ? " on" : ""}`, title: g.star ? "Remove the star" : "Star this game", ariaLabel: g.star ? "Remove the star" : "Star this game",
        onclick: () => act(`/api/games/${g.id}`, "POST", { star: !g.star }) }, icon("star")),
      el("button", { class: "small", title: "Share", ariaLabel: "Share", onclick: () => shareGame(g.id) }, icon("share")),
      el("button", { class: "small remove", ariaLabel: `Delete ${g.white} vs ${g.black}`, title: "Delete", onclick: () => {
        if (!askFirst(`Delete ${g.white} vs ${g.black}, with its saved mistakes and notes?`)) return;
        if (game && game.id === g.id) game = null;
        forget((x, view) => view === "review" && x.id === g.id);
        act(`/api/games/${g.id}`, "DELETE");
      } }, icon("bin"))));
}
const plural = (c, n) => (n === 1 ? c : c === "inaccuracy" ? "inaccuracies" : c + "s");
const date = (d) => (d && !d.startsWith("?") ? d.replaceAll(".", "-").replaceAll("-??", "") : "");

$("#import").onsubmit = async (e) => {
  e.preventDefault();
  const msg = $("#import-msg"), text = $("#pgn").value.trim();
  if (isLink(text)) { msg.className = "msg"; msg.textContent = tr("Getting the game…"); }
  e.submitter && (e.submitter.disabled = true);
  try {
    const r = await api("/api/import", "POST", { pgn: $("#pgn").value, side: $("#side").value, level: $("#level").value });
    msg.className = "msg";
    msg.textContent = tr(r.new === 0 ? "Already in your list." : r.ids.length > 1 ? `${r.new} games added.` : "Game added.");
    $("#pgn").value = "";
    loadGames();
  } catch (err) { msg.className = "msg error"; msg.textContent = tr(err.message); }
  e.submitter && (e.submitter.disabled = false);
};
/** Text that is a link to a game, not the game itself: the server has to fetch it first. */
const isLink = (text) => text.length < 1000 && !text.includes("[") && /(lichess\.org|chess\.com)\//.test(text);
/** Get games from each site: [[address, name, username or link]]. One site failing does not stop the other. */
async function getOnline(sites, msg, button) {
  msg.className = "msg"; msg.textContent = tr(`Getting games from ${sites.map((x) => x[1]).join(" and ")}…`);
  if (button) button.disabled = true;
  let added = 0;
  const errors = [];
  for (const [site, , source] of sites) {
    try { added += (await api(`/api/${site}`, "POST", { source, count: $("#l-count").value, level: $("#level").value, later: !$("#l-now").checked })).new; } catch (err) { errors.push(tr(err.message)); }
  }
  const done = added ? `${added} new ${added === 1 ? "game" : "games"} added.` : "No new games; you already have these.";
  msg.className = errors.length ? "msg error" : "msg";
  msg.textContent = [...(added || errors.length < sites.length ? [tr(done)] : []), ...errors].join(" ");
  if (button) button.disabled = false;
  loadGames();
  return !errors.length;
}
const accounts = () => [["lichess", "Lichess", $("#l-source").value.trim()], ["chesscom", "chess.com", $("#c-source").value.trim()]].filter((x) => x[2]);
const nameFirst = () => {
  $("#lichess-msg").className = "msg"; $("#lichess-msg").textContent = tr("Enter your username on Lichess or chess.com first.");
  $("#l-source").focus();
};
$("#lichess").onsubmit = (e) => { e.preventDefault(); if (accounts().length) getOnline(accounts(), $("#lichess-msg"), e.submitter); else nameFirst(); };
$("#l-source").onchange = (e) => saveSetting({ lichess: e.target.value.trim() });
$("#c-source").onchange = (e) => saveSetting({ chesscom: e.target.value.trim() });
$("#l-quick").onclick = (e) => {
  if (accounts().length) return getOnline(accounts(), $("#quick-msg"), e.currentTarget);
  show("settings");
  nameFirst();
};
const drawSound = () => $("#g-sound").replaceChildren(icon($("#s-sound").value === "1" ? "sound" : "mute"));
$("#s-sound").onchange = (e) => { saveSetting({ sound: e.target.value }); drawSound(); playSound("move"); };
$("#g-sound").onclick = () => { $("#s-sound").value = $("#s-sound").value === "1" ? "0" : "1"; $("#s-sound").onchange({ target: $("#s-sound") }); toast($("#s-sound").value === "1" ? "Sounds on" : "Sounds off"); };
drawSound();
$("#s-coach").replaceChildren(...Object.entries(COACHES).map(([id, c]) => el("button", { class: id === COACH ? "on" : "", ariaPressed: String(id === COACH),
  onclick: async () => { if (id !== COACH) { await saveSetting({ tone: id }); location.reload(); } } }, face(id), el("span", {}, el("b", {}, c.name[+RTL]), el("small", {}, c.about[+RTL])))));
$("#s-glide").onchange = (e) => { e.target.dataset.chosen = "1"; saveSetting({ glide: e.target.value }); };
$("#level").onchange = (e) => saveSetting({ level: e.target.value });
$("#l-count").onchange = (e) => saveSetting({ count: e.target.value });
$("#l-now").onchange = (e) => saveSetting({ later: e.target.checked ? "0" : "1" });
/** How many games each site has, and how many of them are here. */
$("#l-check").onclick = async (e) => {
  const list = accounts(), box = $("#quick-info"), button = e.currentTarget;
  if (!list.length) { show("settings"); return nameFirst(); }
  button.disabled = true;
  const rows = await Promise.all(list.map(([site, name, source]) => api("/api/available", "POST", { site, source }).then((r) => el("p", {}, `${name}: ${r.total} games there, ${r.have} here`)).catch((err) => el("p", { class: "error" }, err.message))));
  box.replaceChildren(...rows); button.disabled = false;
};
const loadSettings = () => api("/api/settings").then((s) => {
  if (s.lichess) $("#l-source").value = s.lichess;
  if (s.chesscom) $("#c-source").value = s.chesscom;
  if (["0", "220", "450"].includes(s.glide)) { $("#s-glide").value = s.glide; $("#s-glide").dataset.chosen = "1"; }
  if (s.sound) $("#s-sound").value = s.sound;
  drawSound();
  if (s.level) $("#level").value = s.level;
  if (s.count && $(`#l-count option[value="${CSS.escape(s.count)}"]`)) $("#l-count").value = s.count;
  $("#l-now").checked = s.later !== "1"; $("#s-band").value = s.band || "";
  $("#g-warn").checked = s.g_warn === "1"; $("#g-eval").checked = s.g_ahead !== "0"; $("#g-clock").value = s.g_clock ?? "600+0"; $("#g-clock").dataset.chosen = s.g_clock || ""; $("#g-talk").checked = s.g_talk === "1";
  $("#g-turn").checked = s.g_turn !== "0"; $("#g-white").value = s.g_white || ""; $("#g-black").value = s.g_black || "";
  if (!match) chooseWho(s.g_who === "pair");
  if (s.hints) setHints(Math.max(-3, Math.min(3, Math.round(+s.hints) || 1)));
  applyLooks(s.looks);
}).catch(() => {});
loadSettings();
const readFile = async (f) => {
  if (!f) return;
  if (f.size > 1e7) { $("#import-msg").className = "msg error"; $("#import-msg").textContent = tr("That file is too large (10 MB at most)."); return; }
  $("#import-msg").textContent = "";
  $("#pgn").value = await f.text();
};
$("#file").onchange = (e) => { readFile(e.target.files[0]); e.target.value = ""; };
$("#pgn").ondragover = (e) => { e.preventDefault(); $("#pgn").classList.add("drop"); };
$("#pgn").ondragleave = () => $("#pgn").classList.remove("drop");
$("#pgn").ondrop = (e) => { $("#pgn").classList.remove("drop"); if (e.dataTransfer.files[0]) { e.preventDefault(); readFile(e.dataTransfer.files[0]); } };

// ---------- review ----------
let game = null, at = 0, flipped = false, line = null; // line: {key, i} while stepping through a suggested line

async function openGame(id, ply = 0) {
  const from = trail[spot];
  let found;
  try { found = await api(`/api/games/${id}`); } catch (e) { tell(e.message); return; }
  if (trail[spot] !== from) return; // you have gone to another page meanwhile
  game = found;
  flipped = game.side === "black"; line = null; at = ply;
  buildReview();
  show("review");
  bringTimes(id);
  bringKnown(id);
}

/** Lichess games saved without clock times get them now: one request for all of them, once per visit. */
let asked = false;
async function bringTimes(id) {
  const g = game;
  if (asked || !g.lichess || !/^\d+\+\d+$/.test(g.info.TimeControl) || g.analysis.plies.some((p) => p.clock !== null)) return;
  asked = true;
  try {
    if (!(await api("/api/times", "POST", {})).updated) return;
    const fresh = await api(`/api/games/${id}`);
    if (game !== g) return;
    fresh.analysis.plies.forEach((p, i) => { Object.assign(g.analysis.plies[i], { spent: p.spent, clock: p.clock }); });
    g.pgn = fresh.pgn;
    const top = $("#r-moves").scrollTop;
    buildReview(); $("#r-moves").scrollTop = top;
    if ($("#review").classList.contains("on") && !(document.activeElement && document.activeElement.classList.contains("note"))) draw();
  } catch { asked = false; } // offline: try again with the next game
}
function buildReview() {
  const { plies, summary } = game.analysis;
  $("#r-title").textContent = tr(`${game.white} vs ${game.black}`);
  const known = (v) => (v && v !== "?" ? v : "");
  $("#r-sub").textContent = [game.result !== "*" && game.result, date(game.date), known(game.info.Opening)].filter(Boolean).join(" · ");
  const id = /lichess\.org\/(?:game\/)?([A-Za-z0-9]{8})/.exec(game.info.Site);
  game.lichess = id && id[1];
  $("#r-lichess").hidden = !id;
  const other = /^https:\/\/www\.chess\.com\/game\/[\w/-]+$/.test(game.info.Link);
  $("#r-chesscom").hidden = !other;
  if (other) $("#r-chesscom").href = game.info.Link;
  drawSide();
  $("#r-pgn").href = `/api/games/${game.id}/pgn`;
  const w = summary.white, b = summary.black;
  const sign = { accuracy: "%", miss: "✕" };
  const tally = (k, label, mark, about, has) => { const n = ["white", "black"].map((c) => plies.filter((p) => p.color === c && has(p)).length), show = PRAISE[k] || MARK[k] || k === "miss";
    return el("tr", { title: about }, el("td", { class: show && k !== "miss" ? k : "" }, el("i", { class: `mark ${k}`, ariaHidden: "true" }, mark), label), ...n.map((x, i) => el("td", { class: x ? "" : "none" }, x ? el("button", { class: "count", title: "Go to the first one. Click again for the next.", ariaLabel: `${tr(label)}, ${game[["white", "black"][i]]}: ${x}`, onclick: () => jumpTo((p) => p.color === ["white", "black"][i] && has(p)) }, String(x)) : "0"))); };
  const row = (label, k, unit = "", cls = "") => el("tr", {}, el("td", { class: cls }, el("i", { class: `mark ${k}`, ariaHidden: "true" }, sign[k]), label),
    ...[w, b].map((s) => el("td", {}, s[k] === null ? "–" : s[k] + unit)));
  $("#review").classList.toggle("plain", game.plain);
  $("#r-pgn").lastChild.textContent = tr(game.plain ? "Save PGN" : "Save annotated PGN");
  if (game.plain) $("#r-summary").replaceChildren(); else $("#r-summary").replaceChildren(el("table", {}, ...[el("tr", {}, el("th"), el("th", { title: game.white }, game.white), el("th", { title: game.black }, game.black)),
    row("Accuracy", "accuracy", "%"), ...RANKS.filter(([k]) => MARK[k] || plies.some((p) => rankOf(p) === k)).map(([k, label, mark, about]) => tally(k, label, mark, about, (p) => rankOf(p) === k)),
    tally("miss", "Missed chances", sign.miss, "The opponent slipped, and the answer did not use it. These are also counted as mistakes or blunders.", (p) => p.miss),
    plies.some((p) => p.spent !== null) ? el("tr", {}, el("td", {}, el("i", { class: "mark time-mark" }, icon("clock")), "Time used"),
      ...["white", "black"].map((c) => el("td", {}, el("button", { class: "count", title: "Go to the longest think", onclick: () => { const own = plies.filter((p) => p.color === c && p.spent !== null); if (own.length) jumpTo((p) => p === own.reduce((a, b) => (b.spent > a.spent ? b : a))); } }, stamp(plies.reduce((sum, p) => sum + (p.color === c ? p.spent || 0 : 0), 0)))))) : null].filter(Boolean)));
  const cells = [];
  plies.forEach((p, i) => {
    if (p.color === "white" || i === 0) cells.push(el("span", {}, `${p.number}.`));
    if (i === 0 && p.color === "black") cells.push(el("span", {}, "…"));
    const main = p.motifs.find((m) => !["Check", "Defence", "Escape"].includes(m.tag) && !["plain", "plan"].includes(hueOf(m.tag)));
    cells.push(el("button", { class: p.why ? `${p.cls} marked` : PRAISE[p.rank] ? `${p.rank} marked` : "", title: [LABEL[rankOf(p)], ...p.motifs.map((m) => m.tag)].filter(Boolean).map(tr).join(RTL ? "، " : ", "), onclick: () => go(p.ply) },
      el("span", { class: "san" }, fig(p.san), MARK[p.cls] || PRAISE[p.rank] || ""), main ? el("i", { class: `pip tag-${hueOf(main.tag)}` }) : null));
  });
  $("#r-moves").replaceChildren(...cells);
  drawGraph();
  if (game.known) drawKnown(); else $("#r-known").hidden = true; // never what belongs to another game
}

function go(ply) {
  if (!game) return;
  line = null;
  at = Math.max(0, Math.min(game.analysis.plies.length, ply));
  draw();
}
const mine = (p) => game.side === "both" || p.color === game.side;
function jumpMistake(dir) {
  if (!game) return;
  const list = game.analysis.plies.filter((p) => p.why && mine(p));
  const hit = dir > 0 ? list.find((p) => p.ply > at) : list.findLast((p) => p.ply < at);
  if (hit) go(hit.ply);
  else toast(game.plain ? "Analyse the game to find the mistakes." : !list.length ? "No mistakes found" : dir > 0 ? "No more mistakes after this move" : "No mistakes before this move");
}
/** To the first move of a kind; when you are at one already, to the next of them, and after the last to the first again. */
function jumpTo(test) {
  const list = game.analysis.plies.filter(test), here = list.findIndex((p) => p.ply === at), i = (here + 1) % list.length;
  if (!list.length) return;
  setAuto(false);
  go(list[i].ply);
  if (list.length > 1) toast(`${i + 1} of ${list.length}`);
  if (innerWidth <= 820) $("#review .board-col").scrollIntoView({ block: "start" }); // on a phone the board is above
}
/** One move through a suggested line. Before its first move you are back in the game. */
function stepLine(key, d) {
  const moves = game.analysis.plies[at - 1][key], i = (line && line.key === key ? line.i : -1) + d;
  setAuto(false);
  if (i >= moves.length) return;
  line = i < 0 ? null : { key, i };
  draw();
}
const leaveLine = () => { if (line) { line = null; draw(); } };
const actions = {
  start: () => go(0), end: () => game && go(game.analysis.plies.length), prev: () => go(at - 1), next: () => go(at + 1),
  flip: () => { flipped = !flipped; draw(); }, mistake: () => jumpMistake(1), auto: () => setAuto(!auto),
};
/** Play through the game by itself, until its end or until you press something. */
let auto = 0;
function setAuto(on) {
  clearInterval(auto); auto = 0;
  const button = $("[data-go=auto]");
  if (on && game) {
    if (at >= game.analysis.plies.length) go(0);
    auto = setInterval(() => { if (!game || at >= game.analysis.plies.length || !$("#review").classList.contains("on")) setAuto(false); else go(at + 1); }, 1400);
  }
  button.replaceChildren(icon(auto ? "stop" : "play"));
}
const typing = (e) => e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || !!document.querySelector("dialog[open]");
document.querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => { if (b.dataset.go !== "auto") setAuto(false); actions[b.dataset.go](); }));
setAuto(false);
document.addEventListener("keydown", (e) => {
  if (!$("#review").classList.contains("on") || typing(e)) return;
  // In a suggested line the arrow keys follow the line. The buttons under the board always go through the game.
  const walk = (d) => () => (line ? stepLine(line.key, d) : go(at + d));
  const run = { ArrowLeft: walk(-1), ArrowRight: walk(1), Escape: line && leaveLine, ArrowDown: () => jumpMistake(1), ArrowUp: () => jumpMistake(-1),
    Home: actions.start, End: actions.end, f: actions.flip, " ": actions.auto }[e.key];
  if (run) { e.preventDefault(); if (e.key !== " ") setAuto(false); run(); }
});
$("#r-play").onclick = () => {
  if (!game) return;
  const pos = line ? game.analysis.plies[at - 1][line.key][line.i] : at ? game.analysis.plies[at - 1] : game.analysis.start;
  playFrom(pos.fen, game.side === "both" ? (pos.fen.split(" ")[1] === "w" ? "white" : "black") : game.side);
};
const drawSide = () => $("#r-side").querySelectorAll("button").forEach((b) => { const on = b.dataset.side === game.side; b.classList.toggle("on", on); b.ariaPressed = String(on); });
$("#r-side").onclick = async (e) => {
  const b = e.target.closest("button");
  if (!game || !b || b.dataset.side === game.side) return;
  game.side = b.dataset.side;
  drawSide(); draw();
  await api(`/api/games/${game.id}`, "POST", { side: game.side }).catch((err) => tell(err.message));
};

function draw() {
  const coach = $("#coach");
  $("#review").classList.toggle("nogame", !game);
  if (!game) {
    coach.replaceChildren(el("p", { class: "empty" }, "Open a game from the Games tab to review it."));
    return;
  }
  game.now = { at, flipped, line };
  noteMove();
  const { plies, start } = game.analysis;
  const ply = at ? plies[at - 1] : null;
  const pos = ply || start;
  const shown = line ? ply[line.key][line.i] : null;
  const arrows = !line && ply && ply.why ? [[ply.best.uci, "var(--point)"]] : [];
  const marks = {};
  if (ply && !line) for (const m of ply.motifs) if (hueOf(m.tag) !== "plain") for (const sq of m.squares) marks[sq] ||= `ring tag-${hueOf(m.tag)}`;
  drawBoard(shown ? shown.fen : pos.fen, shown ? shown.uci : ply ? ply.uci : "", { arrows, marks, cls: !line && ply && ply.why ? ply.cls : "", legal: line ? [] : pos.legal });
  drawPlayers(shown ? shown.fen : pos.fen);
  if (game.lichess) $("#r-lichess").href = `https://lichess.org/${game.lichess}${flipped ? "/black" : ""}#${at}`;
  if (!game.plain) drawEval($("#evalbar"), line && line.key === "best_line" ? plies[at - 2] || start : pos, flipped); // the better move keeps the evaluation from before the mistake
  document.querySelectorAll("#r-moves button").forEach((b, i) => {
    b.classList.toggle("on", i === at - 1);
    if (i === at - 1) { // scroll only the list, not the page
      const box = $("#r-moves"), top = b.offsetTop - box.offsetTop;
      if (top < box.scrollTop || top > box.scrollTop + box.clientHeight - 32) box.scrollTop = top - box.clientHeight / 2;
    }
  });
  if (!game.plain) $("#graph").moveTo?.(at);
  $("#times").moveTo?.(at);
  const focus = document.activeElement?.dataset?.walk;
  drawCoach(ply);
  const place = `${game.id}/${at}`;
  if (coach.dataset.place !== place) { coach.dataset.place = place; coach.scrollTop = 0; } // another move: its text from the top
  if (focus) document.querySelector(`[data-walk="${focus}"]:not(:disabled)`)?.focus({ preventScroll: true });
}

/** The 64 squares of a position. marks: {square: css class} */
function squares(fen, { last = "", flip = false, marks = {}, coords = false } = {}) {
  const out = [];
  const rows = fen.split(" ")[0].split("/").map((r) => r.replace(/\d/g, (n) => " ".repeat(+n)));
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
    const f = flip ? 7 - x : x, r = flip ? y : 7 - y; // r: 0 is rank 1
    const sq = "abcdefgh"[f] + (r + 1), piece = rows[7 - r][f];
    const hit = last && (last.slice(0, 2) === sq || last.slice(2, 4) === sq);
    const cell = el("div", { class: `sq${(f + r) % 2 ? "" : " dark"}${hit ? " last" : ""} ${marks[sq] || ""}` });
    cell.dataset.sq = sq;
    if (piece !== " ") {
      const color = piece === piece.toUpperCase() ? "w" : "b";
      cell.append(el("img", { src: `/pieces/${root.dataset.pieces}/${color}${piece.toUpperCase()}.svg`, alt: coords ? `${piece} ${sq}` : "", draggable: false }));
    }
    if (coords && x === 0) cell.append(el("i", { class: "r" }, String(r + 1)));
    if (coords && y === 7) cell.append(el("i", { class: "f" }, "abcdefgh"[f]));
    out.push(cell);
  }
  return out;
}
/** Pieces by square: {e4: "P"} */
function piecesOf(fen) {
  const out = {};
  fen.split(" ")[0].split("/").forEach((row, y) => {
    let x = 0;
    for (const c of row) if (/\d/.test(c)) x += +c; else { out["abcdefgh"[x] + (8 - y)] = c; x += 1; }
  });
  return out;
}
/** The square of the king that is in check, or "". */
function checkedKing(fen) {
  const at = piecesOf(fen), white = fen.split(" ")[1] === "w", king = Object.keys(at).find((s) => at[s] === (white ? "K" : "k"));
  if (!king) return "";
  const x = king.charCodeAt(0) - 97, y = +king[1], on = (dx, dy) => at["abcdefgh"[x + dx] + (y + dy)];
  const enemy = (p, kinds) => !!p && (p < "a") !== white && kinds.includes(p.toLowerCase());
  const slides = (dx, dy, kinds) => { for (let i = 1; i < 8; i++) { const p = on(dx * i, dy * i); if (p) return enemy(p, kinds); } return false; };
  const hit = [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]].some(([a, b]) => enemy(on(a, b), "n"))
    || [1, -1].some((d) => enemy(on(d, white ? 1 : -1), "p"))
    || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => slides(a, b, "rq")) || [[1, 1], [1, -1], [-1, 1], [-1, -1]].some(([a, b]) => slides(a, b, "bq"));
  return hit ? king : "";
}
/** Short knocks made on the spot: a move, a capture, a check, the end of a game. */
let audio;
function playSound(kind) {
  if ($("#s-sound").value !== "1" || !navigator.userActivation?.hasBeenActive) return;
  try {
    audio ||= new AudioContext();
    if (audio.state !== "running") audio.resume();
    const t = audio.currentTime + 0.005;
    const tone = (from, to, start, length, loud, type = "sine") => {
      const o = audio.createOscillator(), g = audio.createGain();
      o.type = type; o.frequency.setValueAtTime(from, t + start); o.frequency.exponentialRampToValueAtTime(to, t + start + length);
      g.gain.setValueAtTime(loud, t + start); g.gain.exponentialRampToValueAtTime(0.001, t + start + length);
      o.connect(g).connect(audio.destination); o.start(t + start); o.stop(t + start + length);
    };
    if (kind === "end") return [392, 523, 659].forEach((f, i) => tone(f, f, i * 0.13, 0.35, 0.12));
    tone(kind === "take" ? 240 : 320, 90, 0, 0.09, 0.4, "triangle");
    if (kind === "take") tone(900, 300, 0, 0.04, 0.15, "square");
    if (kind === "check") tone(780, 780, 0.05, 0.16, 0.1);
  } catch { /* no sound is fine */ }
}
/** Which pieces moved between two positions: [{from, to, taken}]. Empty when they are not a move or two apart. */
function glides(before, after) {
  const a = piecesOf(before), b = piecesOf(after);
  const gone = Object.keys(a).filter((s) => a[s] !== b[s]), come = Object.keys(b).filter((s) => a[s] !== b[s]);
  if (gone.length + come.length > 8) return [];
  const far = (s, t) => Math.hypot(s.charCodeAt(0) - t.charCodeAt(0), s[1] - t[1]);
  const pairs = come.flatMap((to) => gone.map((from) => ({ from, to, same: a[from] === b[to], far: far(from, to) })))
    // a pawn that became a queen, or the other way round when stepping back
    .filter((p) => p.same || (a[p.from].toLowerCase() === "p" && /[18]/.test(p.to[1]) || b[p.to].toLowerCase() === "p" && /[18]/.test(p.from[1])) && (a[p.from] < "a") === (b[p.to] < "a") && p.far < 1.5)
    .sort((p, q) => q.same - p.same || p.far - q.far);
  const used = new Set(), out = [];
  for (const { from, to } of pairs) {
    if (used.has(`<${from}`) || used.has(`>${to}`)) continue;
    used.add(`<${from}`).add(`>${to}`);
    out.push({ from, to, taken: a[to] && (a[to] < "a") !== (b[to] < "a") ? a[to] : "" });
  }
  return out;
}
/** The position after a legal move, so that a piece can stay where it was put while the server answers. */
function moved(fen, uci) {
  const at = piecesOf(fen), from = uci.slice(0, 2), to = uci.slice(2, 4), piece = at[from], kind = piece.toLowerCase();
  if (kind === "p" && from[0] !== to[0] && !at[to]) delete at[to[0] + from[1]]; // en passant
  if (kind === "k" && Math.abs(from.charCodeAt(0) - to.charCodeAt(0)) === 2) { // castling
    const [r, s] = to[0] === "g" ? ["h", "f"] : ["a", "d"];
    at[s + from[1]] = at[r + from[1]]; delete at[r + from[1]];
  }
  delete at[from];
  at[to] = !uci[4] ? piece : piece === "P" ? uci[4].toUpperCase() : uci[4];
  const rows = [8, 7, 6, 5, 4, 3, 2, 1].map((r) => [..."abcdefgh"].map((f) => at[f + r] || "1").join("").replace(/1+/g, (n) => n.length));
  return [rows.join("/"), ...fen.split(" ").slice(1)].join(" ");
}
/** How long a piece takes to reach its square, in ms. Without a choice, follow the system's wish for less motion. */
const glideTime = () => ($("#s-glide").dataset.chosen || !matchMedia("(prefers-reduced-motion: reduce)").matches ? +$("#s-glide").value : 0);
/** Call after redrawing a board: slides the pieces that moved since the last drawing.
 *  Redrawing the same position does not cut a movement short. */
function glide(board, fen, flip) {
  drawInk(board, fen, flip); drawHints(board);
  const was = board.glided, now = performance.now(), time = glideTime(), placed = board.dropped;
  board.dropped = "";
  if (!was || was.fen !== fen || was.flip !== flip) {
    const list = was && was.flip === flip && board.offsetParent ? glides(was.fen, fen) : [];
    if (list.length) playSound(checkedKing(fen) ? "check" : Object.keys(piecesOf(fen)).length < Object.keys(piecesOf(was.fen)).length ? "take" : "move");
    board.glided = { fen, flip, start: now, time, list: list.filter((g) => g.from + g.to !== placed) }; // a dragged piece is already there
  }
  const g = board.glided, done = now - g.start;
  if (done >= g.time) return;
  for (const { from, to, taken } of g.list) {
    const cell = board.querySelector(`[data-sq="${to}"]`), img = cell.querySelector("img"), side = flip ? -1 : 1;
    const dx = (from.charCodeAt(0) - to.charCodeAt(0)) * side, dy = (to[1] - from[1]) * side;
    const ghost = taken ? el("img", { class: "taken", src: `/pieces/${root.dataset.pieces}/${taken < "a" ? "w" : "b"}${taken.toUpperCase()}.svg`, alt: "", draggable: false }) : null;
    if (ghost) img.before(ghost);
    cell.style.zIndex = 3;
    const run = img.animate([{ transform: `translate(${dx * 100}%, ${dy * 100}%)` }, { transform: "none" }], { duration: g.time, easing: "cubic-bezier(.3, 0, .2, 1)" });
    run.currentTime = done;
    run.onfinish = () => { cell.style.zIndex = ""; if (ghost) ghost.remove(); };
  }
}
/** Wait until the pieces on a board have arrived. */
const settled = (board) => { const g = board.glided; return wait(g && g.list.length ? Math.max(0, g.start + g.time - performance.now()) : 0); };
const trying = { fen: "", sel: "", promo: null }; // the piece you picked up on the review board
function drawBoard(fen, last, { arrows = [], marks = {}, cls = "", legal = [] } = {}) {
  if (trying.fen !== fen) Object.assign(trying, { fen, sel: "", promo: null });
  if (trying.sel) marks = { ...marks, [trying.sel]: "sel", ...Object.fromEntries(legal.filter((m) => m.startsWith(trying.sel)).map((m) => [m.slice(2, 4), "target"])) };
  const move = (uci) => { // the game's own move steps on, any other one opens the analysis board
    setAuto(false);
    const next = game.analysis.plies[at];
    if (next && next.uci === uci) go(at + 1); else tryInReview(uci);
  };
  $("#board").now = { st: trying, legal, idle: !legal.length, move, redraw: draw };
  const king = checkedKing(fen);
  if (king) marks = { ...marks, [king]: `${marks[king] || ""} in-check` };
  const cells = squares(fen, { last, marks, flip: flipped, coords: true });
  $("#board").className = `board ${cls}`;
  $("#board").replaceChildren(...cells);
  glide($("#board"), fen, flipped);
  const xy = (s) => { const f = s.charCodeAt(0) - 97, r = +s[1] - 1; return flipped ? [7.5 - f, r + 0.5] : [f + 0.5, 7.5 - r]; };
  if (cls) { // the mark in the corner of the square the bad move went to
    const [x, y] = xy(last.slice(2, 4));
    cells[Math.floor(y) * 8 + Math.floor(x)].append(el("b", { class: `corner ${cls}${y < 1 ? " low" : ""}${x > 7 ? " in" : ""}` }, MARK[cls]));
  }
  if (trying.promo) $("#board").append(promoBox(trying, fen.split(" ")[1] === "w", move));
  if (arrows.length) $("#board").append(svg("svg", { viewBox: "0 0 8 8" }, ...arrows.map(([uci, color]) => arrow(xy(uci.slice(0, 2)), xy(uci.slice(2, 4)), color))));
}
/** An arrow between the middles of two squares, in board units. */
function arrow([x1, y1], [x2, y2], color, size = 1) {
  const len = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / len, uy = (y2 - y1) / len;
  const bx = x2 - ux * 0.38 * size, by = y2 - uy * 0.38 * size, w = 0.22 * size;
  // A pale edge around it, so that it stands out on the darker boards too.
  return svg("g", { style: `stroke:${color};fill:${color};opacity:.9` },
    svg("path", { style: "stroke:var(--halo);fill:var(--halo)", "stroke-width": 0.1, "stroke-linejoin": "round", d: `M${x2} ${y2}L${bx - uy * w} ${by + ux * w}L${bx + uy * w} ${by - ux * w}Z` }),
    svg("line", { style: "stroke:var(--halo)", x1, y1, x2: bx, y2: by, "stroke-width": 0.14 * size + 0.09, "stroke-linecap": "round" }),
    svg("line", { x1, y1, x2: bx, y2: by, "stroke-width": 0.14 * size, "stroke-linecap": "round" }),
    svg("path", { stroke: "none", d: `M${x2} ${y2}L${bx - uy * w} ${by + ux * w}L${bx + uy * w} ${by - ux * w}Z` }));
}
// Your own arrows and circles. They belong to a position: going back to it shows them again.
const INKS = [["Red", "#c0392f"], ["Green", "#2e8b57"], ["Blue", "#2f6fb0"], ["Yellow", "#d09a1c"]];
let inkColor = INKS[0][1];
const FIREFOX = /Firefox/.test(navigator.userAgent);
const INK_KEYS = ["", "Ctrl", "Alt", "Ctrl Alt"]; // the key for each colour. Shift with the right button always opens the menu of Firefox, so it draws with the left button
/** The colour to draw with: a key held down picks another one. If that is the chosen colour already, the key gives red. */
function inkFor(e) {
  const i = (e.ctrlKey && e.altKey) || e.shiftKey ? 3 : e.ctrlKey ? 1 : e.altKey ? 2 : -1;
  return i < 0 ? inkColor : INKS[i][1] === inkColor ? INKS[0][1] : INKS[i][1];
}
/** Put the drawings of this position on the board. `draft`: the one being drawn. */
function drawInk(board, fen, flip, draft) {
  board.querySelector(".ink")?.remove();
  board.inkAt = { fen, flip };
  const list = [...(board.inks?.get(fen) || []), ...(draft ? [draft] : [])];
  if (!list.length) return;
  const xy = (s) => { const f = s.charCodeAt(0) - 97, r = +s[1] - 1; return flip ? [7.5 - f, r + 0.5] : [f + 0.5, 7.5 - r]; };
  board.append(svg("svg", { viewBox: "0 0 8 8", class: "ink" }, ...list.map(([from, to, color]) => {
    const [cx, cy] = xy(from);
    return from === to ? svg("circle", { cx, cy, r: 0.45, fill: "none", stroke: color, "stroke-width": 0.07, opacity: 0.9 }) : arrow([cx, cy], xy(to), color);
  })));
}
/** Drag with the right button to draw an arrow, click with it for a circle. The pen button does the same for the left button and for touch. */
function makeDrawable(board) {
  let draft = null, pen = false, ended = 0, held = false; // held: Shift was down with the right button, so the arrow stays yellow when Shift is let go
  board.inks = new Map();
  const under = (e) => { const c = document.elementFromPoint(e.clientX, e.clientY)?.closest(".sq"); return c && board.contains(c) ? c.dataset.sq : ""; };
  const inkAt = (e) => { if (draft && e.shiftKey) held = true; return held ? INKS[3][1] : inkFor(e); };
  const redraw = () => board.inkAt && drawInk(board, board.inkAt.fen, board.inkAt.flip, draft);
  const stop = (e) => { e.preventDefault(); e.stopPropagation(); };
  const erase = () => { if (board.inkAt) board.inks.delete(board.inkAt.fen); redraw(); };
  document.addEventListener("contextmenu", (e) => { if (board.contains(e.target) || draft || performance.now() - ended < 300) e.preventDefault(); }); // also when an arrow is let go beside the board
  board.addEventListener("pointerdown", (e) => {
    if (e.button !== 2 && !((pen || e.shiftKey) && !e.button)) { if (!e.button) erase(); return; } // a normal click clears the drawings
    if (e.target.closest(".promo")) return;
    const sq = under(e);
    stop(e);
    if (!sq) return;
    held = e.button === 2 && e.shiftKey;
    draft = [sq, sq, inkFor(e)];
    draft.fen = board.inkAt?.fen;
    board.setPointerCapture(e.pointerId);
    redraw();
  }, true);
  board.addEventListener("pointermove", (e) => {
    if (!draft) return;
    stop(e);
    const sq = under(e) || draft[1], color = inkAt(e);
    if (sq !== draft[1] || color !== draft[2]) { draft[1] = sq; draft[2] = color; redraw(); }
  }, true);
  for (const kind of ["keydown", "keyup"]) document.addEventListener(kind, (e) => { // a key pressed or let go while drawing changes the colour at once
    if (!draft || !["Control", "Shift", "Alt"].includes(e.key)) return;
    e.preventDefault();
    const color = inkAt(e); if (draft[2] !== color) { draft[2] = color; redraw(); }
  });
  board.addEventListener("pointerup", (e) => {
    if (!draft) return;
    stop(e);
    const [from, to, color] = draft, outside = !under(e), { fen } = draft;
    draft = null; ended = performance.now();
    if (held && e.shiftKey && FIREFOX) toast("Firefox opens its own menu with Shift. Let Shift go before the mouse button, or draw with Shift and the left button.");
    held = false;
    if (!outside && board.inkAt?.fen === fen) { // the position did not change while drawing
      const list = board.inks.get(fen) || [], old = list.find((d) => d[0] === from && d[1] === to);
      board.inks.set(fen, [...list.filter((d) => d !== old), ...(old && old[2] === color ? [] : [[from, to, color]])]); // the same once more takes it away
    }
    redraw();
  }, true);
  board.addEventListener("pointercancel", () => { draft = null; held = false; redraw(); });
  // the pen, its colours and an eraser
  const colors = el("div", { class: "group inks", hidden: true }, ...INKS.map(([name, color], i) => {
    const b = el("button", { title: tr(name) + (INK_KEYS[i] ? ` (${INK_KEYS[i]})` : ""), ariaLabel: name, onclick: () => { inkColor = color; document.querySelectorAll(".inks button").forEach((x) => x.classList.toggle("on", x.title === b.title)); } }, el("i"));
    b.classList.toggle("on", color === inkColor);
    b.firstChild.style.background = color;
    return b;
  }), el("button", { title: "Erase drawings", ariaLabel: "Erase drawings", onclick: erase }, icon("bin")));
  const button = el("button", { title: "Draw on the board (or drag with the right mouse button)", ariaLabel: "Draw on the board", onclick: () => {
    pen = !pen;
    button.classList.toggle("on", pen); button.ariaPressed = String(pen); colors.hidden = !pen; board.classList.toggle("pen", pen);
    if (pen) toast("Drag to draw an arrow, click a square to circle it. Ctrl, Alt or both together change the colour.");
  } }, icon("pen"));
  const controls = board.closest(".board-col").querySelector(".controls"), share = controls.querySelector("[data-share]");
  if (share) share.after(button, colors); else controls.append(button, colors);
}
["#board", "#t-board", "#g-board", "#x-board"].forEach((id) => makeDrawable($(id)));

// ---------- arrows for Stockfish's best moves, in Review and on the analysis board ----------
let hints = 1; // how many; below zero: switched off, and how many there were
const hinted = new Map(), HINT_BOARDS = ["#board", "#x-board"].map((x) => $(x)); // position -> its best moves, best first
let hintNext = null, hintBusy = false, hintError = "";
function drawHints(board) {
  board.querySelector(".hints")?.remove();
  if (hints < 1 || !HINT_BOARDS.includes(board) || !board.inkAt) return;
  const { fen, flip } = board.inkAt, list = hinted.get(fen);
  if (!list) { if (board.id === "board") askHints(fen); return; } // the analysis board asks for its best moves itself
  const xy = (s) => { const f = s.charCodeAt(0) - 97, r = +s[1] - 1; return flip ? [7.5 - f, r + 0.5] : [f + 0.5, 7.5 - r]; };
  const drawn = list.slice(0, hints).map((uci, i) => { const a = arrow(xy(uci.slice(0, 2)), xy(uci.slice(2, 4)), "var(--hint)", [1, 0.75, 0.5][i]); a.style.opacity = [0.85, 0.6, 0.45][i]; return a; });
  if (drawn.length) board.append(svg("svg", { viewBox: "0 0 8 8", class: "hints" }, ...drawn.reverse())); // the best one on top
}
/** Ask for the position on the board in Review once you stop there. */
async function askHints(fen) {
  hintNext = fen;
  if (hintBusy) return;
  hintBusy = true;
  const board = $("#board"), here = (x) => shown() === "review" && hints > 0 && board.inkAt?.fen === x;
  while (hintNext) {
    const ask = hintNext;
    await wait(250);
    if (hintNext !== ask) continue;
    hintNext = null;
    if (!here(ask)) continue;
    try {
      const found = await api("/api/board/lines", "POST", { start: ask, moves: [] });
      hinted.set(ask, found.map((x) => x.line[0].uci)); hintError = "";
    } catch (e) { if (hintError !== e.message) toast(hintError = e.message); }
    if (here(ask) && hinted.has(ask)) drawHints(board);
  }
  hintBusy = false;
}
function setHints(n) {
  hints = n;
  document.querySelectorAll("[data-hints]").forEach((b) => { b.classList.toggle("on", n > 0); b.ariaPressed = String(n > 0); });
  document.querySelectorAll(".hint-count").forEach((g) => { g.hidden = n < 1; [...g.children].forEach((b, i) => { b.classList.toggle("on", i + 1 === n); b.ariaPressed = String(i + 1 === n); }); });
  HINT_BOARDS.forEach(drawHints);
}
for (const board of HINT_BOARDS) {
  const choose = (n) => { setHints(n); saveSetting({ hints: n }); };
  const button = el("button", { title: "Arrows for Stockfish's best moves", ariaLabel: "Arrows for Stockfish's best moves", onclick: () => choose(-hints) }, icon("chip"));
  button.dataset.hints = "";
  board.closest(".board-col").querySelector(".controls .inks").after(button, el("div", { class: "group hint-count", role: "group", ariaLabel: "How many arrows" }, ...[1, 2, 3].map((n) => el("button", { title: n > 1 ? `The best ${n} moves` : "Only the best move", onclick: () => choose(n) }, String(n)))));
}
setHints(hints);
/** The clock of a player at this point of the game, or the time used so far when the game had no clock. */
function timeAt(color) {
  const past = game.analysis.plies.slice(0, at).filter((p) => p.color === color), all = game.analysis.plies.filter((p) => p.color === color);
  const last = past.at(-1), clocked = all.some((p) => p.clock !== null);
  if (!all.some((p) => p.spent !== null || p.clock !== null)) return null;
  const limit = parseInt(game.info.TimeControl, 10);
  const t = clocked ? (last ? last.clock : limit || null) : past.reduce((sum, p) => sum + (p.spent || 0), 0);
  return t === null ? null : el("span", { class: "time", title: clocked ? "Time left" : "Time used" }, stamp(t));
}
/** 75 -> "1:15", 3700 -> "1:01:40" */
const stamp = (s) => { const t = Math.max(0, Math.floor(s)), two = (n) => String(n).padStart(2, "0"); return t < 3600 ? `${Math.floor(t / 60)}:${two(t % 60)}` : `${Math.floor(t / 3600)}:${two(Math.floor(t / 60) % 60)}:${two(t % 60)}`; };
const thought = (p) => (p.spent === null || p.spent === undefined ? null : el("p", { class: "muted timed" }, icon("clock"), `Thought for ${stamp(p.spent)}.`));
function drawPlayers(fen) {
  const { summary } = game.analysis;
  const bar = (color) => {
    const elo = game.info[color === "white" ? "WhiteElo" : "BlackElo"];
    const won = game.result === (color === "white" ? "1-0" : "0-1");
    return [el("i", { class: `dot ${color}` }), el("strong", {}, game[color]),
      /^\d+$/.test(elo) ? el("span", { class: "muted" }, elo) : null, game.side === color ? el("small", {}, "you") : null,
      won ? el("small", { class: "won" }, "won") : null, taken(fen, game.analysis.start.fen, color),
      summary[color].accuracy === null ? null : el("span", { class: "right muted", title: "Accuracy" }, `${summary[color].accuracy}%`), timeAt(color)].filter(Boolean);
  };
  const plies = game.analysis.plies, sum = (list) => list.reduce((t, p) => t + (p.spent || 0), 0);
  $("#r-time").hidden = !plies.some((p) => p.spent !== null);
  $("#r-time span").textContent = `${stamp(sum(plies.slice(0, at)))} / ${stamp(sum(plies))}`;
  $("#p-top").replaceChildren(...bar(flipped ? "white" : "black"));
  $("#p-bottom").replaceChildren(...bar(flipped ? "black" : "white"));
}
function svg(tag, attrs, ...kids) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  n.append(...kids);
  return n;
}
function evalText(p) {
  if (p.mate === 0) return "#";
  if (p.mate !== null) return `${p.mate < 0 ? "-" : ""}M${Math.abs(p.mate)}`;
  const text = (p.cp / 100).toFixed(1);
  return /^-?0\.0$/.test(text) ? "0.0" : (p.cp > 0 ? "+" : "") + text;
}
function drawEval(bar, p, flip) {
  const text = bar.querySelector("span");
  bar.classList.toggle("flip", flip);
  bar.querySelector("div").style.height = p.win + "%";
  bar.title = evalText(p);
  text.textContent = evalText(p).replace(/^[+-]/, "");
  const whiteAhead = p.win >= 50;
  text.className = `${whiteAhead === flip ? "up" : ""} ${whiteAhead ? "" : "on-dark"}`;
}
/** Winning chances through a game: light is White's share. list: [{win, cp, mate, cls, name}], the start first.
 *  Click or drag to go to a move. `room`: leave space for at least this many moves. */
/** Where the middlegame and the endgame begin, by the same rule as the report: up to six pieces besides kings and pawns is an endgame, else the first ten moves are the opening. */
function phases(fens) {
  if (!fens.every(Boolean)) return []; // a game that was begun with an older version
  const at = fens.slice(0, -1).map((fen) => { const [men, , , , , number] = fen.split(" "); return (men.match(/[qrbn]/gi) || []).length <= 6 ? 2 : +number <= 10 ? 0 : 1; });
  const n = at.length, end = at.indexOf(2) < 0 ? n : at.indexOf(2), middle = at.indexOf(1) < 0 ? end : Math.min(at.indexOf(1), end);
  return [["Opening", 0, middle], ["Middlegame", middle, end], ["Endgame", end, n]].filter(([, a, b]) => b > a);
}
const phaseLines = (parts) => parts.slice(1).map(([, x]) => svg("line", { class: "phase", x1: x, x2: x, y1: 0, y2: 100, "vector-effect": "non-scaling-stroke" }));
/** The names above the chart. One too narrow for its name shows it when pointed at. */
const phaseNames = (parts, span) => el("div", { class: "phases" }, ...parts.map(([name, a, b]) => { const s = el("span", { title: name }, b - a > span * 0.15 ? name : ""); s.style.width = `${(100 * (b - a)) / span}%`; return s; }));
function chart(box, list, { at, pick, room = 1 }) {
  const parts = phases(list.map((p) => p.fen));
  const n = list.length - 1, span = Math.max(n, room), line = list.map((p, i) => `${i} ${100 - p.win}`).join("L");
  const spot = (cls, i) => { const d = el("i", { class: cls }); d.style.left = `${(100 * i) / span}%`; d.style.top = `${100 - list[i].win}%`; return d; };
  const cursor = svg("line", { class: "cursor", y1: 0, y2: 100, "vector-effect": "non-scaling-stroke" });
  const tip = el("div", { class: "tip", hidden: true });
  const plot = el("div", { class: "plot" },
    svg("svg", { viewBox: `0 0 ${span} 100`, preserveAspectRatio: "none", role: "img", "aria-label": tr("Winning chances through the game") },
      svg("rect", { class: "black", width: n, height: 100 }), svg("path", { class: "white", d: `M0 100L${line}L${n} 100Z` }),
      svg("line", { class: "middle", x1: 0, x2: span, y1: 50, y2: 50, "vector-effect": "non-scaling-stroke" }),
      svg("path", { class: "edge", d: `M${line}`, "vector-effect": "non-scaling-stroke" }), ...phaseLines(parts), cursor),
    ...list.map((p, i) => (p.cls === "blunder" || p.cls === "mistake" ? spot(`spot ${p.cls}`, i) : null)), tip);
  const toMove = (e) => { const r = plot.getBoundingClientRect(); return Math.max(0, Math.min(n, Math.round(((e.clientX - r.left) / r.width) * span))); };
  plot.onpointerdown = (e) => { if (!e.button) pick(toMove(e)); };
  plot.onpointermove = (e) => {
    const i = toMove(e), p = list[i];
    if (e.buttons & 1) pick(i);
    tip.hidden = false;
    tip.replaceChildren(el("b", {}, i ? fig(p.name + (MARK[p.cls] || "")) : "Start"), el("span", {}, evalText(p)));
    tip.style.left = `clamp(44px, ${(100 * i) / span}%, 100% - 44px)`;
  };
  plot.onpointerleave = () => { tip.hidden = true; };
  box.moveTo = (i) => {
    cursor.setAttribute("x1", i); cursor.setAttribute("x2", i);
    plot.querySelector(".here")?.remove();
    plot.append(spot("here", i));
  };
  box.replaceChildren(phaseNames(parts, span), plot);
  box.moveTo(Math.min(at, n));
}
const moveName = (p) => `${p.number}${p.color === "white" ? "." : "…"} ${p.san}`;
function drawGraph() {
  const { plies, start } = game.analysis;
  $("#graph").hidden = game.plain;
  if (!game.plain) chart($("#graph"), [start, ...plies.map((p) => ({ ...p, name: moveName(p) }))], { at, pick: (i) => { if (i !== at || line) go(i); } });
  timeChart($("#times"), plies, phases([start, ...plies].map((p) => p.fen)));
}
/** Seconds spent on each move: White's bars go up, Black's go down, mistakes and blunders in their colour. */
function timeChart(box, plies, parts) {
  const most = Math.max(...plies.map((p) => p.spent || 0));
  box.hidden = !most; box.moveTo = null;
  if (!most) return box.replaceChildren();
  const n = plies.length, tip = el("div", { class: "tip", hidden: true }), here = svg("rect", { class: "now", y: 0, width: 1, height: 100 });
  const plot = el("div", { class: "plot" }, svg("svg", { viewBox: `0 0 ${n} 100`, preserveAspectRatio: "none", role: "img", "aria-label": tr("Time spent on each move") }, here,
    ...plies.map((p, i) => { const h = p.spent ? Math.max(2, (47 * p.spent) / most) : 0, bad = p.cls === "blunder" || p.cls === "mistake"; return svg("rect", { class: `bar ${p.color} ${bad ? p.cls : ""}`, x: i + 0.12, width: 0.76, y: p.color === "white" ? 50 - h : 50, height: h }); }),
    svg("line", { class: "axis", x1: 0, x2: n, y1: 50, y2: 50, "vector-effect": "non-scaling-stroke" }), ...phaseLines(parts)),
    el("span", { class: "most", title: "The longest think" }, icon("clock"), stamp(most)), tip);
  const under = (e) => { const r = plot.getBoundingClientRect(); return Math.max(0, Math.min(n - 1, Math.floor(((e.clientX - r.left) / r.width) * n))); };
  plot.onpointerdown = (e) => { if (!e.button) go(under(e) + 1); };
  plot.onpointermove = (e) => {
    const i = under(e), p = plies[i];
    if (e.buttons & 1 && i + 1 !== at) go(i + 1);
    tip.hidden = false;
    tip.replaceChildren(el("b", {}, fig(moveName(p) + (MARK[p.cls] || ""))), el("span", {}, p.spent === null ? "–" : p.spent < 10 ? tr("{*} sec").replace("{*}", p.spent) : stamp(p.spent)));
    tip.style.left = `clamp(50px, ${(100 * (i + 0.5)) / n}%, 100% - 50px)`;
  };
  plot.onpointerleave = () => { tip.hidden = true; };
  box.moveTo = (i) => { here.setAttribute("x", i - 1); here.setAttribute("visibility", i ? "visible" : "hidden"); };
  box.replaceChildren(plot); box.moveTo(at);
}
/** What the better move would have done, in one line beside the mistake. */
function instead(c, step) {
  const first = c.best_line && c.best_line[0];
  if (!first || !first.text || ["Missed tactic", "Missed mate"].includes(c.why.theme)) return null; // there the text above says it already
  const move = el("b", { dir: "ltr" }, fig(first.san));
  return el("p", { class: "instead" }, icon("check"), el("span", {}, el("span", { class: "label" }, "Better:"), " ", step ? el("button", { onclick: step, title: "Show it on the board" }, move) : move, " ", el("span", {}, fig(first.text))));
}
/** What each side has taken: small pictures of the pieces, and how far ahead it is. */
const WORTH = { q: 9, r: 5, b: 3, n: 3, p: 1 };
function taken(fen, start, color) {
  const count = (f) => { const out = {}; for (const c of Object.values(piecesOf(f))) out[c] = (out[c] || 0) + 1; return out; };
  const now = count(fen), then = count(start), of = (k, mine) => ((color === "white") === mine ? k.toUpperCase() : k);
  const lost = {};
  let promoted = 0, ahead = 0;
  for (const k of "qrbnp") {
    const theirs = of(k, false), gone = (then[theirs] || 0) - (now[theirs] || 0);
    lost[k] = Math.max(0, gone); if (k !== "p") promoted += Math.max(0, -gone);
    ahead += WORTH[k] * ((now[of(k, true)] || 0) - (now[theirs] || 0));
  }
  lost.p = Math.max(0, lost.p - promoted);
  const pictures = [..."pnbrq"].filter((k) => lost[k]).map((k) => el("span", {}, ...Array.from({ length: lost[k] }, () =>
    el("img", { src: `/pieces/${root.dataset.pieces}/${color === "white" ? "b" : "w"}${k.toUpperCase()}.svg`, alt: "" }))));
  return pictures.length || ahead > 0 ? el("span", { class: "taken-row", title: "Pieces taken" }, ...pictures, ahead > 0 ? el("b", {}, `+${ahead}`) : null) : null;
}

/** A suggested line: the first moves explained in words, the rest as plain moves. */
function lineBox(title, ply, key) {
  const moves = ply[key];
  if (!moves.length) return null;
  const button = (m, i) => el("button", { dir: "ltr", class: line && line.key === key && line.i === i ? "on" : "", onclick: () => { line = { key, i }; draw(); } },
    fig(m.san));
  const i = line && line.key === key ? line.i : -1;
  const arrow = (d, label, off) => { const b = el("button", { title: label, ariaLabel: label, disabled: off, onclick: () => stepLine(key, d) }, svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" }, svg("path", { d: d < 0 ? "M15 6l-6 6 6 6" : "M9 6l6 6-6 6" }))); b.dataset.walk = `${key}${d}`; return b; };
  return el("div", { class: "line" }, el("h3", {}, title), twoColumns(moves, button), el("div", { class: "walk" },
    el("div", { class: "group", dir: "ltr" }, arrow(-1, "Previous move of this line", i < 0), el("span", {}, `${i + 1} / ${moves.length}`), arrow(1, "Next move of this line", i === moves.length - 1)),
    i < 0 ? null : el("button", { class: "home", onclick: leaveLine }, "Back to the game")));
}
/** Moves with White's and Black's in their own columns: the first four or five with words beside them, the rest in pairs. */
function twoColumns(moves, cell, explained = 4) {
  if (moves[explained] && moves[explained].text && moves[explained].num === "") explained += 1; // keep White's and Black's move together
  const rows = [], number = (t) => el("span", { class: "no", dir: "ltr" }, t);
  let white = !/\.\.\./.test(moves[0]?.num || ""), count = parseInt(moves[0]?.num, 10);
  moves.forEach((m, i) => {
    if (white || !i || i <= explained) rows.push([number(white || !i ? `${count}${white ? "." : "…"}` : i === explained ? `${count}…` : ""), "", "", ""]);
    const row = rows.at(-1);
    row[white ? 1 : 2] = cell(m, i);
    if (i < explained) row[3] = el("span", { class: "words" }, m.text || "");
    if (!white) count += 1;
    white = !white;
  });
  return el("ol", { class: "steps" }, el("li", { class: "sides" }, el("span"), el("i", { class: "dot white", title: "White" }), el("i", { class: "dot black", title: "Black" }), el("span")),
    ...rows.map((r) => el("li", {}, ...r.map((c) => (c === "" ? el("span") : c)))));
}
/** Simple explanations keep to the two most important points. */
const pointsOf = (w) => (EASY ? w.points.slice(0, 2) : w.points);
const saveMistake = (id, body) => api(`/api/mistakes/${id}`, "POST", body).catch((e) => tell(e.message));
function noteBox(m) {
  return el("textarea", { rows: 2, class: "note", placeholder: "Your note", value: m.note, ariaLabel: "Your note", dir: "auto",
    onchange: (e) => { m.note = e.target.value; saveMistake(m.id, { note: m.note }); } });
}
function chanceBar(before, after) {
  const was = el("i", { class: "was" }), now = el("i", { class: "now" });
  was.style.width = `${before}%`; now.style.width = `${after}%`;
  return el("div", { class: "chance" },
    el("p", {}, "Winning chances fell from ", el("b", {}, `${before}%`), " to ", el("b", {}, `${after}%`), RTL ? " رسید." : null),
    el("div", { class: "track" }, was, now));
}
const labels = (list) => (list && list.length ? el("ul", { class: "labels" }, ...list.map((m) => el("li", {}, chip(m.tag), el("span", {}, m.text)))) : null);
function positionLink() {
  const fen = line ? game.analysis.plies[at - 1][line.key][line.i].fen : at ? game.analysis.plies[at - 1].fen : game.analysis.start.fen;
  return el("a", { class: "link", target: "_blank", rel: "noopener noreferrer",
    href: `https://lichess.org/analysis/standard/${fen.replaceAll(" ", "_")}${flipped ? "?color=black" : ""}` }, "Open this position on Lichess");
}
/** "Great move" with its sign, what that means, and the engine's choice when it was another one. */
function rankLine(p) {
  const [k, , mark, about] = RANKS.find(([id]) => id === rankOf(p));
  return el("div", { class: "rank" }, el("p", {}, el("i", { class: `mark ${k}`, ariaHidden: "true" }, mark), el("b", {}, LABEL[k])), k === "best" ? null : el("p", {}, about),
    p.cls === "good" && k !== "book" ? el("p", {}, fig(`The engine slightly prefers ${p.best.san}.`)) : null);
}
function drawCoach(ply) {
  const box = $("#coach");
  const put = (...kids) => box.replaceChildren(...kids.filter(Boolean), positionLink());
  if (game.plain) {
    const job = el("div", { class: "card", id: "r-job" });
    put(ply ? el("div", { class: "card" }, el("p", { class: "muted" }, `${game[ply.color]} played`), el("h2", {}, fig(`${ply.number}${ply.color === "white" ? "." : "…"} ${ply.san}`)), labels(ply.motifs), thought(ply))
      : el("div", {}, el("h2", {}, "Just the game"), el("p", { class: "muted" }, "Step through the game with the arrow keys. Analyse it to see the mistakes and why they were wrong.")), job);
    return drawJob();
  }
  if (!ply) {
    const n = game.analysis.plies.filter((p) => p.why && mine(p)).length;
    return put(el("h2", {}, n ? `${n} ${n === 1 ? "moment" : "moments"} to look at` : "No mistakes found"),
      el("p", { class: "muted" }, n ? "Use Next mistake or the down arrow key to go through them." : "Step through the game with the arrow keys."));
  }
  const player = game[ply.color], number = `${ply.number}${ply.color === "white" ? "." : "…"}`;
  if (!ply.why) return put(el("div", { class: `card ranked ${rankOf(ply)}` }, mine(ply) ? praise(ply, rankOf(ply)) : null, el("p", { class: "muted" }, `${player} played`), el("h2", {}, fig(`${number} ${ply.san}`)),
    rankLine(ply),
    labels(ply.motifs), el("p", { class: "muted" }, `Evaluation ${evalText(ply)}`), thought(ply)), knownHere(ply));
  const w = ply.why, prev = at > 1 ? game.analysis.plies[at - 2] : game.analysis.start, saved = game.mistakes[ply.ply];
  put(
    el("div", { class: `card ${ply.cls}` }, mine(ply) ? speaker(ply, w.theme, ply.cls) : speaker(ply, "theirs"),
      el("div", { class: "chips" }, badge(ply.cls), ply.miss ? missBadge() : null, chip(w.theme), w.idea ? chip(w.idea) : null),
      el("p", { class: "muted" }, `${player} played`), el("h2", {}, fig(`${number} ${w.title}`)),
      el("p", {}, fig(w.text)), instead(ply, () => { setAuto(false); line = { key: "best_line", i: 0 }; draw(); }),
      w.points.length ? el("ul", {}, ...pointsOf(w).map((t) => el("li", {}, fig(t)))) : null,
      chanceBar(...w.chance), el("p", { class: "muted" }, `Evaluation ${evalText(prev)} → ${evalText(ply)}`), thought(ply),
      lineBox("What happens next", ply, "reply_line")),
    el("div", { class: "card better" }, el("h3", {}, "Better move"), el("h2", {}, fig(ply.best.san)), el("p", {}, fig(w.better)),
      lineBox("How it continues", ply, "best_line")),
    el("div", { class: "card remember speaker" }, coachButton(), el("div", {}, el("p", {}, coachName(), " ", w.lesson), el("p", {}, el("b", {}, w.habit)), lessonLink(w.study))),
    ply.motifs.length ? el("div", { class: "card" }, el("h3", {}, "What the played move does"), labels(ply.motifs)) : null,
    knownHere(ply, w.study),
    saved && mine(ply) && !(game.guest && game.side === "both") ? el("button", { class: "practise", onclick: () => practise(saved.id) }, "Practise this mistake") : null,
    saved ? el("div", { class: "card" }, el("h3", {}, "Your note"), noteBox(saved)) : null);
}

/** In a game without an analysis: the button that starts it, or how far it is. */
function drawJob() {
  const box = $("#r-job"), g = game && allGames.find((x) => x.id === game.id);
  if (!box) return;
  const post = (body) => act(`/api/games/${game.id}`, "POST", body);
  if (g && ["running", "waiting"].includes(g.status)) return box.replaceChildren(el("div", { class: "job" }, el("progress", { max: 100, value: g.progress || 0 }), el("span", {}, g.status === "running" ? "Analysing" : "Waiting"), el("button", { onclick: () => post({ stop: true }) }, "Stop")));
  box.replaceChildren(...[el("h3", {}, "This game is not analysed yet"), g && g.status === "error" ? el("p", { class: "error" }, g.error || "Analysis failed") : null,
    el("p", {}, "Stockfish looks at every move. You can go on looking at the game meanwhile."), el("button", { class: "primary", onclick: () => post({ level: $("#level").value }) }, "Analyse this game")].filter(Boolean));
}
/** The analysis of the game that is open has finished: show it, at the same move. */
async function freshAnalysis() {
  const old = game;
  if (allGames.find((g) => g.id === old.id)?.status !== "done") return shown() === "review" && drawJob();
  let r;
  try { r = await api(`/api/games/${old.id}`); } catch { return; } // tried again with the next look at the list
  if (game !== old || r.plain) return;
  trail.forEach((p) => { if (p.of === old) p.of = r; });
  r.now = old.now;
  game = r;
  buildReview();
  if (shown() === "review") draw();
  bringKnown(r.id);
}

/** What the game was: its opening, the kind of middlegame and endgame, traps and ideas from the lessons. */
async function bringKnown(id) {
  const now = game;
  let r;
  try { r = await api("/api/found/game", "POST", { id }); } catch { return; } // the review works without it
  now.known = r;
  if (game !== now) return;
  drawKnown();
  drawCoach(at ? game.analysis.plies[at - 1] : null);
}
const toLearning = (kind, open) => { run = { ask: { kind }, items: [], results: [] }; show("puzzles"); open(); };
const trapLine = (t) => `${t.color === "white" ? "White" : "Black"} ${t.fell ? "fell into it" : "avoided it"}`;
const ideaLine = (x) => (x.text ? `${x.color === "white" ? "White" : "Black"} ${x.text}` : "On the board in this game");
function drawKnown() {
  const { phases: parts, traps: met, ideas } = game.known, icons = { Opening: "file", Middlegame: "swords", Endgame: "king" };
  const jump = (plies) => () => { const list = plies.slice(); jumpTo((p) => list.includes(p.ply)); };
  $("#r-known").hidden = !parts.length && !met.length && !ideas.length;
  $("#r-known").replaceChildren(el("h3", {}, "What this game was"),
    el("div", { class: "known-parts" }, ...parts.map((p) => el("div", { class: "known-part" }, el("small", {}, icon(icons[p.phase]), p.phase),
      el("button", { class: "known-name", title: "Go to this moment", disabled: !p.ply, onclick: jump([p.ply]) }, p.name),
      p.about ? el("p", {}, p.about) : null,
      p.family ? el("button", { class: "with-icon lesson-link", onclick: () => toLearning("openings", () => libraryPage(p.family)) }, icon("eye"), el("span", {}, "Learn this opening")) : lessonLink(p.study)))),
    met.length || ideas.length ? el("ul", { class: "known-list" },
      ...met.map((t) => el("li", { class: "trap" }, el("button", { title: "Go to this moment", onclick: jump([t.ply]) }, icon("bolt"), el("b", {}, t.name), el("span", {}, trapLine(t))),
        el("button", { class: "small", onclick: () => toLearning("traps", () => trapPage(t.id)) }, "See this trap"))),
      ...ideas.filter((x) => lessonNames[x.study]).map((x) => el("li", {}, el("button", { title: "Go to this moment", onclick: jump(x.plies) }, x.color ? el("i", { class: `dot ${x.color}` }) : icon("eye"), el("b", {}, lessonNames[x.study]), el("span", {}, ideaLine(x)), x.plies.length > 1 ? el("small", {}, `${x.plies.length} times`) : null),
        el("button", { class: "small", onclick: () => openLesson(x.study) }, "Lesson")))) : null);
}
/** The same, for the move on the board. */
function knownHere(ply, said) {
  if (!ply || !game.known) return null;
  const { phases: parts, traps: met, ideas } = game.known;
  const rows = [
    ...parts.filter((p) => p.ply === ply.ply).map((p) => el("p", {}, el("span", { class: "muted" }, p.phase), " ", el("b", {}, p.name))),
    ...met.filter((t) => t.ply === ply.ply).map((t) => el("p", {}, el("b", {}, t.name), " ", el("span", {}, trapLine(t)))),
    ...ideas.filter((x) => x.study !== said && x.plies.includes(ply.ply) && lessonNames[x.study]).map((x) => el("p", {}, lessonLink(x.study)))];
  return rows.length ? el("div", { class: "card here" }, el("h3", {}, "Seen here"), ...rows) : null;
}
const lessonNames = {}; // "middle/fork": "Double attack"
api("/api/ideas").then((r) => Object.assign(lessonNames, r)).catch(() => {});
/** The lesson that teaches this kind of mistake. */
const lessonLink = (study) => (lessonNames[study] ? el("button", { class: "with-icon lesson-link", onclick: () => openLesson(study) }, icon("eye"), el("span", {}, tr("Lesson:"), " ", lessonNames[study])) : null);
function openLesson(study) {
  const [part, id] = study.split("/");
  run = { ask: { kind: PARTS[part].kind }, items: [], results: [] };
  show("puzzles");
  ideaPage(part, id);
}

// ---------- mistakes ----------
let mistakes = [], theme = "", limit = 30;
async function loadMistakes() {
  try { mistakes = await api("/api/mistakes"); } catch (e) {
    $("#mistake-list").replaceChildren(el("p", { class: "error" }, e.message));
    return;
  }
  drawMistakes();
}
$("#f-cls").onchange = $("#f-learned").onchange = () => { limit = 30; drawMistakes(); };
function drawMistakes() {
  const cls = $("#f-cls").value;
  const pool = mistakes.filter((m) => (!cls || m.cls === cls) && ($("#f-learned").checked || !m.learned));
  const count = {};
  pool.forEach((m) => (count[m.theme] = (count[m.theme] || 0) + 1));
  if (!count[theme]) theme = "";
  const btn = (label, value, n) => el("button", { class: theme === value ? "on" : "", onclick: () => { theme = value; limit = 30; drawMistakes(); } },
    value ? chip(value) : label, el("span", {}, String(n)));
  $("#themes").replaceChildren(btn("All", "", pool.length),
    ...Object.entries(count).sort((a, b) => b[1] - a[1]).map(([t, n]) => btn(t, t, n)));
  const list = pool.filter((m) => !theme || m.theme === theme);
  $("#m-title").textContent = tr(theme || "All mistakes");
  $("#mistake-list").replaceChildren(...(list.length ? [...list.slice(0, limit).map(entry),
    ...(list.length > limit ? [el("button", { onclick: () => { limit += 30; drawMistakes(); } }, `Show more (${list.length - limit} left)`)] : [])] : [el("p", { class: "empty" },
    mistakes.length ? "Nothing matches these filters." : "Mistakes from your analysed games are collected here.")]));
}
function entry(m) {
  return el("article", { class: `entry card ${m.cls}` },
    el("button", { class: "open", ariaLabel: `Open ${m.title}`, onclick: () => openGame(m.game_id, m.ply) },
      el("div", { class: "mini" }, ...squares(m.fen, { last: m.uci, flip: m.color === "black" }))),
    el("div", { class: "main" },
      el("div", { class: "chips" }, badge(m.cls), chip(m.theme), m.idea ? chip(m.idea) : null),
      el("button", { class: "names", onclick: () => openGame(m.game_id, m.ply) }, fig(`${m.number}${m.color === "white" ? "." : "…"} ${m.title}`)),
      el("p", { class: "muted" }, `${m[m.color]} played this · ${m.white} vs ${m.black} ${date(m.date)}`),
      el("p", {}, fig(m.text)), el("p", {}, fig(m.better)), m.habit ? habitLine(m.habit) : null, lessonLink(m.study),
      noteBox(m),
      el("button", { class: "practise", onclick: () => practise(m.id) }, "Practise"),
      el("button", { class: "practise", onclick: () => openShare({ fen: m.fen, last: m.uci, flip: m.color === "black", names: { white: m.white, black: m.black }, file: `mistake-${m.white}-${m.black}`,
        about: [`${m.number}${m.color === "white" ? "." : "…"} ${tr(m.title)}`, `${tr(m.text)} ${tr(m.better)}`].join("\n") }) }, "Share"),
      el("label", { class: "check" }, el("input", { type: "checkbox", checked: !!m.learned,
        onchange: async (e) => { m.learned = +e.target.checked; await saveMistake(m.id, { learned: !!m.learned }); drawMistakes(); } }), "Learned")));
}

// ---------- practice ----------
let run = null; // the current session: {ask, items, i, results, ...state of the current position}
const words = (t) => t.replace(/([A-Z0-9]+)/g, " $1").toLowerCase().trim();
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

async function openPractice() {
  if (!run) return todayPage(); // its page draws the menu too
  try { await fillMenu(); } catch (e) { $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
}
async function fillMenu() {
  markArea();
  const area = areaOf(run), o = await api(area === "learn" ? "/api/learn" : "/api/practice");
  if (areaOf(run) === area) (area === "learn" ? drawLearnMenu : drawMenu)(o);
}
function drawMenu(o) {
  $("#t-level").textContent = tr(`Your level: ${o.level}${o.tried ? `. ${o.solved} of ${o.tried} solved.` : ""}`);
  const same = (ask) => run && run.ask.kind === ask.kind && run.ask.theme === ask.theme;
  const item = (label, n, ask, off) => el("button", { class: same(ask) ? "on" : "", disabled: !!off, onclick: () => startPractice(ask) }, label, el("span", {}, n));
  $("#t-menu").replaceChildren(
    el("button", { class: run && run.ask.kind === "today" ? "on" : "", onclick: todayPage }, "Today's practice", el("span", {}, o.today ? String(o.today) : "")),
    item("Due for review", String(o.due), { kind: "due" }, !o.due),
    el("h3", {}, "From your games and lessons"),
    el("button", { class: run && (run.chain || run.ask.kind === "learned") ? "on" : "", onclick: learnedPage }, "What you learned", el("span", {}, o.learned ? String(o.learned) : "")),
    item("My own mistakes", String(o.own_new), { kind: "own" }, !o.own_new),
    el("h3", {}, "Puzzles"),
    el("button", { class: run && run.ask.kind === "daily" ? "on" : "", onclick: () => startPractice({ kind: "daily" }) }, "Puzzle of the day"),
    el("button", { class: run && run.ask.kind === "rush" ? "on" : "", onclick: rushMenu }, "Puzzle modes"),
    item("Mixed", "", { kind: "theme", theme: "Mixed" }),
    el("button", { class: run && run.ask.kind === "browse" ? "on" : "", onclick: browse }, "Browse all puzzles"),
    o.topics.length ? el("h3", {}, "Lichess puzzles like your mistakes") : "",
    ...o.topics.map(([t, n]) => item(chip(t), String(n), { kind: "theme", theme: t })),
    el("h3", {}, "Looking back"),
    el("button", { class: run && run.ask.kind === "progress" ? "on" : "", onclick: progress }, "Your progress"),
    el("button", { onclick: () => { past.kind = "puzzles"; show("history"); } }, "History"),
    el("p", { class: "muted" }, o.file ? "Puzzles come from the file on this computer." : "Puzzles come from Lichess over the internet. To practise offline, download the puzzle file in Settings."));
}
/** A short plan for the day: repeats, one lesson, then your own positions with puzzles like them. */
async function todayPage() {
  const me = sidePage("today", todayPage);
  let t, o;
  try { [t, o] = await Promise.all([api("/api/today"), api("/api/practice")]); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  const next = t.steps.find((s) => !s.done);
  const start = (s) => (s.id === "learned" ? playQueue(s.keys.map((key) => ({ key }))) : s.id === "lesson" ? ideaPage(s.part, s.lesson, false, true) : startPractice({ kind: "today", theme: s.id }));
  const about = { review: (s) => [`Repeat ${s.count} ${s.count === 1 ? "puzzle" : "puzzles"}`, "You missed these before, and today they are due."],
    learned: (s) => [`Repeat ${s.count} ${s.count === 1 ? "thing" : "things"} you learned`, "Lessons, lines or traps whose day has come."],
    lesson: (s) => [el("span", {}, tr("Lesson:"), " ", s.name), t.theme ? "This is where your games lose the most." : "A good place to begin."],
    practice: (s) => (s.own ? [`${s.own} of your own positions and 5 puzzles`, "First your own mistakes, then puzzles on the same idea."] : ["5 puzzles", "Lichess puzzles at your level."]) };
  $("#t-side").replaceChildren(el("div", { class: "today" }, el("h2", {}, "Today's practice"),
    el("p", {}, next ? (t.theme ? `About ${t.minutes} minutes, chosen from your own games.` : `About ${t.minutes} minutes to begin with.`) : "Done for today. Tomorrow there is a new plan."),
    t.theme && next ? el("div", { class: "chips" }, el("span", { class: "muted" }, "Your weak spot now:"), chip(t.theme)) : null,
    el("ol", {}, ...t.steps.map((s, i) => { const [title, text] = about[s.id](s); return el("li", { class: s.done ? "done" : s === next ? "next" : "" }, el("i", { ariaHidden: "true" }, s.done ? icon("check") : `${i + 1}`),
      el("div", {}, el("b", {}, title), el("p", { class: "muted" }, s.done ? "Done" : text)), el("button", { class: s === next ? "primary" : "", onclick: () => start(s) }, s.done ? "Again" : "Start")); })),
    next ? null : el("div", { class: "actions" }, el("button", { onclick: () => show("play") }, "Play a game")),
    el("h2", {}, "Or choose yourself"), el("div", { class: "zones" }, ...[
      ["bulb", "What you learned", "Lessons, lines, traps and endgames, from memory.", o.learned ? `${o.learned} due` : "", learnedPage],
      ["mark", "My own mistakes", "The positions where you went wrong. Find the better move.", o.own_new ? `${o.own_new} new` : "", () => startPractice({ kind: "own" }), !o.own_new],
      ["target", "Puzzles", "Lichess puzzles at your level, on every theme.", tr(`Rating ${o.level}`), () => startPractice({ kind: "theme", theme: "Mixed" })],
      ["bolt", "Puzzle modes", "Storm, Streak, Racer and more, against the clock.", "", rushMenu],
    ].map(([pic, name, text, n, go, off]) => el("button", { class: "zone", disabled: !!off, onclick: go }, el("b", { class: "titled" }, icon(pic), tr(name)), el("span", { class: "muted" }, text), n ? el("small", {}, n) : null)))));
}
const refreshMenu = () => fillMenu().catch(() => {});
function practise(id) { run = { ask: { kind: "mistake", mistake: id }, items: [] }; show("puzzles"); startPractice(run.ask); }

async function startPractice(ask) {
  visit();
  clearInterval(rushTimer);
  const mineRun = run = { ask, items: [], i: 0, results: [] };
  $("#t-side").replaceChildren(el("p", { class: "muted" }, "Getting puzzles…"));
  $("#t-left").hidden = true;
  refreshMenu();
  try {
    const items = await api("/api/practice/start", "POST", ask);
    if (run !== mineRun) return; // another session was started meanwhile
    run.items = items;
    if (items.length || ask.kind === "today") setPuzzle(0); else drawPractice();
  } catch (e) {
    if (run === mineRun) $("#t-side").replaceChildren(el("div", { class: "card" }, el("p", { class: "error" }, e.message), el("button", { onclick: () => startPractice(ask) }, "Try again")));
  }
}
function setPuzzle(i) {
  const item = run.items[i];
  if (!item && run.ask.kind === "today") api("/api/today/done", "POST", { step: run.ask.theme }).then(refreshMenu).catch((e) => tell(e.message));
  Object.assign(run, { i, step: 0, missed: false, saved: false, solved: false, busy: false, sel: "", marks: {}, promo: null, why: null, line: [],
    note: null, spent: 0, last: item && item.last, fen: item && item.steps[0].fen });
  drawPractice();
}
/** Back at a puzzle that was left in the middle of an answer: that move can be played again. */
function wakeUp(r) {
  const s = r.items[r.i] && r.items[r.i].steps[r.step];
  if (!s || !r.busy) return;
  Object.assign(r, { busy: false, sel: "", promo: null, marks: {}, note: null, fen: s.fen, last: r.step ? r.items[r.i].steps[r.step - 1].reply : r.items[r.i].last });
}
/** The first answer counts; later tries on the same puzzle are only for learning. */
function saveAnswer(right) {
  if (run.saved) return;
  run.saved = true; run.results[run.i] = right;
  api("/api/practice/result", "POST", { key: run.items[run.i].key, right, seconds: run.spent / 1000 }).then(refreshMenu).catch((e) => tell(e.message));
}
function missed(text, uci) {
  run.note = { bad: true, text }; run.missed = true;
  run.marks = uci ? { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong" } : {};
  saveAnswer(false);
  drawPractice();
}
function solved(text) {
  run.solved = true; run.busy = false; run.marks = {}; (run.times ||= [])[run.i] = run.spent;
  run.note = text ? { text } : null;
  saveAnswer(!run.missed);
  drawPractice();
}
/** Put the right move on the board, then the opponent's answer. */
async function advance(shownBy) {
  const now = run, item = run.items[run.i], i = run.i, s = item.steps[run.step];
  Object.assign(run, { fen: s.after, last: s.answer, sel: "", marks: {}, busy: true, why: null, note: shownBy ? null : { text: "Right." } });
  run.line.push(s.san);
  drawPractice();
  if (!s.reply) return solved(shownBy ? "" : run.missed ? "Right." : "Right, at the first try.");
  await settled($("#t-board"));
  await wait(350);
  if (run !== now || run.i !== i) return;
  run.step += 1; run.line.push(s.reply_san);
  Object.assign(run, { fen: item.steps[run.step].fen, last: s.reply, busy: !!shownBy, note: shownBy ? null : { text: "Right. Keep going." } });
  drawPractice();
}
async function answer(uci) {
  const now = run, i = run.i, item = run.items[i], s = item.steps[run.step];
  run.sel = ""; run.promo = null;
  if (uci === s.answer) return advance();
  if (s.mates[uci]) { Object.assign(run, { fen: s.mates[uci], last: uci }); return solved("Right, that is checkmate too."); }
  run.why = null;
  if (item.kind !== "own") {
    missed("Not this move. Try again.", uci);
    // The reason follows when Stockfish has it; trying again need not wait for it.
    const step = run.step, check = (run.check = {});
    api("/api/practice/check", "POST", { fen: s.fen, move: uci, best: s.answer }).then((r) => {
      if (run !== now || run.i !== i || run.step !== step || run.check !== check || run.solved) return;
      if (r.right) run.note = { bad: true, text: `${r.san} is good too, but there is something even stronger. Try again.` };
      else run.why = r.why;
      drawPractice();
    }).catch(() => {}); // without Stockfish the puzzle still works
    return;
  }
  if (uci === item.played) { run.why = item.why; return missed("That is the move from the game. Look for something better.", uci); }
  Object.assign(run, { busy: true, marks: {}, fen: moved(s.fen, uci), last: uci, note: { text: "Checking your move with Stockfish…" } });
  const back = () => Object.assign(run, { fen: s.fen, last: run.step ? item.steps[run.step - 1].reply : item.last });
  drawPractice();
  let r;
  try { r = await api("/api/practice/check", "POST", { fen: s.fen, move: uci, best: s.answer }); } catch (e) {
    if (run !== now || run.i !== i) return;
    back(); run.busy = false; run.note = { bad: true, text: e.message };
    return drawPractice();
  }
  if (run !== now || run.i !== i) return;
  run.busy = false;
  run.why = r.why || null;
  if (!r.right) back();
  if (!r.right) return missed(`${r.san} is not good enough here. Try again.`, uci);
  Object.assign(run, { fen: r.fen, last: uci });
  solved(`Right: ${r.san} is good too. Stockfish's first choice is ${s.san}.`);
}
function hint() {
  if (!run.items[run.i]) return; // another page is opening
  const s = run.items[run.i].steps[run.step];
  run.missed = true; saveAnswer(false);
  run.marks = { [s.answer.slice(0, 2)]: "sel" };
  run.note = { text: "Move the marked piece." };
  drawPractice();
}
async function showSolution() {
  const now = run, i = run.i;
  if (!run.items[i]) return;
  run.missed = true; saveAnswer(false);
  while (run === now && run.i === i && !run.solved) { await advance(true); await settled($("#t-board")); await wait(500); }
}

function drawPractice() {
  const item = run && run.items[run.i], side = $("#t-side");
  $("#t-left").hidden = !item;
  if (!item) return side.replaceChildren(practiceEnd());
  const white = item.steps[0].fen.split(" ")[1] === "w", s = item.steps[run.step];
  drawPlayable($("#t-board"), run, { flip: !white, white, legal: s.legal, idle: run.busy || run.solved, move: answer });
  $("#t-turn").replaceChildren(el("i", { class: `dot ${white ? "white" : "black"}` }), el("strong", {}, `You play ${white ? "White" : "Black"}`));
  $("#t-walk").hidden = true; $("#t-time").hidden = false; $("#t-time").textContent = stamp(run.spent / 1000);
  $("#t-dots").replaceChildren(...run.items.map((_, i) => el("i", { class: `${run.results[i] === undefined ? "" : run.results[i] ? "yes" : "no"}${i === run.i ? " now" : ""}` })));

  const own = item.kind === "own", name = own ? item[item.color] : "";
  const note = run.note ? el("p", { class: `answer ${run.note.bad ? "bad" : run.solved ? "good" : ""}` }, fig(run.note.text)) : null;
  const next = el("button", { class: "primary", onclick: () => setPuzzle(run.i + 1) }, run.i + 1 < run.items.length ? "Next" : "Finish");
  const cards = [el("div", { class: `card ${run.solved ? (run.missed ? "mistake" : "better") : ""}` },
    el("div", { class: "chips" }, own ? badge(item.cls) : chip(`Rating ${item.rating}`), run.solved || !own ? (item.theme === "Mixed" ? null : chip(item.theme)) : null),
    el("h2", {}, own ? "Find a better move" : "Find the best move"),
    own ? el("p", {}, fig(`${name} played ${item.number}${item.color === "white" ? "." : "…"} ${item.played_san} here, against ${item[item.color === "white" ? "black" : "white"]}.`)) : null,
    note, run.solved ? el("p", { class: "muted timed" }, icon("clock"), `Time: ${stamp(run.spent / 1000)}`) : null,
    run.solved ? next : el("div", { class: "actions" }, el("button", { disabled: run.busy, onclick: hint }, "Hint"), el("button", { disabled: run.busy, onclick: showSolution }, "Show solution")))];
  if (run.solved && !lastSan(item).includes("#")) cards[0].append(el("button", { class: "after", onclick: () => playFrom(run.fen, white ? "white" : "black") }, "Play on against Stockfish"));
  if (run.solved) cards[0].append(el("button", { class: "after", onclick: () => openLab({ start: item.steps[0].fen, flip: !white, back: { label: "Back to the puzzle", go: () => show("puzzles") } }) }, "Try other moves"));
  if (run.why && !run.solved) cards.push(whyCard(run.why));
  if (run.solved && own) cards.push(el("div", { class: `card ${item.cls}` }, el("h3", {}, fig(`Why ${item.played_san} was wrong`)), el("p", {}, fig(item.text)), el("p", {}, fig(item.better)),
    item.habit ? habitLine(item.habit) : null, lessonLink(item.study), el("button", { onclick: () => openGame(item.game_id, item.ply) }, "Open in the game")));
  if (run.solved && !own) cards.push(el("div", { class: "card" }, el("h3", {}, "Solution"),
    stepList(item.line),
    el("p", { class: "muted" }, item.themes.map((t) => tr(words(t))).join(RTL ? "، " : ", ")),
    el("a", { class: "link", href: `https://lichess.org/training/${item.id}`, target: "_blank", rel: "noopener noreferrer" }, "Open on Lichess")));
  side.replaceChildren(...cards);
  if (run.solved) next.focus({ preventScroll: true });
}
const lastSan = (item) => (run.fen === item.steps.at(-1).after ? item.steps.at(-1).san : item.steps[run.step].mates[run.last] ? "#" : "");
/** Why a wrong answer is wrong, and what the opponent does about it. */
function whyCard(w, warn = false) {
  return el("div", { class: `card ${w.cls}` }, speaker(w, ...(warn ? ["warn"] : [w.theme, w.cls])), el("div", { class: "chips" }, badge(w.cls), chip(w.theme)),
    el("h2", {}, fig(w.title)), w.text ? el("p", {}, fig(w.text)) : null,
    w.points.length ? el("ul", {}, ...pointsOf(w).map((t) => el("li", {}, fig(t)))) : null, chanceBar(...w.chance),
    w.line.length ? el("div", { class: "line" }, el("h3", {}, fig(`After ${w.san}`)), stepList(w.line.slice(0, 4))) : null);
}
const stepList = (moves) => twoColumns(moves, (m) => el("b", { dir: "ltr" }, fig(m.san)), moves.length);

// ---------- all puzzles ----------
let shelf = { theme: "mix", level: "", themes: [], puzzles: [] };
async function browse() {
  visit();
  clearInterval(rushTimer);
  run = { ask: { kind: "browse" }, items: [], results: [], tag: "browse", again: browse };
  $("#t-left").hidden = true;
  refreshMenu();
  try {
    if (!shelf.themes.length) shelf.themes = (await api("/api/puzzles")).themes;
  } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (shelf.puzzles.length) drawShelf(); else fillShelf();
}
async function fillShelf() {
  const here = run;
  drawShelf("Getting puzzles…");
  let text = "";
  try {
    const r = await api("/api/puzzles", "POST", { theme: shelf.theme, level: +shelf.level || null });
    shelf.puzzles = r.puzzles; shelf.file = r.file;
  } catch (e) { shelf.puzzles = []; text = e.message; }
  if (run === here) drawShelf(text);
}
function drawShelf(text) {
  const pick = (label, value, options, set) => el("label", {}, label, el("select", { onchange: (e) => { set(e.target.value); fillShelf(); } },
    ...options.map(([v, t]) => el("option", { value: v, selected: v === value }, t))));
  const name = (t) => { const w = t === "mix" ? "all themes" : words(t); return w[0].toUpperCase() + w.slice(1); };
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "All puzzles"),
    el("div", { class: "bar" }, pick("Theme", shelf.theme, shelf.themes.map((t) => [t, name(t)]), (v) => (shelf.theme = v)),
      pick("Rating", shelf.level, [["", "Around my level"], ...[600, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2200, 2500].map((n) => [String(n), `About ${n}`])], (v) => (shelf.level = v)),
      el("button", { class: "primary", onclick: fillShelf }, "Show others")),
    text ? el("p", { class: "muted" }, text) : el("p", { class: "muted" }, shelf.file ? "24 random puzzles from the file on this computer. Click one to solve it." : "Puzzles from Lichess. Click one to solve it."),
    el("div", { class: "tiles" }, ...(text ? [] : shelf.puzzles).map((p) => {
      const black = p.fen.split(" ")[1] === "b";
      return el("article", { class: "tile" },
        el("button", { class: "open", ariaLabel: `Solve puzzle rated ${p.rating}`, onclick: () => { p.state ||= "opened"; startPractice({ kind: "puzzle", id: p.id, theme: shelf.theme }); } },
          el("div", { class: "mini" }, ...squares(p.fen, { last: p.last, flip: black }))),
        el("span", { class: "who" }, el("i", { class: `dot ${black ? "black" : "white"}` }), el("b", {}, `Rating ${p.rating}`), p.state && p.state !== "opened" ? el("small", {}, p.state) : null),
        el("span", { class: "muted" }, p.themes.map((t) => tr(words(t))).join(RTL ? "، " : ", ")));
    }))));
}
function practiceEnd() {
  const today = run && run.ask.kind === "today" ? el("button", { class: "primary", onclick: () => toList("today", todayPage) }, "Back to today's practice") : null;
  if (run && run.ask.kind === "daily" && run.items.length) return el("div", { class: "card" }, el("h2", {}, run.results[0] ? "Solved at the first try" : "This one comes back tomorrow"), el("p", {}, "There is a new puzzle of the day tomorrow."));
  if (run && run.ask.from) return el("div", { class: "card" }, el("h2", {}, run.results[0] ? "Solved at the first try" : "This one comes back tomorrow"),
    el("button", { class: "primary", onclick: () => backOr((p) => p.view === "history", () => show("history")) }, "Back to History"));
  if (run && run.ask.kind === "puzzle") return el("div", { class: "card" }, el("h2", {}, run.results[0] ? "Solved at the first try" : "This one comes back tomorrow"),
    el("button", { class: "primary", onclick: () => { const p = shelf.puzzles.find((x) => x.id === run.ask.id); if (p) p.state = run.results[0] ? "solved" : "missed"; toList("browse", browse); } }, "Back to all puzzles"));
  if (!run || !run.items.length) return el("div", {}, el("p", { class: "empty" }, today ? "Nothing to review right now." : "Nothing to review right now. Pick a theme on the left."), today);
  const right = run.results.filter(Boolean).length, total = run.items.length, again = ["mistake", "today"].includes(run.ask.kind) ? null : run.ask;
  return el("div", { class: "card" }, el("h2", {}, `${right} of ${total} right at the first try`),
    run.times ? el("p", { class: "muted timed" }, icon("clock"), `Time: ${stamp(run.times.reduce((a, b) => a + (b || 0), 0) / 1000)}`) : null,
    el("p", {}, right < total ? "The ones you missed come back tomorrow, under Due for review." : "Well done."),
    again && again.kind !== "due" ? el("button", { class: "primary", onclick: () => startPractice(again) }, "Continue") : null, today);
}

// ---------- timed run ----------
// lives: misses that end the run. combo: right moves in a row earn a bonus. skip: puzzles you may pass.
const RUNS = {
  storm: { name: "Storm", about: "Right moves in a row give extra time. A miss costs 10 seconds.", icon: "bolt", seconds: 180, combo: true },
  3: { name: "3 minutes", about: "A quick round for a short break.", icon: "clock", seconds: 180, lives: 3 },
  5: { name: "5 minutes", about: "A little more time to look before you move.", icon: "clock", seconds: 300, lives: 3 },
  mates: { name: "Checkmates", about: "Every puzzle ends in checkmate.", icon: "target", seconds: 180, lives: 3 },
  racer: { name: "Racer", about: "A race against three cars. Right moves in a row drive you faster.", icon: "flag", seconds: 90, combo: true, skip: 1 },
  streak: { name: "Streak", about: "How far do you get without a miss?", icon: "trend", lives: 1, skip: 1 },
  calm: { name: "No clock", about: "Think as long as you like.", icon: "even", lives: 3 },
};
const RUN_GROUPS = [["Against the clock", "Fast and fun. Good for seeing patterns quickly.", ["storm", "racer", "mates", "3", "5"]], ["Without a clock", "Best for thinking properly.", ["streak", "calm"]]];
const COMBO = [5, 12, 20, 30], BONUS = [3, 5, 7, 10]; // after this many right moves in a row; later every 10
/** A side page of Practice: no board, no puzzle in progress. */
function sidePage(kind, again, tag = kind) {
  visit();
  clearInterval(rushTimer);
  run = { ask: { kind }, items: [], results: [], again, tag, chain: coming };
  coming = null;
  $("#t-left").hidden = true;
  refreshMenu();
  return run;
}
let rushTimer;
async function rushMenu() {
  const here = sidePage("rush", rushMenu);
  let best = {};
  try { best = await api("/api/settings"); } catch { /* scores are only for show */ }
  if (run !== here) return;
  const facts = ({ seconds, lives, skip }) => [seconds ? (seconds % 60 ? `${seconds} seconds` : `${seconds / 60} minutes`) : null, lives === 1 ? "One miss ends it" : lives ? `${lives} misses end it` : null, skip ? "One skip" : null].filter(Boolean);
  const tile = (mode) => { const m = RUNS[mode], top = +best[`rush_best_${mode}`]; return el("button", { onclick: () => startRush(mode) }, el("span", { class: "sign" }, icon(m.icon)), el("b", {}, m.name),
    el("span", { class: "facts" }, ...facts(m).filter((f) => f !== m.name).map((f) => el("span", {}, f))), el("span", { class: "about" }, m.about), el("span", { class: "best" }, ...(top ? ["Best score", el("strong", {}, String(top))] : ["Not played yet"])), el("span", { class: "go" }, "Start")); };
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Puzzle modes"), el("p", {}, "Solve as many puzzles as you can. They start easy and get harder. What you miss comes back tomorrow."),
    ...RUN_GROUPS.flatMap(([name, about, modes]) => [el("h3", {}, name), about ? el("p", { class: "muted" }, about) : null, el("div", { class: "kinds" }, ...modes.map(tile))])));
}
async function startRush(mode) {
  const me = sidePage("rush", rushMenu, "run"), rules = RUNS[mode];
  $("#t-side").replaceChildren(el("p", { class: "muted" }, "Getting puzzles…"));
  let items, best = {};
  try { items = await api("/api/practice/rush", "POST", { mode }); best = await api("/api/settings"); } catch (e) {
    if (run === me) $("#t-side").replaceChildren(el("p", { class: "error" }, e.message));
    return;
  }
  if (run !== me) return;
  Object.assign(me, { mode, rules, list: items, n: -1, right: [], wrong: [], spent: 0, combo: 0, points: 0, skips: rules.skip || 0,
    begun: Date.now(), end: rules.seconds ? Date.now() + rules.seconds * 1000 : 0 });
  if (mode === "racer") { // your best run drives too, with a slower and a faster car beside it
    const goal = +best.rush_best_racer || 20;
    me.cars = [["Slow car", Math.max(3, Math.round(goal * 0.6))], [+best.rush_best_racer ? "Your best run" : "Steady car", goal], ["Fast car", Math.round(goal * 1.3) + 1]];
  }
  if (!items.length) return endRush(me);
  if (me.end) rushTimer = setInterval(() => {
    if (run !== me) return clearInterval(rushTimer);
    if (Date.now() >= me.end) return endRush(me);
    const clock = $("#rush-time");
    if (clock) { clock.textContent = minutes(me.end - Date.now()); clock.classList.toggle("low", me.end - Date.now() < 20000); }
    if (me.cars) driveCars(me);
  }, 200);
  nextRush(me);
}
/** The race track. Every car drives at an even pace and reaches its points when the time is up. */
function raceTrack(me) {
  const lane = (name, id, mine) => el("div", { class: `lane${mine ? " mine" : ""}` }, el("span", {}, name), el("div", { class: "road" }, el("i", { id })), el("b", { id: `${id}-n` }));
  return el("div", { class: "race" }, lane("You", "car-me", true), ...me.cars.map(([name], i) => lane(name, `car-${i}`)));
}
function driveCars(me) {
  const share = me.over ? 1 : Math.min(1, (Date.now() - me.begun) / (RUNS.racer.seconds * 1000)), far = Math.max(me.points, ...me.cars.map((c) => c[1]));
  const put = (id, points) => { const i = $(`#${id}`); if (!i) return; i.style.width = `${(100 * points) / far}%`; $(`#${id}-n`).textContent = String(Math.floor(points)); };
  put("car-me", me.points);
  me.cars.forEach(([, goal], i) => put(`car-${i}`, goal * share));
}
/** A right move: count it, and give the bonus when the row is long enough. */
function countRight(me) {
  me.points += 1; me.combo += 1;
  if (!me.rules.combo) return;
  const step = me.combo > 30 && me.combo % 10 === 0 ? 3 : COMBO.indexOf(me.combo);
  if (step < 0) return;
  if (me.cars) { me.points += step + 1; toast(`Bonus: +${step + 1}`); } else { me.end += BONUS[step] * 1000; toast(`Bonus: +${BONUS[step]} seconds`); }
}
const minutes = (ms) => { const t = Math.max(0, Math.ceil(ms / 1000)); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`; };
function nextRush(me) {
  me.n += 1;
  if (me.wrong.length >= (me.rules.lives || Infinity) || me.n >= me.list.length) return endRush(me);
  const p = me.list[me.n];
  Object.assign(me, { step: 0, fen: p.steps[0].fen, last: p.last, sel: "", marks: {}, promo: null, busy: false });
  drawRush(me);
}
function drawRush(me) {
  $("#t-walk").hidden = true;
  const p = me.list[me.n], white = p.steps[0].fen.split(" ")[1] === "w";
  $("#t-left").hidden = false;
  drawPlayable($("#t-board"), me, { flip: !white, white, legal: p.steps[me.step].legal, idle: me.busy, move: (uci) => rushMove(me, uci) });
  $("#t-turn").replaceChildren(el("i", { class: `dot ${white ? "white" : "black"}` }), el("strong", {}, `You play ${white ? "White" : "Black"}`));
  $("#t-dots").replaceChildren(); $("#t-time").hidden = !!me.end; $("#t-time").textContent = stamp(me.spent / 1000);
  $("#t-side").replaceChildren(el("div", { class: "card" },
    me.end ? el("div", { id: "rush-time", class: "clock" }, minutes(me.end - Date.now())) : null,
    el("div", { class: "score" }, el("div", {}, el("span", {}, "Solved"), el("b", {}, String(me.right.length))),
      el("div", {}, el("span", {}, "Misses"), me.rules.lives ? el("div", { class: "lives" }, ...Array.from({ length: me.rules.lives }, (_, i) => el("i", { class: i < me.wrong.length ? "used" : "" }))) : el("b", {}, String(me.wrong.length))),
      me.rules.combo ? el("div", {}, el("span", {}, "In a row"), el("b", {}, String(me.combo))) : null,
      el("div", {}, el("span", {}, "Puzzle rating"), el("b", {}, String(p.rating)))),
    me.cars ? raceTrack(me) : null,
    el("div", { class: "actions" }, me.rules.skip ? el("button", { disabled: !me.skips || me.busy, onclick: () => { me.skips -= 1; nextRush(me); } }, "Skip this one") : null,
      el("button", { onclick: () => endRush(me) }, "End the run"))));
  if (me.cars) driveCars(me);
}
async function rushMove(me, uci) {
  const p = me.list[me.n], s = p.steps[me.step], ok = uci === s.answer || s.mates[uci];
  Object.assign(me, { busy: true, sel: "" });
  if (!ok) {
    me.wrong.push(p.id); me.combo = 0;
    if (me.mode === "storm") me.end -= 10000;
    me.marks = { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong", [s.answer.slice(0, 2)]: "hint", [s.answer.slice(2, 4)]: "hint" };
    drawRush(me);
    await wait(me.mode === "storm" || me.cars ? 600 : 900);
  } else {
    Object.assign(me, { fen: s.mates[uci] || s.after, last: uci, marks: {} });
    const done = !s.reply || s.mates[uci];
    countRight(me);
    if (done) me.right.push(p.id);
    drawRush(me);
    await settled($("#t-board"));
    await wait(150);
    if (run !== me || me.over) return;
    if (!done) {
      me.step += 1;
      Object.assign(me, { fen: p.steps[me.step].fen, last: s.reply, busy: false });
      return drawRush(me);
    }
  }
  if (run === me && !me.over) nextRush(me);
}
async function endRush(me) {
  if (me.over) return;
  me.over = true;
  clearInterval(rushTimer);
  let r;
  try { r = await api("/api/practice/rush/done", "POST", { mode: me.mode, solved: me.right, missed: me.wrong, points: me.points }); } catch (e) { r = { score: me.right.length, solved: me.right.length, best: me.right.length, missed: [], error: e.message }; }
  if (run !== me) return;
  $("#t-left").hidden = true;
  refreshMenu();
  if (me.cars) setTimeout(() => driveCars(me));
  $("#t-side").replaceChildren(el("div", { class: `card ${r.record ? "better" : ""}` }, el("h2", {}, me.cars && !r.error ? `You finished ${["first", "second", "third", "last"][me.cars.filter((c) => c[1] > me.points).length]}, with ${r.score} points` : `${r.solved} solved`),
    me.cars ? raceTrack(me) : null,
    el("p", {}, r.record ? "A new record!" : `Best: ${r.best}`), r.error ? el("p", { class: "error" }, r.error) : null,
    el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => startRush(me.mode) }, "Play again"), el("button", { onclick: rushMenu }, "Other modes"),
      el("button", { onclick: () => copyText(`${tr("Chess Coach")}, ${tr(RUNS[me.mode].name)}: ${tr(me.cars ? `${r.score} points` : `${r.solved} solved`)}. ${tr(`Best: ${r.best}`)}`, "Copied. Paste it anywhere.") }, "Copy the result"))),
    r.missed.length ? el("div", { class: "card" }, el("h3", {}, "You missed these. They come back tomorrow; click one to solve it now."),
      el("div", { class: "tiles" }, ...r.missed.map((p) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: `Solve puzzle rated ${p.rating}`, onclick: () => startPractice({ kind: "puzzle", id: p.id, theme: "mix" }) },
        el("div", { class: "mini" }, ...squares(p.fen, { last: p.last, flip: p.fen.split(" ")[1] === "b" }))), el("span", {}, `Rating ${p.rating}`))))) : "");
}

// ---------- progress ----------
async function progress() {
  const here = sidePage("progress", progress);
  let p;
  try { p = await api("/api/practice/progress"); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== here) return;
  const top = Math.max(4, ...p.days.map((d) => d.total)), bar = (n, cls) => { const i = el("i", { class: cls }); i.style.height = `${(80 * n) / top}%`; return i; };
  const figure = (label, value) => el("div", {}, el("span", {}, label), el("b", {}, String(value)));
  $("#t-side").replaceChildren(
    el("div", { class: "card" }, el("h2", {}, "Your progress"), el("div", { class: "score" }, figure("Level", p.level), figure("Days in a row", p.streak),
      figure("Storm", p.best.storm), figure("Streak", p.best.streak), figure("Racer", p.best.racer), figure("3 minutes", p.best["3"]), figure("5 minutes", p.best["5"]), p.pace ? figure("Seconds per solved puzzle", Math.round(p.pace)) : null),
      el("button", { onclick: () => copyText([tr("Your progress"), ...[["Level", p.level], ["Days in a row", p.streak], ["Storm", p.best.storm], ["Streak", p.best.streak], ["Racer", p.best.racer]].map(([k, v]) => `${tr(k)}: ${v}`)].join("\n"), "Copied. Paste it anywhere.") }, "Copy the result")),
    el("div", { class: "card" }, el("h3", {}, "Last 14 days: solved in green, missed in red"),
      el("div", { class: "days" }, ...p.days.map((d) => el("div", { title: `${d.day}: ${d.right} of ${d.total} solved` }, bar(d.total - d.right, "no"), bar(d.right, ""), el("span", {}, String(+d.day.slice(8))))))),
    el("div", { class: "card" }, el("h3", {}, "By theme, weakest first"),
      ...(p.themes.length ? p.themes.map((t) => { const i = el("i"); i.style.width = `${(100 * t.right) / t.total}%`;
        return el("div", { class: "skill" }, el("span", {}, t.theme === "Mixed" ? "Mixed" : chip(t.theme)), el("div", { class: "track" }, i), el("span", { class: "muted" }, `${t.right} of ${t.total}`)); })
        : [el("p", { class: "muted" }, "Solve a few puzzles and your themes appear here.")])));
}

// ---------- a board you can play on ----------
/** Draw a position. `st` holds {fen, last, sel, marks, promo}; `move` gets the chosen move. */
function drawPlayable(board, st, { flip, white, legal, idle, move }) {
  const marks = { ...st.marks };
  if (st.sel) {
    marks[st.sel] = "sel";
    legal.filter((m) => m.startsWith(st.sel)).forEach((m) => (marks[m.slice(2, 4)] = "target"));
  }
  const king = checkedKing(st.fen);
  if (king) marks[king] = `${marks[king] || ""} in-check`;
  board.replaceChildren(...squares(st.fen, { last: st.last, flip, marks, coords: true }));
  glide(board, st.fen, flip);
  board.classList.toggle("idle", idle);
  board.now = { st, legal, idle, move, redraw: () => drawPlayable(board, st, { flip, white, legal, idle, move }) };
  if (st.promo) board.append(promoBox(st, white, move));
}
const promoBox = (st, white, move) => el("div", { class: "promo" }, ...st.promo.map((m) => el("button", { ariaLabel: { q: "Queen", r: "Rook", b: "Bishop", n: "Knight" }[m[4]],
  onclick: () => { st.promo = null; move(m); } }, el("img", { src: `/pieces/${root.dataset.pieces}/${white ? "w" : "b"}${m[4].toUpperCase()}.svg`, alt: "" }))));
/** Moves by clicking two squares or by dragging. */
function makePlayable(board) {
  let drag = null;
  const under = (e) => { const c = document.elementFromPoint(e.clientX, e.clientY)?.closest(".sq"); return c && board.contains(c) ? c.dataset.sq : ""; };
  const attempt = (from, to, dropped) => {
    const { st, legal, move, redraw } = board.now, moves = to ? legal.filter((m) => m.startsWith(from + to)) : [];
    if (!moves.length) return false;
    st.sel = "";
    if (moves.length > 1) { st.promo = moves; redraw(); } else { board.dropped = dropped ? from + to : ""; move(moves[0]); }
    return true;
  };
  board.onpointerdown = (e) => {
    if (e.button || !board.now || board.now.idle || e.target.closest(".promo")) return;
    const { st, legal, redraw } = board.now, sq = under(e);
    st.promo = null;
    if (st.sel && st.sel !== sq && attempt(st.sel, sq)) return;
    const can = sq && legal.some((m) => m.startsWith(sq)), again = st.sel === sq;
    st.sel = can ? sq : "";
    redraw();
    if (!can) return;
    e.preventDefault();
    drag = { sq, again, x: e.clientX, y: e.clientY, img: board.querySelector(`[data-sq="${sq}"] img`), moved: false };
    board.setPointerCapture(e.pointerId);
  };
  board.onpointermove = (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.moved && Math.hypot(dx, dy) < 5) return;
    drag.moved = true; drag.img.classList.add("held");
    drag.img.style.transform = `translate(${dx}px, ${dy}px)`;
  };
  board.onpointerup = (e) => {
    if (!drag) return;
    const d = drag, { st, redraw } = board.now;
    drag = null;
    if (d.moved) { if (!attempt(d.sq, under(e), true)) redraw(); } else if (d.again) { st.sel = ""; redraw(); }
  };
  board.onpointercancel = () => { drag = null; board.now?.redraw(); };
}
["#board", "#t-board", "#g-board", "#x-board"].forEach((id) => makePlayable($(id)));

// ---------- play Stockfish ----------
let ready = []; // openings and endgames to start from
/** A game between two people at this board. It has no "you": both sides move here. */
const PAIR = "Two players", duo = (m) => m.level === PAIR, mayMove = (m) => duo(m) || m.turn === m.color;
let pairing = false; // what the panel offers for the next game
function chooseWho(pair) {
  pairing = pair;
  document.querySelectorAll("#g-who button").forEach((b) => { const on = (b.dataset.who === "pair") === pair; b.classList.toggle("on", on); b.ariaPressed = String(on); });
  $("#g-alone").hidden = $("#g-about").hidden = pair; $("#g-pair").hidden = $("#g-turn-row").hidden = $("#g-about-pair").hidden = !pair;
}
$("#g-who").onclick = (e) => { const b = e.target.closest("button"); if (b) { chooseWho(b.dataset.who === "pair"); saveSetting({ g_who: b.dataset.who }); } };
$("#g-turn").onchange = (e) => { saveSetting({ g_turn: e.target.checked ? "1" : "0" }); if (match && duo(match) && e.target.checked && match.view === null && !match.over && match.fen) { match.flip = match.turn === "black"; drawMatch(); } };
for (const c of ["white", "black"]) $(`#g-${c}`).onchange = (e) => saveSetting({ [`g_${c}`]: e.target.value.trim() });
/** Show the choices of a game in the panel. */
function showChoice(m) {
  chooseWho(duo(m));
  if (!duo(m)) { $("#g-color").value = m.color; $("#g-level").value = m.level; }
}
const pairNames = () => ({ white: $("#g-white").value.trim() || "White", black: $("#g-black").value.trim() || "Black" });
/** A sentence about a player. A typed name can be in any language, so the sentence is translated without it. */
const withName = (name, what) => tr({ won: "{*} won", "to move": "{*} to move", "resign?": "Does {*} resign?" }[what]).replace("{*}", tr(name));
/** Who plays, for the board and for sharing: {white, black} */
const sideNames = (m) => (duo(m) ? { white: m.names.white, black: m.names.black } : { [m.color]: "You", [m.color === "white" ? "black" : "white"]: `Stockfish, ${m.level}` });
const shareNames = (m) => { const n = sideNames(m); return { white: tr(n.white), black: tr(n.black) }; };
let match = null; // {start, level, color, moves, resigned, ...what the server says about the position}
async function openPlay() {
  if (match) return drawMatch();
  $("#g-left").hidden = true;
  try {
    const { levels, starts, game: saved } = await api("/api/play");
    ready = starts;
    const groups = [...new Set(starts.map((x) => x.group))];
    $("#g-start").replaceChildren(el("option", { value: "" }, "Normal position"),
      ...groups.map((g) => { const o = el("optgroup", {}, ...starts.filter((x) => x.group === g).map((x) => el("option", { value: x.name }, x.name))); o.label = tr(g); return o; }),
      el("option", { value: "fen" }, "My own position"));
    $("#g-level").replaceChildren(...levels.map((l) => el("option", { value: l }, l)));
    $("#g-level").value = "Casual";
    if (saved && !match) {
      showChoice(saved); await beginMatch(saved);
      if (match && match.fen && !match.clock && !match.over && !match.resigned && !match.id && $("#g-clock").dataset.chosen) { setClock(match); drawMatch(); } // the list says "10 min", so the clock does too
    }
    else $("#g-side").replaceChildren(el("p", { class: "empty" }, "Choose your opponent, then start a new game."));
  } catch (e) { $("#g-side").replaceChildren(el("p", { class: "error" }, e.message)); }
}
const unfinished = () => match && match.moves.length > match.base + 1 && !match.over && !match.resigned && !match.id;
function beginMatch(m) {
  match = { marks: {}, sel: "", promo: null, resigned: false, moves: [], sans: [], base: 0, clock: null, evals: [], times: [], spent: 0, view: null, flip: m.color === "black", ...m, since: Date.now() };
  match.times = match.moves.map((_, i) => match.times[i] || 0);
  if (duo(match)) match.names ||= pairNames();
  match.key ||= crypto.randomUUID(); // its name in the history
  if (shown() === "play" && trail[spot] && trail[spot].view === "play") trail[spot].of = match; // a rematch is no new place
  return talk();
}
$("#g-new").onclick = () => {
  const color = $("#g-color").value;
  const from = ready.find((x) => x.name === $("#g-start").value), own = $("#g-start").value === "fen";
  if (own && !$("#g-fen").value.trim()) return $("#g-fen").focus();
  if (unfinished()) toast("The other game is kept in History");
  beginMatch({ start: own ? $("#g-fen").value.trim() : from ? from.fen : "", moves: from ? from.moves : [], base: from ? from.moves.length : 0, clock: newClock(),
    level: pairing ? PAIR : $("#g-level").value, color: pairing ? "white" : color === "random" ? (Math.random() < 0.5 ? "white" : "black") : color });
};
$("#g-start").onchange = (e) => { $("#g-fen").hidden = e.target.value !== "fen"; };
$("#g-clock").onchange = (e) => {
  saveSetting({ g_clock: e.target.value });
  if (!match || !match.fen || match.over || match.resigned || match.id) return;
  setClock(match); drawMatch();
  api("/api/play", "POST", record(match)).catch(() => {}); // keep it for the next start
};
/** Give the game on the board the chosen clock: the time of each side less what it has used already. */
function setClock(m) {
  const clock = newClock(), rest = (color) => Math.max(60, clock[color] - (used(m, color) - (m.turn === color ? passed(m) : 0)));
  m.clock = clock && { white: rest("white"), black: rest("black"), inc: clock.inc };
}
$("#g-talk").onchange = (e) => { saveSetting({ g_talk: e.target.checked ? "1" : "0" }); if (match && match.fen) drawComment(match); };
$("#g-warn").onchange = (e) => saveSetting({ g_warn: e.target.checked ? "1" : "0" });
$("#g-eval").onchange = (e) => { saveSetting({ g_ahead: e.target.checked ? "1" : "0" }); if (match && match.fen) { drawAhead(match); follow(match); } };
function newClock() {
  const [time, inc] = ($("#g-clock").value || "0+0").split("+").map(Number);
  return time ? { white: time, black: time, inc } : null;
}
// The clock runs from the first move, and only while this page is open in front of you.
const ticking = (m) => m && !m.over && !m.resigned && !m.warn && !m.checking && !m.error && m.fen && m.moves.length > m.base;
const passed = (m) => (ticking(m) ? (Date.now() - m.since) / 1000 : 0);
const left = (m, color) => m.clock[color] - (m.turn === color ? passed(m) : 0);
/** Seconds a side has used so far, for a game without a time limit. */
function used(m, color) {
  const whiteFirst = !m.start || m.start.split(" ")[1] === "w", at = (i) => ((i % 2 === 0) === whiteFirst ? "white" : "black");
  return m.times.reduce((sum, t, i) => sum + (at(i) === color ? t : 0), 0) + (m.turn === color ? m.spent + passed(m) : 0);
}
const noteTime = (m) => { m.times = [...m.times, Math.round(m.spent * 10) / 10]; m.spent = 0; };
/** Stockfish has moved: note its time and take it off its clock. */
function press(m, color) {
  m.spent += passed(m); noteTime(m);
  if (m.clock && m.moves.length > m.base) m.clock = { ...m.clock, [color]: Math.max(0, left(m, color)) + m.clock.inc };
  m.since = Date.now();
}
let ticked = Date.now();
setInterval(() => {
  const m = match, now = Date.now(), gap = now - ticked;
  ticked = now;
  if (!ticking(m)) { if (m) m.since = now; return; }
  if (!$("#play").classList.contains("on")) { m.since += gap; return; }
  document.querySelectorAll("#g-left .time").forEach((n) => showTime(n, m));
  if (m.clock && left(m, m.turn) <= 0 && !m.flag) { m.flag = m.turn; m.clock = { ...m.clock, [m.turn]: 0 }; talk(); }
}, 100);
function showTime(node, m) {
  const on = !!ticking(m) && m.turn === node.dataset.color;
  if (!m.clock) { node.textContent = stamp(used(m, node.dataset.color)); node.className = `time${on ? " on" : ""}`; return; }
  const t = left(m, node.dataset.color);
  node.textContent = t < 10 && t > 0 ? `0:0${t.toFixed(1)}` : minutes(t * 1000);
  node.className = `time${on ? (t < 20 ? " low" : " on") : ""}`;
}
$("#g-level").onchange = (e) => { if (match && !duo(match) && !match.over && !match.id) { match.level = e.target.value; drawMatch(); } }; // the next answers use it
/** Play on from any position of an analysis or a puzzle. */
async function playFrom(fen, color, moves = [], pair = false) {
  if (!match) await openPlay(); // fills the lists and brings back the last game
  if (unfinished()) toast("The other game is kept in History");
  if (!pair) $("#g-color").value = color;
  chooseWho(pair);
  match = null;
  const begun = beginMatch({ start: fen, moves, base: moves.length, level: pair ? PAIR : $("#g-level").value, color, clock: newClock() });
  show("play");
  return begun;
}
const record = (m) => ({ key: m.key, start: m.start, moves: m.moves, level: m.level, color: m.color, resigned: m.resigned, clock: m.clock, flag: m.flag, base: m.base, times: m.times, names: m.names });
/** Send the moves, show the position, then let Stockfish answer if it is its turn. */
async function talk() {
  const m = match, turn = (m.talking = {}), stale = () => match !== m || m.talking !== turn;
  const ask = (think) => api("/api/play", "POST", { ...record(m), think });
  Object.assign(m, { busy: true, error: "", hint: null, warn: null, marks: {} });
  try {
    const now = await ask(false);
    if (stale()) return;
    Object.assign(m, now);
    drawMatch();
    follow(m);
    if (duo(m)) {
      const flip = m.turn === "black";
      if ($("#g-turn").checked && !m.over && m.flip !== flip) { // once the move has been seen, the board turns to the other player
        await settled($("#g-board")); await wait(350);
        if (stale()) return;
        m.flip = flip;
      }
    } else if (!m.over && !m.resigned && m.turn !== m.color) {
      const r = await ask(true);
      await settled($("#g-board")); // your piece arrives before the answer sets off
      if (stale()) return; // for example, time ran out meanwhile
      press(m, m.turn);
      Object.assign(m, r);
      api("/api/play", "POST", record(m)).catch(() => {}); // keep the new time as well
    }
    if (m.over && !m.rang) { m.rang = true; playSound("end"); }
  } catch (e) { if (stale()) return; m.error = e.message; }
  m.busy = false;
  drawMatch();
  follow(m);
}
/** Work out who is ahead after each move, without holding up the game. */
async function follow(m) {
  if (m.following || !$("#g-eval").checked) return;
  m.following = true;
  try {
    while (match === m && $("#g-eval").checked && m.evals.length <= m.moves.length) {
      const moves = m.moves, from = m.evals.length;
      const more = await api("/api/play/evals", "POST", { start: m.start, moves, from, before: from ? m.evals[from - 1].win : null });
      if (match !== m) return;
      const upTo = from + more.length - 1; // moves taken back meanwhile make this answer useless
      if (m.evals.length !== from || String(moves.slice(0, upTo)) !== String(m.moves.slice(0, upTo))) continue;
      m.evals.push(...more);
      drawAhead(m);
    }
  } catch { /* the game goes on without the chart */ } finally { m.following = false; }
}
/** What Stockfish thinks of your last move (or the one you are looking at), and what its answer does. */
function drawComment(m) {
  const box = $("#g-comment");
  if (!box) return;
  if (!$("#g-talk").checked) return box.replaceChildren();
  let n = Math.min(seenPly(m), m.sans.length);
  if (n && !duo(m) && m.sans[n - 1].color !== m.color) n -= 1; // from its answer back to your move
  if (n <= m.base) return box.replaceChildren();
  const moves = m.moves.slice(0, n), key = moves.join(" "), known = (m.comments ||= {})[key], x = m.sans[n - 1];
  const cards = [];
  if (!known || known === "asked") cards.push(el("p", { class: "muted" }, "Stockfish is looking at your move…"));
  else if (known.error) cards.push(el("p", { class: "muted" }, "Your move could not be looked at."));
  else cards.push(commentCard(known));
  if (m.view === null && m.sans.length === n + 1 && m.did.length) cards.push(el("div", { class: "card" }, el("h3", {}, "Stockfish's answer"), el("h2", {}, fig(moveName(m.sans[n]))), labels(m.did)));
  box.replaceChildren(...cards);
  if (known) return;
  m.comments[key] = "asked";
  api("/api/play/comment", "POST", { start: m.start, moves, number: n }).then((r) => { m.comments[key] = { ...r, name: moveName(x) }; }, () => { m.comments[key] = { error: true }; })
    .then(() => { if (match === m) drawComment(m); });
}
function commentCard(c) {
  const w = c.why;
  if (!w) return el("div", { class: `card ranked ${rankOf(c)}` }, praise(c.motifs, rankOf(c)), el("h2", {}, fig(c.name)), rankLine(c), labels(c.motifs));
  return el("div", { class: `card ${c.cls}` }, speaker(w, w.theme, c.cls), el("div", { class: "chips" }, badge(c.cls), chip(w.theme), w.idea ? chip(w.idea) : null),
    el("h2", {}, fig(`${c.number}${c.color === "white" ? "." : "…"} ${w.title}`)), el("p", {}, fig(w.text)), instead(c),
    w.points.length ? el("ul", {}, ...pointsOf(w).map((t) => el("li", {}, fig(t)))) : null, chanceBar(...w.chance),
    el("p", {}, fig(w.better)), c.reply_line.length ? el("div", { class: "line" }, el("h3", {}, "What happens next"), stepList(c.reply_line.slice(0, 4))) : null,
    c.best_line.length ? el("div", { class: "line" }, el("h3", {}, "Better move"), stepList(c.best_line.slice(0, 3))) : null);
}
/** Your move: Stockfish looks at it first when you asked to be warned. */
async function userMove(m, uci) {
  m.spent += passed(m);
  if (m.clock && m.moves.length > m.base) m.clock = { ...m.clock, [m.turn]: Math.max(0.1, left(m, m.turn)) };
  m.since = Date.now();
  const before = { fen: m.fen, last: m.last };
  if ($("#g-warn").checked) {
    Object.assign(m, { busy: true, checking: true, hint: null, marks: {}, fen: moved(before.fen, uci), last: uci });
    drawMatch();
    let warn = null;
    try { warn = (await api("/api/play/check", "POST", { start: m.start, moves: m.moves, move: uci })).warn; } catch { /* no warning is better than no game */ }
    if (match !== m || m.resigned) return;
    Object.assign(m, { busy: false, checking: false, checked: !warn, marks: {} });
    if (warn) {
      Object.assign(m, before, { warn, asked: uci, marks: { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong" } });
      return drawMatch();
    }
  }
  commit(m, uci);
}
function commit(m, uci) {
  if (m.clock && m.moves.length > m.base) m.clock = { ...m.clock, [m.turn]: m.clock[m.turn] + m.clock.inc };
  noteTime(m);
  m.since = Date.now(); m.warn = null;
  if (m.last !== uci || !m.checked) { m.fen = moved(m.fen, uci); m.last = uci; }
  Object.assign(m, { checked: false, moves: [...m.moves, uci], turn: m.turn === "white" ? "black" : "white", busy: true, hint: null, marks: {} });
  drawMatch();
  talk();
}
async function askHint(m) {
  if (m.hint) { m.hint.full = true; } else {
    m.busy = true; drawMatch();
    try { m.hint = await api("/api/play/hint", "POST", { start: m.start, moves: m.moves }); } catch (e) { tell(e.message); }
    if (match !== m) return;
    m.busy = false;
  }
  if (m.hint) m.marks = { [m.hint.uci.slice(0, 2)]: "hint", ...(m.hint.full ? { [m.hint.uci.slice(2, 4)]: "hint" } : {}) };
  drawMatch();
}
/** Look at an earlier position; the game itself stays where it is. */
function look(ply) {
  const m = match;
  if (!m || !m.fen || m.warn || m.checking) return;
  const n = Math.max(0, Math.min(m.sans.length, ply));
  m.view = n === m.sans.length ? null : n; m.sel = ""; m.promo = null;
  drawMatch();
}
const seenPly = (m) => m.view ?? m.sans.length;
const looks = { start: () => look(0), prev: () => match && look(seenPly(match) - 1), next: () => match && look(seenPly(match) + 1), end: () => match && look(match.sans.length),
  flip: () => { if (match && match.fen) { match.flip = !match.flip; drawMatch(); } } };
document.querySelectorAll("[data-look]").forEach((b) => (b.onclick = looks[b.dataset.look]));
document.addEventListener("keydown", (e) => {
  if (!$("#play").classList.contains("on") || typing(e)) return;
  const run = { ArrowLeft: looks.prev, ArrowRight: looks.next, Home: looks.start, End: looks.end, f: looks.flip }[e.key];
  if (run) { e.preventDefault(); run(); }
});
// ---------- set up a position ----------
const HOMES = { K: ["e1", "h1"], Q: ["e1", "a1"], k: ["e8", "h8"], q: ["e8", "a8"] }; // where castling needs the king and the rook
const FIRST = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
let making = null; // {at: {square: piece}, turn, castle, tail, flip, tool, past, says, ok}
const layout = (fen) => { const [, turn, castle, ...tail] = fen.split(" "); return { at: piecesOf(fen), turn: turn || "w", castle: (castle || "-").replace("-", ""), tail: tail.length === 3 ? tail.join(" ") : "- 0 1" }; };
const canCastle = (at, c) => at[HOMES[c][0]] === (c < "a" ? "K" : "k") && at[HOMES[c][1]] === (c < "a" ? "R" : "r");
function madeFen(m = making) {
  const rows = [8, 7, 6, 5, 4, 3, 2, 1].map((r) => [..."abcdefgh"].map((f) => m.at[f + r] || "1").join("").replace(/1+/g, (n) => n.length));
  return `${rows.join("/")} ${m.turn} ${[..."KQkq"].filter((c) => m.castle.includes(c) && canCastle(m.at, c)).join("") || "-"} ${m.tail}`;
}
function openEditor(fen = FIRST, flip = false) {
  making = { ...layout(fen), flip, tool: "hand", past: [], says: "", ok: false };
  show("editor");
}
/** Change the position; the one before can be brought back. */
function remake(change, keepTail) {
  const m = making, before = madeFen(m);
  m.at = { ...m.at };
  change(m);
  if (!keepTail) m.tail = "- 0 1";
  if (madeFen(m) !== before || keepTail) m.past.push(before);
  drawEditor();
}
const unmake = () => { if (making.past.length) { Object.assign(making, layout(making.past.pop())); drawEditor(); } };
function drawEditor() {
  if (!making) return openEditor();
  const m = making, fen = madeFen(m), board = $("#e-board");
  board.replaceChildren(...squares(fen, { flip: m.flip, coords: true }));
  board.classList.toggle("paint", m.tool !== "hand");
  const pick = (tool, label, face) => { const b = el("button", { class: m.tool === tool ? "on" : "", title: label, ariaLabel: tr(label) }, face); b.dataset.tool = tool; b.ariaPressed = String(m.tool === tool); return b; };
  const tray = (white) => [..."kqrbnp"].map((p) => pick(white ? p.toUpperCase() : p, `${white ? "White" : "Black"} ${{ k: "king", q: "queen", r: "rook", b: "bishop", n: "knight", p: "pawn" }[p]}`, el("img", { src: `/pieces/${root.dataset.pieces}/${white ? "w" : "b"}${p.toUpperCase()}.svg`, alt: "", draggable: false })));
  $("#e-top").replaceChildren(...tray(m.flip), pick("hand", "Move pieces", icon("hand")));
  $("#e-bottom").replaceChildren(...tray(!m.flip), pick("bin", "Remove pieces", icon("bin")));
  document.querySelectorAll("#e-turn button").forEach((b) => { const on = b.dataset.turn === m.turn; b.classList.toggle("on", on); b.ariaPressed = String(on); });
  document.querySelectorAll("#e-castle input").forEach((i) => { i.disabled = !canCastle(m.at, i.value); i.checked = !i.disabled && m.castle.includes(i.value); });
  if (document.activeElement !== $("#e-fen")) $("#e-fen").value = fen;
  $("#e-undo").disabled = !m.past.length;
  if (m.asked !== fen) { m.asked = fen; m.ok = false; m.says = ""; checkMade(m, fen); }
  drawVerdict();
}
/** Can this be played? The rules on the server decide. */
async function checkMade(m, fen) {
  await wait(120);
  if (making !== m || m.asked !== fen) return;
  let r, says = "";
  try { r = await api("/api/play/look", "POST", { start: fen, moves: [] }); } catch (e) { says = e.message; }
  if (making !== m || m.asked !== fen) return;
  Object.assign(m, { ok: !!r, over: r && r.over, says: says || (r.over ? r.over.text : "This position can be played.") });
  drawVerdict();
}
function drawVerdict() {
  const m = making, bad = !m.ok && m.says;
  $("#e-says").className = `verdict${bad ? " bad" : m.ok ? " good" : ""}`;
  $("#e-says").replaceChildren(...(m.says ? [icon(bad ? "cross" : "check"), el("span", {}, m.says)] : [el("span", { class: "muted" }, "Checking the position…")]));
  $("#e-analyse").disabled = !m.ok; $("#e-play").disabled = $("#e-pair").disabled = !m.ok || !!m.over;
}
{ // take a piece from the tray or the board and drop it; or choose one and click squares
  const board = $("#e-board"), page = $("#editor");
  let drag = null;
  const under = (e) => { const c = document.elementFromPoint(e.clientX, e.clientY)?.closest(".sq"); return c && board.contains(c) ? c.dataset.sq : ""; };
  const put = (sq, piece) => remake((m) => { if (piece) m.at[sq] = piece; else delete m.at[sq]; });
  const stop = () => { if (drag && drag.ghost) drag.ghost.remove(); drag = null; };
  page.addEventListener("contextmenu", (e) => { if (board.contains(e.target)) e.preventDefault(); });
  page.addEventListener("pointerdown", (e) => {
    const b = e.target.closest("[data-tool]"), sq = b ? "" : under(e), m = making;
    if (!m || !(b || sq) || drag) return;
    e.preventDefault(); document.activeElement?.blur();
    if (sq && e.button === 2) { if (m.at[sq]) put(sq); return; }
    if (e.button) return;
    if (b) { m.tool = b.dataset.tool; drawEditor(); if (m.tool.length > 1) return; drag = { piece: m.tool, from: "", x: e.clientX, y: e.clientY }; }
    else if (m.tool === "hand") { if (!m.at[sq]) return; drag = { piece: m.at[sq], from: sq, x: e.clientX, y: e.clientY }; }
    else { drag = { paint: m.tool === "bin" || m.at[sq] === m.tool ? "" : m.tool, last: sq }; put(sq, drag.paint); }
    page.setPointerCapture(e.pointerId);
  });
  page.addEventListener("pointermove", (e) => {
    if (!drag) return;
    if ("paint" in drag) { const sq = under(e); if (sq && sq !== drag.last) { drag.last = sq; if ((making.at[sq] || "") !== drag.paint) put(sq, drag.paint); } return; }
    if (!drag.ghost) {
      if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 5) return;
      drag.ghost = el("img", { class: "ghost", src: `/pieces/${root.dataset.pieces}/${drag.piece < "a" ? "w" : "b"}${drag.piece.toUpperCase()}.svg`, alt: "" });
      drag.ghost.style.width = `${board.clientWidth / 8}px`;
      page.append(drag.ghost);
      if (drag.from) board.querySelector(`[data-sq="${drag.from}"] img`)?.classList.add("lifted");
    }
    drag.ghost.style.left = `${e.clientX}px`; drag.ghost.style.top = `${e.clientY}px`;
  });
  page.addEventListener("pointerup", (e) => {
    if (!drag) return;
    const d = drag, to = under(e);
    stop();
    if ("paint" in d || !d.ghost) return;
    if (!d.from) making.tool = "hand"; // dragged from the tray: no need to keep it chosen
    if (d.from === to || (!d.from && !to)) return drawEditor();
    remake((m) => { if (d.from) delete m.at[d.from]; if (to) m.at[to] = d.piece; }); // beside the board it is gone
  });
  page.addEventListener("pointercancel", () => { stop(); if (making) drawEditor(); });
}
$("#e-turn").onclick = (e) => { const b = e.target.closest("button"); if (b && b.dataset.turn !== making.turn) remake((m) => { m.turn = b.dataset.turn; }); };
$("#e-castle").onchange = (e) => remake((m) => { m.castle = e.target.checked ? m.castle + e.target.value : m.castle.replace(e.target.value, ""); });
$("#e-first").onclick = () => remake((m) => Object.assign(m, layout(FIRST)));
$("#e-clear").onclick = () => remake((m) => { m.at = {}; m.castle = ""; });
$("#e-undo").onclick = unmake;
$("#e-flip").onclick = () => { making.flip = !making.flip; drawEditor(); };
$("#e-share").onclick = () => openShare({ fen: madeFen(), last: "", flip: making.flip, file: "position" });
$("#e-fen").onchange = async (e) => {
  const text = e.target.value.trim();
  if (!text) return drawEditor();
  if (!/^([pnbrqkPNBRQK1-8]{1,8}\/){7}[pnbrqkPNBRQK1-8]{1,8}( [wb]( \S+){0,4})?$/.test(text) || text.split(" ")[0].split("/").some((r) => r.replace(/\d/g, (n) => " ".repeat(+n)).length !== 8)) return toast("This is not a position (FEN)");
  e.target.blur();
  remake((m) => Object.assign(m, layout(text)), true);
};
const madeStart = () => (madeFen() === FIRST ? "" : madeFen());
$("#e-analyse").onclick = () => openLab({ start: madeStart(), flip: making.flip, back: { label: "Back to the editor", go: () => show("editor") } });
$("#e-play").onclick = () => playFrom(madeStart(), making.turn === "w" ? "white" : "black");
$("#e-pair").onclick = () => playFrom(madeStart(), "white", [], true);
document.addEventListener("keydown", (e) => {
  if (!$("#editor").classList.contains("on") || !making || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || document.querySelector("dialog[open]")) return;
  if ((e.ctrlKey || e.metaKey) && e.code === "KeyZ") { e.preventDefault(); unmake(); } else if (!e.ctrlKey && !e.altKey && !e.metaKey && e.code === "KeyF") $("#e-flip").click();
});

// ---------- share ----------
async function copyText(text, done) {
  let ok = true;
  try { await navigator.clipboard.writeText(text); } catch { // the older way, for browsers that refuse the first
    const t = el("textarea", { value: text });
    ($("#share").open ? $("#share") : document.body).append(t); t.select(); ok = document.execCommand("copy"); t.remove();
  }
  toast(ok ? done : "That could not be copied");
}
function saveFile(name, blob) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
/** A piece as a picture. The files give no size of their own, and browsers then guess one and squeeze the piece. */
async function pieceImage(p) {
  const text = await (await fetch(`/pieces/${root.dataset.pieces}/${p < "a" ? "w" : "b"}${p.toUpperCase()}.svg`)).text();
  return loadImage(`data:image/svg+xml,${encodeURIComponent(text.replace("<svg ", '<svg width="200" height="200" '))}`);
}
const loadImage = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
/** The board as a picture, with the names, the last move and your arrows. -> PNG blob */
async function boardPicture(board, names) {
  const { fen, flip } = board.glided, size = 100, pad = 16, bar = names ? 56 : 0, side = size * 8, canvas = document.createElement("canvas");
  const css = getComputedStyle(root), color = (n) => css.getPropertyValue(n).trim(), c = canvas.getContext("2d");
  canvas.width = side + 2 * pad; canvas.height = side + 2 * (bar || pad);
  c.fillStyle = color("--bg"); c.fillRect(0, 0, canvas.width, canvas.height);
  const top = bar || pad, pieces = piecesOf(fen);
  const pictures = Object.fromEntries(await Promise.all([...new Set(Object.values(pieces))].map(async (p) => [p, await pieceImage(p)])));
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
    const f = flip ? 7 - x : x, r = flip ? y : 7 - y, sq = "abcdefgh"[f] + (r + 1);
    const cell = board.querySelector(`[data-sq="${sq}"]`);
    c.fillStyle = cell ? getComputedStyle(cell).backgroundColor : color((f + r) % 2 ? "--sq-light" : "--sq-dark");
    c.fillRect(pad + x * size, top + y * size, size, size);
    if (pieces[sq]) c.drawImage(pictures[pieces[sq]], pad + x * size, top + y * size, size, size);
    c.fillStyle = "#2c3331"; c.font = "600 15px 'Segoe UI', sans-serif"; c.textAlign = "left";
    if (x === 0) c.fillText(String(r + 1), pad + 5, top + y * size + 18);
    if (y === 7) c.fillText("abcdefgh"[f], pad + x * size + size - 14, top + side - 6);
  }
  for (const s of board.querySelectorAll(":scope > svg")) { // arrows
    const copy = s.cloneNode(true);
    copy.setAttribute("xmlns", "http://www.w3.org/2000/svg"); copy.setAttribute("width", side); copy.setAttribute("height", side);
    c.drawImage(await loadImage(`data:image/svg+xml,${encodeURIComponent(new XMLSerializer().serializeToString(copy).replace(/var\((--[a-z]+)\)/g, (_, n) => color(n) || "transparent"))}`), pad, top, side, side);
  }
  c.strokeStyle = color("--frame"); c.lineWidth = 4; c.strokeRect(pad - 2, top - 2, side + 4, side + 4);
  if (names) {
    c.fillStyle = color("--text"); c.font = "600 26px Vazirmatn, 'Segoe UI', sans-serif"; c.textAlign = "left";
    c.fillText(names[flip ? "white" : "black"], pad, 37, side); c.fillText(names[flip ? "black" : "white"], pad, top + side + 38, side);
  }
  return new Promise((ok) => canvas.toBlob(ok, "image/png"));
}
/** The game against Stockfish as PGN text. */
function matchPgn(m) {
  const day = m.day || localDay();
  const me = m.color === "white", other = `Stockfish (${m.level})`, pair = duo(m) && m.names;
  const result = m.over ? m.over.result : m.resigned ? (me ? "0-1" : "1-0") : "*";
  const heads = [["Event", pair ? "Game for two" : "Game against Stockfish"], ["Site", "Chess Coach"], ["Date", day.replaceAll("-", ".")], ["Round", "-"],
    ["White", pair ? pair.white.replace(/["\\]/g, "") : me ? "Me" : other], ["Black", pair ? pair.black.replace(/["\\]/g, "") : me ? other : "Me"], ["Result", result], ...(m.start ? [["SetUp", "1"], ["FEN", m.root]] : [])];
  const moves = m.sans.map((x, i) => `${x.color === "white" ? `${x.number}. ` : i ? "" : `${x.number}... `}${x.san}`).join(" ");
  return `${heads.map(([k, v]) => `[${k} "${v}"]`).join("\n")}\n\n${moves} ${result}\n`;
}
/** What can be shared of an analysed game. */
function gameToShare(g) {
  const id = /lichess\.org\/(?:game\/)?([A-Za-z0-9]{8})/.exec(g.info.Site);
  const link = id ? `https://lichess.org/${id[1]}` : /^https:\/\/www\.chess\.com\/game\/[\w/-]+$/.test(g.info.Link) ? g.info.Link : "";
  const share = (c) => (g.analysis.summary[c].accuracy === null ? "" : ` (${g.analysis.summary[c].accuracy}%)`);
  return { pgn: g.pgn, notes: g.plain ? "" : `/api/games/${g.id}/pgn`, names: { white: g.white, black: g.black }, link, linkName: "Copy link to the game", file: `${g.white}-${g.black}`,
    about: [`${g.white}${share("white")} vs ${g.black}${share("black")}, ${g.result}`, [date(g.date), g.info.Opening].filter(Boolean).join(", "), link].filter(Boolean).join("\n") };
}
async function shareGame(id) {
  try {
    const g = await api(`/api/games/${id}`), end = g.analysis.plies.at(-1) || g.analysis.start;
    openShare({ ...gameToShare(g), fen: end.fen, last: end.uci, flip: g.side === "black" });
  } catch (e) { tell(e.message); }
}
/** A solved puzzle as PGN, with its solution. */
const puzzlePgn = (item) => `[Event "Puzzle ${item.id}"]\n[Site "https://lichess.org/training/${item.id}"]\n[SetUp "1"]\n[FEN "${item.steps[0].fen}"]\n\n${item.line.map((m) => `${m.num}${m.num ? " " : ""}${m.san}`).join(" ")} *\n`;
/** What can be shared from this page: {pgn, notes, names, link, about, file} */
function sharing(view) {
  if (view === "review" && game) return gameToShare(game);
  if (view === "play" && match && match.fen) {
    return { pgn: match.sans.length ? matchPgn(match) : "", names: shareNames(match), file: duo(match) ? "game-for-two" : "stockfish-game" };
  }
  if (view === "lab" && lab) return { pgn: lab.node.parent ? labPgn() : "", file: "analysis" };
  const item = view === "puzzles" && run && (run.items && run.items[run.i] || (run.list && run.list[run.n]));
  if (!item || !item.id) return { file: "puzzle" };
  const link = `https://lichess.org/training/${item.id}`;
  return { file: `puzzle-${item.id}`, link, linkName: "Copy link to the puzzle", pgn: run.solved && item.line ? puzzlePgn(item) : "",
    about: `${tr("Find the best move")} · ${tr(item.steps[0].fen.split(" ")[1] === "w" ? "White" : "Black")} · ${tr(`Rating ${item.rating}`)}\n${link}` };
}
/** The share window. `board` is a board on the page; without one, x.fen says which position to show. */
function openShare(x, board) {
  const box = $("#share");
  if (!board) {
    board = el("div", { hidden: true }, ...squares(x.fen, { last: x.last, flip: x.flip }));
    board.glided = { fen: x.fen, flip: x.flip };
  } else if (!board.glided) return;
  const own = board.hidden ? board : null;
  const { fen, flip } = board.glided, name = x.file.replace(/[^\p{L}\p{N}_-]+/gu, "_");
  const row = (pic, label, go) => el("button", { onclick: async () => { try { await go(); } catch { toast("That did not work here"); } } }, icon(pic), tr(label));
  const part = (title, ...rows) => (rows.filter(Boolean).length ? el("div", { class: "part" }, el("h3", {}, title), ...rows.filter(Boolean)) : null);
  const view = el("img", { class: "preview", alt: "" }), notes = async () => (await fetch(x.notes)).text();
  let made;
  const picture = () => (made ||= boardPicture(board, x.names));
  const text = (t) => new Blob([t], { type: "application/x-chess-pgn" });
  box.replaceChildren(...[el("div", { class: "card-head" }, el("h2", {}, "Share"), el("button", { ariaLabel: "Close", title: "Close", onclick: () => box.close() }, icon("cross"))),
    own, view,
    part("Game", x.pgn ? row("copy", "Copy PGN", () => copyText(x.pgn, "PGN copied")) : null, x.pgn ? row("down", "Save PGN file", () => saveFile(`${name}.pgn`, text(x.pgn))) : null,
      x.notes ? row("copy", "Copy PGN with explanations", async () => copyText(await notes(), "PGN copied")) : null, x.notes ? row("down", "Save PGN with explanations", async () => saveFile(`${name}-explained.pgn`, text(await notes()))) : null),
    x.about || x.link ? part("Text and link", x.about ? row("file", "Copy as text", () => copyText(x.about, "Text copied")) : null, x.link ? row("link", x.linkName, () => copyText(x.link, "Link copied")) : null) : null,
    part("This position", row("picture", "Copy picture", async () => { await navigator.clipboard.write([new ClipboardItem({ "image/png": picture() })]); toast("Picture copied"); }),
      row("down", "Save picture", async () => saveFile(`${name}.png`, await picture())), row("copy", "Copy position (FEN)", () => copyText(fen, "Position copied")),
      row("link", "Copy link to this position", () => copyText(`https://lichess.org/analysis/standard/${fen.replaceAll(" ", "_")}${flip ? "?color=black" : ""}`, "Link copied"))),
    navigator.share ? part("Other apps", row("share", "Send with an app", async () => {
      const file = new File([await picture()], `${name}.png`, { type: "image/png" }), what = { text: x.about || x.pgn || x.link || fen };
      try { await navigator.share(navigator.canShare?.({ ...what, files: [file] }) ? { ...what, files: [file] } : what); } catch (e) { if (e.name !== "AbortError") throw e; }
    })) : null].filter(Boolean));
  box.showModal();
  picture().then((blob) => { view.src = URL.createObjectURL(blob); view.onload = () => URL.revokeObjectURL(view.src); }).catch(() => view.remove());
}
document.querySelectorAll("[data-share]").forEach((b) => (b.onclick = () => openShare(sharing(b.dataset.share), $(`#${b.dataset.share} .board`))));
document.querySelectorAll("dialog").forEach((d) => (d.onclick = (e) => { if (e.target === d) d.close(); })); // a click beside the window
const STATES = [[55, "roughly equal"], [65, "slightly better"], [80, "clearly better"], [101, "winning"]];
/** "White is clearly better" */
function whoIsAhead(e) {
  const share = Math.max(e.win, 100 - e.win), word = STATES.find(([limit]) => share < limit)[1];
  return word === STATES[0][1] ? "Roughly equal" : `${e.win > 50 ? "White" : "Black"} is ${word}`;
}
/** The bar beside the board, the chart and the marks in the score sheet. The board is left alone, so a piece in your hand stays there. */
function drawAhead(m) {
  const on = $("#g-eval").checked, box = $("#g-ahead"), bar = $("#g-evalbar"), at = Math.min(seenPly(m), m.evals.length - 1), now = on && m.evals[at];
  bar.hidden = !on; $("#g-left").classList.toggle("barred", on);
  if (on) drawEval(bar, now || { win: 50, cp: 0, mate: null }, m.flip);
  const sheet = $("#g-side .sheet");
  if (sheet) {
    const top = sheet.scrollTop, fresh = moveSheet(m);
    sheet.replaceWith(fresh); fresh.scrollTop = top;
  }
  if (!box) return;
  box.hidden = !on;
  if (!now) return box.replaceChildren(el("p", { class: "muted" }, "Working out who is ahead…"));
  const graph = el("div", { class: "graph" });
  box.replaceChildren(el("div", { class: "ahead" }, el("i", { class: `dot ${now.win >= 50 ? "white" : "black"}` }), el("strong", {}, whoIsAhead(now)), el("span", { class: "value" }, evalText(now))), graph,
    el("p", { class: "muted" }, `White's winning chances: ${Math.round(now.win)}%`));
  chart(graph, m.evals.slice(0, m.sans.length + 1).map((e, i) => ({ ...e, name: i ? moveName(m.sans[i - 1]) : "" })), { at, room: 24, pick: (i) => { if (i !== seenPly(m)) look(i); } });
}
/** The moves so far as a score sheet, with the one on the board marked. Click a move to look at it. */
function moveSheet(m) {
  const rows = [], head = (color) => el("th", {}, el("i", { class: `dot ${color}` }), el("span", {}, duo(m) ? m.names[color] : color === m.color ? "You" : "Stockfish"));
  m.sans.forEach((x, i) => {
    if (x.color === "white" || !i) rows.push([`${x.number}.`, x.color === "white" ? "" : "…", ""]);
    const e = $("#g-eval").checked && i >= m.base && m.evals[i + 1], cls = e && (e.cls === "blunder" || e.cls === "mistake") ? e.cls : "";
    rows.at(-1)[x.color === "white" ? 1 : 2] = el("button", { class: `${cls} ${i + 1 === seenPly(m) ? "now" : ""}`, onclick: () => look(i + 1) }, fig(x.san), cls ? el("b", {}, MARK[cls]) : null);
  });
  return el("div", { class: "sheet", role: "region", ariaLabel: "Moves" }, el("table", {},
    el("thead", {}, el("tr", {}, el("th", {}, "#"), head("white"), head("black"))),
    el("tbody", {}, ...(rows.length ? rows.map((r) => el("tr", {}, ...r.map((t) => el("td", {}, t))))
      : [el("tr", {}, el("td", {}, ""), el("td", { class: "none", colSpan: 2 }, "No moves yet."))]))));
}
function drawMatch() {
  const m = match, side = $("#g-side");
  $("#g-left").hidden = !m.fen;
  if (!m.fen) return side.replaceChildren(el("p", { class: m.error ? "error" : "muted" }, m.error || "Setting up…"));
  const white = m.color === "white", ended = m.over || m.resigned, pair = duo(m), mover = mayMove(m), names = sideNames(m);
  const back = m.view !== null, past = back && (m.view ? m.sans[m.view - 1].fen : m.root);
  if (back) drawPlayable($("#g-board"), { fen: past, last: m.view ? m.moves[m.view - 1] : "", marks: {} }, { flip: m.flip, white, legal: [], idle: true });
  else drawPlayable($("#g-board"), m, { flip: m.flip, white: pair ? m.turn === "white" : white, legal: m.legal, idle: !!(m.busy || m.warn || ended || !mover), move: (uci) => userMove(m, uci) });
  const clockOf = (color) => { const n = el("span", { title: m.clock ? "Time left" : "Time used" }); n.dataset.color = color; showTime(n, m); return n; };
  const name = (color) => [el("i", { class: `dot ${color}` }), el("strong", {}, names[color]),
    !pair && color !== m.color && !mover && !ended && !m.error && !m.checking ? el("span", { class: "think", ariaLabel: "Stockfish is thinking…" }, el("i"), el("i"), el("i")) : null,
    m.root ? taken(back ? past : m.fen, m.root, color) : null,
    clockOf(color)].filter(Boolean);
  $("#g-top").replaceChildren(...name(m.flip ? "white" : "black"));
  $("#g-bottom").replaceChildren(...name(m.flip ? "black" : "white"));
  const won = m.over && m.over.result === (white ? "1-0" : "0-1"), lost = m.resigned || (m.over && m.over.result === (white ? "0-1" : "1-0"));
  const winner = pair && m.over && { "1-0": names.white, "0-1": names.black }[m.over.result];
  const title = back ? "Looking back" : pair && ended ? (winner ? withName(winner, "won") : "Draw") : pair && !m.warn && !m.checking ? withName(names[m.turn], "to move") : ended ? (won ? "You won" : lost ? "Stockfish won" : "Draw") : m.checking ? "Checking your move…" : m.warn ? "Are you sure?" : mover ? "Your move" : "Stockfish is thinking…";
  const undo = () => { // back to your previous turn; with two players one move, or only the end of the game
    const n = m.moves.length - (pair ? (m.resigned || m.flag ? 0 : 1) : mover && !ended ? 2 : m.turn === m.color ? 2 : 1);
    m.moves = m.moves.slice(0, Math.max(0, n)); m.times = m.times.slice(0, m.moves.length); m.spent = 0; m.evals.length = Math.min(m.evals.length, m.moves.length + 1); m.view = null; m.rang = false; m.resigned = false; m.id = m.found = null; m.since = Date.now();
    if (m.flag) { m.flag = null; m.clock = newClock() || { ...m.clock, white: 60, black: 60 }; } // a fresh clock after losing on time
    talk();
  };
  const starter = m.start ? m.start.split(" ")[1] === "w" : true;
  const first = pair ? m.base : m.base + ((m.base % 2 ? !starter : starter) === white ? 0 : 1); // plies before your first turn
  drawAhead(m);
  if (m.warn) return side.replaceChildren(el("div", { class: "card" }, el("h2", {}, title), el("div", { class: "actions" },
    el("button", { class: "primary", onclick: () => { Object.assign(m, { warn: null, marks: {}, since: Date.now() }); drawMatch(); } }, "Choose another move"),
    el("button", { onclick: () => commit(m, m.asked) }, "Play it anyway"))), whyCard(m.warn, true));
  side.replaceChildren(el("div", { class: `card ${won || winner ? "better" : ""}` }, el("h2", { class: "titled" }, back || !ended ? null : icon(won || winner ? "cup" : lost ? "flag" : "even"), title),
    m.over ? el("p", {}, m.over.text) : m.resigned ? el("p", {}, "You resigned.") : null,
    m.error ? el("p", { class: "error" }, m.error) : null,
    el("div", { id: "g-ahead" }),
    m.hint ? el("p", {}, fig(m.hint.full ? `Best move: ${m.hint.san}` : "Move the marked piece.")) : null,
    moveSheet(m),
    el("div", { class: "actions" },
      m.error ? el("button", { class: "primary", onclick: talk }, "Try again") : null,
      back ? el("button", { class: "primary", onclick: looks.end }, "Back to the game") : null,
      ended && !back ? el("button", { onclick: () => beginMatch({ start: m.start, moves: m.moves.slice(0, m.base), times: m.times.slice(0, m.base), base: m.base, level: m.level, color: m.color, names: m.names, clock: newClock() }) }, "Rematch") : null,
      ended ? null : el("button", { disabled: back || !!m.busy || !mover || !!(m.hint && m.hint.full), onclick: () => askHint(m) }, m.hint ? "Show the move" : "Hint"),
      el("button", { disabled: !!m.busy || m.moves.length <= first, onclick: undo }, "Take back"),
      ended ? null : el("button", { class: "danger", disabled: !!m.busy || !m.moves.length, onclick: () => { if (askFirst(pair ? withName(names[m.turn], "resign?") : "Resign this game?")) { m.resigned = true; talk(); } } }, "Resign"),
      pair && !ended ? el("button", { disabled: !!m.busy || !m.moves.length, onclick: () => { if (askFirst("Do both players agree on a draw?")) { m.resigned = 2; talk(); } } }, "Agree on a draw") : null,
      m.moves.length && !m.id ? el("button", { disabled: !!m.busy, class: ended && !back ? "primary" : "", onclick: () => fileMatch(m) }, ended ? "Analyse this game" : "Save and analyse") : null),
    el("div", { id: "g-analysis" })), el("div", { id: "g-comment" }));
  drawAhead(m);
  drawComment(m);
  drawResult(m);
  const list = side.querySelector(".sheet"), now = list.querySelector(".now");
  if (now) list.scrollTop = now.closest("tr").offsetTop - list.clientHeight / 2;
}
/** The analysis of the game just played: how far it is, then what it found. */
async function drawResult(m) {
  const box = $("#g-analysis"), g = m.id && allGames.find((x) => x.id === m.id);
  if (!box || !m.id) return;
  if (!g || g.status === "waiting" || g.status === "running") return box.replaceChildren(el("div", { class: "job" }, el("progress", { max: 100, value: g ? g.progress || 0 : 0 }), el("span", {}, "Analysing your game…")));
  if (g.status !== "done") return box.replaceChildren(el("p", { class: "error" }, g.error || "The analysis was stopped."),
    el("button", { onclick: async () => { await api("/api/analyse", "POST", { ids: [m.id] }).catch((e) => tell(e.message)); loadGames(); } }, "Try again"));
  if (!m.found) {
    try { m.found = await api(`/api/games/${m.id}`); } catch (e) { return box.replaceChildren(el("p", { class: "error" }, e.message)); }
    if (match !== m || !box.isConnected) return;
  }
  if (duo(m)) {
    const { white, black } = m.found.analysis.summary;
    return box.replaceChildren(el("div", { class: "found" }, el("h3", {}, "Accuracy"), ...[["white", white], ["black", black]].map(([c, x]) => el("p", {}, el("i", { class: `dot ${c}` }), " ", el("b", {}, x.accuracy === null ? "–" : `${x.accuracy}%`), " ", el("span", { class: "muted" }, m.names[c]))),
      el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => openGame(m.id) }, "Go through the game"))));
  }
  const mine = m.found.analysis.plies.filter((p) => p.color === m.color), worst = mine.filter((p) => p.why).sort((a, b) => a.accuracy - b.accuracy)[0], count = (k) => mine.filter((p) => rankOf(p) === k).length;
  const s = m.found.analysis.summary[m.color];
  box.replaceChildren(el("div", { class: "found" }, el("h3", {}, "Analysis"), el("p", {}, el("b", { class: "big" }, `${s.accuracy}%`), " ", el("span", { class: "muted" }, "Your accuracy")),
    el("div", { class: "tallies" }, ...RANKS.filter(([k]) => count(k)).map(([k, label, mark]) => el("span", { title: label }, el("i", { class: `mark ${k}` }, mark), String(count(k)), " ", el("small", {}, label)))),
    el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => openGame(m.id) }, "Go through the game"),
      worst ? el("button", { onclick: () => openGame(m.id, worst.ply) }, "Show my biggest mistake") : null)));
}
async function fileMatch(m) {
  try {
    m.id = (await api("/api/play", "POST", { ...record(m), save: true })).id;
    loadGames();
  } catch (e) { m.error = e.message; }
  drawMatch();
}

// ---------- history ----------
const past = { kind: "games", who: "", how: "", show: "", limit: 30 };
const localDay = (back = 0) => { const d = new Date(); d.setDate(d.getDate() - back); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
const dayName = (d) => (d === localDay() ? "Today" : d === localDay(1) ? "Yesterday" : d || "No date");
const figures = (list) => el("div", { class: "score" }, ...list.map(([label, value]) => el("div", {}, el("span", {}, label), el("b", {}, String(value)))));
/** Split a list that is in order of days: [[day, items]] */
const byDay = (list) => list.reduce((out, x) => { if (!out.length || out.at(-1)[0] !== x.day) out.push([x.day, []]); out.at(-1)[1].push(x); return out; }, []);
async function loadHistory() {
  const here = (past.now = {}), games = past.kind === "games", list = $("#h-list");
  const choice = (label, value, options, set) => [el("label", {}, label), el("select", { ariaLabel: label, onchange: (e) => { set(e.target.value); past.limit = 30; loadHistory(); } },
    ...options.map(([v, t]) => el("option", { value: v, selected: v === value }, t)))];
  const tab = (kind, label, pic) => el("button", { class: `with-icon${past.kind === kind ? " on" : ""}`, onclick: () => { past.kind = kind; list.replaceChildren(); loadHistory(); } }, icon(pic), tr(label));
  $("#h-menu").replaceChildren(tab("games", "Games", "grid"), tab("puzzles", "Puzzles", "target"));
  $("#h-filter").replaceChildren(...(games ? [...choice("Against", past.who, [["", "All"], ["machine", "Stockfish"], ["people", "People"]], (v) => (past.who = v)),
    ...choice("Result", past.how, [["", "All"], ["won", "You won"], ["lost", "You lost"], ["draw", "Draw"], ["open", "Not finished"]], (v) => (past.how = v))]
    : choice("Show", past.show, [["", "All"], ["solved", "Solved"], ["missed", "Missed"]], (v) => (past.show = v))));
  $("#h-title").textContent = tr(games ? "Your games" : "Your puzzles");
  try {
    if (games) {
      const [all, played] = await Promise.all([api("/api/games"), api("/api/history/games")]);
      if (past.now === here) drawPastGames(all, played);
    } else {
      const r = await api("/api/history/puzzles", "POST", { show: past.show });
      if (past.now === here) drawPastPuzzles(r);
    }
  } catch (e) { if (past.now === here) list.replaceChildren(el("p", { class: "error" }, e.message)); }
}
function drawPastGames(all, played) {
  const linked = new Set(played.map((p) => p.game_id));
  const rows = [...played.map((p) => ({ day: p.updated.slice(0, 10), time: p.updated.slice(11, 16), side: duo(p) ? "both" : p.color, result: p.result, machine: !duo(p), p, g: all.find((g) => g.id === p.game_id) })),
    ...all.filter((g) => !linked.has(g.id) && !(g.guest && g.side === "both")).map((g) => ({ day: date(g.date), time: "", side: g.side, result: g.result, machine: g.event === "Game against Stockfish", g }))]
    .map((x) => ({ ...x, how: outcome(x.side, x.result) })).filter((x) => !past.who || x.machine === (past.who === "machine"))
    .sort((a, b) => b.day.localeCompare(a.day) || b.time.localeCompare(a.time));
  const n = (how) => rows.filter((x) => x.how === how).length, shown = rows.filter((x) => !past.how || x.how === past.how);
  $("#h-list").replaceChildren(figures([["Games", rows.length], ["Won", n("won")], ["Lost", n("lost")], ["Draws", n("draw")]]),
    ...(shown.length ? byDay(shown.slice(0, past.limit)).flatMap(([day, list]) => [el("h3", { class: "day" }, dayName(day)), ...list.map(pastGame)])
      : [el("p", { class: "empty" }, rows.length ? "No game matches these filters." : "Games you play or add appear here.")]),
    ...(shown.length > past.limit ? [el("button", { onclick: () => { past.limit += 30; drawPastGames(all, played); } }, `Show more (${shown.length - past.limit} left)`)] : []));
}
const HOW = { won: "You won", lost: "You lost", draw: "Draw", open: "Not finished", "": "" };
function pastGame({ time, side, result, how, p, g }) {
  const done = g && g.status === "done", flip = side === "black", x = done && side !== "both" ? g.summary[side].accuracy : null;
  const open = () => (p && !done ? openMatch(p) : openGame(g.id)), title = p ? (duo(p) ? `${tr(p.names.white)} ${tr("vs")} ${tr(p.names.black)}` : `Stockfish, ${p.level}`) : `${g.white} vs ${g.black}`;
  const facts = [side === "both" ? (result === "*" ? null : result) : side === "white" ? "White" : "Black", p && `${Math.ceil(p.moves.length / 2)} ${p.moves.length > 2 ? "moves" : "move"}`, p && p.reason, p && p.times.length ? `Time: ${stamp(p.times.reduce((a, b) => a + b, 0))}` : null,
    x !== null ? `${x}% accuracy` : null, time].filter(Boolean).map(tr).join(" · ");
  const fen = p ? p.fen : g.fen, last = p ? p.moves.at(-1) : g.uci;
  return el("article", { class: "past" },
    fen ? el("button", { class: "open", ariaLabel: `Open ${title}`, onclick: open }, el("div", { class: "mini" }, ...squares(fen, { last, flip }))) : el("div", { class: "mini blank" }),
    el("div", { class: "main" }, el("div", { class: "who" }, el("b", {}, title), how ? el("small", { class: how === "open" ? "" : how }, HOW[how]) : null), el("p", { class: "muted" }, facts),
      el("div", { class: "actions" }, g ? el("button", { onclick: () => openGame(g.id) }, done ? "Review" : "Look at the game") : null,
        p && p.result === "*" ? el("button", { onclick: () => openMatch(p) }, "Continue the game") : p ? el("button", { onclick: () => openMatch(p) }, "Replay") : null,
        p && !g ? el("button", { onclick: () => filePast(p) }, "Save and analyse") : null,
        g && !done ? el("span", { class: "muted" }, { running: "Analysing", waiting: "Waiting", stopped: "Not analysed" }[g.status] || "Analysis failed") : null,
        el("button", { onclick: () => (g ? shareGame(g.id) : sharePast(p)) }, "Share"),
        p ? el("button", { onclick: async () => {
          if (!askFirst("Remove this game from the history?")) return;
          if (match && match.key === p.key) match = null;
          forget((x, view) => view === "play" && x.key === p.key);
          await api(`/api/history/games/${p.id}`, "DELETE").catch((e) => tell(e.message));
          loadHistory();
        } }, "Delete") : null)));
}
const pastRecord = (p) => ({ key: p.key, start: p.start || "", moves: p.moves, times: p.times || [], level: p.level, color: p.color, clock: p.clock, base: p.base, flag: p.flag, resigned: p.resigned, names: p.names || undefined });
async function openMatch(p) {
  if (!match || match.key !== p.key) {
    if (!match) await openPlay();
    beginMatch({ ...pastRecord(p), id: p.game_id, rang: true });
  }
  showChoice(p);
  show("play");
}
async function filePast(p) {
  try {
    const { id } = await api("/api/play", "POST", { ...pastRecord(p), save: true });
    if (match && match.key === p.key) match.id = id;
    toast("Saved and being analysed");
  } catch (e) { tell(e.message); }
  loadGames(); loadHistory();
}
async function sharePast(p) {
  try {
    const { sans, root: from } = await api("/api/play/look", "POST", pastRecord(p)), white = p.color === "white";
    openShare({ fen: p.fen, last: p.moves.at(-1), flip: !white, names: shareNames(p), file: duo(p) ? "game-for-two" : "stockfish-game",
      pgn: matchPgn({ ...p, sans, root: from, over: { result: p.result }, day: p.updated.slice(0, 10) }) });
  } catch (e) { tell(e.message); }
}
function drawPastPuzzles(r) {
  const list = $("#h-list"), draw = () => {
    list.replaceChildren(figures([["Solved", r.solved], ["Missed", r.total - r.solved], ["Right", `${r.total ? Math.round((100 * r.solved) / r.total) : 0}%`], ["Time", stamp(r.seconds)]]),
      ...(r.runs.length ? [el("h3", { class: "day" }, "Puzzle modes"), el("div", { class: "runs" }, ...r.runs.map((x) => el("button", { title: "Play again", onclick: () => { run = { ask: { kind: "rush" }, items: [], results: [] }; show("puzzles"); startRush(x.mode); } },
        icon(RUNS[x.mode].icon), el("b", {}, RUNS[x.mode].name), el("span", {}, x.mode === "racer" ? `${x.score} points` : `${x.solved} solved`), el("span", { class: "muted" }, dayName(x.at.slice(0, 10))))))] : []),
      ...(r.items.length ? byDay(r.items).flatMap(([day, items]) => [el("h3", { class: "day" }, dayName(day)), el("div", { class: "tiles" }, ...items.map(pastPuzzle))])
        : [el("p", { class: "empty" }, r.total ? "Nothing matches these filters." : "Puzzles you solve appear here.")]),
      ...(r.more ? [el("button", { onclick: async (e) => {
        e.target.disabled = true;
        const now = past.now;
        try { const next = await api("/api/history/puzzles", "POST", { show: past.show, before: r.items.at(-1).id }); r.items.push(...next.items); r.more = next.more; } catch (err) { tell(err.message); }
        if (past.now === now) draw();
      } }, "Show older ones")] : []));
  };
  draw();
}
function pastPuzzle(a) {
  const black = a.fen && a.fen.split(" ")[1] === "b", again = () => {
    if (a.mistake) return practise(a.mistake);
    run = { ask: { kind: "puzzle", id: a.puzzle, theme: "mix", from: "history" }, items: [] };
    show("puzzles"); startPractice(run.ask);
  };
  return el("article", { class: "tile" },
    a.fen ? el("button", { class: `open ${a.right ? "solved" : "missed"}`, title: "Solve it again", ariaLabel: "Solve it again", onclick: again }, el("div", { class: "mini" }, ...squares(a.fen, { last: a.last, flip: black })))
      : el("div", { class: "mini blank" }, "Its game was deleted"),
    el("span", { class: `who ${a.right ? "good" : "bad"}` }, icon(a.right ? "check" : "cross"), el("b", {}, a.right ? "Solved" : "Missed"), a.rating ? el("small", {}, String(a.rating)) : a.cls ? el("small", {}, LABEL[a.cls]) : null),
    el("span", { class: "muted" }, [a.mode ? RUNS[a.mode].name : a.theme, a.seconds !== null && stamp(a.seconds), a.at && a.at.slice(11, 16)].filter(Boolean).map(tr).join(" · ")));
}

// ---------- analysis board ----------
// {start, root, node, flip, back}. A node is a position: {uci, san, color, number, fen, parent, kids, next} and, once asked for,
// {legal, did, over} from the rules, {lines} and {said} from Stockfish.
let lab = null;
const labMoves = (n) => (n.parent ? [...labMoves(n.parent), n] : []);
const labAsk = (start, nodes) => ({ start, moves: nodes.map((n) => n.uci) });
const addKid = (parent, uci, x) => { const kid = { ...x, uci, parent, kids: [] }; parent.kids.push(kid); parent.next ||= kid; return kid; };
/** Open a game or a position on the analysis board. game: {white, black, result, date, pgn} when it is a played game. at: the move to stand on. back: {label, go}. try: a move to play there at once. */
async function openLab({ start = "", moves = [], at = moves.length, flip = false, back = null, attempt = "", game: about = null }) {
  let r;
  try { r = await api("/api/play/look", "POST", { start, moves }); } catch (e) { return toast(e.message); }
  const root = { fen: r.root, kids: [] };
  let node = root, here = root;
  r.sans.forEach((x, i) => { node = addKid(node, r.moves[i], x); if (i + 1 === at) here = node; });
  Object.assign(node, { legal: r.legal, did: r.did, over: r.over });
  lab = { start, root, node: here, flip, back, about };
  $("#x-board").glided = null; $("#x-msg").textContent = "";
  show("lab");
  if (attempt) labPlay(attempt);
}
function labGo(node) {
  if (!lab || !node) return;
  lab.node = node; lab.sel = ""; lab.promo = null;
  for (let n = node; n.parent; n = n.parent) n.parent.next = n;
  drawLab(); labThink(lab);
}
/** Play moves from the position on the board; ones you tried before are found again. */
async function labPlay(...ucis) {
  const me = lab;
  for (const uci of ucis) {
    const from = me.node, old = from.kids.find((k) => k.uci === uci);
    let kid = old;
    if (!kid) {
      let r;
      try { r = await api("/api/play/look", "POST", { start: me.start, moves: [...labMoves(from).map((n) => n.uci), uci] }); } catch (e) { toast(e.message); return drawLab(); }
      if (lab !== me || me.node !== from) return;
      kid = addKid(from, uci, r.sans.at(-1));
      Object.assign(kid, { legal: r.legal, did: r.did, over: r.over });
    }
    from.next = kid; me.node = kid; me.sel = ""; me.promo = null;
  }
  labGo(me.node);
}
/** Ask for what is not known yet about the position on the board, one question at a time. */
async function labThink(me) {
  if (me.busy) return;
  me.busy = true;
  while (lab === me) {
    const n = me.node, path = labMoves(n), ask = labAsk(me.start, path);
    const seen = n.people && n.peopleBand === band();
    if (n.failed || (n.legal && seen && n.lines && (!n.parent || n.said))) break;
    try {
      if (!n.legal) {
        const r = await api("/api/play/look", "POST", ask);
        Object.assign(n, { legal: r.legal, did: r.did, over: r.over });
        if (lab === me && me.node === n) drawLab();
      } else if (!n.lines) {
        await wait(250); // stepping quickly through a game should not start Stockfish at every move
        if (me.node !== n) continue;
        n.lines = await api("/api/board/lines", "POST", ask);
        hinted.set(n.fen, n.lines.map((x) => x.line[0].uci));
        if (lab === me && me.node === n) drawHints($("#x-board"));
      } else if (!seen) {
        const b = band();
        n.people = await api("/api/explorer", "POST", { ...ask, band: b }); n.peopleBand = b;
      } else n.said = await api("/api/play/comment", "POST", { ...ask, number: path.length });
    } catch (e) { n.failed = e.message; }
    if (lab === me && me.node === n) drawLabSide();
  }
  me.busy = false;
}
function drawLab() {
  if (!lab) return openLab({});
  const n = lab.node, white = n.fen.split(" ")[1] === "w";
  Object.assign(lab, { fen: n.fen, last: n.uci || "", marks: {} });
  drawPlayable($("#x-board"), lab, { flip: lab.flip, white, legal: n.legal || [], idle: !(n.legal || []).length, move: (uci) => labPlay(uci) });
  drawLabSide();
}
/** Everything but the board, so a piece in your hand stays there when Stockfish answers. */
function drawLabSide() {
  const n = lab.node, path = labMoves(n), start = lab.start || lab.root.fen;
  let known = n;
  while (known.parent && !(known.lines && known.lines.length) && !known.over) known = known.parent; // until Stockfish answers, the last value stays
  const top = known.lines && known.lines[0], mated = known.over && known.over.text === "Checkmate";
  const e = known.over ? { mate: mated ? 0 : null, cp: 0, win: mated ? (known.fen.split(" ")[1] === "w" ? 0 : 100) : 50 } : top || { cp: 0, mate: null, win: 50 };
  drawEval($("#x-evalbar"), e, lab.flip);
  const name = (color) => [el("i", { class: `dot ${color}` }), lab.about ? el("strong", { translate: "no" }, lab.about[color]) : el("strong", {}, color === "white" ? "White" : "Black"), taken(n.fen, start, color)].filter(Boolean);
  $("#x-top").replaceChildren(...name(lab.flip ? "white" : "black"));
  $("#x-bottom").replaceChildren(...name(lab.flip ? "black" : "white"));

  // the moves: the way to this position, then on along the last way taken
  const all = [...path], cells = [], box = $("#x-moves");
  for (let k = n.next; k; k = k.next) all.push(k);
  all.forEach((x, i) => {
    if (x.color === "white" || !i) cells.push(el("span", {}, `${x.number}.`));
    if (!i && x.color === "black") cells.push(el("span", {}, "…"));
    const cls = x.said && MARK[x.said.cls] ? x.said.cls : "";
    cells.push(el("button", { class: `${cls ? `${cls} marked` : ""}${x === n ? " on" : ""}`, onclick: () => labGo(x) }, el("span", { class: "san" }, fig(x.san), MARK[cls] || "")));
  });
  box.replaceChildren(...(cells.length ? cells : [el("p", { class: "muted", dir: "auto" }, "No moves yet.")]));
  const on = box.querySelector(".on");
  if (on) box.scrollTop = on.offsetTop - box.offsetTop - box.clientHeight / 2;
  const others = [...(n.parent ? n.parent.kids.filter((k) => k !== n) : []), ...(n.kids.length > 1 ? n.kids.filter((k) => k !== n.next) : [])];
  $("#x-other").replaceChildren(...(others.length ? [el("h3", {}, "Other moves tried here"), el("div", { class: "actions" }, ...others.map((k) => el("button", { dir: "ltr", onclick: () => labGo(k) }, fig(moveName(k)))))] : []));
  const whiteMoves = n.fen.split(" ")[1] === "w";
  document.querySelectorAll("#x-turn button").forEach((b) => { const on = (b.dataset.turn === "w") === whiteMoves; b.classList.toggle("on", on); b.ariaPressed = String(on); });
  $("#x-back").hidden = !lab.back;
  if (lab.back) { $("#x-back span").textContent = tr(lab.back.label); }
  $("#x-drop").disabled = !n.parent; $("#x-line").hidden = !!lab.start || path.length < 2;

  const cards = [], g = lab.about;
  if (g) cards.push(el("div", { class: "card" }, el("p", { dir: "auto" }, el("b", { translate: "no" }, `${g.white} – ${g.black}`), " ", el("bdi", { class: "muted", dir: "ltr" }, [g.result === "*" ? "" : g.result, date(g.date)].filter(Boolean).join(" · "))),
    el("div", { class: "actions" }, el("button", { class: "primary with-icon", onclick: (e) => analyseOther(g.pgn, e.currentTarget) }, icon("chart"), tr("Analyse this game"))),
    el("p", { class: "muted" }, "It is saved with your games, and every move gets its grade and its reason.")));
  if (n.failed) cards.push(el("div", { class: "card" }, el("p", { class: "error" }, n.failed), el("button", { onclick: () => { n.failed = ""; drawLabSide(); labThink(lab); } }, "Try again")));
  if (n.over) cards.push(el("div", { class: "card" }, el("h2", {}, n.over.text)));
  if (!n.parent && !n.over && !n.failed) cards.push(el("div", { class: "card" }, el("h2", {}, withName(whiteMoves ? "White" : "Black", "to move")),
    n.lines ? el("p", {}, el("b", {}, whoIsAhead(e)), " ", el("span", { class: "muted", dir: "ltr" }, evalText(e))) : el("p", { class: "muted" }, "Stockfish is looking at this position…"),
    el("p", { class: "muted" }, "You can also move the pieces of both sides, and Stockfish tells you what it thinks of each move.")));
  if (n.parent && n.said) cards.push(commentCard({ ...n.said, name: moveName(n) }));
  else if (n.parent && !n.failed) cards.push(el("div", { class: "card" }, el("h2", {}, fig(moveName(n))), labels(n.did), el("p", { class: "muted" }, "Stockfish is looking at this move…")));
  if (n.lines && n.lines.length) cards.push(el("div", { class: "card" }, el("h3", {}, "Best moves here"), ...n.lines.map((x) => el("div", { class: "try" }, el("b", { class: "value", title: "Evaluation" }, evalText(x)),
    el("div", { dir: "ltr" }, ...x.line.slice(0, 6).map((m, i) => el("button", { class: i ? "" : "first", onclick: () => labPlay(...x.line.slice(0, i + 1).map((y) => y.uci)) }, m.num ? el("span", { class: "muted" }, m.num.replace("...", "…")) : null, fig(m.san)))),
    x.line[0].text ? el("p", { class: "muted" }, fig(x.line[0].text)) : null)), el("p", { class: "muted" }, "Click a move to play the line up to there.")));
  cards.push(peopleCard(n));
  $("#x-side").replaceChildren(...cards.filter(Boolean));
}
const labs = { start: () => labGo(lab.root), prev: () => labGo(lab.node.parent), next: () => labGo(lab.node.next), end: () => { let n = lab.node; while (n.next) n = n.next; labGo(n); },
  flip: () => { lab.flip = !lab.flip; drawLab(); } };
document.querySelectorAll("[data-lab]").forEach((b) => (b.onclick = () => lab && labs[b.dataset.lab]()));
document.addEventListener("keydown", (e) => {
  if (!$("#lab").classList.contains("on") || typing(e) || !lab) return;
  const run = { ArrowLeft: labs.prev, ArrowRight: labs.next, Home: labs.start, End: labs.end, f: labs.flip }[e.key];
  if (run) { e.preventDefault(); run(); }
});
$("#x-back").onclick = () => backOr((p) => ["review", "puzzles", "editor"].includes(p.view), lab.back.go);
$("#x-new").onclick = () => openLab({});
/** The same position with the other side to move, as a new start. Back returns to the moves before it. */
$("#x-turn").onclick = (e) => {
  const b = e.target.closest("button"), parts = lab ? lab.node.fen.split(" ") : [];
  if (!b || !lab || b.dataset.turn === parts[1]) return;
  parts[1] = b.dataset.turn; parts[3] = "-";
  openLab({ start: parts.join(" "), flip: lab.flip, back: lab.back });
};
$("#x-edit").onclick = () => openEditor(lab ? lab.node.fen : FIRST, lab && lab.flip);
$("#g-setup").onclick = () => openEditor();
$("#x-play").onclick = () => lab && playFrom(lab.node.fen, lab.node.fen.split(" ")[1] === "w" ? "white" : "black");
$("#x-drop").onclick = () => {
  const n = lab && lab.node, up = n && n.parent;
  if (!up) return; // the board is still opening
  up.kids = up.kids.filter((k) => k !== n);
  if (up.next === n) up.next = up.kids[0];
  labGo(up);
};
$("#x-open").onsubmit = async (e) => {
  e.preventDefault();
  const msg = $("#x-msg"), button = e.submitter, text = $("#x-text").value, before = trail[spot];
  msg.className = "msg"; msg.textContent = isLink(text) ? tr("Getting the game…") : "";
  if (button) button.disabled = true;
  try {
    const r = await api("/api/board", "POST", { text });
    if ($("#x-text").value === text) $("#x-text").value = "";
    if (trail[spot] === before) await openLab({ ...r, at: 0 }); // unless you have gone to another page meanwhile
    else msg.textContent = "";
  } catch (err) { msg.className = "msg error"; msg.textContent = tr(err.message); }
  if (button) button.disabled = false;
};
/** Save a game of other people, analyse it and open its review. */
async function analyseOther(pgn, button) {
  const before = trail[spot];
  if (button) button.disabled = true;
  try {
    const r = await api("/api/import", "POST", { pgn, level: $("#level").value, guest: true });
    if (!r.new) await api("/api/analyse", "POST", { ids: r.ids });
    loadGames();
    if (trail[spot] !== before) return;
    $("#others").close();
    await openGame(r.ids[0]);
  } catch (e) { toast(e.message); }
  if (button) button.disabled = false;
}

// ---------- games of any player ----------
const others = { site: "lichess", count: 12, asked: 0 };
const pickSite = (site) => { others.site = site; $("#o-site").querySelectorAll("button").forEach((b) => { const on = b.dataset.site === site; b.classList.toggle("on", on); b.ariaPressed = String(on); }); };
pickSite("lichess");
$("#o-site").onclick = (e) => { const b = e.target.closest("button"); if (b) pickSite(b.dataset.site); };
document.querySelectorAll("[data-others]").forEach((b) => (b.onclick = () => { $("#others").showModal(); $("#o-name").focus(); }));
$("#o-close").onclick = () => $("#others").close();
$("#o-form").onsubmit = (e) => { e.preventDefault(); others.count = 12; findOthers(); };
$("#o-more").onclick = () => { others.count = Math.min(100, others.count + 24); findOthers(); };
async function findOthers() {
  const msg = $("#o-msg"), more = $("#o-more"), source = $("#o-name").value.trim(), turn = ++others.asked, count = others.count;
  if (/chess\.com\//.test(source)) pickSite("chesscom");
  else if (/lichess\.org\//.test(source)) pickSite("lichess");
  if (count === 12) $("#o-list").replaceChildren();
  msg.className = "msg"; msg.textContent = tr("Getting the games…"); more.hidden = true;
  try {
    const r = await api("/api/player", "POST", { site: others.site, source, count });
    if (turn !== others.asked) return; // another name was typed meanwhile
    msg.textContent = "";
    $("#o-list").replaceChildren(...r.games.map((g) => otherCard(g, r.user)));
    more.hidden = r.games.length < count || count >= 100 || !r.user;
  } catch (err) { if (turn === others.asked) { msg.className = "msg error"; msg.textContent = tr(err.message); } }
}
function otherCard(g, user) {
  const flip = !!user && g.black.toLowerCase() === user.toLowerCase();
  const who = (color, i) => el("span", { class: "who" }, el("i", { class: `dot ${color}` }), el("b", { title: g[color], translate: "no", dir: "ltr" }, g[color]), el("small", { class: "muted" }, g.ratings[i]),
    g.result === (i ? "0-1" : "1-0") ? el("small", { class: "won" }, "won") : null);
  const pair = [who("white", 0), who("black", 1)];
  return el("article", { class: "tile" },
    el("button", { class: "open", title: "Open on the analysis board", ariaLabel: `Look at ${g.white} vs ${g.black}`, onclick: async () => {
      const r = await api("/api/board", "POST", { text: g.pgn }).catch((e) => toast(e.message));
      if (r) { $("#others").close(); openLab({ ...r, at: 0, flip }); }
    } }, el("div", { class: "mini" }, ...squares(g.fen, { last: g.last, flip }))),
    ...(flip ? pair : pair.reverse()),
    el("span", { class: "muted" }, [g.speed && tr(g.speed), tr(`${g.moves} ${g.moves === 1 ? "move" : "moves"}`)].filter(Boolean).join(" · "), " · ", el("bdi", { dir: "ltr" }, date(g.date))),
    el("button", { class: "with-icon", onclick: (e) => analyseOther(g.pgn, e.currentTarget) }, icon("chart"), tr("Analyse")));
}
$("#x-line").onsubmit = async (e) => {
  e.preventDefault();
  const msg = $("#x-line-msg");
  try {
    await api("/api/openings/own", "POST", { opening: $("#x-opening").value, name: "", color: $("#x-color").value, moves: labMoves(lab.node).map((n) => n.uci) });
    msg.className = "msg"; msg.textContent = tr("Saved. Find it under Practice, Openings.");
  } catch (err) { msg.className = "msg error"; msg.textContent = tr(err.message); }
};
function labPgn() {
  const path = labMoves(lab.node), heads = [["Event", "Analysis"], ["Site", "Chess Coach"], ["Result", "*"], ...(lab.start ? [["SetUp", "1"], ["FEN", lab.root.fen]] : [])];
  return `${heads.map(([k, v]) => `[${k} "${v}"]`).join("\n")}\n\n${path.map((x, i) => `${x.color === "white" ? `${x.number}. ` : i ? "" : `${x.number}... `}${x.san}`).join(" ")} *\n`;
}
/** From Review: the whole game on the analysis board, at the move you are looking at. */
function tryInReview(attempt = "") {
  if (!game) return;
  const g = game, { plies, start } = g.analysis, standard = start.fen === "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", back = { label: "Back to the game", go: () => { if (game === g) show("review"); else openGame(g.id); } };
  setAuto(false);
  if (line) { // a suggested line: up to the move that is on the board
    const from = line.key === "reply_line" ? at : at - 1, moves = [...plies.slice(0, from), ...plies[at - 1][line.key].slice(0, line.i + 1)].map((p) => p.uci);
    return openLab({ start: standard ? "" : start.fen, moves, flip: flipped, back });
  }
  openLab({ start: standard ? "" : start.fen, moves: plies.map((p) => p.uci), at, flip: flipped, back, attempt });
}
$("#r-try").onclick = () => tryInReview();

// ---------- report card over all games ----------
const card = { tab: "overview", speed: "", color: "", against: "people", days: "", pool: "", now: null };
const TABS = [["overview", "Overview"], ["accuracy", "Accuracy"], ["results", "Results"], ["openings", "Openings"], ["time", "Thinking time"], ["causes", "Causes"]];
async function loadReport() {
  const here = (card.now = {});
  try {
    const r = await api("/api/report", "POST", { speed: card.speed, color: card.color, against: card.against, days: +card.days || null });
    if (card.now === here) { card.data = r; drawReport(r); }
  } catch (e) { if (card.now === here) $("#c-body").replaceChildren(el("p", { class: "error" }, e.message)); }
}
function drawReport(r) {
  const start = { speed: "", color: "", against: "people", days: "" }, changedOnes = Object.keys(start).filter((k) => card[k] !== start[k]);
  $("#c-count").textContent = tr(`${r.games} ${r.games === 1 ? "game" : "games"}`);
  const pick = (name, label, options) => el("div", { class: "pick" }, el("span", {}, label), el("div", { class: "segments", role: "group", ariaLabel: label }, ...options.map(([v, t]) =>
    el("button", { class: card[name] === v ? "on" : "", ariaPressed: String(card[name] === v), onclick: () => { card[name] = v; loadReport(); } }, t))));
  const kinds = new Set([...r.speeds_seen, card.speed].filter(Boolean));
  $("#c-filter").replaceChildren(pick("speed", "Game length", [["", "All"], ...["Bullet", "Blitz", "Rapid", "Classical", "Correspondence"].filter((k) => kinds.has(k)).map((k) => [k, k])]),
    pick("color", "Your side", [["", "Both"], ["white", "White"], ["black", "Black"]]),
    pick("against", "Against", [["", "All"], ["people", "People"], ["machine", "Computer"]]),
    pick("days", "Period", [["", "All"], ["30", "30 days"], ["90", "3 months"], ["365", "12 months"]]));
  $("#c-reset").hidden = !changedOnes.length;
  $("#c-reset").onclick = () => { Object.assign(card, start); loadReport(); };
  $("#c-tabs").replaceChildren(...TABS.map(([id, t]) => el("button", { class: card.tab === id ? "on" : "", role: "tab", ariaSelected: String(card.tab === id), onclick: () => { card.tab = id; drawReport(r); } }, t)));
  $("#c-tabs").hidden = !r.games;
  intoView($("#c-tabs"), $("#c-tabs .on"));
  const seeTheme = (t) => { theme = t; $("#f-cls").value = ""; show("mistakes"); };
  /** Rows with a bar each. x: {name, value, text}; the longest bar fills the track. */
  const bars = (rows, open) => { const most = Math.max(...rows.map((x) => x.value), 0.0001);
    return rows.map((x) => { const i = el("i"); i.style.width = `${(100 * x.value) / most}%`;
      return el("div", { class: "skill wide-text", title: x.text }, open ? el("button", { class: "names", onclick: () => open(x.name) }, chip(x.name)) : el("span", {}, x.name), el("div", { class: "track" }, i), el("span", { class: "muted" }, x.text)); }); };
  const per = (p) => (p.moves ? { name: p.name, value: p.bad / p.moves, text: `${Math.round((100 * p.bad) / p.moves)} in 100 moves (${p.moves} played)` } : { name: p.name, value: 0, text: "No moves" });
  const table = (head, rows) => el("div", { class: "scroll" }, el("table", { class: "facts" }, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))), el("tbody", {}, ...rows.map((x) => el("tr", {}, ...x.map((c) => el("td", {}, c)))))));
  const score = (x) => [String(x.games), String(x.won), String(x.draw), String(x.lost), x.accuracy === null ? "–" : `${x.accuracy}%`], heads = ["Games", "Won", "Draws", "Lost", "Accuracy"];
  const side = (c) => el("span", { class: "who" }, el("i", { class: `dot ${c}` }), tr(c === "white" ? "White" : "Black"));
  const box = (title, ...kids) => el("div", { class: "card" }, el("h3", {}, title), ...kids);
  const body = $("#c-body");
  if (!r.games) return body.replaceChildren(el("p", { class: "empty" }, r.skipped ? "None of your games says which side you played. Choose it in Review." : "No games match this choice. Get your games on the Games page."));
  const rest = r.todo.length ? el("div", { class: "actions" }, el("button", { onclick: async () => { await api("/api/analyse", "POST", { ids: r.todo }).catch((e) => tell(e.message)); loadGames(); loadReport(); } },
    `Analyse the other ${r.todo.length} ${r.todo.length === 1 ? "game" : "games"}`), r.minutes ? el("span", { class: "muted" }, `About ${r.minutes < 60 ? `${r.minutes} min` : `${Math.floor(r.minutes / 60)} h ${r.minutes % 60} min`}`) : null) : null;
  const few = r.analysed < 20 ? el("p", { class: "muted" }, `Accuracy and mistakes rest on ${r.analysed} analysed ${r.analysed === 1 ? "game" : "games"}. With 30 or more it becomes much more reliable.`) : null;
  const none = !r.analysed ? el("p", { class: "empty" }, "None of these games is analysed yet.") : null;
  const f = r.focus, trend = el("div", { class: "trend" });
  const pages = {
    overview: () => {
      const pool = r.ratings.find((x) => x.name === card.pool) || r.ratings[0], total = r.won + r.draw + r.lost || 1, share = el("div", { class: "share" });
      for (const how of ["won", "draw", "lost"]) if (r[how]) { const i = el("i", { class: how, title: `${r[how]} ${how}` }); i.style.flexGrow = r[how] / total; share.append(i); }
      const stat = (pic, title, value, more, ...kids) => el("section", { class: "stat" }, el("header", {}, icon(pic), el("h3", {}, title), more), el("b", { class: "big" }, value), el("div", { class: "fig" }, ...kids));
      const dots = el("p", { class: "tally-line" }, ...[["won", r.won, "won"], ["draw", r.draw, "drawn"], ["lost", r.lost, "lost"]].map(([how, n, word]) => el("span", {}, el("i", { class: how }), `${n} ${word}`)));
      const gain = pool ? pool.points.at(-1).rating - pool.points[0].rating : 0;
      return [el("div", { class: "trio" },
        stat("target", "Accuracy", r.accuracy === null ? "–" : `${r.accuracy}%`, null, ratingLine(r.trend.map((g) => ({ rating: g.accuracy })), "%"),
          el("p", { class: "muted" }, `From ${r.analysed} of ${r.games} games`)),
        stat("cup", "Points", r.score === null ? "–" : `${r.score}%`, null, share, dots),
        pool ? stat("trend", "Rating", String(pool.points.at(-1).rating),
          r.ratings.length > 1 ? el("select", { ariaLabel: "Rating", onchange: (e) => { card.pool = e.target.value; drawReport(r); } }, ...r.ratings.map((x) => el("option", { value: x.name, selected: x === pool }, x.name))) : el("span", { class: "muted" }, pool.name),
          ratingLine(pool.points),
          pool.points.length > 1 ? el("p", { class: "muted" }, `Since ${date(pool.points[0].date)}: `, el("b", { class: gain > 0 ? "up" : gain < 0 ? "down" : "", dir: "ltr" }, changed(gain))) : null) : null),
      few, rest,
      box(r.form.length === 1 ? "Last game" : `Last ${r.form.length} games`, el("div", { class: "form" }, ...r.form.map((g) => el("button", { class: g.how, title: `${g.white} vs ${g.black} ${date(g.date)}`, ariaLabel: `${{ won: "Won", draw: "Draw", lost: "Lost" }[g.how]}: ${g.white} vs ${g.black}`,
        onclick: () => openGame(g.id) }, { won: "W", draw: "½", lost: "L" }[g.how]))), el("p", { class: "muted" }, "The newest is last.")),
      f ? el("div", { class: "card better" }, el("h3", {}, "Work on this first"), el("div", { class: "chips" }, chip(f.theme)),
        el("p", {}, `It happened ${f.count} times and took ${f.share}% of all the winning chances your mistakes cost you.`),
        el("div", { class: "actions" }, f.puzzles ? el("button", { class: "primary", onclick: () => { startPractice({ kind: "theme", theme: f.theme }); show("puzzles"); } }, "Practise this") : null,
          el("button", { class: f.puzzles ? "" : "primary", onclick: () => seeTheme(f.theme) }, "See these mistakes"))) : null,
      r.notes.length ? box("What stands out", el("ul", {}, ...r.notes.map((t) => el("li", {}, t)))) : null,
      r.slips.length ? box("Latest mistakes", el("div", { class: "tiles" }, ...r.slips.map((s) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: `Open ${moveName({ ...s })}`, onclick: () => openGame(s.game, s.ply) },
        el("div", { class: "mini" }, ...squares(s.fen, { last: s.uci, flip: s.color === "black" }))), el("div", { class: "chips" }, badge(s.cls), el("b", { dir: "ltr" }, fig(moveName(s)))), el("span", { class: "muted" }, date(s.date)))))) : null];
    },
    accuracy: () => [none, few, r.trend.length > 1 ? box("Accuracy, game by game", trend) : null, r.analysed ? box("Mistakes and blunders by phase", ...bars(r.phases.map(per))) : null, rest],
    results: () => [box("By side", table(["", ...heads], r.colors.filter((c) => c.games).map((c) => [side(c.color), ...score(c)]))),
      r.kinds.length ? box("By game length", table(["", ...heads], r.kinds.map((x) => [x.name, ...score(x)]))) : null,
      r.opponents.length ? box("By opponent", table(["", ...heads], r.opponents.map((x) => [el("bdi", {}, x.name), ...score(x)]))) : null,
      r.endings.length ? box("How your games end", ...["won", "lost"].map((how) => [how, r.endings.filter((x) => x.how === how)]).filter(([, x]) => x.length).flatMap(([how, x]) =>
        [el("h4", {}, how === "won" ? "Games you won" : "Games you lost"), el("div", { class: "plain" }, ...bars(x.map((e) => ({ name: e.name, value: e.count, text: `${e.count} ${e.count === 1 ? "game" : "games"}` }))))])) : null],
    openings: () => [r.openings.length ? box("By opening", table(["", ...heads], r.openings.map((o) => [el("span", { class: "who" }, el("i", { class: `dot ${o.color}`, title: o.color === "white" ? "White" : "Black" }), o.name), ...score(o)]))) : el("p", { class: "empty" }, "These games do not name their opening."),
      el("button", { onclick: () => { openingsPage(); show("puzzles"); } }, "Practise openings")],
    time: () => [none, few, r.speeds.length ? box("Mistakes and blunders by thinking time", ...bars(r.speeds.map(per)), el("p", { class: "muted" }, "Without the first five moves.")) : none ? null : el("p", { class: "empty" }, "These games have no clock times."), rest],
    causes: () => [none, few, r.causes.length ? box("What costs you the most", ...bars(r.causes.map((c) => ({ name: c.theme, value: c.lost, text: `${c.count} ${c.count === 1 ? "time" : "times"}` })), seeTheme), el("p", { class: "muted" }, "Longer bar: more winning chances lost.")) : null, rest],
  };
  body.replaceChildren(...[r.skipped ? el("p", { class: "muted" }, `${r.skipped} ${r.skipped === 1 ? "game is" : "games are"} left out: your side is not known.`) : null, ...pages[card.tab]()].filter(Boolean));
  if (trend.isConnected) trendChart(trend, r.trend);
}
const changed = (n) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : "±0");
/** Values over time as a small line, with a dot on the latest. */
function ratingLine(points, unit = "") {
  if (points.length < 2) return null;
  const all = points.map((p) => p.rating), low = Math.min(...all), high = Math.max(...all), y = (v) => (high === low ? 50 : 90 - (80 * (v - low)) / (high - low));
  const dot = el("i"); dot.style.top = `${y(all.at(-1))}%`;
  return el("div", { class: "spark", title: `${low}${unit} to ${high}${unit}` }, svg("svg", { viewBox: "0 0 100 100", preserveAspectRatio: "none", "aria-hidden": "true" },
    svg("path", { d: `M${all.map((v, i) => `${(100 * i) / (all.length - 1)} ${y(v)}`).join("L")}`, "vector-effect": "non-scaling-stroke" })), dot);
}
/** One dot per game and, with enough games, the average of the last five as a line. Click a dot to open the game. */
function trendChart(box, games) {
  const low = Math.max(0, Math.floor((Math.min(...games.map((g) => g.accuracy)) - 3) / 10) * 10), n = games.length, span = 100 - low;
  const x = (i) => (n === 1 ? 50 : (100 * (i + 0.5)) / n), y = (v) => (100 * (100 - v)) / span;
  const smooth = n >= 8 ? games.map((_, i) => { const part = games.slice(Math.max(0, i - 4), i + 1); return part.reduce((s, g) => s + g.accuracy, 0) / part.length; }).map((v, i) => [i, v]).slice(4) : [];
  const steps = [low, low + span / 2, 100], tip = el("div", { class: "tip", hidden: true });
  const plot = el("div", { class: "plot" }, svg("svg", { viewBox: "0 0 100 100", preserveAspectRatio: "none", "aria-hidden": "true" },
    ...steps.map((v) => svg("line", { class: "rule", x1: 0, x2: 100, y1: y(v), y2: y(v), "vector-effect": "non-scaling-stroke" })),
    ...(smooth.length ? [svg("path", { class: "average", d: `M${smooth.map(([i, v]) => `${x(i)} ${y(v)}`).join("L")}`, "vector-effect": "non-scaling-stroke" })] : [])), tip);
  games.forEach((g, i) => {
    const b = el("button", { class: "point", ariaLabel: `${g.white} vs ${g.black} ${date(g.date)}: ${g.accuracy}%`, onclick: () => openGame(g.id) });
    b.style.left = `${x(i)}%`; b.style.top = `${y(g.accuracy)}%`;
    b.onpointerenter = b.onfocus = () => { tip.hidden = false; tip.replaceChildren(el("b", {}, `${g.accuracy}%`), el("span", {}, `${g.white} vs ${g.black}`), el("span", {}, date(g.date))); tip.style.left = `clamp(150px, ${x(i)}%, 100% - 150px)`; };
    b.onpointerleave = b.onblur = () => { tip.hidden = true; };
    plot.append(b);
  });
  box.replaceChildren(el("div", { class: "axis" }, ...steps.map((v) => { const s = el("span", {}, `${Math.round(v)}%`); s.style.top = `${y(v)}%`; return s; })), plot,
    el("div", { class: "keys muted" }, el("span", {}, el("i", { class: "point" }), "One game"), smooth.length ? el("span", {}, el("i", { class: "average" }), "Average of the last five") : null));
}

// ---------- Learn: the way in, and everything learned so far ----------
const LEARN = ["learn", "openings", "traps", "middle", "endgames"]; // the pages of Learn; all others belong to Practice
const areaOf = (r) => (r && !r.chain && !r.today && LEARN.includes(r.ask.kind) ? "learn" : "practice");
const keptRun = {}; // what was open last in each of the two
let coming = null; // the queue that the next page belongs to
/** Learn and Practice share one page with one board; this shows which of them is open. */
function markArea() {
  const area = areaOf(run);
  if (run) keptRun[area] = run;
  if (shown() === "puzzles") document.querySelectorAll('.rail [data-view="learn"], .rail [data-view="puzzles"]').forEach((b) => b.classList.toggle("on", (b.dataset.view === "learn") === (area === "learn")));
  $("#t-title").textContent = tr(area === "learn" ? "Learning" : "Practice");
}
/** The two buttons in the main menu. The first click brings back what was open there, a second one its start page. */
function openArea(area) {
  const home = area === "learn" ? learnPage : todayPage, was = shown() === "puzzles" && areaOf(run) === area ? null : keptRun[area];
  if (!was) home(); else resume(was);
  show("puzzles");
}
function resume(old) {
  visit();
  clearInterval(rushTimer);
  run = old;
  const idle = !old.busy && !old.demo;
  if (old.items.length) { wakeUp(old); drawPractice(); }
  else if (idle && old.drill === "idea" && old.L) drawIdea(old);
  else if (idle && old.drill === "ending" && old.at) drawEnd(old);
  else if (idle && old.drill && old.drill.steps) drawLine(old);
  else if (old.again) { coming = old.chain; old.again(); } else startPractice(old.ask);
}
const PART_OF = { opening: { icon: "file", name: "Openings", about: "Good first moves, and short lines to know by heart." }, traps: { icon: "bolt", name: "Traps", about: "Win quickly when your opponent slips, and do not fall in yourself." },
  middle: { icon: "swords", name: "Middlegame", about: "Tactics first, then plans." }, ending: { icon: "king", name: "Endgames", about: "Win what is won and hold what can be held." } };
const openPart = { opening: () => openingsPage(), traps: () => trapsPage(), middle: () => middlePage(), ending: () => endgamesPage() };
const KIND_OF = { opening: "openings", traps: "traps", middle: "middle", ending: "endgames" };
function drawLearnMenu(o) {
  $("#t-level").textContent = tr(o.learned ? `${o.learned} ${o.learned === 1 ? "thing" : "things"} learned so far` : "Pick a lesson to begin.");
  const on = (kind) => (run && run.ask.kind === kind ? "on" : ""), n = (p) => el("span", {}, `${p.bars.reduce((s, b) => s + b.done, 0)} / ${p.bars.reduce((s, b) => s + b.all, 0)}`);
  $("#t-menu").replaceChildren(el("button", { class: on("learn"), onclick: learnPage }, "Overview"),
    ...o.parts.map((p) => el("button", { class: on(KIND_OF[p.id]), onclick: openPart[p.id] }, PART_OF[p.id].name, n(p))),
    el("div", { class: "aside" }, el("h3", {}, "Then practise"), el("p", { class: "muted" }, "What you learn here comes back in Practice after a day, then after 3, 7, 21 and 60 days."),
      el("button", { class: "wide", disabled: !o.learned, onclick: learnedPage }, "What you learned", el("span", {}, o.due ? tr(`${o.due} due`) : ""))));
}
const meter = (b) => { const i = el("i"); i.style.width = `${b.all ? (100 * b.done) / b.all : 0}%`; return el("div", { class: "meter" }, el("div", { class: "track" }, i), el("span", { class: "muted" }, `${b.done} of ${b.all} ${b.of}`)); };
const following = (x) => (x.kind === "trap" ? trapPage(x.id) : ideaPage(x.part, x.id));
async function learnPage() {
  const me = sidePage("learn", learnPage);
  let o;
  try { o = await api("/api/learn"); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  $("#t-side").replaceChildren(el("div", { class: "shelf home" }, chalk("", teacherSays("home")), el("h2", {}, o.learned ? "Go on learning" : "Start here"), el("p", {}, "The next step in each part. You see an idea on the board, answer a few questions, and practise it later."),
    el("div", { class: "nexts" }, ...o.next.map((x) => el("button", { class: "step", onclick: () => following(x) }, el("div", { class: "mini" }, ...squares(x.fen, { last: x.last, flip: x.color === "black" })),
      el("span", { class: "main" }, el("small", {}, PART_OF[x.part].name), el("b", {}, x.name), el("span", { class: "muted" }, fig(x.about)))))),
    o.next.length ? null : el("p", { class: "answer good" }, "You have been through every lesson. Keep them fresh in Practice."),
    el("section", { class: "block" }, el("div", { class: "block-head" }, el("div", {}, el("h2", {}, "Do not fall into it"), el("p", { class: "muted" }, "Your opponent has set a trap and it is your move. Would you see it?")), meter({ ...o.guarded, of: "traps avoided" })),
      el("div", { class: "nexts pairs" }, ...o.guards.map((x) => el("button", { class: "step", onclick: () => guardPage(x.id) }, el("div", { class: "mini" }, ...squares(x.fen, { last: x.last, flip: x.color === "black" })),
        el("span", { class: "main" }, el("small", { class: "sided" }, el("i", { class: `dot ${x.color}` }), tr(x.color === "white" ? "You play White" : "You play Black")), el("b", {}, x.name), el("span", { class: "muted" }, "What do you play here?"))))),
      el("div", { class: "actions" }, el("button", { onclick: () => { trapSide = "guard"; trapsPage(); } }, "All traps to avoid"))),
    el("h2", {}, "All parts"), el("div", { class: "zones" }, ...o.parts.map((p) => el("button", { class: "zone", onclick: openPart[p.id] }, el("b", { class: "titled" }, icon(PART_OF[p.id].icon), tr(PART_OF[p.id].name)), el("span", { class: "muted" }, PART_OF[p.id].about), ...p.bars.map(meter)))),
    el("div", { class: "card handover" }, el("div", { class: "main" }, el("h3", {}, "Practise what you learned"), el("p", {}, o.due ? `${o.due} ${o.due === 1 ? "thing is" : "things are"} due today.` : o.learned ? "Nothing is due today. You can still practise ahead." : "Finish a lesson and it waits for you in Practice.")),
      o.learned ? el("button", { class: "primary", onclick: learnedPage }, "To practice") : null)));
}

// Everything learned, to be asked again: due ones first, or any you like.
let pickPart = "";
async function learnedPage() {
  const me = sidePage("learned", learnedPage);
  let all;
  try { all = (await api("/api/learned")).items; } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  if (!all.some((x) => x.part === pickPart)) pickPart = "";
  const list = all.filter((x) => !pickPart || x.part === pickPart), due = list.filter((x) => x.now).slice(0, 15), mix = [...list].sort(() => Math.random() - 0.5).slice(0, 10);
  const tab = (part, name) => el("button", { class: pickPart === part ? "on" : "", onclick: () => { pickPart = part; learnedPage(); } }, name);
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "What you learned"),
    ...(all.length ? [el("p", {}, "Lessons, opening lines, traps and endgames, asked from memory. A right answer lets it rest longer, a miss brings it back tomorrow."),
      el("div", { class: "segments", role: "group", ariaLabel: "Part" }, tab("", "All"), ...Object.keys(PART_OF).filter((p) => all.some((x) => x.part === p)).map((p) => tab(p, PART_OF[p].name))),
      el("div", { class: "actions" }, due.length ? el("button", { class: "primary", onclick: () => playQueue(due) }, `Practise ${due.length} due`) : null,
        el("button", { class: due.length ? "" : "primary", onclick: () => playQueue(mix) }, list.length > 1 ? "Mix them" : "Practise")),
      el("div", { class: "tiles" }, ...list.map((x) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: tr("Practise {*}").replace("{*}", tr(x.name)), onclick: () => playQueue([x]) },
        el("div", { class: "mini" }, ...squares(x.fen, { last: x.last, flip: x.color === "black" }))), el("b", { title: x.name }, x.name), el("span", { class: "muted" }, x.of), el("small", { class: x.box ? "won" : "" }, restState(x)))))]
      : [el("div", { class: "card" }, el("p", {}, "Nothing here yet. Finish a lesson, a line or a trap, and you can practise it here."), el("button", { class: "primary", onclick: () => openArea("learn") }, "Go to Learning"))])));
}
const restState = (x) => (x.now ? "Due today" : x.box ? tr("Again on {*}").replace("{*}", date(x.due)) : "Comes back tomorrow");
/** Practise several learned things one after another, whatever kind they are. */
function playQueue(list) { stepQueue({ list, i: 0 }); }
async function stepQueue(q) {
  const x = q.list[q.i];
  if (!x) return learnedPage();
  const [kind, ...rest] = x.key.split("/"), here = run;
  let topic;
  if (kind === "end") try { topic = (await api("/api/endgames")).topics.find((t) => t.id === rest[0]); } catch (e) { return tell(e.message); }
  if (run !== here) return; // you have opened something else meanwhile
  coming = q;
  $("#t-side").replaceChildren(); // the old buttons must not be clicked while the next one loads
  if (kind === "idea") ideaPage(rest[0], rest[1], true); else if (kind === "guard") guardPage(rest[0]); else if (kind === "end") startEnding(topic); else startLines([x.key]);
  show("puzzles");
}
/** The button at the end of one of them. */
function queueNext(me) {
  if (!me.chain) return null;
  const { list, i } = me.chain, more = i + 1 < list.length;
  return el("button", { class: "primary", onclick: () => stepQueue({ list, i: i + 1 }) }, more ? "Next" : "Finish");
}
const queueNote = (me) => (me.chain && me.chain.list.length > 1 ? el("span", { class: "chip" }, `${me.chain.i + 1} of ${me.chain.list.length}`) : null);
const queueOut = () => el("button", { onclick: learnedPage }, "Back to what you learned");

// ---------- traps ----------
let trapSide = "spring"; // which half of the traps the list shows: setting them or avoiding them
async function trapsPage() {
  const me = sidePage("traps", trapsPage);
  let list;
  try { list = (await api("/api/traps")).traps; } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  const known = list.filter((t) => t.spring.tries || t.guard.tries), due = list.filter((t) => t.due);
  const avoid = trapSide === "guard", tile = (t) => { const r = t[trapSide], at = avoid ? t.guard : t; return el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: tr("Open {*}").replace("{*}", t.name), title: avoid ? "" : t.how, onclick: () => { (avoid ? guardPage : trapPage)(t.id); $("#puzzles .work").scrollTop = 0; } },
    el("div", { class: "mini" }, ...squares(at.fen, { last: at.last, flip: at.color === "black" }))), el("b", { title: t.name }, t.name), el("span", { class: "muted" }, t.level), r.tries ? el("small", { class: r.box ? "won" : "" }, lineState(r)) : null); };
  const group = (color, title) => [el("h3", { class: "sided" }, el("i", { class: `dot ${color}` }), tr(title)), el("div", { class: "tiles" }, ...list.filter((t) => (avoid ? t.guard : t).color === color).map(tile))];
  const half = (side, name) => el("button", { class: trapSide === side ? "on" : "", onclick: () => { trapSide = side; trapsPage(); } }, name);
  const asked = (ts) => playQueue(ts.flatMap((t) => [["trap", t.spring], ["guard", t.guard]].filter(([, r]) => r.tries && (ts === known || r.due <= localDay())).map(([k]) => ({ key: `${k}/${t.id}` }))));
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Traps"), chalkAs("sly", "", teacherSays("traps")), el("div", { class: "segments", role: "group", ariaLabel: "Traps" }, half("spring", "Set the trap"), half("guard", "Do not fall into it")),
    el("p", {}, avoid ? "Now you are the one who is being tricked. Find the move that keeps you safe." : "You set the trap. Learn the moves and play them from memory."),
    known.length ? el("div", { class: "actions" }, due.length ? el("button", { class: "primary", onclick: () => asked(due) }, "Practise what is due") : null, el("button", { onclick: () => asked(known) }, "Practise all I know")) : null,
    ...group("white", "You play White"), ...group("black", "You play Black")));
}
async function trapPage(id) {
  const me = sidePage("traps", () => trapPage(id), `trap:${id}`);
  let t;
  try { t = (await api("/api/traps")).traps.find((x) => x.id === id); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me || !t) return;
  const flip = t.color === "black", half = (title, text, r, label, go) => el("div", { class: "half" }, el("div", { class: "main" }, el("h3", {}, title), el("p", {}, fig(text)), r.tries ? el("small", { class: r.box ? "won" : "" }, lineState(r)) : null), el("button", { class: "primary", onclick: go }, label));
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("button", { class: "back", onclick: () => toList("traps", trapsPage) }, "Back to the traps"),
    el("div", { class: "card opening" }, el("div", { class: "mini" }, ...squares(t.fen, { last: t.last, flip })), el("div", { class: "main" }, el("h2", {}, t.name),
      el("div", { class: "chips" }, el("span", { class: "chip" }, el("i", { class: `dot ${t.color}` }), tr(flip ? "You play Black" : "You play White")), el("span", { class: "chip" }, t.level)),
      el("p", { dir: "ltr", class: "sans" }, numbered(t.san)),
      el("p", { class: t.sound ? "muted" : "verdict" }, t.sound ? "Sound: these are good moves even if your opponent sees the trap." : "Risky: if your opponent sees the trap, you stand worse. Best in quick games."),
      el("div", { class: "actions" }, el("button", { onclick: () => playLine(t.moves.slice(0, t.bad - 1), t.color) }, "Play it against Stockfish"),
        el("button", { onclick: () => openLab({ moves: t.moves, at: t.bad, flip, back: { label: "Back to the traps", go: () => { trapPage(id); show("puzzles"); } } }) }, "Open on the analysis board")))),
    el("div", { class: "halves" }, half("Set the trap", t.how, t.spring, t.spring.tries ? "Practise" : "Learn", () => startLines([`trap/${id}`], { trap: id })),
      half("Do not fall into it", t.avoid, t.guard, "Practise", () => guardPage(id))), ownGames("trap", id, "Did you or your opponents ever fall into it?")));
}
/** One question from the other side of the board: find something better than walking into the trap. */
async function guardPage(id) {
  const me = sidePage("traps", () => guardPage(id), `guard:${id}`);
  let g;
  try { g = await api("/api/traps/guard", "POST", { id }); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  const L = { name: g.name, slip: "", steps: [], quiz: g.quiz.map((q) => ({ ...q, task: "Now you are on the other side. Find a move that does not fall into the trap." })), themes: [], remember: g.avoid, about: "", next: g.next };
  Object.assign(me, { drill: "idea", L, part: "traps", id, missed: 0, marks: {}, sel: "", promo: null, last: "", won: [null], save: (right) => api("/api/openings/result", "POST", { key: `guard/${id}`, right }) });
  $("#t-board").glided = null; $("#puzzles .work").scrollTop = 0;
  ideaGo(me, 0);
}

// ---------- openings ----------
let books = null; // what the server says about all openings
async function openingsPage(id) {
  const me = sidePage("openings", () => openingsPage(id), id ? `openings:${id}` : "openings");
  try { const [all, ideas] = await Promise.all([api("/api/openings"), api("/api/ideas/opening")]); books = { ...all, ideas }; } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  const one = id && books.openings.find((o) => o.id === id);
  if (one) drawOpening(one); else drawOpenings();
}
const lineState = (x) => (!x.tries ? "New" : x.due <= localDay() ? "Due today" : x.box ? "You know this" : "Comes back tomorrow");
function drawOpenings() {
  const { openings, left, due } = books;
  const tile = (o) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: `Open ${o.name}`, onclick: () => { openingsPage(o.id); $("#puzzles .work").scrollTop = 0; } },
    el("div", { class: "mini" }, ...squares(o.fen, { last: o.last, flip: o.color === "black" }))), el("span", { class: "who" }, el("i", { class: `dot ${o.color}` }), el("b", { title: o.name }, o.name)),
    el("span", { class: "muted" }, `${o.lines.filter((x) => x.box).length} of ${o.lines.length} lines learned`), o.games ? el("span", { class: "muted" }, `In ${o.games} of your games`) : null);
  const group = (title, list) => (list.length ? [el("h3", {}, title), el("div", { class: "tiles" }, ...list.sort((a, b) => b.games - a.games).map(tile))] : []);
  const yours = openings.filter((o) => o.chosen), rest = openings.filter((o) => !o.chosen);
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Openings"), courseTabs("courses"), chalk("", teacherSays("opening")),
    el("p", {}, "Learn a few short lines by playing them. Two or three openings are enough to begin with."),
    due.length ? el("button", { class: "primary", onclick: () => startLines(due) }, `Repeat ${due.length} due ${due.length === 1 ? "line" : "lines"}`) : null,
    ...ideaShelf("opening", books.ideas), block("Openings, move by move", "Pick one and learn its lines by playing them.", null, ...group("Your openings", yours), ...group("With White", rest.filter((o) => o.color === "white")), ...group("With Black", rest.filter((o) => o.color === "black"))),
    yours.length ? leftBox(left) : null));
}
/** Where your games left the lines of the openings you chose. */
function leftBox(left) {
  return el("div", { class: "card leaving" }, el("h3", {}, "Where your games left your lines"), ...(left.length ? left.map((f) => el("div", { class: "other" },
    el("div", {}, el("p", {}, ...fig(f.you ? `You played ${f.number}${f.turn === "white" ? "." : "…"} ${f.san}, the line has ${f.book.join(" or ")}.` : `Your opponent left the line with ${f.number}${f.turn === "white" ? "." : "…"} ${f.san}.`)),
      el("p", { class: "muted" }, `${tr(`${f.white} vs ${f.black}`)} · ${date(f.date)} · ${tr(f.opening)}`)),
    el("div", { class: "actions" }, el("button", { onclick: () => openGame(f.game, f.ply) }, "Open in the game"), f.you ? el("button", { onclick: () => startLines([f.line]) }, "Learn the line") : null)))
    : [el("p", { class: "muted" }, "None of your games so far.")]));
}
function drawOpening(o) {
  const again = () => openingsPage(o.id);
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("button", { class: "back", onclick: () => toList("openings", openingsPage) }, "Back to the openings"),
    el("div", { class: "card opening" }, el("div", { class: "mini" }, ...squares(o.fen, { last: o.last, flip: o.color === "black" })), el("div", { class: "main" }, el("h2", {}, o.name), o.idea ? el("p", {}, o.idea) : null,
      el("p", { class: "muted" }, o.color === "white" ? "You play White" : "You play Black"),
      el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => startLines(o.lines.map((x) => x.key), o.id) }, "Practise all its lines"),
        o.base && o.base.length ? el("button", { onclick: () => playLine(o.base, o.color) }, "Play it against Stockfish") : null,
        o.own ? null : el("button", { onclick: async () => { await api("/api/openings/choose", "POST", { id: o.id, on: !o.chosen }).catch((e) => tell(e.message)); again(); } }, o.chosen ? "Remove from my openings" : "Add to my openings")))),
    o.plan && o.plan.length ? el("div", { class: "card" }, el("h3", {}, "After the opening"), el("ul", {}, ...o.plan.map((t) => el("li", {}, fig(t))))) : null,
    ownGames("opening", o.id, "How often you played it, how it went, and where the games left the lines."),
    el("div", { class: "card" }, el("h3", {}, "Lines"), ...o.lines.map((x) => el("div", { class: "other" }, el("span", {}, el("b", {}, x.name), " ", el("small", { class: x.box ? "won" : "" }, lineState(x))),
      el("div", { class: "actions" }, el("button", { onclick: () => startLines([x.key], o.id) }, x.tries ? "Practise" : "Learn"),
        el("button", { onclick: async () => { try { const d = await api("/api/openings/line", "POST", { key: x.key }); openLab({ moves: d.steps.map((s) => s.uci), at: 0, flip: o.color === "black", back: { label: "Back to the openings", go: () => { openingsPage(o.id); show("puzzles"); } } }); } catch (e) { tell(e.message); } } }, "Open on the analysis board"),
        x.row ? el("button", { onclick: async () => { if (!askFirst("Delete this line?")) return; await api(`/api/openings/own/${x.row}`, "DELETE").catch((e) => tell(e.message)); again(); } }, "Delete") : null))))));
}
/** Play through lines one after another. A new line is shown first, then asked from memory. */
function startLines(keys, from) {
  const me = sidePage(from && from.trap ? "traps" : "openings", () => startLines(keys, from), "lines");
  Object.assign(me, { drill: "lines", queue: keys, at: -1, from, right: 0 });
  show("puzzles");
  nextLine(me);
}
const leaveLines = (me) => (me.from && me.from.trap ? trapPage(me.from.trap) : me.from && me.from.library ? libraryPage(me.from.library) : openingsPage(me.from));
async function nextLine(me) {
  me.at += 1;
  if (me.at >= me.queue.length) return leaveLines(me);
  let d;
  try { d = await api("/api/openings/line", "POST", { key: me.queue[me.at] }); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  Object.assign(me, { drill: d, learn: !d.tries });
  beginLine(me);
}
function beginLine(me) {
  const s = me.drill.steps;
  me.word = teacherSays(me.learn ? "watch" : "memory");
  Object.assign(me, { n: 0, turn: {}, misses: 0, missed: 0, note: null, marks: {}, sel: "", promo: null, ended: false, look: null, fen: s[0].before, last: "" });
  lineOn(me);
}
/** Let the other side play, up to your next move or the end of the line. */
async function lineOn(me) {
  const steps = me.drill.steps, mark = (me.turn = {}), here = () => run === me && me.turn === mark;
  me.busy = true; me.marks = {}; me.misses = 0;
  drawLine(me);
  while (steps[me.n] && !steps[me.n].mine) {
    await settled($("#t-board")); await wait(350);
    if (!here()) return;
    Object.assign(me, { fen: steps[me.n].fen, last: steps[me.n].uci, n: me.n + 1 });
    drawLine(me);
  }
  me.busy = false;
  if (me.n >= steps.length) {
    me.ended = true;
    if (!me.learn) api("/api/openings/result", "POST", { key: me.drill.key, right: !me.missed }).then(refreshMenu).catch((e) => tell(e.message));
  } else if (me.learn) me.marks = pointTo(steps[me.n].uci);
  drawLine(me);
}
const pointTo = (uci) => ({ [uci.slice(0, 2)]: "hint", [uci.slice(2, 4)]: "hint" });
function lineMove(me, uci) {
  const s = me.drill.steps[me.n];
  me.sel = ""; me.promo = null;
  if (uci === s.uci) {
    Object.assign(me, { fen: s.fen, last: uci, n: me.n + 1, note: { text: "Right." } });
    return lineOn(me);
  }
  if (!me.learn) { me.missed += 1; me.misses += 1; }
  const tell_ = me.learn || me.misses > 1;
  me.note = { bad: true, text: tell_ ? `The line plays ${s.san}.` : "That is not the move of this line. Try again." };
  me.marks = tell_ ? pointTo(s.uci) : { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong" };
  drawLine(me);
}
function drawLine(me) {
  const d = me.drill, white = d.color === "white", s = d.steps[me.n];
  $("#t-left").hidden = false; $("#t-time").hidden = true;
  // The arrows go back through the moves so far. While you learn a line, the one to the right also plays the next move.
  const seen = lookBack(me, [{ fen: d.steps[0].before, last: "" }, ...d.steps.slice(0, me.n).map((x) => ({ fen: x.fen, last: x.uci }))], d.steps.length, () => drawLine(me), me.learn && s && s.mine && !me.busy ? () => lineMove(me, s.uci) : null);
  drawPlayable($("#t-board"), seen || me, { flip: !white, white, legal: !seen && s && s.mine ? s.legal : [], idle: !!seen || me.busy || me.ended, move: (uci) => lineMove(me, uci) });
  $("#t-turn").replaceChildren(el("i", { class: `dot ${d.color}` }), el("strong", {}, `You play ${white ? "White" : "Black"}`));
  $("#t-dots").replaceChildren(...(me.queue.length > 1 ? me.queue.map((_, i) => el("i", { class: i < me.at ? "yes" : i === me.at ? "now" : "" })) : []));
  const done = d.steps.slice(0, me.n).map((x) => ({ ...x, num: x.color === "white" ? `${x.number}.` : "" })), more = me.at + 1 < me.queue.length;
  const task = me.ended ? (me.learn ? "Now from memory" : me.missed ? (d.trap ? "This trap comes back tomorrow" : "This line comes back tomorrow") : d.trap ? "Trap learned" : "Line learned") : me.learn ? (d.trap ? "Learn the trap" : "Learn the line") : "Play it from memory";
  const trap = d.trap, go = me.ended && (!me.learn && !more && queueNext(me) || el("button", { class: "primary", onclick: () => { if (me.learn) { me.learn = false; beginLine(me); } else nextLine(me); } }, me.learn ? "Ask me" : more ? "Next line" : "Finish"));
  const slip = trap && me.n === trap.bad && !me.ended && d.steps[me.n - 1];
  if (me.ended && !me.learn && !me.verdict) me.verdict = teacherSays(me.missed ? "again" : "passed");
  if (!me.ended) me.verdict = "";
  const past = seen && me.look ? d.steps[me.look - 1] : null;
  const said = past ? [el("p", {}, el("b", { dir: "ltr" }, fig(`${past.number}${past.color === "white" ? "." : "…"} ${past.san}`)), " ", ...inHerVoice(() => fig(past.text || "")))] : me.learn && s && s.mine && !me.busy ? [inHerVoice(() => `${tr(`Play ${s.san}.`)} ${tr(s.text || "")}`)] : [];
  const mood = past ? "" : me.ended ? (me.learn ? "" : me.missed ? "" : "proud") : me.note && me.note.bad ? "oops" : me.learn ? (d.trap ? "sly" : "") : "think";
  $("#t-side").replaceChildren(chalkAs(mood, "", past ? "" : me.verdict || (me.n < 2 || !said.length ? me.word : ""), ...said), el("div", { class: `card ${me.ended && !me.learn ? (me.missed ? "mistake" : "better") : ""}` },
    el("p", { class: "muted" }, `${tr(d.opening)} · ${tr(d.name)}`, " ", queueNote(me)), el("h2", {}, task),
    slip ? el("p", { class: "answer" }, fig(`${slip.san} falls into the trap.`)) : null,
    me.note && !(me.learn && !me.note.bad) && !me.ended ? el("p", { class: `answer ${me.note.bad ? "bad" : ""}` }, fig(me.note.text)) : null,
    el("div", { class: "actions" }, go || null,
      me.ended && !me.learn ? el("button", { onclick: () => beginLine(me) }, "Try again") : null,
      !me.ended && me.learn ? el("button", { onclick: () => { me.learn = false; beginLine(me); } }, "I know it, ask me") : null,
      !me.ended && !me.learn ? el("button", { disabled: me.busy, onclick: () => { me.missed += 1; me.look = null; me.marks = pointTo(s.uci); me.note = { text: `The line plays ${s.san}.` }; drawLine(me); } }, "Show the move") : null,
      me.ended && !me.learn && !d.steps.at(-1).san.endsWith("#") ? el("button", { onclick: () => playLine(d.steps.map((x) => x.uci), d.color) }, "Play on against Stockfish") : null,
      me.ended && !me.learn && trap && !me.chain ? el("button", { onclick: () => guardPage(trap.id) }, "Now avoid it yourself") : null,
      me.chain ? queueOut() : trap ? el("button", { onclick: () => toList(`trap:${trap.id}`, () => trapPage(trap.id)) }, "Back to the trap") : el("button", { onclick: () => toList(me.from && me.from.library ? `library:${me.from.library}` : me.from ? `openings:${me.from}` : "openings", () => leaveLines(me)) }, "Back to the openings"))),
    d.named < d.steps.length && me.n > d.named ? el("p", { class: "muted" }, "The named opening ends earlier. After it come the moves strong players choose most often.") : "",
    trap && (me.learn || me.ended) ? el("div", { class: "card" }, el("h3", {}, "How it works"), el("p", {}, fig(trap.how))) : "",
    done.length ? el("div", { class: "card line" }, el("h3", {}, "The line so far"), stepList(done)) : "");
  if (go) go.focus({ preventScroll: true });
}

// ---------- all openings ----------
const band = () => ($("#s-band").value === "" ? null : +$("#s-band").value);
let shelfWord = "";
const courseTabs = (on) => el("div", { class: "segments", role: "group", ariaLabel: "Openings" }, el("button", { class: on === "courses" ? "on" : "", onclick: () => openingsPage() }, "Short courses"), el("button", { class: on === "all" ? "on" : "", onclick: () => libraryPage() }, "All openings"));
async function libraryPage(name) {
  const me = sidePage("openings", () => libraryPage(name), name ? `library:${name}` : "library");
  me.library = true;
  let r;
  try { r = await api("/api/library", "POST", name ? { name } : {}); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  if (name) return drawFamily(r);
  if (!r.about) return $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Openings"), courseTabs("all"), el("div", { class: "card" }, el("h3", {}, "Not downloaded yet"),
    el("p", {}, "Every named opening, about 3,800 lines, and how often people of each rating play each move."), getFiles("openings", () => libraryPage()))));
  const box = el("div", { class: "tiles" }), count = el("span", { class: "muted" });
  const fill = () => {
    const words = shelfWord.toLowerCase().split(/\s+/).filter(Boolean), found = r.families.filter((f) => words.every((w) => `${f.name} ${tr(f.name)} ${f.eco}`.toLowerCase().includes(w)));
    count.textContent = tr(`${found.length} openings`);
    box.replaceChildren(...found.slice(0, me.many || 48).map((f) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: `Open ${f.name}`, onclick: () => { libraryPage(f.name); $("#puzzles .work").scrollTop = 0; } }, el("div", { class: "mini" }, ...squares(f.fen, { last: f.last }))),
      el("b", { title: f.name }, f.name), el("span", { class: "muted" }, `${f.lines} ${f.lines === 1 ? "line" : "lines"}${f.learned ? `, ${f.learned} learned` : ""}`))), ...(found.length > (me.many || 48) ? [el("button", { onclick: () => { me.many = 999; fill(); } }, "Show all")] : []));
  };
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Openings"), courseTabs("all"),
    el("div", { class: "bar" }, el("input", { placeholder: "Find an opening", ariaLabel: "Find an opening", value: shelfWord, autocomplete: "off", spellcheck: false, oninput: (e) => { shelfWord = e.target.value; fill(); } }), count),
    el("p", { class: "muted" }, "The most played ones come first. You can learn and play each of them as White or as Black."), box));
  fill();
}
function drawFamily(r) {
  const side = card.learn || "white", mine = r.lines.filter((x) => x[side]), fresh = mine.filter((x) => !x[side].box).slice(0, 5), top = [...r.lines].sort((a, b) => a.moves.length - b.moves.length)[0];
  const flip = side === "black", again = () => libraryPage(r.name);
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("button", { class: "back", onclick: () => toList("library", libraryPage) }, "Back to the openings"),
    el("div", { class: "card opening" }, el("div", { class: "mini" }, ...squares(top.fen, { last: top.last, flip })), el("div", { class: "main" }, el("h2", {}, r.name), el("p", { dir: "ltr", class: "sans" }, numbered(top.san)),
      el("div", { class: "segments", role: "group", ariaLabel: "Your side" }, ...[["white", "Learn as White"], ["black", "Learn as Black"]].map(([v, t]) => el("button", { class: side === v ? "on" : "", onclick: () => { card.learn = v; drawFamily(r); } }, t))),
      el("p", { class: "muted" }, `${mine.filter((x) => x[side].box).length} of ${mine.length} lines learned`),
      el("div", { class: "actions" }, fresh.length ? el("button", { class: "primary", onclick: () => startLines(fresh.map((x) => x[side].key), { library: r.name }) }, fresh.length === 1 ? "Learn the next line" : `Learn the next ${fresh.length} lines`) : null,
        el("button", { onclick: () => playLine(top.moves.split(","), side) }, "Play it against Stockfish")))),
    ownGames("family", r.name, "How often you played it and how it went."),
    el("div", { class: "card" }, el("h3", {}, "Lines"), ...r.lines.map((x) => { const s = x[side]; return el("div", { class: "other" },
      el("div", { class: "main" }, el("p", {}, el("b", {}, x.name || "Main line"), " ", s ? el("small", { class: s.box ? "won" : "" }, lineState(s)) : null), el("p", { class: "muted sans", dir: "ltr" }, numbered(x.san))),
      el("div", { class: "actions" }, s ? el("button", { onclick: () => startLines([s.key], { library: r.name }) }, s.tries ? "Practise" : "Learn") : null,
        el("button", { onclick: () => playLine(x.moves.split(","), side), title: "Play it against Stockfish" }, "Play it"),
        el("button", { onclick: () => openLab({ moves: x.moves.split(","), at: 0, flip, back: { label: "Back to the openings", go: () => { again(); show("puzzles"); } } }), title: "Open on the analysis board" }, "Board"))); }))));
}
const numbered = (san) => fig(san.split(" ").map((s, i) => (i % 2 ? s : `${i / 2 + 1}. ${s}`)).join(" "));
/** A game against Stockfish that starts with these moves already played. */
async function playLine(moves, color) {
  await playFrom("", color, moves);
}
/** A download button with progress for the pages that need the files. */
function getFiles(kind, ready) {
  const box = el("div", { class: "job" });
  const look = async () => {
    let s;
    try { s = await api("/api/system"); } catch (e) { return box.replaceChildren(el("p", { class: "error" }, e.message)); }
    const j = s.downloads[kind];
    if (j && j.running) {
      box.replaceChildren(el("progress", { max: j.total || 1, value: j.done }), el("span", {}, j.reading ? "Reading the games. This takes a moment." : j.total ? `${size(j.done)} of ${size(j.total)}` : "Starting"), el("button", { onclick: () => api(`/api/downloads/${kind}`, "POST", { cancel: true }) }, "Cancel"));
      return setTimeout(() => box.isConnected && look(), 700);
    }
    if (kind === "openings" ? s.explorer : s.tables_ready) return ready();
    box.replaceChildren(...[el("button", { class: "primary", onclick: async () => { await api(`/api/downloads/${kind}`, "POST", {}).catch((e) => tell(e.message)); look(); } }, "Download"), el("span", { class: "muted" }, kind === "openings" ? "About 80 MB, from Lichess. It keeps only a small file." : "About 40 MB, from Lichess."),
      j && j.error ? el("p", { class: "error" }, j.error) : null].filter(Boolean));
  };
  look();
  return box;
}
/** What people play in this position, on the analysis board. */
function peopleCard(n) {
  const p = n.people && n.people.found, turn = n.fen.split(" ")[1];
  if (!p) return n.people && labMoves(n).length < 10 && !lab.start ? el("div", { class: "card" }, el("h3", {}, "What people play here"), el("p", { class: "muted" }, "Download the openings in Settings to see it.")) : null;
  const choose = el("select", { ariaLabel: "Rating of the players", onchange: (e) => { $("#s-band").value = e.target.value; saveSetting({ band: e.target.value }); labThink(lab); } },
    el("option", { value: "" }, "All ratings"), ...n.people.bands.map((b, i) => el("option", { value: String(i) }, b)));
  choose.value = $("#s-band").value;
  return el("div", { class: "card people" }, el("div", { class: "card-head" }, el("h3", {}, "What people play here"), choose), p.name ? el("p", {}, el("b", {}, p.name)) : null,
    ...(p.moves.length ? p.moves.map((m) => { const bar = el("div", { class: "share" });
      for (const c of ["white", "draw", "black"]) if (m[c]) { const pc = Math.round((100 * m[c]) / m.games), i = el("i", { class: c }, pc >= 14 ? `${pc}%` : ""); i.style.flexGrow = m[c] / m.games; bar.append(i); }
      return el("div", { class: "row" }, el("button", { dir: "ltr", onclick: () => labPlay(m.uci) }, fig(m.san)), el("span", { class: "muted" }, `${Math.round((100 * m.games) / p.games)}%`), bar); }) : [el("p", { class: "muted" }, "Too few games reached this position.")]),
    p.moves.length ? el("p", { class: "muted" }, `${p.games} games. Bars: White wins, draws, Black wins.`) : null);
}

// ---------- the arrows under the board, in everything you learn ----------
/** What the two arrows do now. They work from the keyboard as well. */
function walkBar(text, prev, next) {
  const bar = $("#t-walk"), [back, on] = bar.querySelectorAll("button");
  run.walk = [prev || null, next || null];
  bar.hidden = false; bar.querySelector("span").textContent = text;
  back.disabled = !prev; on.disabled = !next;
}
$("#t-walk").onclick = (e) => { const b = e.target.closest("button"); if (b && run && run.walk) (run.walk[b === b.parentElement.firstElementChild ? 0 : 1] || (() => {}))(); };
/** Lets the arrows go back through the positions so far; `me.look` is the one looked at. -> that position, or null at the newest one */
function lookBack(me, spots, all, redraw, onward) {
  const end = spots.length - 1, at = me.look === null || me.look === undefined || me.look >= end ? end : me.look, go = (i) => () => { me.look = i >= end ? null : i; redraw(); };
  walkBar(`${at} / ${all}`, at > 0 && go(at - 1), at < end ? go(at + 1) : onward);
  return at < end ? { ...spots[at], marks: {}, sel: "", promo: null } : null;
}

// ---------- lessons for the opening, the middlegame and the endgame ----------
const PARTS = { opening: { kind: "openings", phase: "Opening", back: "Back to the openings", open: () => openingsPage() }, middle: { kind: "middle", phase: "Middlegame", back: "Back to the middlegame", open: () => middlePage() },
  traps: { kind: "traps", back: "Back to the traps", open: () => trapsPage() },
  ending: { kind: "endgames", phase: "Endgame", back: "Back to the endgames", open: () => endgamesPage() } };
/** The lessons of one part as tiles, and your own mistakes from that part. */
/** One clearly separate part of a page: its name, what it is, and what belongs to it. */
const block = (name, about, side, ...kids) => el("section", { class: "block" }, el("div", { class: "block-head" }, el("div", {}, el("h2", {}, name), el("p", { class: "muted" }, about)), side || null), ...kids);
function ideaShelf(part, { lessons, own }) {
  const learned = lessons.filter((x) => x.box).length, due = lessons.filter((x) => x.tries && x.due <= localDay());
  return [own ? el("section", { class: "block own-bank" }, el("span", { class: "sign" }, icon("mark")), el("div", { class: "main" }, el("h2", {}, "From your own games"), el("p", { class: "muted" }, own === 1 ? "1 position where you went wrong in this part of the game. Find the better move." : `${own} positions where you went wrong in this part of the game. Find the better move.`)),
    el("button", { class: "primary", onclick: () => startPractice({ kind: "part", theme: PARTS[part].phase }) }, "Practise my mistakes")) : null,
    block("Lessons", "The same for everybody: the teacher shows you an idea and asks you about it.", el("span", { class: "muted" }, `${learned} of ${lessons.length} lessons learned`),
      due.length ? el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => ideaPage(part, due[0].id, true) }, `Repeat ${due.length} due ${due.length === 1 ? "lesson" : "lessons"}`)) : null,
      el("div", { class: "tiles" }, ...lessons.map((x) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: tr("Open {*}").replace("{*}", x.name), title: x.about, onclick: () => ideaPage(part, x.id) },
      el("div", { class: "mini" }, ...squares(x.fen, { last: x.last, flip: x.color === "black" }))), el("b", { title: x.name }, x.name), el("span", { class: "muted" }, x.level), x.tries ? el("small", { class: x.box ? "won" : "" }, lineState(x)) : null))))];
}
async function middlePage() {
  const me = sidePage("middle", middlePage);
  let r;
  try { r = await api("/api/ideas/middle"); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Middlegame"), chalk("", teacherSays("middle")), el("p", {}, "First tactics, then plans. Each lesson shows an idea on the board, asks you about it, and comes back after a few days."), ...ideaShelf("middle", r)));
}
/** A lesson: steps to look at, then questions to answer on the board. */
async function ideaPage(part, id, ask, today) {
  const me = sidePage(PARTS[part].kind, () => ideaPage(part, id, false, today), `idea:${part}:${id}`);
  if (today) { me.today = true; markArea(); refreshMenu(); } // it belongs to today's practice
  let L;
  try { L = await api("/api/ideas/lesson", "POST", { part, id }); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  Object.assign(me, { drill: "idea", L, part, id, today, missed: 0, marks: {}, sel: "", promo: null, last: "", won: L.quiz.map(() => null) });
  $("#t-board").glided = null; $("#puzzles .work").scrollTop = 0;
  ideaGo(me, ask ? L.steps.length : 0);
}
/** Go to a step or a question. A step just after the one before it is played out; others are shown at once. */
async function ideaGo(me, k, atOnce) {
  const { steps, quiz } = me.L, before = me.k, mark = (me.turn = {}), here = () => run === me && me.turn === mark;
  if (k < 0 || k > steps.length + quiz.length) return;
  Object.assign(me, { k, busy: false, solved: false, misses: 0, shown: false, word: "", marks: {}, sel: "", promo: null, note: null, look: null, arrows: [] });
  const s = steps[k], q = quiz[k - steps.length];
  if (!s && !q) {
    me.word = teacherSays(me.missed ? "again" : "passed");
    (me.save ? me.save(!me.missed) : api("/api/ideas/result", "POST", { part: me.part, id: me.id, right: !me.missed })).then(refreshMenu).catch((e) => tell(e.message));
    return drawIdea(me);
  }
  if (q) {
    if (k === steps.length) { me.missed = 0; me.won = quiz.map(() => null); }
    Object.assign(me, { fen: q.fen, last: q.last, word: q.wrong ? "" : teacherSays("ask") });
    $("#t-board").glided = null;
    return drawIdea(me);
  }
  Object.assign(me, { fen: s.fen, last: s.last });
  if (s.new) $("#t-board").glided = null;
  if ((atOnce || before !== undefined && k < before) && s.moves.length) Object.assign(me, { fen: s.moves.at(-1).fen, last: s.moves.at(-1).uci });
  else for (const m of s.moves) {
    me.busy = true; drawIdea(me);
    await settled($("#t-board")); await wait(s.new && m === s.moves[0] ? 900 : 450);
    if (!here()) return;
    Object.assign(me, { fen: m.fen, last: m.uci });
  }
  me.busy = false; me.arrows = s.arrows;
  drawIdea(me);
}
async function ideaMove(me, uci) {
  const q = me.L.quiz[me.k - me.L.steps.length], fen = q.right[uci] || q.mates[uci], mark = me.turn;
  me.sel = ""; me.promo = null;
  if (!fen) {
    me.missed += 1; me.misses += 1;
    me.marks = me.misses > 1 ? { [Object.keys(q.right)[0].slice(0, 2)]: "hint" } : { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong" };
    me.note = { bad: true, text: uci === q.wrong ? "That move falls into the trap. Look again." : me.misses > 1 ? "Not this one either. The marked piece has the answer." : q.wrong ? "There is something better here. Look again." : "Perhaps playable, but the lesson is after something else. Look again." };
    me.word = teacherSays("wrong");
    if (uci === q.wrong && q.fall) return showFall(me, q);
    drawIdea(me);
    return explainWrong(me, q, uci, me.note);
  }
  Object.assign(me, { fen, last: uci, marks: {}, note: null, busy: true });
  drawIdea(me);
  if (uci === Object.keys(q.right)[0]) for (const m of q.then) {
    await settled($("#t-board")); await wait(500);
    if (run !== me || me.turn !== mark) return;
    Object.assign(me, { fen: m.fen, last: m.uci });
    drawIdea(me);
  }
  const clean = !me.misses && !me.shown;
  me.won[me.k - me.L.steps.length] = clean;
  Object.assign(me, { busy: false, solved: true, fresh: me.k - me.L.steps.length, word: teacherSays(clean ? "right" : "late") });
  drawIdea(me); me.fresh = -1;
}
/** Stockfish says what is wrong with your answer, or that it is good as well. */
async function explainWrong(me, q, uci, note) {
  let r;
  try { r = await api("/api/practice/check", "POST", { fen: q.fen, move: uci, best: Object.keys(q.right)[0] }); } catch { return; } // without Stockfish there is only the short answer
  if (run !== me || me.note !== note) return;
  note.why = r.right ? "Your move is not bad at all, but it is not the idea of this lesson." : r.why.title || r.why.text;
  if (!r.right && me.misses < 2 && !q.wrong) note.text = "Look again.";
  if (r.right && me.misses < 2) note.text = "Good thinking! Now look for the move that shows the idea.";
  drawIdea(me);
}
/** You walked into the trap: see what happens, then try again. */
async function showFall(me, q) {
  const mark = (me.turn = {}), here = () => run === me && me.turn === mark, marks = me.marks;
  const again = () => { // the arrow to the right does this at once
    me.turn = {};
    Object.assign(me, { fen: q.fen, last: q.last, busy: false, falling: null, marks });
    $("#t-board").glided = null;
    drawIdea(me);
  };
  Object.assign(me, { busy: true, falling: again, marks: {} });
  for (const m of q.fall) {
    Object.assign(me, { fen: m.fen, last: m.uci }); drawIdea(me);
    await settled($("#t-board")); await wait(850);
    if (!here()) return;
  }
  await wait(1400);
  if (here()) again();
}
function drawIdea(me) {
  const { L, k } = me, { steps, quiz } = L, s = steps[k], n = k - steps.length, q = s ? null : quiz[n], total = steps.length + quiz.length, flip = (s || q || quiz.at(-1)).color === "black";
  const board = $("#t-board"), part = PARTS[me.part];
  $("#t-left").hidden = false; $("#t-time").hidden = true;
  // The arrows: step by step through the lesson. In a question about a trap they go back through the moves that led there.
  let seen = null;
  if (q && q.lead && !me.solved && !me.falling) seen = lookBack(me, [{ fen: q.start, last: "" }, ...q.lead.map((m) => ({ fen: m.fen, last: m.uci }))], q.lead.length, () => drawIdea(me));
  else walkBar(`${Math.min(k + 1, total)} / ${total}`, k > 0 && !me.falling && (() => ideaGo(me, k - 1)), me.falling ? me.falling : s ? () => (me.busy ? ideaGo(me, k, true) : ideaGo(me, k + 1)) : q && me.solved && (() => ideaGo(me, k + 1)));
  drawPlayable(board, seen || me, { flip, white: q ? q.color === "white" : true, legal: q && !me.solved && !seen ? q.legal : [], idle: !q || me.solved || me.busy || !!seen, move: (uci) => ideaMove(me, uci) });
  const xy = (c) => { const f = c.charCodeAt(0) - 97, r = +c[1] - 1; return flip ? [7.5 - f, r + 0.5] : [f + 0.5, 7.5 - r]; };
  if (me.arrows.length) board.append(svg("svg", { viewBox: "0 0 8 8", class: "ideas" }, ...me.arrows.map((a) => { const [cx, cy] = xy(a.slice(0, 2)); return a.slice(0, 2) === a.slice(2) ? svg("g", { fill: "none" }, svg("circle", { cx, cy, r: 0.43, stroke: "var(--halo)", "stroke-width": 0.14 }), svg("circle", { cx, cy, r: 0.43, stroke: "var(--point)", "stroke-width": 0.08 })) : arrow([cx, cy], xy(a.slice(2)), "var(--point)", 0.8); })));
  $("#t-turn").replaceChildren(...(q ? [el("i", { class: `dot ${q.color}` }), el("strong", {}, q.color === "white" ? "White to move" : "Black to move")] : [el("strong", {}, L.name)]));
  $("#t-dots").replaceChildren(...Array.from({ length: total }, (_, i) => el("i", { class: i < k ? "yes" : i === k ? "now" : "" })));
  const back = me.chain ? queueOut() : el("button", { onclick: () => (me.save ? toList(`trap:${me.id}`, () => trapPage(me.id)) : toList(part.kind, part.open)) }, me.save ? "Back to the trap" : part.back), done = k >= total, onward = done && queueNext(me);
  const go = (label, to, off) => el("button", { class: "primary", disabled: off, onclick: () => ideaGo(me, to) }, label);
  const next = s ? go(k + 1 < steps.length ? "Next" : "To the questions", k + 1, me.busy) : q ? (me.solved ? go(k + 1 < total ? "Next question" : "Finish", k + 1) : null) : null;
  const prev = k > 0 && !done ? el("button", { onclick: () => ideaGo(me, k - 1) }, "Previous step") : null;
  const puzzles = L.themes.map((t) => el("button", { onclick: () => startPractice({ kind: "angle", theme: t }) }, words(t).replace(/^./, (c) => c.toUpperCase())));
  const where = [L.name, " · ", done ? tr("Finished") : s ? tr("Step {*}").replace("{*}", `${k + 1} / ${steps.length}`) : tr("Question {*}").replace("{*}", `${n + 1} / ${quiz.length}`), " ", queueNote(me)];
  const said = s ? [k === 0 ? L.hello : "", s.text] : done ? [me.word] : me.solved ? [me.word, q.why] : me.falling ? ["Oh dear, that is the trap. Watch what happens now!"] : me.note ? [`${me.word} ${tr(me.note.text)}`, me.note.why, q.task] : [q.task, me.word ? el("p", { class: "muted" }, me.word) : ""];
  const mood = me.falling ? "oops" : done ? (me.missed ? "" : "proud") : me.solved ? "happy" : me.note ? "oops" : q ? (q.lead ? "sly" : "think") : "";
  const after = L.next && !onward && !me.today, link = (label, run_, main) => el("button", { class: main ? "primary" : "", onclick: run_ }, label);
  $("#t-side").replaceChildren(chalkAs(mood, where, ...said),
    !s && (quiz.length > 1 || done) ? el("div", { class: "card star-row" }, stars(me.won, me.fresh), done ? el("b", {}, me.save ? (me.missed ? "This one comes back tomorrow" : "You did not fall for it") : me.missed ? "This lesson comes back tomorrow" : "Lesson learned") : el("span", { class: "muted" }, "One star for each right answer at the first try")) : "",
    el("div", { class: "actions lesson-nav" }, onward || null, next, prev,
      q && !me.solved ? el("button", { disabled: me.busy, onclick: () => { me.missed += 1; me.look = null; me.shown = true; const u = Object.keys(q.right)[0]; me.marks = pointTo(u); me.note = null; drawIdea(me); } }, "Show the move") : null,
      s && k + 1 < steps.length ? link("Skip to the questions", () => ideaGo(me, steps.length)) : null,
      done && me.today ? link("Back to today's practice", () => toList("today", todayPage), true) : null,
      done && after ? link(me.save ? "Next trap" : "Next lesson", () => (me.save ? guardPage(L.next.id) : ideaPage(me.part, L.next.id)), true) : null,
      done ? link("Ask me again", () => ideaGo(me, steps.length), !me.today && !onward && !after) : null, done && steps.length ? link("See the lesson again", () => ideaGo(me, 0)) : null, back),
    done && after ? el("p", { class: "muted" }, tr("Next: {*}").replace("{*}", L.next.name)) : "",
    done ? el("div", { class: "card" }, el("h3", {}, "For your notebook"), el("ul", { class: "note-list" }, el("li", {}, el("b", {}, "Remember"), fig(L.remember)), L.slip ? el("li", {}, el("b", {}, "The mistake I see most often"), fig(L.slip)) : null)) : "",
    done && !me.chain && puzzles.length ? el("div", { class: "card" }, el("h3", {}, "Practise this now"), el("p", { class: "muted" }, "Lichess puzzles at your level on the same idea, or positions from your own games."),
      el("div", { class: "actions" }, ...puzzles, el("button", { onclick: () => startPractice({ kind: "part", theme: part.phase }) }, "My own mistakes"), el("button", { onclick: learnedPage }, "What you learned"))) : "",
    !me.save && !me.chain && (k === 0 || done) ? ownGames("idea", `${me.part}/${me.id}`) : "");
  if (next && !next.disabled) next.focus({ preventScroll: true });
}

// ---------- endgames ----------
async function endgamesPage(id) {
  const me = sidePage("endgames", () => endgamesPage(id), id ? `endgames:${id}` : "endgames");
  let r;
  let ideas;
  try { [r, ideas] = await Promise.all([api("/api/endgames"), api("/api/ideas/ending")]); } catch (e) { return $("#t-side").replaceChildren(el("p", { class: "error" }, e.message)); }
  if (run !== me) return;
  me.all = r;
  const one = r.topics.find((t) => t.id === id);
  if (one) return drawEnding(one, r.ready);
  const due = r.topics.filter((t) => t.tries && t.due <= localDay());
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("h2", {}, "Endgames"), chalk("", teacherSays("ending")), ...ideaShelf("ending", ideas),
    block("Drills", "Play an endgame out to the end. The tables know the exact result of every position, so every move is judged correctly.", null,
    r.ready ? null : el("div", { class: "card" }, el("h3", {}, "The drills need the endgame tables"), getFiles("endgames", () => endgamesPage())),
    due.length && r.ready ? el("button", { class: "primary", onclick: () => startEnding(due[0]) }, `Repeat ${due.length} due ${due.length === 1 ? "endgame" : "endgames"}`) : null,
    el("div", { class: "tiles" }, ...r.topics.map((t) => el("article", { class: "tile" }, el("button", { class: "open", ariaLabel: `Open ${t.name}`, onclick: () => { endgamesPage(t.id); $("#puzzles .work").scrollTop = 0; } }, el("div", { class: "mini" }, ...squares(t.fen, { flip: t.color === "black" }))),
      el("b", { title: t.name }, t.name), el("span", { class: "muted" }, t.level), t.tries ? el("small", { class: t.box ? "won" : "" }, lineState(t)) : null)))),
    r.own.length ? el("div", { class: "card" }, el("h3", {}, "Endgames you let slip"), ...r.own.map((s) => el("div", { class: "other" },
      el("div", { class: "main" }, el("p", {}, ...fig(`${s.number}${s.color === "white" ? "." : "…"} ${s.san} ${s.was > 0 ? (s.now === 0 ? "turned a win into a draw." : "turned a win into a loss.") : "turned a draw into a loss."}`)), el("p", { class: "muted" }, `${tr(`${s.white} vs ${s.black}`)} · ${date(s.date)}`)),
      el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => startEnding(null, s) }, "Try it again"), el("button", { onclick: () => openGame(s.game, s.ply) }, "Open in the game"))))) : null));
}
function drawEnding(t, ready) {
  $("#t-side").replaceChildren(el("div", { class: "shelf" }, el("button", { class: "back", onclick: () => toList("endgames", endgamesPage) }, "Back to the endgames"),
    el("div", { class: "card opening" }, el("div", { class: "mini" }, ...squares(t.fen, { flip: t.color === "black" })), el("div", { class: "main" }, el("h2", {}, t.name), chalk("", t.about), el("h3", {}, "How it works"), el("ol", {}, ...t.tips.map((x) => el("li", {}, x))),
      ready ? el("div", { class: "actions" }, el("button", { class: "primary", onclick: () => startEnding(t) }, "Practise"), el("button", { onclick: () => startEnding(t, { fen: t.fen, goal: t.goal, color: t.color, demo: true }) }, "Show me how")) : getFiles("endgames", () => endgamesPage(t.id))))));
}
const GOALS = { mate: "Give checkmate", progress: "Win: queen the pawn or win a piece", draw: "Hold the draw" };
async function startEnding(topic, own) {
  const me = sidePage("endgames", () => startEnding(topic, own), "ending");
  Object.assign(me, { drill: "ending", topic, own, marks: {}, sel: "", promo: null, busy: true, missed: false, misses: 0, note: null });
  show("puzzles");
  try { me.at = own ? { start: own.fen, moves: [], fen: own.fen, last: "", goal: own.goal, color: own.color, ...await api("/api/play/look", "POST", { start: own.fen, moves: [] }).then((r) => ({ legal: r.legal })) } : await api("/api/endgames/start", "POST", { topic: topic.id }); }
  catch (e) { if (run === me) $("#t-side").replaceChildren(el("div", { class: "card" }, el("p", { class: "error" }, e.message), el("button", { onclick: () => endgamesPage() }, "Back to the endgames"))); return; }
  if (run !== me) return;
  Object.assign(me, { fen: me.at.fen, last: me.at.last, busy: false, look: null, spots: [{ fen: me.at.fen, last: me.at.last }] });
  $("#t-board").glided = null;
  drawEnd(me);
  if (own && own.demo) demoEnding(me);
}
const endAsk = (me, more = {}) => ({ start: me.at.start, moves: me.at.moves, goal: me.at.goal, color: me.at.color, ...more });
async function endMove(me, uci) {
  Object.assign(me, { busy: true, sel: "", promo: null, marks: {}, note: null });
  let r;
  try { r = await api("/api/endgames/step", "POST", endAsk(me, { move: uci })); } catch (e) { me.busy = false; me.note = { bad: true, text: e.message }; return run === me && drawEnd(me); }
  if (run !== me) return;
  if (!r.ok) {
    me.missed = true; me.misses += 1; me.busy = false;
    me.marks = { [uci.slice(0, 2)]: "wrong", [uci.slice(2, 4)]: "wrong" };
    me.note = { bad: true, text: r.result === "stalemate" ? `${r.san} is stalemate: a draw.` : r.result === "draw" ? `${r.san} gives the win away. It is a draw now.` : `${r.san} loses.` };
    return drawEnd(me);
  }
  me.misses = 0;
  Object.assign(me, { fen: r.between || r.fen, last: uci }); me.spots.push({ fen: me.fen, last: uci });
  drawEnd(me);
  if (r.reply) {
    await settled($("#t-board")); await wait(250);
    if (run !== me) return;
    Object.assign(me, { fen: r.fen, last: r.reply.uci }); me.spots.push({ fen: r.fen, last: r.reply.uci });
  }
  me.at = r; me.busy = false;
  if (r.over) {
    me.over = r.over;
    if (me.topic) api("/api/endgames/result", "POST", { topic: me.topic.id, right: r.over === "won" && !me.missed }).then(refreshMenu).catch((e) => tell(e.message));
  }
  drawEnd(me);
}
/** Let both sides play it out, slowly enough to follow. */
async function demoEnding(me) {
  Object.assign(me, { demo: true, busy: true, missed: true, marks: {}, note: null, look: null, paused: false, word: "", line: [], seen: 0 });
  drawEnd(me);
  try { me.line = await api("/api/endgames/show", "POST", endAsk(me)); } catch (e) { me.demo = me.busy = false; me.note = { bad: true, text: e.message }; return run === me && drawEnd(me); }
  while (me.seen < me.line.length) {
    if (run === me) await settled($("#t-board"));
    await wait(750);
    while (run === me && (!$("#puzzles").classList.contains("on") || me.paused)) await wait(300);
    if (run !== me || !me.demo) return;
    if (me.seen < me.line.length) demoTo(me, me.seen + 1);
  }
  me.shown = true;
  drawEnd(me);
}
/** Show the demonstration after this many moves. */
function demoTo(me, n) {
  const m = me.line[n - 1] || { fen: me.at.fen, uci: me.at.last };
  Object.assign(me, { seen: n, fen: m.fen, last: m.uci });
  drawEnd(me);
}
function drawEnd(me) {
  const at = me.at, white = at.color === "white", t = me.topic, over = me.over, idle = me.busy || !!over || me.demo;
  $("#t-left").hidden = false; $("#t-time").hidden = true;
  // In a demonstration the arrows stop it and go move by move; in a drill they look back at what was played.
  let seen = null;
  const step = (n) => () => { me.paused = n < me.line.length; demoTo(me, n); };
  if (me.demo) walkBar(`${me.seen} / ${me.line.length}`, me.seen > 0 && step(me.seen - 1), me.seen < me.line.length && step(me.seen + 1));
  else seen = lookBack(me, me.spots, me.spots.length - 1, () => drawEnd(me));
  drawPlayable($("#t-board"), seen || me, { flip: !white, white, legal: seen ? [] : at.legal || [], idle: idle || !!seen, move: (uci) => endMove(me, uci) });
  $("#t-turn").replaceChildren(el("i", { class: `dot ${at.color}` }), el("strong", {}, `You play ${white ? "White" : "Black"}`));
  $("#t-dots").replaceChildren();
  const onward = over && !me.demo && queueNext(me), back = me.chain ? queueOut() : el("button", { onclick: () => toList(t ? `endgames:${t.id}` : "endgames", () => endgamesPage(t && t.id)) }, "Back to the endgames"), next = () => { coming = me.chain; startEnding(t, t && !me.demo ? undefined : t ? undefined : me.own); };
  const title = me.demo ? "Watch how it is done" : over === "won" ? (at.goal === "draw" ? "You held the draw" : "Well done, that is a win") : over ? "It took too long: a draw" : GOALS[at.goal];
  if (over && !me.verdict) me.verdict = teacherSays(over === "won" && !me.missed ? "passed" : "again");
  me.word ||= teacherSays(me.demo ? "show" : "drill");
  $("#t-side").replaceChildren(chalkAs(me.demo ? "" : over ? (over === "won" && !me.missed ? "proud" : "") : me.note && me.note.bad ? "oops" : "think", "", me.demo ? me.word : me.verdict || me.word), el("div", { class: `card ${over ? (over === "won" ? "better" : "mistake") : ""}` }, el("p", { class: "muted" }, t ? t.name : `${me.own.white} vs ${me.own.black}`, " ", queueNote(me)), el("h2", {}, title),
    !over && !me.demo && at.goal === "draw" ? el("p", {}, "Do not lose for 12 moves.") : null,
    !over && !me.demo && at.distance ? el("p", { class: "muted" }, at.goal === "mate" ? `Mate in ${at.distance} with best play.` : `${at.distance} ${at.distance === 1 ? "move" : "moves"} to the next step with best play.`) : null,
    over && me.missed ? el("p", { class: "muted" }, "With help or a slip on the way, so it comes back tomorrow.") : null,
    me.note ? el("p", { class: `answer ${me.note.bad ? "bad" : ""}` }, fig(me.note.text)) : null,
    el("div", { class: "actions" }, onward || null, over || me.demo ? el("button", { class: onward ? "" : "primary", onclick: next }, t ? (me.demo ? "Now let me try" : "Next position") : "Try again") : null,
      me.demo && !me.shown ? el("button", { onclick: () => { me.paused = !me.paused; drawEnd(me); } }, me.paused ? "Continue" : "Pause") : null,
      !over && !me.demo ? el("button", { disabled: me.busy, onclick: async () => {
        me.missed = true;
        try { const h = await api("/api/endgames/hint", "POST", endAsk(me)); if (run !== me) return; me.marks = pointTo(h.uci); me.note = { text: `Best is ${h.san}.` }; } catch (e) { me.note = { bad: true, text: e.message }; }
        drawEnd(me); } }, "Hint") : null,
      !over && !me.demo ? el("button", { disabled: me.busy, onclick: () => demoEnding(me) }, "Show me how") : null,
      !over && !me.demo && t ? el("button", { disabled: me.busy, onclick: next }, "Another position") : null, back)),
    t ? el("div", { class: "card" }, el("h3", {}, "How it works"), el("ol", {}, ...t.tips.map((x) => el("li", {}, x)))) : "",
    me.demo && me.seen ? el("div", { class: "card" }, el("h3", {}, "Moves"), el("p", { dir: "ltr", class: "sans" }, fig(me.line.slice(0, me.seen).map((m, i) => `${m.color === "white" ? `${m.number}. ` : i ? "" : `${m.number}… `}${m.san}`).join(" ")))) : "");
}

// ---------- keyboard ----------
const KEYS = [["Everywhere", [["Alt ←", "Back to where you were"], ["1 – 9", "Open a page of the menu"], ["?", "Show this list"]]], ["Review", [["← →", "One move back or forward"], ["↑ ↓", "Mistake before or after"], ["← →", "In a suggested line: move by move"], ["Esc", "Leave the suggested line"], ["Home End", "Start or end"], ["Space", "Play through the game by itself"], ["F", "Flip board"]]], ["Analysis board", [["← →", "One move back or forward"], ["Home End", "Start or end"], ["F", "Flip board"]]],
  ["Learning", [["← →", "One step back or forward"]]], ["Practice", [["H", "Hint"], ["S", "Show solution"], ["N", "Next puzzle"]]], ["Play", [["← →", "One move back or forward"], ["F", "Flip board"]]],
  ["Drawing with the right mouse button", [["Ctrl", "Green"], ["Alt", "Blue"], ["Ctrl Alt", "Yellow"], ["Shift", "Yellow, best with the left button"]]], ["Set up a position", [["Ctrl Z", "Undo"], ["F", "Flip board"]]]];
function showKeys() {
  const box = $("#keys");
  box.replaceChildren(el("div", { class: "card-head" }, el("h2", {}, "Keyboard shortcuts"), el("button", { ariaLabel: "Close", title: "Close", onclick: () => box.close() }, icon("cross"))),
    ...KEYS.flatMap(([title, rows]) => [el("h3", {}, title), el("dl", {}, ...rows.flatMap(([k, what]) => [el("dt", { dir: "ltr" }, el("kbd", {}, k)), el("dd", {}, what)]))]));
  box.showModal();
}
$("#s-keys").onclick = showKeys;
document.addEventListener("keydown", (e) => {
  if (typing(e)) return;
  if (e.key === "?" || e.key === "؟") { e.preventDefault(); return showKeys(); }
  const page = document.querySelectorAll(".rail [data-view]")[+e.key - 1];
  if (/^[1-9]$/.test(e.key) && page) return page.click();
  if (!$("#puzzles").classList.contains("on") || !run) return;
  if (run.walk && !$("#t-left").hidden && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); const go = run.walk[+(e.key === "ArrowRight")]; return go && go(); }
  if (!run.items || !run.items[run.i]) return;
  const key = e.code; // by place, so it works with a Persian keyboard too
  if (run.solved) { if (key === "KeyN") setPuzzle(run.i + 1); } else if (!run.busy && key === "KeyH") hint(); else if (!run.busy && key === "KeyS") showSolution();
});

// ---------- settings ----------
let systemTimer;
const size = (n) => (n >= 1e6 ? `${(n / 1e6).toFixed(n >= 1e8 ? 0 : 1)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`);
const settle = async (work) => {
  $("#s-msg").textContent = "";
  try { await work(); } catch (e) { $("#s-msg").textContent = tr(e.message); }
  loadSystem();
};
/** The icon in the Start menu and on the desktop, to switch on and off. There are none outside Windows. */
async function drawLinks(box, change) {
  let there, error = "";
  try { if (change) await api("/api/shortcuts", "POST", change); } catch (e) { error = e.message; }
  try { there = await api("/api/shortcuts"); } catch { return; }
  const names = { start: "In the Start menu", desktop: "On the desktop" };
  box.hidden = !Object.keys(there).length;
  box.replaceChildren(el("h3", {}, "Chess Coach icon"),
    ...Object.entries(there).map(([where, on]) => el("label", { class: "check" }, el("input", { type: "checkbox", checked: on, onchange: (e) => drawLinks(box, { where, on: e.target.checked }) }), " ", el("span", {}, names[where]))),
    el("p", { class: error ? "error" : "muted", role: "status" }, error || "For the taskbar: find Chess Coach in the Start menu, right-click it and choose Pin to taskbar."));
  if (change) { const again = box.querySelectorAll("input")[Object.keys(there).indexOf(change.where)]; if (again) again.focus(); }
}
/** Everything that can be downloaded, or used from where it is already. */
const FILES = {
  engine: { title: "Stockfish", about: "The chess engine that finds your mistakes.", source: "About 80 MB, from the official Stockfish page on GitHub.", mb: 80, file: "File or folder", like: "D:\\Chess\\stockfish.exe" },
  puzzles: { title: "Lichess puzzles", about: "About 6 million puzzles with rating and theme.", source: "About 300 MB, from database.lichess.org.", mb: 300, file: "File or folder", like: "D:\\Chess\\lichess_db_puzzle.csv.zst" },
  openings: { title: "Openings", about: "Every named opening, about 3,800 lines, and how often people of each rating play each move.", source: "About 80 MB, from Lichess. It keeps only a small file.", mb: 80, file: "File or folder", like: "D:\\Chess\\openings.db" },
  endgames: { title: "Endgame tables", about: "The exact result of the positions in the endgame drills.", source: "About 40 MB, from Lichess.", mb: 40, file: "Folder", like: "D:\\Chess\\syzygy" },
};
const inUse = (s, kind) => (kind === "endgames" ? (s.tables_ready ? s.endgames : null) : kind === "openings" ? (s.explorer ? s.openings : null) : s[kind]);
/** Draw a box again without losing what is typed, opened or focused in it. */
function redraw(box, ...kids) {
  const typed = [...box.querySelectorAll("input[id]:not([type=checkbox])")].map((i) => [i.id, i.value]), open = [...box.querySelectorAll("details[open]")].map((d) => d.id), focus = document.activeElement.id;
  box.replaceChildren(...kids.filter(Boolean));
  const find = (id) => id && box.querySelector(`#${CSS.escape(id)}`);
  typed.forEach(([id, v]) => { const i = find(id); if (i) i.value = v; });
  open.forEach((id) => { const d = find(id); if (d) d.open = true; });
  if (find(focus)) find(focus).focus();
}
/** "I already have this file": its address instead of a download. */
function addressForm(kind, s, place, after) {
  const f = FILES[kind], id = `${place}-${kind}`, chosen = s.chosen[kind], msg = el("p", { class: "error", role: "alert" });
  const use = async (path, button) => {
    button.disabled = true; msg.textContent = "";
    try {
      await api(`/api/files/${kind}`, "POST", { path });
      const box = document.getElementById(id); if (box) box.open = false;
      books = null; after();
    } catch (e) { msg.textContent = tr(e.message); }
    button.disabled = false;
  };
  return el("details", { id, class: "address" }, el("summary", {}, chosen ? "Address on this computer" : "I already have it"),
    chosen ? el("p", { class: chosen.there ? "muted" : "error" }, chosen.there ? "It is used from this address and stays where it is:" : "Nothing is at this address any more:", " ", el("bdi", { class: "path" }, chosen.path)) : null,
    el("form", { class: "inline", onsubmit: (e) => { e.preventDefault(); use(document.getElementById(`${id}-path`).value, e.submitter || e.target.querySelector("button")); } },
      el("label", { htmlFor: `${id}-path` }, f.file), el("input", { id: `${id}-path`, required: true, autocomplete: "off", spellcheck: false, placeholder: f.like }), el("button", {}, "Use it")),
    msg, el("p", { class: "muted" }, "In Windows, right-click the file or folder, choose Copy as path and paste it here."),
    chosen ? el("button", { type: "button", onclick: (e) => use("", e.target) }, "Forget this address") : null);
}
async function loadSystem() {
  clearTimeout(systemTimer);
  let s;
  try { s = await api("/api/system"); } catch (e) { $("#s-msg").textContent = tr(e.message); return; }
  if (s.engine && $("#import-msg").dataset.missing) { $("#import-msg").textContent = ""; delete $("#import-msg").dataset.missing; }
  const busy = Object.values(s.downloads).some((d) => d.running);
  if (busy && $("#settings").classList.contains("on")) systemTimer = setTimeout(loadSystem, 1000);
  // While nothing changed, leave the page alone.
  const box = $("#s-files"), key = JSON.stringify(s);
  if (key === box.dataset.key) return;
  box.dataset.key = key;
  redraw(box, databaseCard(s.database), ...Object.keys(FILES).map((kind) => fileCard(kind, s)),
    s.tables_ready && s.endgames.files < 290 ? el("article", { class: "card" }, el("h2", {}, "All endgames with up to five pieces"), el("p", { class: "muted" }, "Only needed to find more slips in the endgames of your own games."),
      jobRow("endgames_all", s.downloads.endgames_all, "About 950 MB more, from Lichess.")) : null, programCard(s.program));
}
/** Where the program lives and what it is made of. */
function programCard(p) {
  const line = (name, ...value) => [el("dt", {}, name), el("dd", {}, ...value)];
  return el("article", { class: "card" }, el("div", { class: "card-head" }, el("h2", {}, "Program and folders"), status(p.zstd, p.zstd ? "Complete" : "A package is missing")),
    el("p", { class: "muted" }, "start.bat downloads the Python packages by itself when one is missing."),
    el("dl", {}, ...line("Program", p.folder), ...line("Downloads", p.downloads), ...line("Your data", p.data), ...line("Python", `${p.python}, ${p.python_path}`), ...line("Packages", Object.entries(p.packages).map(([n, v]) => `${n} ${v}`).join(", "))),
    p.zstd ? null : el("p", { class: "error" }, "Close Chess Coach, connect to the internet and run start.bat again."),
    el("div", { class: "actions" }, el("button", { onclick: () => settle(() => api("/api/reveal", "POST", { what: "app" })) }, "Show the program folder"),
      el("button", { onclick: () => settle(() => api("/api/reveal", "POST", { what: "downloads" })) }, "Show the downloads folder")));
}

// The set-up window: at the first start, and from Settings.
let setupTimer;
const leftOut = new Set();
async function drawSetup() {
  clearTimeout(setupTimer);
  if (!$("#setup").open) return;
  let s;
  const msg = $("#u-msg");
  try { s = await api("/api/system"); } catch (e) { msg.textContent = tr(e.message); setupTimer = setTimeout(drawSetup, 2000); return; }
  if (!$("#setup").open) return;
  clearTimeout(setupTimer);
  const kinds = Object.keys(FILES), running = (k) => !!(s.downloads[k] && s.downloads[k].running);
  const wanted = () => kinds.filter((k) => !inUse(s, k) && !running(k) && !leftOut.has(k));
  if (kinds.some(running)) setupTimer = setTimeout(drawSetup, 1000);
  const go = $("#u-go"), count = () => {
    const list = wanted(), none = kinds.every((k) => inUse(s, k));
    go.hidden = none || (!list.length && kinds.some(running)); go.disabled = !list.length;
    go.textContent = tr(list.length ? `Download what is ticked (about ${list.reduce((n, k) => n + FILES[k].mb, 0)} MB)` : "Nothing is ticked");
    $("#u-close").textContent = tr(kinds.some(running) ? "Go on, the download continues" : none ? "Start" : "Not now");
    $("#u-close").classList.toggle("primary", go.hidden);
  };
  go.onclick = async () => {
    msg.textContent = ""; go.disabled = true;
    for (const k of wanted()) try { await api(`/api/downloads/${k}`, "POST", {}); } catch (e) { msg.textContent = tr(e.message); }
    drawSetup();
  };
  const box = $("#u-files"), key = JSON.stringify([s.engine, s.puzzles, s.explorer, s.tables_ready, s.chosen, s.downloads]);
  count();
  if (key === box.dataset.key) return;
  box.dataset.key = key;
  redraw(box, ...kinds.map((k) => {
    const have = inUse(s, k), job = s.downloads[k];
    return el("section", { class: "part-row" },
      el("div", { class: "card-head" }, have || running(k) ? el("h3", {}, FILES[k].title)
        : el("label", { class: "check" }, el("input", { type: "checkbox", id: `u-tick-${k}`, checked: !leftOut.has(k), onchange: (e) => { leftOut[e.target.checked ? "delete" : "add"](k); count(); } }), " ", el("h3", {}, FILES[k].title)),
      have || running(k) || k === "engine" ? status(!!have, running(k) ? "Downloading" : have ? "Ready" : "Needed") : el("span", { class: "muted" }, "Optional")),
      el("p", { class: "muted" }, FILES[k].about, " ", have || running(k) ? null : el("span", {}, FILES[k].source)),
      running(k) || (job && job.error && !have) ? jobRow(k, job, "", drawSetup) : null,
      have || running(k) ? null : addressForm(k, s, "u", drawSetup));
  }));
}
function openSetup() {
  if ($("#setup").open) return;
  $("#u-files").dataset.key = ""; $("#u-msg").textContent = "";
  $("#setup").showModal(); drawSetup(); drawLinks($("#u-links"));
}
$("#u-close").onclick = () => $("#setup").close();
$("#setup").addEventListener("close", () => { api("/api/setup", "POST", {}).catch(() => {}); if ($("#settings").classList.contains("on")) { loadSystem(); drawLinks($("#s-links")); } noEngine(); });
$("#s-setup").onclick = openSetup;
const where = (f) => el("dl", {}, el("dt", {}, "File"), el("dd", {}, f.path), el("dt", {}, "Size"), el("dd", {}, size(f.size)),
  el("dt", {}, "Changed"), el("dd", {}, f.date));
const revealButton = (what) => el("button", { onclick: () => settle(() => api("/api/reveal", "POST", { what })) }, "Show in folder");
const status = (ok, text) => el("span", { class: `status ${ok ? "ok" : "missing"}` }, text);

function databaseCard(d) {
  const use = (body) => settle(async () => {
    await api("/api/database", "POST", body);
    game = null; theme = ""; run = null; match = null; lab = null; forget(() => true); // the open game belongs to the other database
    delete keptRun.learn; delete keptRun.practice; books = null; shelf.puzzles = []; pickPart = "";
    document.querySelectorAll("#s-files input").forEach((i) => (i.value = ""));
    await loadSettings();
    loadGames();
  });
  const form = (id, label, placeholder, button, body) => el("form", { class: "inline", onsubmit: (e) => { e.preventDefault(); use(body(document.getElementById(id).value)); } },
    el("label", { htmlFor: id }, label), el("input", { id, required: true, autocomplete: "off", spellcheck: false, placeholder }), el("button", {}, button));
  return el("article", { class: "card" }, el("div", { class: "card-head" }, el("h2", {}, "Database"), status(true, `In use: ${d.name}`)),
    el("p", { class: "muted" }, `${d.games} ${d.games === 1 ? "game" : "games"} and ${d.mistakes} saved ${d.mistakes === 1 ? "mistake" : "mistakes"}, with your notes.`),
    where(d), revealButton("database"),
    d.others.length ? el("h3", {}, "Other databases") : null,
    ...d.others.map((o) => el("div", { class: "other" }, el("span", {}, el("b", {}, o.name), ` ${size(o.size)}, ${o.date}`),
      el("button", { onclick: () => use({ path: o.path }) }, "Use this"))),
    el("h3", {}, "Change database"),
    form("db-new", "New, empty database", "Name", "Create", (v) => ({ create: v })),
    form("db-open", "Database somewhere else", "D:\\Chess\\my-games.db", "Open", (v) => ({ path: v })));
}

function fileCard(kind, s) {
  const { title, about, source } = FILES[kind], file = inUse(s, kind), job = s.downloads[kind], running = job && job.running;
  const version = kind === "engine" ? file && (file.version || "This file does not start") : kind === "openings" ? file && `${s.explorer.lines} lines, ${s.explorer.games} games` : kind === "endgames" ? file && `${file.files} files` : null;
  const again = kind === "openings" ? "Get newer games" : kind === "endgames" ? null : "Download the newest";
  return el("article", { class: "card" },
    el("div", { class: "card-head" }, el("h2", {}, title), status(!!file, running ? "Downloading" : file ? version || "Downloaded" : "Not downloaded")),
    el("p", { class: "muted" }, about, " ", el("a", { href: s.sources[kind], target: "_blank", rel: "noopener" }, "Source")),
    file ? where(file) : null,
    file && !running && !(job && job.error) ? null : jobRow(kind, job, source),
    file ? el("div", { class: "actions" }, revealButton(kind), kind === "puzzles" ? el("button", { onclick: () => { browse(); show("puzzles"); } }, "Browse puzzles") : null,
      kind === "openings" ? el("button", { onclick: () => { libraryPage(); show("puzzles"); } }, "Browse openings") : null,
      again && !running ? el("button", { onclick: () => settle(() => api(`/api/downloads/${kind}`, "POST", {})) }, again) : null,
      kind === "endgames" ? el("button", { onclick: () => { endgamesPage(); show("puzzles"); } }, "Open the endgames") : null) : null,
    running ? null : addressForm(kind, s, "s", loadSystem));
}
/** The download button, or how far the download is. */
function jobRow(kind, job, source, after) {
  const get = async (body) => { if (!after) return settle(() => api(`/api/downloads/${kind}`, "POST", body)); try { await api(`/api/downloads/${kind}`, "POST", body); } catch (e) { $("#u-msg").textContent = tr(e.message); } after(); };
  return el("div", {}, job && job.running ? el("div", { class: "job" }, el("progress", { max: job.total || 1, value: job.done }),
    el("span", {}, job.reading ? "Reading the games. This takes a moment." : job.total ? `${size(job.done)} of ${size(job.total)}` : "Starting"), el("button", { onclick: () => get({ cancel: true }) }, "Cancel"))
    : after ? null : el("div", { class: "job" }, el("button", { onclick: () => get({}) }, "Download"), el("span", { class: "muted" }, source)),
  job && job.error ? el("p", { class: "error" }, job.error) : null);
}
// The stopwatch of Practice: it stands still while you look at something else.
let beat = Date.now();
setInterval(() => {
  const now = Date.now(), gap = Math.min(now - beat, 2000), on = (id) => $(id).classList.contains("on");
  beat = now;
  if (document.hidden) return;
  if (run && !run.solved && !run.over && on("#puzzles") && !$("#t-left").hidden) { run.spent = (run.spent || 0) + gap; $("#t-time").textContent = stamp(run.spent / 1000); }
}, 250);
if (history.state && history.state.view) { // after a reload you are where you were
  spot = history.state.at; trail[spot] = { view: history.state.view, of: null, fresh: true };
  reopen(history.state);
  if (history.state.view !== "games") loadGames();
} else show("games");
const noEngine = () => api("/api/status").then((s) => {
  const msg = $("#import-msg");
  if (s.engine) { if (msg.dataset.missing) { msg.textContent = ""; delete msg.dataset.missing; } return s; }
  msg.className = "msg error"; msg.dataset.missing = 1;
  msg.textContent = tr("Stockfish was not found. Open Settings to download it.");
  return s;
}).catch(() => {});
noEngine().then((s) => { if (s && s.setup) openSetup(); });
