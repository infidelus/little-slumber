/* Runs the page: asks Python for news of the village, draws it, and fills in the panel. */
"use strict";

const $ = (s) => document.querySelector(s);
const canvas = $("#map"), content = $("#content");
let pen = canvas.getContext("2d");      // only the rink borrows it (see skating.js)
const sound = new Soundscape();
let world, state, painter, tab = "news", chosen = null, followed = null;
let news = [], lastLine = 0, seenPaper = 0, seenCase = 0, seenClue = 0, statements = {}, crossed = new Set(), wetness = [];
const view = { x: 0, y: 0, zoom: 1 }, figures = new Map(), creatures = new Map();
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---- talking to Python -------------------------------------------------- */
async function get(path) { const r = await fetch("/api/" + path); if (!r.ok) throw new Error(path); return r.json(); }
async function post(path, body) {
  const r = await fetch("/api/" + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(path); return r.json();
}

/* Build a page element. Text always goes in as text, never as HTML. */
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k in node ? node[k] = v : node.setAttribute(k, v);
  const all = children.flat(Infinity).filter(c => c !== null && c !== undefined);
  // A comma or a full stop that comes after somebody's name stays on the same line as it.
  for (let i = all.length - 1; i > 0; i--) if (typeof all[i] === "string" && /^[,.;:)?!’”]/.test(all[i]) && all[i - 1].className === "link") { const both = document.createElement("span"); both.className = "stuck"; both.append(all[i - 1], all[i][0]); all.splice(i - 1, 2, both, all[i].slice(1)); }
  node.append(...all);
  return node;
}
/* What nobody tells you, for anybody who'd like to be told. It stays shut until it's asked. */
const theTrick = (...lines) => el("details", { className: "gap trick" }, el("summary", {}, "What’s the trick?"), lines.map(line => el("p", {}, line)));
const link = (p) => el("button", { className: "link", onclick: () => showPerson(p.id) }, p.name);
const listed = (people) => people.flatMap((p, i) => i ? [", ", link(p)] : [link(p)]);

/* ---- the panel ----------------------------------------------------------- */
function fill(...nodes) { content.className = tab === "paper" && !chosen ? "newsprint" : ""; content.replaceChildren(...nodes.flat(Infinity).filter(Boolean)); meanwhile(); offerNap(); sceneFor(tab); }

/* When there is nothing on a page but a sentence about why there is nothing on it, say what else is going on. */
function meanwhile() {
  const back = content.firstElementChild; if (!back || back.textContent !== "Back" || content.textContent.length > 520 || content.querySelector("canvas, svg, select, input, textarea, .action, .line, .grave, .churchboard")) return;
  const box = el("div", { className: "meanwhile", hidden: true }), here = tab; content.append(box);
  get("today").then(list => {
    if (!box.isConnected) return; const some = list.filter(t => t.page !== here).slice(0, 3); box.hidden = false;
    box.append(el("h3", {}, "Meanwhile"), ...some.map(suggestionLine), el("p", { className: "quiet" }, "Or there is always ", el("button", { className: "link", onclick: () => drawBoard().catch(() => {}) }, "the noticeboard"), "."));
  }).catch(() => box.remove());
}

function openTab(name) {
  fromTheBoard = false; backWay = null; tab = name; chosen = null;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === name);
  content.scrollTop = 0;
  return render();
}

async function render() {
  const was = tab;
  if (chosen) return drawPerson();
  if (tab === "news") return drawNews();
  // The pages that are reached from the News, for when somebody presses Back on their way from one of them.
  const others = { theircard: () => drawTheirCard(), comic: () => drawComic(), snakes: () => drawSnakes(), introduce: () => drawIntroduce(), alike: () => drawAlike(), beetle: () => drawBeetle(), neighbour: () => drawNeighbour(), lives: () => drawLives(), thoughts: () => drawThoughts(), topiary: () => drawTopiary(), blanket: () => drawBlanket(), limericks: () => drawLimericks(), draughts: () => drawDraughts(), surprise: () => drawSurprise(), snowglobe: () => drawSnowglobe(), gobetween: () => drawGobetween(), lostproperty: () => drawLostproperty(), lardycake: () => drawLardycake(), nicknames: () => drawNicknames(), ferry: () => drawFerry(), tangram: () => drawTangram(), auction: () => drawAuction(), kaleidoscope: () => drawKaleidoscope(), ghostwalk: () => drawGhostwalk(), bingo: () => drawBingo(), aeroplane: () => drawAeroplane(), foldedpaper: () => drawFoldedpaper(), wordsearch: () => drawWordsearch(), flickbook: () => drawFlickbook(), modelvillage: () => drawModelVillage(), clocks: () => drawClocks(), hideseek: () => drawHideseek(), schoolphoto: () => drawSchoolphoto(), owls: () => drawOwls(), birdtable: () => drawBirdtable(), benches: () => drawBenches(), marbles: () => drawMarbles(), library: () => drawLibrary(), ancestors: () => drawAncestors(), roast: () => drawRoast(), poster: () => drawPoster(), barndance: () => drawBarndance(), locks: () => drawLocks(), sampler: () => drawSampler(), problems: () => drawProblems(), handbells: () => drawHandbells(), quilt: () => drawQuilt(), balloon: () => drawBalloon(), bowls: () => drawBowls(), carpark: () => drawCarPark(), detector: () => drawDetector(), snowballs: () => drawSnowFight(), fences: () => drawFences(), bicycle: () => drawBikeRace(), camera: () => drawCamera(), onfoot: () => drawOnFoot(), papercraft: () => drawPapercraft(), basic: () => drawBasic(), adventure: () => drawAdventure(), foxgeese: () => drawFoxGeese(), conjuror: () => drawConjuror(), paperround: () => drawPaperRound(), robot: () => drawRobot(), maze: () => drawMaze(), swaps: () => drawSwaps(), pottery: () => drawPottery(), golf: () => drawGolf(), villagesign: () => drawSignShed(), training: () => drawTraining(), patience: () => drawPatience(), dresser: () => drawDresser(), pulpit: () => drawPulpit(), hours: () => drawHours(), program: () => drawProgram(), keepsafe: () => drawKeepsafe(), batting: () => drawBatting(), passage: () => drawPassage(), skittles: () => drawSkittles(), flags: () => drawFlags(), window: () => drawWindow(), newer: () => drawNewer(), firstfoot: () => drawFirstFoot(), morris: () => drawMorris(), milk: () => drawMilk(), conkers: () => drawConkers(), garden: () => drawGarden(), guessing: () => drawGuessing(), spy: () => drawSpy(), snails: () => drawSnails(), forecast: () => drawForecast(), resolutions: () => drawResolutions(), bees: () => drawBees(), company: () => drawCompany(), cottage: () => drawCottage(), exchange: () => drawExchange(), marking: () => drawMarking(), hapenny: () => drawHapenny(), tin: () => drawTin(), mole: () => drawMole(), dreams: () => drawDreams(), valentines: () => drawValentines(), lambs: () => drawLambs(), nap: () => drawNap(), chorus: () => drawChorus(), sweeping: () => drawSweeping(), ride: () => drawRide(), rainbow: () => drawRainbow(), traffic: () => drawTraffic(), washing: () => drawWashing(), sticks: () => drawSticks(), scrapbook: () => drawScrapbook(), railway: () => drawRailway(), board: () => drawBoard(true), knitting: () => drawKnitting(), allotments: drawAllotments, annual: drawAnnual, bells: () => drawBells(), football: () => drawFootball(), wassail: () => drawWassail(), counter: () => drawCounter(), marsh: () => drawMarsh(), hopes: () => drawHopes(), album: () => drawAlbum(), bonfire: () => drawBonfire(), maypole: () => drawMaypole(), crossword: () => drawCrossword(), dominoes: () => drawDominoes(), stars: () => drawStars(), supper: () => drawSupper(), horoscope: () => drawHoroscope(), band: () => drawBand(), callers: () => drawCallers(), concert: () => drawConcert(), drawing: () => drawDrawing(), crib: () => drawCrib(), breakfast: () => drawBreakfast(), bestkept: () => drawBestKept(), powercut: () => drawPowercut(), pig: () => drawPigPage(), bakeoff: () => drawBakeoff(), treasure: () => drawTreasure(), flood: () => drawFlood(), sportsday: () => drawSportsDay(), jumble: () => drawJumble(), bounds: () => drawBounds(), scarecrows: () => drawScarecrows(), asking: () => drawAsking(), walling: () => drawWalling(), desk: () => drawDesk(), sheep: () => drawSheepdog(), darts: () => drawDarts(), beast: () => drawBeastPage(), raft: () => drawRaftPage(), tune: () => drawTune(), seaside: () => drawSeaside(), favours: () => drawFavours(), kite: () => drawKitePage(), leaks: () => drawLeaks(), fog: () => drawFog(), wireless: () => drawWireless(), bonds: drawBonds, cats: drawCats, churchyard: drawChurchyard, council: drawCouncil, diaries: () => drawDiaries(), eggs: drawEggs, fete: drawFete, fishing: drawFishing, jigsaw: () => drawJigsaw(), league: drawLeague, letters: drawLetters, listening: drawListening, museum: () => drawMuseum(),
    notebook: drawNotebook, pancakes: drawPancakes, panto: drawPanto, place: () => showPlace(lastPlace), presents: drawPresents, quiz: drawQuiz, register: drawRegister, skating: drawSkating, snowman: drawSnowman, visits: drawVisits, you: drawYou };
  if (others[tab]) return others[tab]();
  const data = await get({ people: "people", gossip: "gossip", case: "case", paper: "paper" }[tab]);
  if (was !== tab || chosen) return;
  if (tab === "people") drawPeople(data);
  if (tab === "gossip") drawGossip(data);
  if (tab === "paper") drawPaper(data);
  if (tab === "case") { const folk = await get("people"), visit = await get("stranger"); if (visit && visit.here) visit.person = await get("person?id=" + visit.id).catch(() => null); if (was !== tab || chosen || content.querySelector(".stranger select:focus, .sifting select:focus")) return; drawCase(data, folk, visit); }
}

/* Worked out afresh each time, because today does not stay today. */

/* What is worth doing just now. It is kept between drawings, so that the page does not jump. */
const todays = el("div", { className: "todays" }), fleeting = el("div");
let suggested = [];                // the pages in it, so that the same thing is not offered twice
/* Whatever will not last, unless it is among the suggestions already. */
function drawFleeting() {
  const some = passing().filter(([, open]) => !suggested.includes(String(open)));
  fleeting.replaceChildren(...(some.length ? [el("div", { className: "also" }, el("span", {}, "Only for now"), some.map(([name, open]) => el("button", { className: "link", onclick: () => open().catch(() => {}) }, name)))] : []));
}
const suggestedPages = () => ({ comic: () => drawComic(), snakes: () => drawSnakes(), introduce: () => drawIntroduce(), alike: () => drawAlike(), beetle: () => drawBeetle(), neighbour: () => drawNeighbour(), lives: () => drawLives(), thoughts: () => drawThoughts(), topiary: () => drawTopiary(), blanket: () => drawBlanket(), limericks: () => drawLimericks(), draughts: () => drawDraughts(), surprise: () => drawSurprise(), snowglobe: () => drawSnowglobe(), gobetween: () => drawGobetween(), lostproperty: () => drawLostproperty(), lardycake: () => drawLardycake(), nicknames: () => drawNicknames(), ferry: () => drawFerry(), tangram: () => drawTangram(), auction: () => drawAuction(), kaleidoscope: () => drawKaleidoscope(), ghostwalk: () => drawGhostwalk(), bingo: () => drawBingo(), aeroplane: () => drawAeroplane(), foldedpaper: () => drawFoldedpaper(), wordsearch: () => drawWordsearch(), flickbook: () => drawFlickbook(), modelvillage: () => drawModelVillage(), clocks: () => drawClocks(), hideseek: () => drawHideseek(), schoolphoto: () => drawSchoolphoto(), owls: () => drawOwls(), birdtable: () => drawBirdtable(), benches: () => drawBenches(), marbles: () => drawMarbles(), library: () => drawLibrary(), ancestors: () => drawAncestors(), roast: () => drawRoast(), poster: () => drawPoster(), barndance: () => drawBarndance(), locks: () => drawLocks(), sampler: () => drawSampler(), problems: () => drawProblems(), handbells: () => drawHandbells(), quilt: () => drawQuilt(), balloon: () => drawBalloon(), bowls: () => drawBowls(), carpark: () => drawCarPark(), detector: () => drawDetector(), snowballs: () => drawSnowFight(), fences: () => drawFences(), bicycle: () => drawBikeRace(), camera: () => drawCamera(), onfoot: () => drawOnFoot(), papercraft: () => drawPapercraft(), basic: () => drawBasic(), adventure: () => drawAdventure(), foxgeese: () => drawFoxGeese(), conjuror: () => drawConjuror(), paperround: () => drawPaperRound(), robot: () => drawRobot(), maze: () => drawMaze(), swaps: () => drawSwaps(), pottery: () => drawPottery(), golf: () => drawGolf(), villagesign: () => drawSignShed(), training: () => drawTraining(), patience: () => drawPatience(), dresser: () => drawDresser(), pulpit: () => drawPulpit(), batting: () => drawBatting(), passage: () => drawPassage(), skittles: () => drawSkittles(), flags: () => drawFlags(), window: () => drawWindow(), firstfoot: () => drawFirstFoot(), morris: () => drawMorris(), milk: () => drawMilk(), conkers: () => drawConkers(), garden: () => drawGarden(), guessing: () => drawGuessing(), spy: () => drawSpy(), snails: () => drawSnails(), forecast: () => drawForecast(), resolutions: () => drawResolutions(), bees: () => drawBees(), company: () => drawCompany(), cottage: () => drawCottage(), exchange: () => drawExchange(), marking: () => drawMarking(), hapenny: () => drawHapenny(), tin: () => drawTin(), mole: () => drawMole(), dreams: () => drawDreams(), valentines: () => drawValentines(), lambs: () => drawLambs(), nap: () => drawNap(), chorus: () => drawChorus(), sweeping: () => drawSweeping(), ride: () => drawRide(), rainbow: () => drawRainbow(), traffic: () => drawTraffic(), washing: () => drawWashing(), sticks: () => drawSticks(), scrapbook: () => drawScrapbook(), railway: () => drawRailway(), knitting: () => drawKnitting(), callers: () => drawCallers(), concert: () => drawConcert(), drawing: () => drawDrawing(), crib: () => drawCrib(), breakfast: () => drawBreakfast(), bestkept: () => drawBestKept(), powercut: () => drawPowercut(), pig: () => drawPigPage(), bakeoff: () => drawBakeoff(), treasure: () => drawTreasure(), flood: () => drawFlood(), sportsday: () => drawSportsDay(), jumble: () => drawJumble(), bounds: () => drawBounds(), scarecrows: () => drawScarecrows(), asking: () => drawAsking(), walling: () => drawWalling(), desk: () => drawDesk(), sheep: () => drawSheepdog(), darts: () => drawDarts(), beast: () => drawBeastPage(), raft: () => drawRaftPage(), tune: () => drawTune(), seaside: () => drawSeaside(), favours: () => drawFavours(), kite: () => drawKitePage(), leaks: () => drawLeaks(), fog: () => drawFog(), supper: () => drawSupper(), stars: () => drawStars(), wireless: () => drawWireless(), dominoes: () => drawDominoes(), crossword: () => drawCrossword(), maypole: () => drawMaypole(), bonfire: () => drawBonfire(), hopes: () => drawHopes(), marsh: () => drawMarsh(), counter: () => drawCounter(), wassail: () => drawWassail(), football: () => drawFootball(), dinner: async () => { const at = Object.keys(state.dinner); if (at.length) showPlace(world.places[at[Math.floor(Math.random() * at.length)]]); }, churchyard: drawChurchyard, panto: drawPanto, council: drawCouncil, allotments: drawAllotments, presents: drawPresents, quiz: drawQuiz, fishing: drawFishing, letters: () => drawLetters(), snowman: () => drawSnowman(), skating: () => drawSkating(), fete: () => drawFete(), eggs: () => drawEggs(), pancakes: () => drawPancakes(), jigsaw: () => drawJigsaw(), stranger: () => toTheStranger() });
/* One of them, with its picture. */
const suggestionLine = (t) => el("div", { className: "todo" }, EMBLEMS.has(t.page) ? EMBLEMS.draw(t.page) : el("i"), el("div", {}, t.text, " ", el("button", { className: "link", onclick: () => openSuggestion(t) }, t.see)));
const openSuggestion = (t) => { const page = suggestedPages()[t.page]; return page ? page().catch(() => {}) : anyNotice(t.page) ? anyNotice(t.page)[3]().catch(() => {}) : openTab(t.page); };
let todaySaid = "";
async function drawToday() {
  const list = await get("today").catch(() => null), said = JSON.stringify(list); if (!list || said === todaySaid || todays.contains(document.activeElement)) return; todaySaid = said;
  const pages = suggestedPages();
  suggested = list.map(t => String(pages[t.page])); drawFleeting();
  todays.replaceChildren(...(list.length ? [el("h2", {}, "Worth doing today")] : []), ...list.map(suggestionLine));
}

function drawNews() {
  const lines = news.filter(l => l.kind !== "paper").slice(-80).reverse();
  const also = (label, open) => el("button", { className: "link", onclick: () => open().catch(() => {}) }, label);
  const links = (label, list) => { const some = list.filter(Boolean); return some.length ? el("div", { className: "also" }, el("span", {}, label), some.map(([name, open]) => also(name, open))) : null; };
  drawToday(); drawFleeting(); fill(todays, fleeting,
    // Whatever will not last comes first, and only while there is any of it. Everything else is on the noticeboard.
    links("Favourites", favourites().map(n => [noticeName(n), n[3]])),
    links("Lately", noticed.lately.map(anyNotice).filter(Boolean).map(n => [noticeName(n), n[3]])),
    el("button", { className: "toboard", onclick: () => drawBoard() }, EMBLEMS.draw("board"), el("b", {}, "The noticeboard"), el("span", {}, notTried().length === everyNotice().length ? `Everything that there is to do: ${notTried().length} things for any day, and ${ANNUALS.length} that come once a year.` : notTried().length ? `Everything that there is to do. You haven't tried ${notTried().length} of the ${everyNotice().length} that are there on any day.` : "Everything that there is to do. You have tried all of it.")),
    el("button", { className: "toboard yourhome", onclick: () => drawYou().catch(() => {}) }, EMBLEMS.draw("you"), el("b", {}, state.you ? "Your life here" : "Move in yourself"), el("span", {}, state.you ? "Go somewhere, talk to somebody, or see what they think of you." : "Take a cottage and a hat, and live here like anybody else.")),
    el("button", { className: "toboard afoot", onclick: () => drawOnFoot().catch(() => {}) }, EMBLEMS.draw("onfoot"), el("b", {}, "Go down there"), el("span", {}, "Walk about in 3D, play hide and seek, or go up in the balloon.")),
    links(`Little Slumber ${world.version}`, [[state.newer ? "There is a newer version" : "Look for a newer version", () => drawNewer()], ["Show me round", () => showMeRound()], ["How time passes", () => drawHours()], ["Starting and stopping", () => drawProgram()], ["Copies of the village", () => drawKeepsafe()]]),
    state.post || state.haunted ? el("div", { className: "also" }, state.post ? also(`There ${state.post === 1 ? "is a letter" : `are ${state.post} letters`} for you`, () => drawLetters()) : null, state.haunted ? also("The churchyard is restless", () => drawChurchyard()) : null) : null,
    el("h2", { className: "gap" }, "What's been going on"), newsByDay(lines),
    el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: newVillage }, "Found a new village"), world.others ? el("button", { className: "action plain", onclick: () => otherVillages().catch(() => {}) }, "Your other villages") : null));
}

/* Turn the first name mentioned in a line of news into a link to that person. */
function withNames(line) {
  const parts = [line.text];
  for (const id of line.who || []) {
    const name = (figures.get(id) || {}).full; if (!name) continue;
    const i = parts.findIndex(p => typeof p === "string" && p.includes(name)); if (i < 0) continue;
    const [before, ...rest] = parts[i].split(name);
    parts.splice(i, 1, before, link({ id, name }), rest.join(name));
  }
  return el("span", {}, parts);
}

async function otherVillages() {
  const all = await get("others"), box = $("#welcome");
  box.replaceChildren(el("h2", {}, "Your other villages"), el("p", { className: "quiet" }, `Each has carried on without you, a day for every hour. ${world.names.village} will be put away while you are gone.`),
    ...all.map(v => el("div", { className: "line" }, el("button", { className: "link", onclick: () => post("back", { file: v.file }).catch(() => {}).then(() => location.reload()) }, v.name), `, last seen on ${v.left}`)),
    el("button", { className: "action plain", onclick: () => box.close() }, "Stay here"));
  box.showModal(); box.scrollTop = 0;
}

let search = "", sorting = "name", relist = null;
/* The ways of sorting everybody out: what the headings are, what order they go in, and what it says at the end of each row. */
const SORTINGS = {
  name: ["By name", null, (p) => `${p.title}, ${p.age}`],
  where: ["By where they are", (p) => [p.where.startsWith("on the way") ? "zz" : p.where, p.where.startsWith("on the way") ? "On the way somewhere" : cap1(p.where)], (p) => p.doing],
  house: ["By house", (p) => [p.house, cap1(p.house)], (p) => `${p.title}, ${p.age}`],
  hobby: ["By hobby", (p) => [p.hobby, cap1(p.hobby)], (p) => p.title],
  mood: ["By mood", (p) => [String(p.level), cap1(p.spirits)], (p) => p.doing],
  age: ["By age", (p) => { const n = p.age < 5 ? 0 : p.age < 18 ? 1 : p.age < 40 ? 2 : p.age < 65 ? 3 : 4; return [String(n), ["Very small", "Children", "Under forty", "Old enough to know better", "Sixty-five and over"][n]]; }, (p) => `${p.age}`],
};
function drawPeople(people) {
  const list = el("div"), box = el("input", { type: "search", placeholder: "Search by name, house, hobby or coat", value: search, "aria-label": "Search the villagers", oninput: () => { search = box.value; show(); } });
  const order = el("select", { "aria-label": "How to sort them", onchange: () => { sorting = order.value; show(); order.blur(); } }, Object.entries(SORTINGS).map(([key, [name]]) => el("option", { value: key, selected: key === sorting }, name)));
  const show = () => {
    const [, group, note] = SORTINGS[sorting], groups = new Map();
    for (const p of people) if (`${p.name} ${p.title} ${p.hobby} ${p.coat} ${p.house} ${p.traits.join(" ")}`.toLowerCase().includes(search.trim().toLowerCase())) { const [key, name] = group ? group(p) : ["", ""]; if (!groups.has(key)) groups.set(key, { name, who: [] }); groups.get(key).who.push(p); }
    const rows = (who) => (sorting === "age" ? [...who].sort((a, b) => a.age - b.age) : who).map(p => el("button", { className: "villager", onclick: () => showPerson(p.id) }, smallFace(p), el("b", {}, p.name), el("span", { className: "quiet" }, note(p))));
    list.replaceChildren(...[...groups].sort((a, b) => a[0].replace(/^at (the )?/i, "").localeCompare(b[0].replace(/^at (the )?/i, ""))).flatMap(([, g]) => [...(g.name ? [el("h3", { className: "sorted" }, g.name, " ", el("span", { className: "quiet" }, g.who.length > 1 ? String(g.who.length) : ""))] : []), ...rows(g.who)]));
    if (!groups.size) list.append(el("p", { className: "quiet gap" }, "Nobody like that lives here."));
  };
  // Where they are and how they feel don't stay the same for long, so those keep up, unless you're just about to press one.
  relist = async () => { if (tab !== "people" || chosen || !["where", "mood"].includes(sorting) || !list.isConnected || list.matches(":hover, :focus-within")) return; const now = await get("people"); if (list.isConnected && !list.matches(":hover, :focus-within")) { people = now; const top = content.scrollTop; show(); content.scrollTop = top; } };
  show(); fill(el("h2", {}, `${people.length} residents`), el("button", { className: "action plain gap", onclick: () => drawBonds().catch(() => {}) }, "Who likes whom?"), " ", el("button", { className: "action plain gap", onclick: () => drawYou().catch(() => {}) }, state.you ? "Your life here" : "Move in yourself"), " ", el("button", { className: "action plain gap", onclick: () => drawNeighbour().catch(() => {}) }, "Bring in somebody you know"), box, el("div", { className: "sortedby" }, order), list);
}

let cameFrom = 0, lastPlace = null;         // how far down the page you were, and which building you were looking into
/* Go back to where you were on the page. Some pages finish themselves off a moment late, so if it isn't long enough yet, have another go. */
function backTo(top) { content.scrollTop = top; const got = content.scrollTop, page = tab; if (got < top - 1) setTimeout(() => { if (tab === page && !chosen && content.scrollTop === got) content.scrollTop = top; }, 300); }
function showPerson(id) { if (!chosen) cameFrom = content.scrollTop; chosen = id; followed = id; content.scrollTop = 0; drawPerson().catch(() => {}); }

async function drawPerson() {
  if (!chosen) return;                  // the page was left while something else was still being fetched
  const p = await get("person?id=" + chosen);
  const why = p.alive && whyOpen === p.id ? await get("why?id=" + p.id) : null;
  if (p.id !== chosen || content.querySelector(".meddle:focus-within, .meddle.busy") || document.querySelector(".chooser")) return;
  const fact = (k, ...v) => [el("dt", {}, k), el("dd", {}, ...v)];
  const bonds = p.bonds.filter(b => b.kind !== "friends" || b.cause).map(b =>
    fact({ friends: "Friend", feud: "Feud", courting: "Courting", engaged: "Engaged" }[b.kind], link(b), b.cause ? `, ${b.kind === "feud" ? "over" : "since"} ${b.cause}` : ""));
  fill(el("button", { className: "link", onclick: async () => { chosen = followed = null; await render(); backTo(cameFrom); } }, "Back"),
    el("h2", { className: "gap" }, p.name), el("p", { className: "quiet" }, `${p.title[0].toUpperCase() + p.title.slice(1)}, ${p.age}. ${p.title === "stranger" || p.visiting ? "Staying" : p.alive ? "Lives" : "Lived"} at ${p.home}.`), likenessOf(p),
    p.alive ? el("p", { className: "gap" }, `Now: ${p.activity}${p.activity === "asleep" ? "" : ", " + p.place}. Feeling ${p.mood}. `, why ? null : whyBox(p, null)) : el("p", { className: "gap" }, p.moved ? `Has gone ${p.moved}.` : "Much missed."),
    p.thinking ? el("p", { className: "musing" }, p.thinking.dreaming ? p.thinking.text : `“${p.thinking.text}”`) : null, why ? whyBox(p, why) : null,
    el("dl", { className: "facts" }, p.traits.flatMap(([t, d]) => fact({ early: "Early bird", nightowl: "Night owl" }[t] || t[0].toUpperCase() + t.slice(1), d)),
      p.nick ? fact("Known as", `“${p.nick}”`) : [], fact("Looks", `${p.height}, ${p.coat} coat, ${p.hat}`), fact("Hobby", p.hobby), p.dog ? fact("Dog", p.dog) : [],
      bonds.flat()), facesOf("At home", p.family, f => f.how), facesOf("Fond of", p.likes), facesOf("Avoids", p.dislikes),
    /stars|get dark/.test(p.activity) ? el("button", { className: "action plain gap", onclick: () => { chosen = null; drawStars().catch(() => {}); } }, "Lie down as well") : null,
    p.you ? el("button", { className: "action plain gap", onclick: () => drawYou().catch(() => {}) }, "Your life here") : null,
    state.cottage && p.alive && !p.you && p.age >= 18 && !p.visiting ? el("button", { className: "action plain gap", onclick: () => askToTea(p.id).catch(() => {}) }, "Ask to tea") : null,
    p.alive && !p.you && p.age >= 5 ? el("button", { className: "action plain gap", onclick: () => writeTo(p.id).catch(() => {}) }, `Write to ${p.first || p.name.split(" ")[0]}`) : null,
    p.bonds.some(b => b.kind === "feud") && !p.you ? el("button", { className: "action plain gap", onclick: () => { chosen = followed = null; backWay = () => showPerson(p.id); drawGobetween().catch(() => {}); } }, "Carry a message for them") : null,
    p.alive && !p.visiting ? el("button", { className: "action plain gap", onclick: () => theirYesterday(p.id).catch(() => {}) }, "See where they went yesterday") : null,
    p.alive && !p.visiting && p.title !== "stranger" && !/seaside|somewhere in town/.test(p.place) ? el("button", { className: "action plain gap", onclick: () => drawTheirCard(p).catch(() => {}) }, p.you ? "Send somebody a postcard" : `A postcard from ${p.first}`) : null, p.dress ? el("button", { className: "action plain gap", onclick: () => drawDress(p).catch(() => {}) }, p.you ? "Change what you’re wearing" : `Change what ${p.first} looks like`) : null, !p.you && !p.visiting && p.title !== "stranger" ? el("button", { className: "action plain gap", onclick: () => drawLives(p.id).catch(() => {}) }, "The story of their life") : null, !p.you && !p.visiting && p.title !== "stranger" && p.age >= 4 && p.alive ? el("button", { className: "action plain gap", onclick: () => drawComic(p.id).catch(() => {}) }, "Yesterday, as a comic") : null,
    p.tree ? el("button", { className: "action plain gap", onclick: () => { registerAt.view = "trees"; registerAt.who = p.id; drawRegister().catch(() => {}); } }, "Family tree") : null,
    p.diarist ? el("button", { className: "action plain gap", onclick: () => drawDiaries(p.id).catch(() => {}) }, "Read their diary") : null,
    p.talk.length ? talker(p) : null,
    p.alive ? meddler(p) : null,
    p.memories.length ? el("h3", {}, "Hasn't forgotten") : null,
    p.memories.map(m => el("div", { className: "line" }, el("time", {}, `${m.good ? "Fondly" : "Darkly"}, ${m.when}`), m.text[0].toUpperCase() + m.text.slice(1) + ".")),
    p.diary.length ? el("h3", {}, "Lately") : null,
    p.diary.map(d => el("div", { className: "line" }, el("time", {}, d.when), d.text)));
}

/* Three ways to interfere, once a day. */
function meddler(p) {
  const box = el("div", { className: "meddle" });
  if (!p.meddle) return box.append(el("h3", {}, "Meddle"), el("p", { className: "quiet" }, "You have done enough for one day. Try again tomorrow.")), box;
  const done = async (body) => { const { said } = await post("meddle", { id: p.id, ...body }); box.replaceChildren(el("div", { className: "verdict" }, said)); };
  const others = [...figures.values()].filter(f => f.id !== p.id).sort((a, b) => a.full.localeCompare(b.full));
  const choose = (list, label) => { const s = el("select", {}, list.map(f => el("option", { value: f.id }, f.full))); s.setAttribute("aria-label", label); return s; };
  const back = el("button", { className: "link", onclick: () => box.replaceWith(meddler(p)) }, "Never mind");
  const rumour = async () => {
    box.classList.add("busy");
    const who = choose(others, "Who the rumour is about"), what = el("select"); what.setAttribute("aria-label", "What they did");
    const load = async () => what.replaceChildren(...(await get("sayable?id=" + who.value)).map(r => el("option", { value: r.key }, r.text + ".")));
    who.onchange = load; await load();
    box.replaceChildren(el("h3", {}, `Tell ${p.first} that...`), who, what, el("div", { className: "row" }, el("button", { className: "action", onclick: () => done({ how: "whisper", other: who.value, key: what.value }) }, "Whisper it"), back));
    who.focus();
  };
  const tea = () => {
    box.classList.add("busy");
    const who = choose(others.filter(f => f.age >= 18), "Who to invite");
    box.replaceChildren(el("h3", {}, `Invite ${p.first} to tea with...`), who, el("div", { className: "row" }, el("button", { className: "action", onclick: () => done({ how: "tea", other: who.value }) }, "Send the notes"), back));
    who.focus();
  };
  box.append(el("h3", {}, "Meddle"), el("p", { className: "quiet" }, "One small interference a day. Choose wisely, or don't."),
    el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: rumour }, "Start a rumour"),
      p.adult ? el("button", { className: "action plain", onclick: tea }, "Arrange a tea") : null, el("button", { className: "action plain", onclick: () => done({ how: "pie" }) }, "Leave a pie")));
  return box;
}


function tableOf(rows, head, bold) {
  return el("table", {}, head ? el("tr", {}, head.map(h => el("th", {}, h))) : null,
    rows.map(r => el("tr", { className: r[0] === bold ? "ours" : "" }, r.map(c => el("td", {}, String(c))))));
}
const leagueTable = (rows) => tableOf(rows, ["", "P", "W", "D", "L", "Pts"], world.names.village);
const matchCard = (m) => [el("p", {}, `${m.date}. ${m.result}`), m.card.length ? tableOf(m.card, null, "Total") : null, m.notes ? el("p", {}, m.notes) : null];

/* Living here yourself. */
function talker(p) {
  const box = el("div", { className: "meddle" });
  box.append(el("h3", {}, `Go and talk to ${p.first}`), el("div", { className: "row" }, p.talk.map(([how, label]) => el("button", { className: "action plain", onclick: async () => {
    box.classList.add("busy"); const { said } = await post("talk", { id: p.id, how }).catch(() => ({ said: "They were not in the mood." }));
    box.replaceChildren(el("div", { className: "verdict" }, said)); setTimeout(() => box.classList.remove("busy"), 9000);
  } }, label))));
  return box;
}
const regardOpen = new Set();
async function drawYou(said) {
  const y = await get("you"); tab = "you"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back");
  if (!y.id) return drawMoveIn(y, back);
  if (y.away) return fill(back, el("h2", { className: "gap" }, y.name), el("p", {}, "You are away, staying in somebody else's village. People here have noticed the curtains."), el("button", { className: "action plain gap", onclick: () => drawVisits().catch(() => {}) }, "Your travel arrangements"));
  const me = await get("person?id=" + y.id), tile = (key, name, open) => el("button", { className: "hometile", onclick: () => Promise.resolve(open()).catch(() => {}) }, EMBLEMS.draw(key), el("span", {}, name)); if (tab !== "you" || chosen) return; followed = y.id;
  const send = (place) => async () => { const r = await post("go", { place }).catch(() => ({ said: "" })); drawYou(r.said).catch(() => {}); };
  const pup = el("input", { type: "text", maxLength: 20, required: true, placeholder: "A name for a dog", "aria-label": "A name for a dog" });
  const walk = (name) => async () => { const r = await post("dog", { name }).catch(() => ({ said: "The dog would rather not." })); drawYou(r.said).catch(() => {}); };
  const leave = el("button", { className: "link quiet", onclick: async () => { if (leave.sure) { await post("moveout", {}).catch(() => {}); followed = null; openTab("news"); } else { leave.sure = true; leave.textContent = "Really pack up and leave?"; } } }, "Move out");
  fill(back, el("h2", { className: "gap" }, y.name), el("p", { className: "quiet" }, `Of ${y.home}, for ${y.days ? `${y.days} day${y.days === 1 ? "" : "s"}` : "a few hours"}. You will be considered local in ${y.local}.`), likenessOf(me),
    el("p", { className: "gap" }, y.rank), said ? el("p", { className: "answer" }, said) : null,
    el("p", { id: "doing" }, y.looking ? `You are looking for ${y.looking}.` : `Now: ${y.doing}${y.doing === "asleep" ? "" : y.place ? `, at ${y.place}` : ", on the way"}.`),
    state.favour ? el("p", {}, `${state.favour} is at your front door. `, el("button", { className: "link", onclick: () => drawFavours() }, "Open it")) : null,
    el("div", { className: "hometiles" }, tile("cottage", "Decorate your cottage", () => drawCottage()), tile("garden", "Plant your garden", () => drawGarden()), tile("company", "Ask somebody to tea", () => drawCompany()), tile("favours", "Look at your mantelpiece", () => drawFavours()),
      tile("neighbour", "Change what you’re wearing", () => drawDress(me)), tile("letters", "Send somebody a postcard", () => drawTheirCard(me))),
    doormat(y, send),
    y.about.length ? [el("h3", { id: "aboutnow" }, "Have a word with somebody"), y.about.map(p => el("div", { className: "line withface" }, facesIn({ who: [p.id] }), el("div", {}, link(p), el("div", { className: "quiet" }, `${cap1(p.doing)}${p.place ? `, at ${p.place}` : ", on the way somewhere"}`)))), el("p", { className: "quiet" }, "Click on anybody, here or on the map, and choose what to say. You will go and find them. Once a day each is plenty.")] : null,
    el("h3", {}, "Go somewhere"), el("div", { className: "row" }, y.outings.map(o => el("button", { className: "action plain", onclick: send(o.place) }, o.name[0].toUpperCase() + o.name.slice(1)))),
    y.dog ? el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: walk(null) }, `Walk ${y.dog}`), el("button", { className: "action plain", onclick: () => drawTraining().catch(() => {}) }, `Teach ${y.dog} something`))
      : el("form", { className: "row gap", onsubmit: (e) => { e.preventDefault(); walk(pup.value)(); } }, pup, el("button", { className: "action plain", type: "submit" }, "Get a dog")),
    el("p", { className: "quiet gap" }, "Left to yourself, you will potter about."),
    el("h3", {}, "What they are saying about you"), y.gossip.length ? y.gossip.map(g => el("div", { className: "line" }, g.text + ".", el("div", { className: "quiet" }, `${g.believe} ${g.believe === 1 ? "person believes" : "people believe"} this. ${g.true ? "It is true." : g.innocent ? "It was nothing to do with you." : "It has grown a little."}`))) : el("p", { className: "quiet" }, "Nothing yet. Give it a day or two."),
    el("h3", {}, "Where you stand"), y.regard.map(band => { const lot = el("details", { className: "regard", open: band.who.length < 7 || regardOpen.has(band.text) }, el("summary", {}, band.text, el("span", { className: "quiet" }, ` ${band.who.length}`)), el("div", {}, band.who.map(q => faceButton(q)))); lot.ontoggle = () => { regardOpen[lot.open ? "add" : "delete"](band.text); }; return lot; }),
    y.memories.length ? el("h3", {}, "They haven't forgotten") : null, y.memories.map(m => el("div", { className: "line withface" }, facesIn({ who: [m.by.id] }), el("div", {}, link(m.by), `, ${m.good ? "fondly" : "darkly"}: ${m.text}.`))),
    el("p", { className: "gap" }, leave));
}
/* The list that somebody has pushed through your door. See settling.py. */
let doormatOpen = false, doormatAll = false;
function doormat(y, send) {
  const d = y.doormat, places = { people: () => { const near = $("#aboutnow"); if (near) near.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" }); else openTab("people"); }, favours: () => drawFavours(), letters: () => drawLetters(), company: () => drawCompany() }, all = d.done === d.rows.length;
  const go = (goes) => goes.startsWith("go ") ? send(goes.slice(3)) : () => Promise.resolve(places[goes]()).catch(() => {});
  // Only the next few things, unless you ask for the rest, so that everything else on the page is still within reach.
  const next = d.rows.filter(r => !r.done).slice(0, 3), items = d.rows.map(r => { const li = el("li", { className: r.done ? "ticked" : "", hidden: !(doormatAll || d.settled || next.includes(r)) }, el("span", { className: "mark", role: "img", "aria-label": r.done ? "Done" : "Not done yet" }, r.done ? "✓" : ""), el("div", {}, el("span", {}, r.text), r.after ? el("em", {}, ` ${r.after}`) : r.see ? [" ", el("button", { className: "link", onclick: go(r.goes) }, r.see)] : null)); return li; });
  const more = doormatAll || d.settled ? null : el("button", { className: "link", onclick: () => { doormatAll = true; for (const li of items) li.hidden = false; more.remove(); } }, d.done ? `All ten, with the ${NUMBERED[d.done] || d.done} that you have done` : "All ten of them");
  const list = el("details", { className: "doormat", open: !d.settled || doormatOpen }, el("summary", {}, d.settled ? `The list from the doormat: ${d.done} of ${d.rows.length}` : "How we do things here"), d.settled ? null : el("p", {}, "Somebody has pushed this through your door. It isn’t signed, but the spelling is very good."),
    el("ul", {}, items), more,
    el("p", {}, all ? "That is all of it. There isn’t a second list." : d.settled ? "There is no hurry about the rest." : `Eight will do. Everything that you tick brings you two years nearer to being local.`));
  list.ontoggle = () => { doormatOpen = list.open; };
  return [d.settled ? el("p", {}, "You have settled in. ", link({ id: d.settled.id, name: d.settled.by }), ` left ${d.settled.present} on the step.`) : null, list];
}
function drawMoveIn(y, back) {
  const text = (name, max) => el("input", { type: "text", name, maxLength: max, required: true, autocomplete: "off" }), traits = traitsFrom(y.traits), two = pickFrom("two", traits), trouble = el("p", { className: "answer", hidden: true }); two.selectedIndex = 2;
  const form = el("form", { className: "movein", onsubmit: async (e) => {
    e.preventDefault(); const f = Object.fromEntries(new FormData(form)); f.traits = [f.one, f.two];
    const r = f.one === f.two ? { problem: "choose two different things about yourself" } : await post("movein", f).catch(() => ({ problem: "that did not make sense" }));
    if (r.problem) { trouble.hidden = false; trouble.textContent = r.problem[0].toUpperCase() + r.problem.slice(1) + "."; } else { await update(); drawYou("The boxes are in. Somebody across the road is pretending to water a plant.").catch(() => {}); }
  } }, formRow("First name", text("first", 20)), formRow("Surname", text("last", 20)), formRow("Age", el("input", { type: "number", name: "age", min: 18, max: 100, value: 45, required: true })), formRow("People should say", pickFrom("pronoun", [["they", "They"], ["she", "She"], ["he", "He"]])),
    formRow("One thing about you", pickFrom("one", traits)), formRow("And another", two), formRow("Hobby", pickFrom("hobby", y.hobbies)), ownColours(), formRow("Coat", pickFrom("coat", y.coats)), formRow("Hat", pickFrom("hat", y.hats)), formRow("Height", pickFrom("height", y.heights)), trouble,
    el("div", { className: "row" }, el("button", { className: "action", type: "submit" }, "Move in"), el("button", { className: "action plain", type: "button", onclick: () => anyOldHow(form) }, "Choose for me")));
  fill(back, el("h2", { className: "gap" }, "Move in yourself"), el("p", { className: "quiet" }, "You will live here like anybody else. People will like you or they won't, and either way they will talk about you."), onTheStep(form, "You, as you will look"), form);
}

/* Six questions about your own village. */
async function drawQuiz(q) {
  q = q || await get("quiz"); tab = "quiz"; chosen = null;
  const last = q.questions.length - 1; let busy = false;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The quiz"), q.note ? el("p", { className: "answer", role: "status" }, q.note) : null,
    q.finished ? el("p", { className: "answer" }, `${q.score} out of ${q.of}. ${q.verdict} There will be another tomorrow.`)
      : el("p", { className: "quiet" }, `${cap1(NUMBERED[q.of] || String(q.of))} questions about this village, once a village day. Conferring is expected.${q.best ? ` Your best so far is ${q.best}.` : ""}`),
    q.questions.map((k, i) => {
      const done = k.right !== undefined;
      return el("div", { className: "question", id: i === last ? "last-question" : "" }, el("h3", {}, `${i + 1}. ${k.text}`), k.options.map((o, n) => done
        ? el("div", { className: "option" + (n === k.right ? " right" : n === k.yours ? " wrong" : "") }, o[0].toUpperCase() + o.slice(1), n === k.right ? el("b", {}, n === k.yours ? " Correct" : " It was this one") : null)
        : el("button", { className: "option", onclick: async () => { if (busy) return; busy = true; const r = await post("quiz", { number: i, choice: n, day: q.day }).catch(() => null); if (tab === "quiz") drawQuiz(r).catch(() => {}); } }, o[0].toUpperCase() + o.slice(1))));
    }));
  if (q.finished) content.scrollTop = 0; else $("#last-question").scrollIntoView({ block: "nearest" });
}

/* A postcard of whatever is on the screen, saved as a picture. */
async function postcard() {
  const w = 1500, h = 1000, card = el("canvas", { width: w, height: h }), c = card.getContext("2d"), edge = 44, iw = w - edge * 2, ih = h - edge * 2 - 96;
  c.fillStyle = "#f6f3ea"; c.fillRect(0, 0, w, h);
  const k = Math.min(canvas.width / iw, canvas.height / ih), sw = iw * k, sh = ih * k;
  c.imageSmoothingQuality = "high"; c.drawImage(canvas, (canvas.width - sw) / 2, (canvas.height - sh) / 2, sw, sh, edge, edge, iw, ih);
  c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(edge, edge, iw, ih);
  const face = getComputedStyle($("#village-name")).fontFamily; c.fillStyle = "#233f3a"; c.textBaseline = "alphabetic";
  c.font = `58px ${face}`; c.fillText(`Greetings from ${world.names.village}`, edge, h - 50);
  c.font = `32px ${getComputedStyle(document.body).fontFamily}`; c.textAlign = "right"; c.fillText(state.date.replace(/^\w+ /, ""), w - edge, h - 52);
  const a = el("a", { download: `${world.names.village} ${state.date.replace(/^\w+ /, "")}.png` }); a.href = card.toDataURL("image/png"); a.click();
  const note = $("#spotted"); note.textContent = "Postcard saved in your Downloads folder."; note.onclick = () => { note.hidden = true; }; note.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => note.hidden = true, 5000);
}

/* The churchyard: headstones to read, and on Hallowe'en, their owners. */
async function drawChurchyard(who, answer) {
  const yard = await get("churchyard"), people = await get("people"); tab = "churchyard"; chosen = null; followed = null;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const stones = [...yard.stones].sort((a, b) => (b.id === who) - (a.id === who) || b.up - a.up);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The churchyard"),
    el("p", { className: "quiet" }, yard.tonight ? "Some of them are up. Each wants one sort of villager: look people up under People to see what they are like, then come back and bring somebody." : "Mostly quiet. They say it is different on Hallowe'en."),
    answer ? el("p", { className: "answer" }, answer) : null,
    el("div", { className: "graves" }, stones.map(s => {
      const pick = s.up ? el("select", { "aria-label": `Somebody for ${s.name}` }, el("option", { value: "" }, "Who should come?"), people.filter(p => !p.guest).map(p => el("option", { value: p.id }, p.name))) : null;
      const n = Number(s.id.slice(5)) || 0;
      return el("div", { className: "grave" + (s.up ? " up" : "") }, el("div", { className: `headstone shape${n % 3}`, style: `rotate: ${(scatter(n, 4) - .5) * 3}deg` }, el("h3", {}, s.name), el("div", { className: "years" }, s.years), el("div", { className: "epitaph" }, `${s.epitaph}.`)),
        s.rest ? el("div", { className: "quiet" }, s.rest) : null,
        s.up ? [el("p", { className: "says" }, `\u201c${s.says}\u201d`), pick, el("div", { className: "row" }, el("button", { className: "action", onclick: async () => {
          if (!pick.value) return pick.focus();
          const r = await post("bring", { stone: s.id, id: pick.value }).catch(() => ({ text: "They had already gone." }));
          drawChurchyard(s.id, r.text).catch(() => {});
        } }, "Bring them"), el("span", { className: "quiet" }, `${s.tries} ${s.tries === 1 ? "try" : "tries"} left`))] : null);
    })));
  content.scrollTop = 0;
}

/* Secret Santa: the shapes of the parcels beforehand, and the whole truth afterwards. */
async function drawPresents(p) {
  p = p || await get("presents"); if (!p) return; tab = "presents"; chosen = null; content.scrollTop = 0;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Under the tree"),
    el("p", { className: "quiet" }, p.opened ? "Who gave what to whom, and what was said. The worst are at the top." : "The village Secret Santa. Everything is opened at half past two on Christmas Day. Until then, no shaking."),
    p.choice ? [el("h3", {}, "You have drawn ", link(p.choice.to)), el("p", {}, "What will you give? It might help to find out what they are like."),
      ...p.choice.options.map((o, i) => el("button", { className: "option" + (i === p.choice.chosen ? " chosen" : ""), "aria-pressed": i === p.choice.chosen, onclick: async () => drawPresents(await post("presents", { number: i }).catch(() => null)).catch(() => {}) }, o[0].toUpperCase() + o.slice(1))),
      el("h3", {}, "Everybody's parcels")] : null,
    p.parcels.map(g => el("div", { className: "line" }, p.opened
      ? [link(g.to), ` was given ${g.gift} by `, link(g.by), `. \u201c${g.said}${/[?!]$/.test(g.said) ? "" : "."}\u201d`]
      : [link(g.to), `: ${g.parcel}.`])));
}

let toastTimer;
async function spotCreature(w) {
  if (w.ghost) return drawChurchyard(w.ghost);
  if (w.sleigh) {
    const note = $("#spotted"); note.textContent = "You saw nothing. Go to bed."; note.onclick = () => { note.hidden = true; };
    note.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => note.hidden = true, 6000); return;
  }
  const found = await post("spot", { id: w.id }), note = $("#spotted"); if (found.gone) return; pointedAt = null; if (found.new && tab === "notebook" && !chosen) drawNotebook(found.kind).catch(() => {});
  note.textContent = found.new ? `You spotted ${found.name}! It's in your notebook.` : `${found.name[0].toUpperCase() + found.name.slice(1)}. You've met before.`;
  note.onclick = () => { note.hidden = true; drawNotebook(found.kind); }; note.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => note.hidden = true, 6000);
}

async function drawLeague() {
  const l = await get("league"); tab = "league"; content.scrollTop = 0;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, `The ${l.sport} league, ${l.year}`),
    el("p", { className: "quiet" }, `Next: ${l.next}, on the green at two o'clock on Saturday, unless there is something better on.`), leagueTable(l.table),
    l.top.length ? el("h3", {}, "Top scorers") : null,
    l.top.map(p => el("div", { className: "line" }, link(p), `, ${p.score} ${l.sport === "cricket" ? "run" : "goal"}${p.score === 1 ? "" : "s"}`)),
    l.last ? el("h3", {}, "Last match") : null, l.last ? matchCard(l.last) : null,
    l.about.length ? el("h3", { className: "gap" }, "What they’re like") : null, l.about.map(([name, text]) => el("div", { className: "line" }, el("b", {}, name), `. ${text}`)));
}

/* Everybody sits round a big table, next to the people they live with. */
const asking = ["", ""];
async function drawBonds() {
  const entering = tab !== "bonds", { people, ties, watch, ask } = await get("bonds"); tab = "bonds"; if (entering) content.scrollTop = 0;
  const NS = "http://www.w3.org/2000/svg", R = 128, spot = {};
  const make = (t, a) => { const n = document.createElementNS(NS, t); for (const k in a) n.setAttribute(k, a[k]); return n; };
  const svg = make("svg", { viewBox: "-186 -186 372 372", class: "table", role: "img", "aria-label": "Friendships and feuds between villagers" });
  const homes = new Set(people.map(p => p.home)).size, slots = people.length + homes * .7; let at = 0, last = null;
  for (const p of people) { if (last && last !== p.home) at += .7; last = p.home; const a = at++ / slots * Math.PI * 2 - Math.PI / 2; spot[p.id] = [Math.cos(a) * R, Math.sin(a) * R, a]; }
  const caption = el("p", { className: "quiet" }, "Point at somebody, or click a name to visit them.");
  const colours = { friends: "#8fc7a4", feud: "#eb937a", courting: "#e0ae4d", engaged: "#e0ae4d", married: "#e0ae4d" };
  const lines = ties.map(t => { const [x, y] = spot[t.a], [u, v] = spot[t.b]; const n = make("path", { d: `M${x} ${y}Q${(x + u) * .18} ${(y + v) * .18} ${u} ${v}`, fill: "none", stroke: colours[t.kind], "stroke-width": t.kind === "friends" ? 1 : 1.8, "stroke-dasharray": t.kind === "feud" ? "5 3" : "none", opacity: .6 }); svg.append(n); return [t, n]; });
  const name = Object.fromEntries(people.map(p => [p.id, p.name]));
  const light = (id) => {
    for (const [t, n] of lines) n.setAttribute("opacity", !id ? .6 : t.a === id || t.b === id ? 1 : .07);
    if (!id) return caption.replaceChildren("Point at somebody, or click a name to visit them.");
    const says = { friends: "friends with", feud: "not speaking to", courting: "courting", engaged: "engaged to", married: "with" }, mine = lines.map(l => l[0]).filter(t => t.a === id || t.b === id);
    caption.replaceChildren(el("b", {}, name[id]), mine.length ? ": " + Object.keys(says).map(k => { const w = mine.filter(t => t.kind === k).map(t => name[t.a === id ? t.b : t.a] + (t.cause ? ` (${t.cause})` : "")); return w.length ? `${says[k]} ${w.join(", ")}` : null; }).filter(Boolean).join("; ") + "." : " keeps out of it.");
  };
  for (const p of people) {
    const [x, y, a] = spot[p.id], flip = Math.cos(a) < 0, g = make("g", { tabindex: 0, role: "button", "aria-label": p.name });
    g.append(make("circle", { cx: x, cy: y, r: 4.2, fill: world.coats[p.coat], stroke: "#f1ead8", "stroke-width": .8 }));
    const label = make("text", { transform: `translate(${Math.cos(a) * (R + 8)} ${Math.sin(a) * (R + 8)}) rotate(${a * 180 / Math.PI + (flip ? 180 : 0)})`, "text-anchor": flip ? "end" : "start", "dominant-baseline": "middle" });
    label.textContent = p.name.split(" ")[0]; g.append(label);
    g.addEventListener("pointerenter", () => light(p.id)); g.addEventListener("focus", () => light(p.id)); g.addEventListener("pointerleave", () => light(null));
    const visit = () => { tab = "people"; showPerson(p.id); }; g.addEventListener("click", visit); g.addEventListener("keydown", e => { if (e.key === "Enter") visit(); });
    svg.append(g);
  }
  const key = (c, t) => { const s = el("span", { className: "key" }); s.style.background = c; return el("span", { className: "row" }, s, t); };
  const pair = (q, ...said) => el("div", { className: "line twofaces" }, el("div", {}, smallFace(q.a), smallFace(q.b)), el("div", {}, el("p", {}, link(q.a), " and ", link(q.b), "."), el("p", { className: "quiet" }, ...said)));
  const some = (kinds) => watch.ties.filter(t => kinds.includes(t.kind)), group = (title, about, list, ...more) => list.length ? [el("h3", { className: "gap" }, title), about ? el("p", { className: "quiet" }, about) : null, list, ...more] : null;
  const sweet = some(["courting", "engaged"]), feuds = some(["feud"]), pals = some(["friends"]), few = pals.slice(0, 5).map(q => pair(q, `Friends ${q.long}.${q.cause ? ` It goes back to ${q.cause}.` : ""}`));
  const rest = pals.length > 5 ? el("button", { className: "action plain small", onclick: (e) => { e.currentTarget.replaceWith(...pals.slice(5).map(q => pair(q, `Friends ${q.long}.${q.cause ? ` It goes back to ${q.cause}.` : ""}`))); } }, `And ${NUMBERED[pals.length - 5] || pals.length - 5} more`) : null;
  // Two people, and what they think of each other. It's remembered, so that it's still there when you come back from one of them.
  const asked = el("div", { role: "status" }), chooser = (n) => { const box = el("select", { "aria-label": n ? "The other person" : "One person", onchange: () => { asking[n] = box.value; box.blur(); tellMe().catch(() => {}); } }, el("option", { value: "" }, n ? "And somebody else" : "Somebody"), ask.map(p => el("option", { value: p.id, selected: p.id === asking[n] }, p.name))); return box; };
  const tellMe = async () => {
    if (!asking[0] || !asking[1]) return asked.replaceChildren(); const got = await get(`between?a=${encodeURIComponent(asking[0])}&b=${encodeURIComponent(asking[1])}`); if (got.trouble) return asked.replaceChildren(el("p", { className: "answer" }, got.trouble));
    asked.replaceChildren(el("div", { className: "answer twofaces" }, el("div", {}, smallFace(got.a), smallFace(got.b)), el("div", {}, got.lines.map(t => el("p", {}, t)), got.remembers.map(m => el("p", { className: "quiet" }, el("b", {}, `${m.first}: `), m.text)))));
  };
  await tellMe().catch(() => {}); if (tab !== "bonds" || chosen) return;
  fill(el("button", { className: "link", onclick: () => openTab("people") }, "Back"), el("h2", { className: "gap" }, "Who likes whom"), svg,
    el("div", { className: "row keys" }, key(colours.friends, "Friends"), key(colours.married, "Sweethearts"), key(colours.feud, "Not speaking")), el("div", { className: "caption" }, caption),
    el("h3", { className: "gap" }, "Ask about two people"), el("div", { className: "asktwo" }, chooser(0), chooser(1)), asked,
    group("Sweethearts", "", sweet.map(q => pair(q, q.kind === "engaged" ? "They’re going to be married." : `Courting ${q.long}.`))),
    group("Not speaking", "", feuds.map(q => pair(q, `It’s over ${q.cause || "something"}, and it’s been going on ${q.long}.`)), el("p", { className: "gap" }, el("button", { className: "link", onclick: () => drawGobetween().catch(() => {}) }, "Carry a message for them"))),
    group("Friends", "", few, rest),
    group("It won’t be long", "These aren’t quite friends yet, but nobody else is surprised.", watch.warming.map(q => pair(q, q.said))),
    group("Give them some room", "These haven’t fallen out yet, but don’t mention the casserole dish.", watch.cooling.map(q => pair(q, q.said))),
    group("One of them hasn’t noticed", "", watch.lopsided.map(q => pair(q, `${q.a.first} likes ${q.b.first} a good deal more than ${q.b.first} likes ${q.a.first}.`))),
    el("p", { className: "gap" }, el("button", { className: "link", onclick: () => drawIntroduce().catch(() => {}) }, "Introduce two people")));
}

function drawGossip(stories) {
  const open = new Set([...content.querySelectorAll("details[open]")].map(d => d.dataset.id));
  fill(el("h2", {}, "They're saying..."), el("p", { className: "quiet" }, "Everything here began with something that really happened. Open one to see who changed what. ", el("button", { className: "link", onclick: () => openTab("people") }, "Choose somebody"), ", and you can start one of your own, once a day."),
    stories.map(s => {
      const d = el("details", { "data-id": s.id, open: open.has(String(s.id)) },
        el("summary", { className: "withteller" }, facesIn({ who: s.who }), el("div", {}, el("div", { className: "say" }, s.wildest + "."),
          el("div", { className: "quiet" }, s.versions === 1 ? `${s.invented ? "Entirely your doing" : "True, for now"}. ${s.heard} of ${s.of} have heard.`
            : `${s.believers} ${s.believers === 1 ? "person believes" : "people believe"} this. ${s.heard} of ${s.of} have heard one of ${s.versions} versions.`), el("div", { className: "trace" }, s.versions === 1 ? "What happened" : "How it got like that"))),
        el("ol", { className: "chain" }, s.chain.map((c, i) => tellingOf(s, c, i))));
      return d;
    }));
}

function drawPaper(p) {
  if (!p) return fill(el("p", {}, "The first Gazette comes out on Saturday."));
  seenPaper = Math.max(seenPaper, p.number); badges();
  const turn = (n, words) => el("button", { className: "link", disabled: n < p.first || n > p.last, onclick: async () => { drawPaper(await get("paper?n=" + n)); content.scrollTop = 0; } }, words);
  const story = (a) => el("div", {}, el("h3", {}, a.head), el("p", {}, `${a.when}: ${a.text}`), a.quote ? quotedBy(a.quote) : null);
  const part = (title, items, cls = "") => items.length ? el("section", { className: cls }, el("h3", {}, title), items.map(i => el("p", {}, i))) : null;
  const lead = story(p.articles[0] || { head: "NO NEWS", when: "All week", text: "Nothing happened." }); lead.className = "lead"; lead.prepend(...[frontPhoto(p)].filter(Boolean));
  fill(el("div", { className: "pager" }, turn(p.number - 1, "Earlier issue"), el("button", { className: "link", onclick: () => openBroadsheet(p) }, "Open it out"), turn(p.number + 1, "Later issue")),
    el("div", { className: "masthead" }, el("h2", {}, p.title), el("p", {}, `${p.date}. No. ${p.number}. Price: one biscuit.`)),
    p.sales ? el("p", { className: "sales" }, `The front page was chosen by ${p.sales.editor}, and it sold ${p.sales.sold}. `, p.number === p.last ? el("button", { className: "link", onclick: () => drawDesk().catch(() => {}) }, "Who bought it") : null) : null, lead, p.number === p.last ? el("button", { className: "link", onclick: () => drawCrossword().catch(() => {}) }, "This week's crossword") : null, p.number === p.last ? el("p", {}, el("button", { className: "link", onclick: () => drawHoroscope().catch(() => {}) }, "Your stars")) : null, p.articles.slice(1).map(story),
    p.match ? el("div", { className: "match" }, el("h3", {}, `${p.match.sport === "cricket" ? "Cricket" : "Football"}: ${p.match.opponent}`), matchCard(p.match), p.league.length ? leagueTable(p.league) : null) : null,
    el("div", { className: "cols" }, part("Overheard", p.overheard), part("Corrections", p.corrections), part("Letters", p.letters), part("The problem page", p.problems || []),
      part("Sport", p.sport), part("Nature notes", p.nature || []), part("The stranger", p.stranger || []), part("Weather", [p.weather]), part("The week ahead", p.ahead), part("Small ads", p.ads, "ads"),
      part("Thought for the week", [`\u201c${p.thought[0]}\u201d`, p.thought[1]])));
}

/* What people have found out for you, and who else could be asked. */
function owedHint({ heard = [], owed = [] }) {
  if (!heard.length && !owed.length) return null;
  return el("div", { className: "gap" }, heard.map(t => el("p", {}, t)), owed.length ? el("p", { className: "quiet" }, `${owed.length === 1 ? `${owed[0]} owes` : owed.length === 2 ? `${owed[0]} and ${owed[1]} owe` : `${owed[0]}, ${owed[1]} and ${owed.length === 3 ? owed[2] : "others"} owe`} you a favour. `, el("button", { className: "link", onclick: () => drawFavours().catch(() => {}) }, "Ask for some help")) : null);
}

/* Whoever has taken the room above the pub, and what everybody makes of it. */
function strangerCard(v) {
  if (!v) return null;
  if (v.here) seenClue = Math.max(seenClue, (state.stranger || [0, 0])[1]);
  badges();
  const name = (k) => (v.choices.find(c => c[0] === k) || ["", ""])[1], most = Math.max(1, ...v.theories.map(t => t[1]));
  const box = el("section", { className: "stranger" }), add = (...n) => box.append(...n.flat().filter(Boolean));
  add(el("h2", {}, v.here ? "The stranger at the pub" : "The last stranger"));
  if (v.here) {
    const pick = el("select", {}, el("option", { value: "", disabled: true, selected: !v.guess }, "I haven't decided"), v.choices.map(([k, t]) => el("option", { value: k, selected: k === v.guess }, t)));
    pick.setAttribute("aria-label", "Who you think the stranger is");
    pick.onchange = async () => { await post("theory", { key: pick.value }); v.guess = pick.value; pick.blur(); };
    add(el("p", {}, link(v), ` took the room above ${world.names.pub} (${v.since}). ${v.leaving ? "All will be explained at eleven o'clock." : "Nobody knows why."}`), v.person ? likenessOf(v.person) : null,
      el("h3", {}, "What has been seen"), v.clues.length ? v.clues.map(c => el("div", { className: "line withface" }, facesIn({ who: [c.who] }), el("div", {}, `${c.by} saw ${c.text}, ${c.when}.`))) : el("p", { className: "quiet" }, "Nothing odd yet. Give it a day or two."),
      owedHint(v), el("h3", {}, "I think the stranger is..."), pick, el("p", { className: "quiet" }, "You can change your mind until it all comes out. Only one answer fits everything."));
  } else add(el("div", { className: "verdict" }, el("p", {}, v.answer)),
    v.guess ? el("p", { className: "gap" }, v.guess === v.truth ? "You had it right." : `You thought it was ${name(v.guess)}.`, ` You have been right about ${v.right} of ${v.guessed}.`) : null);
  if (v.theories.length) add(el("h3", {}, v.here ? "What the village thinks" : "What the village thought"), v.theories.map(([t, n]) => {
    const bar = el("i"); bar.style.width = n / most * 100 + "%"; return el("div", { className: "poll" }, el("span", {}, t[0].toUpperCase() + t.slice(1)), el("b", {}, String(n)), bar); }));
  return box;
}

/* The stranger is on the same page as the theft, some way down. */
async function toTheStranger() { await openTab("case"); const card = $(".stranger"); if (card) card.scrollIntoView({ block: "start" }); }

/* Which of the suspects to show. It starts again with every case. */
const sieve = { id: null };
function drawCase(data, people, visit) {
  const c = data.case;
  const record = el("p", { className: "quiet" }, `Your record: ${data.solved} solved out of ${data.total}.`);
  if (!c) return fill(el("h2", {}, "Nothing is missing"), CASEBOOK.scene({ id: "", item: "the big jar of humbugs", kind: "shop", status: "solved" }), el("p", {}, "Everything is where it should be. It won't last."), strangerCard(visit));
  seenCase = Math.max(seenCase, c.id); badges();
  const title = el("h2", {}, `The case of ${c.item}`);
  if (c.status !== "open") return fill(title, CASEBOOK.scene(c), el("div", { className: "verdict" }, el("p", {}, `${c.status === "solved" ? "Solved." : "Unsolved."} It was ${c.culprit}. ${c.motive}`)), record,
    el("p", { className: "gap" }, "Something else will go missing before long."), strangerCard(visit));
  const adults = people.filter(p => p.adult); if (sieve.id !== c.id) Object.assign(sieve, { id: c.id, height: "", coat: "", hobby: "" });
  const sift = (what, name) => { const box = el("select", { "aria-label": `Suspects by ${what}`, "data-sift": what, onchange: () => { sieve[what] = box.value; box.blur(); drawCase(data, people, visit); $(`[data-sift="${what}"]`).focus({ preventScroll: true }); $(`[data-sift="${what}"]`).blur(); } }, el("option", { value: "" }, name), [...new Set(adults.map(p => p[what]))].sort().map(v => el("option", { value: v, selected: v === sieve[what] }, cap1(v)))); return box; };
  const fits = adults.filter(p => ["height", "coat", "hobby"].every(what => !sieve[what] || p[what] === sieve[what]));
  fill(title, visit && visit.here ? el("p", { className: "quiet" }, "There is a stranger at the pub as well. ", el("button", { className: "link", onclick: () => $(".stranger").scrollIntoView({ block: "start" }) }, "What has been seen")) : null, CASEBOOK.scene(c), el("p", {}, `Taken from ${c.place} at about ${c.taken}. ${c.finder} noticed, ${c.found}.`),
    el("h3", {}, "Clues"), c.clues.map(x => el("div", { className: "line withface clue" }, el("div", { className: "whoin" }, CASEBOOK.clue(x)), el("div", {}, x))),
    el("p", { className: "quiet" }, `${c.guesses} guess${c.guesses > 1 ? "es" : ""} and ${c.days_left} day${c.days_left === 1 ? "" : "s"} left. Hobbies, coats and heights matter. Somebody saw something, and somebody is fibbing.`),
    owedHint(c), el("h3", {}, "Suspects"), el("div", { className: "sifting" }, sift("height", "Any height"), sift("coat", "Any coat"), sift("hobby", "Any hobby")), el("p", { className: "quiet" }, fits.length === adults.length ? `All ${adults.length} of them.` : fits.length ? `${fits.length} of ${adults.length}.` : "Nobody here is like that."),
    fits.map(p => {
      const out = crossed.has(p.id) || c.accused.includes(p.id);
      return el("div", { className: "suspect" + (out ? " out" : "") },
        el("div", { className: "top" }, smallFace(p), el("span", {}, p.name, el("br"), el("small", {}, `${p.height}, ${p.coat} coat, ${p.hobby}`)),
          el("button", { className: "link", onclick: () => { crossed.has(p.id) ? crossed.delete(p.id) : crossed.add(p.id); drawCase(data, people, visit); } }, out ? "Put back" : "Rule out")),
        statements[c.id + p.id] ? el("blockquote", {}, statements[c.id + p.id].join(" ")) : null,
        out ? null : el("div", { className: "row" },
          statements[c.id + p.id] ? null : el("button", { className: "action plain", onclick: async () => { statements[c.id + p.id] = (await post("ask", { id: p.id })).said; drawCase(data, people, visit); } }, "Question"),
          el("button", { className: "action plain", onclick: () => accuse(p, c) }, "Accuse")));
    }), record, strangerCard(visit));
}

async function accuse(p, c) {
  if (!confirm(`Accuse ${p.name} of taking ${c.item}?`)) return;
  const { right } = await post("accuse", { id: p.id });
  crossed.add(p.id); if (right) crossed.clear();
  await render(); content.scrollTop = 0;
  if (!right) content.prepend(el("div", { className: "verdict" }, `It wasn't ${p.name}, who is now telling everybody about you.`));
}

function badges() {
  const mark = (name, on) => $(`nav [data-tab=${name}]`).classList.toggle("fresh", on);
  mark("paper", state.papers > seenPaper); mark("case", state.case > seenCase || (state.stranger && state.stranger[1] > seenClue));
}

/* ---- the map ---------------------------------------------------------------- */
function fitView() {
  const w = canvas.clientWidth, h = canvas.clientHeight, W = painter.w * CELL, H = painter.h * CELL;
  view.zoom = Math.max(w / W, h / H); view.x = W / 2 - w / 2 / view.zoom; view.y = H / 2 - h / 2 / view.zoom; clampView();
}
function clampView() {
  const w = canvas.clientWidth, h = canvas.clientHeight, W = painter.w * CELL, H = painter.h * CELL;
  view.zoom = Math.min(5, Math.max(Math.max(w / W, h / H), view.zoom));
  view.x = Math.max(0, Math.min(W - w / view.zoom, view.x)); view.y = Math.max(0, Math.min(H - h / view.zoom, view.y));
}
let stageSize = null;
/* The map keeps what was in the middle of it in the middle. */
function resize() {
  const r = devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight; canvas.width = w * r; canvas.height = h * r;
  if (painter && stageSize) { view.x += (stageSize[0] - w) / 2 / view.zoom; view.y += (stageSize[1] - h) / 2 / view.zoom; clampView(); }
  stageSize = [w, h, r];
}

/* 0 at midday, 1 in the dead of night. */
function darkness() {
  const n = state.now, dusk = 50;
  const night = n < 720 ? (state.rise + 15 - n) / dusk : (n - state.down + 15) / dusk;
  return Math.max(0, Math.min(1, night));
}

function drawFigure(f, time) {
  const child = f.age < 16, k = (child ? .55 + f.age * .02 : { short: .88, middling: 1, tall: 1.13 }[f.height]) * 1.15;
  const step = f.moving && !calm ? Math.sin(time / 90 + f.seed * 9) : 0;
  pen.save(); pen.translate(f.x, f.y);
  if (f.id === state.you) { const y = (calm ? 0 : Math.sin(time / 350) * 1.5) - 30; pen.fillStyle = "#e0ae4d"; pen.strokeStyle = INK; pen.lineWidth = .8; pen.beginPath(); pen.moveTo(-4, y); pen.lineTo(4, y); pen.lineTo(0, y + 5.5); pen.closePath(); pen.fill(); pen.stroke(); }
  if (f.id === followed) { pen.strokeStyle = "#fff"; pen.lineWidth = 1.6; pen.beginPath(); pen.ellipse(0, 0, 9, 4.5, 0, 0, 7); pen.stroke(); }
  pen.fillStyle = "rgba(30,30,50,.28)"; pen.beginPath(); pen.ellipse(1, 0, 5 * k, 2 * k, 0, 0, 7); pen.fill();
  pen.scale(k, k); pen.translate(0, -Math.abs(step) * .9 - hop(pen, f, time) - (f.seated && !f.moving ? 2.4 : 0));
  pen.strokeStyle = INK; pen.lineWidth = 1.7; pen.beginPath(); pen.moveTo(-1.5, -5); pen.lineTo(-1.5 + step * 1.8, 0); pen.moveTo(1.5, -5); pen.lineTo(1.5 - step * 1.8, 0); pen.stroke();
  const wool = state.jumpers && state.jumpers[f.id];               // somebody has knitted them something
  pen.lineWidth = .8; pen.fillStyle = wool ? wool[0] : world.coats[f.coat]; pen.beginPath(); pen.moveTo(-3.8, -4); pen.lineTo(-2.6, -11.5); pen.lineTo(2.6, -11.5); pen.lineTo(3.8, -4); pen.closePath(); pen.fill(); pen.stroke();
  if (wool) { pen.fillStyle = wool[1]; pen.fillRect(-1.5, -9.8, 3, 3); pen.fillRect(-3.2, -5.6, 6.4, .9); }
  pen.fillStyle = f.skin; pen.beginPath(); pen.arc(0, -13.8, 2.9, 0, 7); pen.fill(); pen.stroke();
  if (f.hat === "no hat at all") { pen.fillStyle = hairOf(f); pen.beginPath(); pen.arc(0, -14.6, 3, Math.PI, 0); pen.fill(); }
  else if (f.hat === "a bobble hat") { pen.fillStyle = "#c4553f"; pen.beginPath(); pen.arc(0, -14.6, 3.1, Math.PI, 0); pen.fill(); pen.fillStyle = "#fff"; pen.beginPath(); pen.arc(0, -18.2, 1.3, 0, 7); pen.fill(); }
  else { pen.fillStyle = f.hat === "a flat cap" ? "#5c5548" : "#dcb964"; pen.fillRect(-2.5, -18, 5, 3.4); pen.fillRect(f.hat === "a flat cap" ? -3.2 : -4.8, -15.6, f.hat === "a flat cap" ? 7 : 9.6, 1.5); }
  carrying(pen, f);
  pen.restore();
  if (f.dog) animal(f.x + 10, f.y + 1.5, ["#8a5a35", "#e6dccb", "#3b3532"][Math.floor(f.seed * 3)], 1.15, time + f.seed * 999, f.moving);
}

function animal(x, y, colour, k, time, moving) {
  pen.save(); pen.translate(x, y); pen.scale(k, k);
  const s = moving && !calm ? Math.sin(time / 70) * 1.4 : 0;
  pen.strokeStyle = colour; pen.lineWidth = 1.3; pen.lineCap = "round"; pen.beginPath();
  pen.moveTo(-3, -3); pen.lineTo(-3 + s, 0); pen.moveTo(2.4, -3); pen.lineTo(2.4 - s, 0); pen.moveTo(-3.6, -4); pen.quadraticCurveTo(-6.5, -5, -6, -8); pen.stroke();
  pen.fillStyle = colour; pen.beginPath(); pen.ellipse(0, -4, 4, 2.2, 0, 0, 7); pen.fill(); pen.beginPath(); pen.arc(4.2, -6, 2.1, 0, 7); pen.fill();
  pen.beginPath(); pen.moveTo(2.8, -7.2); pen.lineTo(3.2, -9.8); pen.lineTo(4.4, -8); pen.lineTo(5.6, -9.6); pen.lineTo(6, -7); pen.fill(); pen.restore();
}

function glow(x, y, r, strength, colour = "255,196,105") {
  const g = pen.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${colour},${strength})`); g.addColorStop(1, `rgba(${colour},0)`);
  pen.fillStyle = g; pen.fillRect(x - r, y - r, r * 2, r * 2);
}

let lastFrame = 0;
function frame(time) {
  requestAnimationFrame(frame);
  if (!state || !painter || state.nap) return;      // nobody is looking out of the window while they are asleep, and it would flicker
  const dt = Math.min(.1, (time - lastFrame) / 1000), ratio = devicePixelRatio || 1; lastFrame = time;
  if (stageSize[0] !== canvas.clientWidth || stageSize[1] !== canvas.clientHeight || stageSize[2] !== ratio) resize();
  painter.refresh(state);
  // Glide everybody towards where Python says they are.
  for (const f of figures.values()) {
    if (f.skates && Math.hypot(f.ax - f.x, f.ay - f.y) < CELL * 5) [f.tx, f.ty] = gliding(f, time);
    const dx = f.tx - f.x, dy = f.ty - f.y, far = Math.hypot(dx, dy);
    f.moving = far > 1.2 && state.speed > 0;
    if (far > CELL * 14) { f.x = f.tx; f.y = f.ty; } else { const p = Math.min(1, dt * 4.5); f.x += dx * p; f.y += dy * p; }
  }
  for (const w of creatures.values()) {
    const dx = w.tx - w.x, dy = w.ty - w.y, p = Math.min(1, dt * (FLYING[w.kind] ? 1.6 : 2.4)); w.moving = Math.hypot(dx, dy) > 1.5 && state.speed > 0;
    if (Math.abs(dx) > 2) w.face = Math.sign(dx); w.x += dx * p; w.y += dy * p;
  }
  if (footLoose) return;                  // you're down there yourself, and can't see the map (see onfoot.js)
  const star = followed && figures.get(followed);
  if (star && !drag) { const z = view.zoom, gx = star.x - canvas.clientWidth / 2 / z, gy = star.y - canvas.clientHeight / 2 / z; view.x += (gx - view.x) * Math.min(1, dt * 3); view.y += (gy - view.y) * Math.min(1, dt * 3); clampView(); }

  pen.setTransform(ratio * view.zoom, 0, 0, ratio * view.zoom, -view.x * ratio * view.zoom, -view.y * ratio * view.zoom);
  pen.drawImage(painter.sheet, 0, 0, painter.w * CELL, painter.h * CELL);
  // The church clock tells the right time.
  const [cx, cy] = painter.clockFace; pen.strokeStyle = INK; pen.lineCap = "round";
  for (const [turn, len, wide] of [[state.now / 720, 3.6, 1.4], [state.now / 60, 5.6, .9]]) { const a = turn * Math.PI * 2 - Math.PI / 2; pen.lineWidth = wide; pen.beginPath(); pen.moveTo(cx, cy); pen.lineTo(cx + Math.cos(a) * len, cy + Math.sin(a) * len); pen.stroke(); }
  if (state.sportsday) flagsOnGreen(pen);
  if (state.flood.level) highWater(pen, time);
  if (state.frozen) scratches(pen); else ducks(time);
  for (const [name, x, y, colour] of state.cats) animal((x + .5) * CELL, (y + .8) * CELL, colour, .85, time, false);
  treasureAbout(pen, time); strawAbout(pen, time); wallAbout(pen); sheepAbout(pen, time); lambsAbout(pen, time); vanAbout(pen, time); beastAbout(pen); pigAbout(pen, time); hiddenEggs(pen); untidiness(pen, time);
  puddlesAbout(pen, time); leavesAbout(pen); tinAbout(pen, time); molehillsAbout(pen, time); hiveAbout(pen, time); washingAbout(pen, time); binsAbout(pen); busStop(pen);
  gardenAbout(pen, time);
  if (state.guy) guyOnMap();
  if (state.concert) bandOnMap(time);
  if (state.snowman) { const [x, y] = snowmanSpot(); pen.save(); pen.translate(x, y); pen.scale(1.05, 1.05); snowmanOn(pen, state.snowman); pen.restore(); }
  raftsAbout(pen, time); const paddling = afloat(), passing = onTheRoad(time);
  const about = [...figures.values()].filter(f => !f.inside && !paddling.has(f.id) && !hidingNow(f.id)).map(f => { const up = passing.length ? stepAside(f, passing) : 0; return { y: f.y - up, draw: up ? () => { pen.save(); pen.translate(0, -up); drawFigure(f, time); pen.restore(); } : () => drawFigure(f, time) }; });
  for (const v of passing) about.push({ y: v.y, draw: () => { pen.save(); pen.translate(v.x, v.y); wheelsOn(pen, v.kind, v.way, time, v.moving); pen.restore(); } });
  if (marrowOut()) about.push({ y: marrowSpot()[1], draw: () => marrowAbout(pen) });
  about.push({ y: signSpot()[1], draw: () => signAbout(pen) }); if (state.hedge) about.push({ y: hedgeSpot()[1], draw: () => hedgeAbout(pen) }); if (posterOut()) about.push({ y: posterSpot()[1], draw: () => posterAbout(pen) }); for (const b of state.benches) { const [x, y] = benchFoot(b); about.push({ y, draw: () => { pen.save(); pen.translate(x, y); newBenchOn(pen, b.shape, b.paint); pen.restore(); } }); }
  if (state.seaside && state.seaside.coach) about.push({ y: coachSpot()[1], draw: () => coachAbout(pen) });
  about.sort((a, b) => a.y - b.y).forEach(q => q.draw());
  if (state.puddles.length) wheelsThrough(pen, passing, time); leavesFalling(pen, time); kitesAbout(pen, time); rainbowAbout(pen);
  for (const w of creatures.values()) if (!NOCTURNAL.has(w.kind)) drawCreature(pen, w, time, calm || !state.speed);
  if (state.match) visitors(time);
  bonfire(time);
  smoke(time);

  const dark = darkness();
  const W = painter.w * CELL, H = painter.h * CELL;
  const murk = { storm: .3, rain: .2, drizzle: .12, fog: .06, snow: .06, cloud: .07 }[state.sky] || 0;
  pen.globalCompositeOperation = "multiply";
  if (murk) { pen.fillStyle = `rgba(110,125,150,${murk * 1.6})`; pen.fillRect(0, 0, W, H); }
  if (dark > 0) {
    if (dark < .9) { pen.fillStyle = `rgba(255,170,110,${Math.sin(dark * Math.PI) * .32})`; pen.fillRect(0, 0, W, H); }
    pen.fillStyle = `rgba(38,48,98,${dark * .76})`; pen.fillRect(0, 0, W, H);
  }
  pen.globalCompositeOperation = "source-over";
  if (dark > .25) { lights(dark); lampsOf(passing, dark); if (state.dark.out) candleLight(dark, time); }
  if (painter.christmas) fairyLights(time, dark);
  // Creatures of the night are drawn by moonlight, on top of the dark.
  pen.globalAlpha = .88; for (const w of creatures.values()) if (NOCTURNAL.has(w.kind)) drawCreature(pen, w, time, calm || !state.speed); pen.globalAlpha = 1;
  if (pointedAt) ringRound(pen, time);
  fireworks(time);
  haunt(time, dt);
  somebodyBusy(time, dt);
  seekersAbout(pen, time);
  bubbles(time); thinkingAbout(pen);
  humming(time);
  pen.setTransform(ratio, 0, 0, ratio, 0, 0);
  weather(time, dt);
}

function lights(dark) {
  for (const id of state.lit) if (!byCandle(id)) for (const [x, y, w, h] of painter.windows[id] || []) { pen.fillStyle = `rgba(255,211,122,${dark})`; pen.fillRect(x + .6, y + .6, w - 1.2, h - 1.2); }
  pen.globalCompositeOperation = "lighter";
  for (const id of state.lit) { const wins = painter.windows[id]; if (wins && !byCandle(id)) for (const [x, y, w, h] of wins) glow(x + w / 2, y + h / 2 + 4, 24, .2 * dark); }
  if (!state.dark.out && state.built.some(b => b[0] === "lamps")) for (const [x, y] of builtSpots("lamps", world.places)) { glow(x, y - 29, 20, .7 * dark); glow(x, y - 4, 58, .34 * dark); }
  for (const f of figures.values()) if (!f.inside) glow(f.x + 4, f.y - 6, 22, .3 * dark);     // everybody carries a torch
  pen.globalCompositeOperation = "source-over";
}

function fairyLights(time, dark) {
  painter.baubles.forEach(([x, y, colour], i) => { pen.globalAlpha = calm ? 1 : .55 + .45 * Math.sin(time / 420 + i * 2); pen.fillStyle = colour; pen.beginPath(); pen.arc(x, y, 1.6, 0, 7); pen.fill(); });
  pen.globalAlpha = 1; const [x, y] = painter.star; pen.fillStyle = "#ffe28a"; pen.beginPath();
  for (let i = 0; i < 10; i++) { const r = i % 2 ? 1.8 : 4.4, a = i * Math.PI / 5 - Math.PI / 2; pen.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } pen.fill();
  if (dark > .2) { pen.globalCompositeOperation = "lighter"; glow(x, y + 24, 46, .3 * dark); pen.globalCompositeOperation = "source-over"; }
}

/* The other side, who came on the bus. They exist only for the afternoon. */
const visitorsAt = () => [world.places.green, state.month >= 5 && state.month <= 9, world.places.pond.x < world.places.green.x ? 2.9 : -2.9];
function visitorSpot(i, time) { const [g, cricket, side] = visitorsAt(), t = calm || !state.speed ? i : time / 1900 + i * 2.4, reach = cricket ? .25 : 1; return [(g.x + side + Math.cos(i * 1.9) * 2.8 + Math.sin(t * .9 + i) * 1.6 * reach) * CELL, (g.y + 1.8 + Math.sin(i * 2.7) * 2.6 + Math.cos(t * .7 + i * 2) * reach) * CELL]; }
function ballSpot(time) { const [g, , side] = visitorsAt(), b = calm ? 0 : time / 700; return [(g.x + side + Math.sin(b) * 3) * CELL, (g.y + 2 + Math.cos(b * .7) * 1.6) * CELL, Math.abs(Math.sin(b * 2)) * 9]; }
function visitorOn(c, i, s, cricket) {
  c.fillStyle = "rgba(30,30,50,.28)"; c.beginPath(); c.ellipse(1, 0, 5, 2, 0, 0, 7); c.fill();
  c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-1.5, -5); c.lineTo(-1.5 + s, 0); c.moveTo(1.5, -5); c.lineTo(1.5 - s, 0); c.stroke();
  c.lineWidth = .8; c.fillStyle = cricket ? "#f4f0e4" : "#2f2d33"; c.beginPath(); c.rect(-3, -12, 6, 7.5); c.fill(); c.stroke();
  if (!cricket) { c.fillStyle = "#e0ae4d"; c.fillRect(-2.6, -9.4, 5.2, 2); }
  c.fillStyle = ["#f0cfae", "#c99266", "#9a6844", "#e8bd95"][i % 4]; c.beginPath(); c.arc(0, -14.4, 2.8, 0, 7); c.fill(); c.stroke();
}
function visitors(time) {
  const cricket = visitorsAt()[1]; for (let i = 0; i < 11; i++) { pen.save(); pen.translate(...visitorSpot(i, time)); visitorOn(pen, i, calm || !state.speed ? 0 : Math.sin(time / 90 + i) * 1.8 * (cricket ? .25 : 1), cricket); pen.restore(); }
  const [bx, by, up] = ballSpot(time); pen.fillStyle = cricket ? "#a5291f" : "#fff"; pen.strokeStyle = INK; pen.lineWidth = .7; pen.beginPath(); pen.arc(bx, by - up, cricket ? 1.7 : 2.7, 0, 7); pen.fill(); pen.stroke();
}

/* Sheets are traditional. */
const spirits = new Map();
function haunt(time, dt) {
  const up = new Set();
  for (const [id, name, x, y] of state.ghosts) {
    up.add(id); const tx = (x + .5) * CELL, ty = (y + .6) * CELL; let g = spirits.get(id);
    if (!g) spirits.set(id, g = { id, name, x: tx, y: ty, seed: spirits.size * 2.1 });
    const k = Math.min(1, dt * 1.5); g.x += (tx - g.x) * k; g.y += (ty - g.y) * k;
    const t = calm ? 0 : time / 600 + g.seed, wave = (i) => Math.sin(t * 2 + i * 1.7) * 1.6;
    pen.save(); pen.translate(g.x, g.y - 6 + Math.sin(t) * 3); glowRound(pen, 0, -10, 34, .35);
    pen.globalAlpha = .82; pen.fillStyle = "#eef3fb"; pen.beginPath(); pen.moveTo(-8, 4 + wave(0)); pen.quadraticCurveTo(-9, -24, 0, -24); pen.quadraticCurveTo(9, -24, 8, 4 + wave(4));
    pen.quadraticCurveTo(5.5, -1, 3, 5 + wave(3)); pen.quadraticCurveTo(0, -1, -3, 5 + wave(2)); pen.quadraticCurveTo(-5.5, -1, -8, 4 + wave(0)); pen.fill();
    blob(pen, "#26304f", -2.6, -16, 1.3, 1.9); blob(pen, "#26304f", 2.8, -16, 1.3, 1.9); blob(pen, "#26304f", .2, -11, 1.2, 1.5 + Math.sin(t) * .5);
    pen.restore();
  }
  for (const id of spirits.keys()) if (!up.has(id)) spirits.delete(id);
}

/* Ten to midnight on Christmas Eve. */
const sleigh = { on: false, x: 0, y: 0, way: 0 };
function somebodyBusy(time, dt) {
  const gone = state.month === 12 && state.day === 24 && state.now >= 1430 ? state.now - 1430 : state.month === 12 && state.day === 25 && state.now < 20 ? state.now + 10 : -1;
  sleigh.on = gone >= 0; if (!sleigh.on) { sleigh.way = 0; return; }
  const aim = gone / 30; sleigh.way = Math.abs(aim - sleigh.way) > .3 ? aim : sleigh.way + (aim - sleigh.way) * Math.min(1, dt * 2);
  const at = (w) => [(-.12 + w * 1.24) * painter.w * CELL, (.42 - Math.sin(w * Math.PI) * .2) * painter.h * CELL];
  [sleigh.x, sleigh.y] = at(sleigh.way);
  for (let i = 1; i < 60; i++) { const [x, y] = at(sleigh.way - i * .0035); pen.globalAlpha = (1 - i / 60) * (.5 + scatter(i, Math.floor(time / 120)) * .5); pen.fillStyle = i % 3 ? "#ffe9a8" : "#fff"; pen.beginPath(); pen.arc(x - 34, y - 4 + (scatter(i, 3) - .5) * (6 + i * .5), 1.7 * (1 - i / 80), 0, 7); pen.fill(); }
  pen.globalAlpha = 1; pen.lineCap = "round"; pen.lineJoin = "round";
  for (let i = 3; i >= 0; i--) {
    const [x, y] = at(sleigh.way + .013 + i * .0165); pen.save(); pen.translate(x, y + (calm ? 0 : Math.sin(time / 170 + i) * 2)); pen.scale(.8, .8);
    CREATURE_ART.deer(pen, 0, calm ? 0 : Math.sin(time / 90 + i) * 3); strokes(pen, "#e2cfa0", 1.3, [9, -23, 7, -31, 4, -33], [7, -31, 11, -34]);
    if (i === 3) { glowRound(pen, 15, -20, 13, .7); blob(pen, "#f0301e", 15, -20, 2.4, 2.4); } pen.restore();
  }
  const [fx, fy] = at(sleigh.way + .066); strokes(pen, "#e0ae4d", .9, [sleigh.x + 12, sleigh.y - 8, fx, fy - 10]);
  pen.save(); pen.translate(sleigh.x, sleigh.y);
  strokes(pen, "#e0ae4d", 2, [-19, 2, 15, 2, 20, -4]); blob(pen, "#7a5a36", -11, -17, 8.5, 9.5);
  pen.fillStyle = "#b8302a"; pen.strokeStyle = INK; pen.lineWidth = 1; pen.beginPath(); pen.moveTo(-21, -15); pen.quadraticCurveTo(-19, -1, -10, -1); pen.lineTo(10, -1); pen.quadraticCurveTo(18, -3, 16, -13); pen.quadraticCurveTo(9, -5, 0, -9); pen.quadraticCurveTo(-12, -9, -21, -15); pen.fill(); pen.stroke();
  blob(pen, "#c93a30", 3, -14, 5.6, 6.5); blob(pen, "#f0cfae", 4.5, -22, 3.3, 3.2); blob(pen, "#fff", 5.5, -19, 3.6, 3.4); pen.fillStyle = "#c93a30"; pen.beginPath(); pen.moveTo(.8, -24); pen.lineTo(8, -24); pen.lineTo(-3, -32); pen.fill(); blob(pen, "#fff", -3, -32, 1.7, 1.7); strokes(pen, "#fff", 2, [.8, -24, 8, -24]);
  pen.restore();
}

function bonfire(time) {
  if (!(state.month === 11 && state.day === 5 && state.now > 18 * 60 && state.now < 21 * 60)) return;
  const p = world.places.field, x = p.x * CELL, y = p.y * CELL;
  for (let i = 0; i < 14; i++) { const t = (time / 700 + i / 14) % 1; pen.fillStyle = ["#f6c945", "#ef8b32", "#d9532c"][i % 3]; pen.globalAlpha = 1 - t; pen.beginPath(); pen.arc(x + Math.sin(i * 5 + t * 4) * 7, y - t * 34, 7 * (1 - t) + 1, 0, 7); pen.fill(); }
  pen.globalAlpha = 1;
}

/* Over the field on Bonfire Night, and over the green as the New Year comes in. Each lasts a couple of seconds. */
let rockets = [], nextRocket = 0;
function fireworks(time) {
  const guy = state.month === 11 && state.day === 5 && state.now > 18.75 * 60 && state.now < 20.4 * 60, year = state.month === 1 && state.day === 1 && state.now < 45;
  if (!guy && !year || !state.speed) { rockets = []; return; }
  const p = world.places[guy ? "field" : "green"];
  // Never more than about two a second, and nothing that flashes.
  if (time > nextRocket) {
    nextRocket = time + (calm ? 1600 : 500 + Math.random() * 500);
    rockets.push({ x: (p.x + (Math.random() - .5) * 13) * CELL, y: (p.y - 4 - Math.random() * 7) * CELL, from: p.y * CELL, born: time, size: 34 + Math.random() * 34, colour: ["#ffc93c", "#ff6b57", "#5cc4ff", "#7ee06f", "#d58bff", "#ff9ed0"][Math.floor(Math.random() * 6)], heard: false });
  }
  rockets = rockets.filter(r => time - r.born < 2600);
  for (const r of rockets) {
    const t = (time - r.born) / 1000;
    if (t < .7) {
      if (calm) continue;
      const up = 1 - (1 - t / .7) ** 2, y = r.from + (r.y - r.from) * up;
      pen.strokeStyle = r.colour; pen.globalAlpha = .7; pen.lineWidth = 1.4; pen.beginPath(); pen.moveTo(r.x, y + 12); pen.lineTo(r.x, y); pen.stroke(); continue;
    }
    if (!r.heard) { r.heard = true; sound.bang(); }
    const b = calm ? .6 : (t - .7) / 1.9, reach = r.size * (1 - (1 - b) ** 3), fade = Math.max(0, 1 - b);
    pen.globalAlpha = 1; pen.globalCompositeOperation = "lighter"; glow(r.x, r.y, r.size * 1.8, .34 * fade); pen.globalCompositeOperation = "source-over"; pen.fillStyle = r.colour;
    for (let ring = 1; ring < 4; ring++) for (let i = 0; i < 6 * ring; i++) {
      const a = i / (6 * ring) * Math.PI * 2 + ring * .22, far = reach * ring / 3; pen.globalAlpha = fade;
      pen.beginPath(); pen.arc(r.x + Math.cos(a) * far, r.y + Math.sin(a) * far + b * b * 14, 2.3 * fade + .5, 0, 7); pen.fill();
    }
  }
  pen.globalAlpha = 1;
}

function ducks(time) {
  const p = world.places.pond, x = p.x * CELL + 8, y = (p.y - 2) * CELL + 8;
  for (let i = 0; i < 4; i++) {
    const a = (calm ? 0 : time / 9000) * (i % 2 ? 1 : -1) + i * 1.7, dx = x + Math.cos(a) * (18 + i * 5), dy = y + Math.sin(a) * (7 + i * 2), face = -Math.sin(a) * (i % 2 ? 1 : -1) > 0 ? 1 : -1;
    pen.fillStyle = i ? "#8a6a4b" : "#f7f4ea"; pen.beginPath(); pen.ellipse(dx, dy, 3.6, 2, 0, 0, 7); pen.fill();
    pen.fillStyle = i ? "#3d6b4c" : "#f7f4ea"; pen.beginPath(); pen.arc(dx + face * 3.2, dy - 2.2, 1.6, 0, 7); pen.fill(); pen.fillStyle = "#e39a35"; pen.fillRect(dx + face * 4.4 - .8, dy - 2.4, 1.6, .9);
  }
}

/* Smoke from every chimney with somebody at home on a cold day. */
function smoke(time) {
  if (state.temp > 12) return;
  const inside = new Set([...figures.values()].filter(f => f.inside && f.activity !== "asleep").map(f => f.inside));
  const lean = state.sky === "wind" || state.sky === "storm" ? 26 : 9;
  for (const id of inside) { const c = painter.chimneys[id]; if (!c) continue;
    for (let i = 0; i < 5; i++) { const t = ((calm ? 0 : time / 4200) + i / 5 + c[0] * .013) % 1; pen.fillStyle = `rgba(235,235,238,${.42 * (1 - t)})`; pen.beginPath(); pen.arc(c[0] + t * lean + Math.sin(t * 6 + i) * 2, c[1] - t * 28, 2 + t * 5, 0, 7); pen.fill(); } }
}

let earshot = [];
function bubbles(time) {
  earshot = [];
  if (state.speed > 12) return;
  const spots = new Map();
  for (const [t, a, b] of state.chats) { const f = figures.get(a); if (!f || f.inside === "seaside") continue; const p = f.inside && world.places[f.inside]; spots.set(p ? p.id : a, p ? [(p.x + p.w / 2) * CELL, p.y * CELL - 6] : [f.x, f.y - 24]); spots.get(p ? p.id : a).push({ a, b, t }); }
  for (const [x, y, chat] of spots.values()) {
    earshot.push([x, y, chat]);
    pen.fillStyle = "#fffdf5"; pen.strokeStyle = INK; pen.lineWidth = .9; pen.beginPath(); pen.ellipse(x, y, 8, 5.4, 0, .75, Math.PI * 2 + .35); pen.lineTo(x + 2, y + 9); pen.closePath(); pen.fill(); pen.stroke();
    pen.fillStyle = INK; for (let i = -1; i < 2; i++) { pen.beginPath(); pen.arc(x + i * 3.6, y + (calm ? 0 : Math.sin(time / 160 + i) * .8), 1, 0, 7); pen.fill(); }
  }
}

function weather(time, dt) {
  const w = canvas.clientWidth, h = canvas.clientHeight, sky = state.sky, still = calm || state.speed === 0;
  const count = { drizzle: 70, rain: 220, storm: 380, snow: 210 }[sky] || 0;
  while (wetness.length < count) wetness.push({ x: Math.random(), y: Math.random(), s: .6 + Math.random() * .8 });
  wetness.length = count;
  if (sky === "snow") pen.fillStyle = "rgba(255,255,255,.88)"; else { pen.strokeStyle = "rgba(215,228,242,.5)"; pen.lineWidth = 1.1; pen.beginPath(); }
  for (const d of wetness) {
    if (!still) { d.y += dt * d.s * (sky === "snow" ? .09 : 1.25); d.x += dt * (sky === "snow" ? Math.sin(time / 1300 + d.s * 20) * .02 : sky === "storm" ? .3 : .05); }
    if (d.y > 1) { d.y = 0; d.x = Math.random(); } if (d.x > 1) d.x -= 1;
    const x = d.x * w, y = d.y * h;
    if (sky === "snow") { pen.beginPath(); pen.arc(x, y, d.s * 1.9, 0, 7); pen.fill(); } else { pen.moveTo(x, y); pen.lineTo(x + (sky === "storm" ? 5 : 1), y + 13 * d.s); }
  }
  if (count && sky !== "snow") pen.stroke();
  if (sky === "fog") for (let i = 0; i < 6; i++) { const x = ((time / 60000 * (still ? 0 : 1) + i / 6) % 1.4 - .2) * w, y = (i * .37 % 1) * h, r = w * .42, g = pen.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, "rgba(226,230,230,.5)"); g.addColorStop(1, "rgba(226,230,230,0)"); pen.fillStyle = g; pen.fillRect(0, 0, w, h); }
}

/* ---- mouse and touch -------------------------------------------------------------- */
let drag = null; const touches = new Map();
const toMap = (e) => { const r = canvas.getBoundingClientRect(); return [(e.clientX - r.left) / view.zoom + view.x, (e.clientY - r.top) / view.zoom + view.y]; };
function under([x, y]) {
  for (const [cx, cy, chat] of earshot) if (Math.hypot(cx - x, cy - y) < 11) return { chat };
  const bow = rainbowUnder(x, y); if (bow) return bow;
  const musing = thoughtUnder(x, y); if (musing) return musing;
  const egg = eggUnder(x, y); if (egg) return { egg };
  const pig = pigUnder(x, y); if (pig) return pig;
  if (tinUnder(x, y)) return { tin: tinUnder(x, y) };
  if (molehillUnder(x, y)) return { molehill: true }; if (hiveUnder(x, y)) return { hive: true };
  const lamb = lambUnder(x, y); if (lamb) return lamb;
  const ewe = sheepUnder(x, y); if (ewe) return ewe;
  const van = vanUnder(x, y); if (van) return van;
  if (beastUnder(x, y)) return { beast: true };
  const scarecrow = strawUnder(x, y); if (scarecrow) return scarecrow;
  if (judgeUnder(x, y)) return { judge: true }; const mess = messUnder(x, y); if (mess) return { mess };
  let best = null, near = 14;
  for (const f of figures.values()) if (!f.inside && !hidingNow(f.id)) { const d = Math.hypot(f.x - x, f.y - 8 - y); if (d < near) { near = d; best = { person: f }; } }
  for (const g of spirits.values()) if (Math.hypot(g.x - x, g.y - 14 - y) < 18) return { creature: { ghost: g.id, name: g.name } };
  if (sleigh.on && Math.hypot(sleigh.x - x, sleigh.y - y) < 60) return { creature: { sleigh: true } };
  for (const w of creatures.values()) { const d = Math.hypot(w.x - x, w.y - (FLYING[w.kind] || 6) - y); if (d < Math.min(near, w.kind === "geese" ? 50 : pointedAt && pointedAt.id === w.id ? 24 : 14) || (w.kind === "geese" && d < 50)) { near = d; best = { creature: w }; } }
  if (best) return best;
  const wheels = trafficUnder(x, y); if (wheels) return { wheels };
  const cat = state.cats.findIndex(([, cx, cy]) => Math.hypot((cx + .5) * CELL - x, (cy + .8) * CELL - 4 - y) < 10); if (cat >= 0) return { cat };
  if (state.rafts && state.rafts.some((r, i) => { const [a, b] = raftSpot(r, i); return Math.abs(a - x) < 12 && Math.abs(b - 10 - y) < 16; })) return { rafts: true };
  const river = world.places.bridge; if (Math.abs(x - (river.x + .5) * CELL) < 38 && Math.abs(y - (river.y + .5) * CELL) < 16) return { river: true };
  if (state.mayday) { const [a, b] = maypoleSpot(); if (Math.abs(x - a) < 9 && y < b + 4 && y > b - 58) return { maypole: true }; }
  if (state.concert) { const [a, b] = standSpot(); if (Math.abs(x - a) < 52 && y < b + 8 && y > b - 62) return { concert: true }; }
  if (state.guy) { const [a, b] = guySpot(); if (Math.abs(x - a) < 14 && y < b + 4 && y > b - 36) return { guy: true }; }
  if (marrowUnder(x, y)) return { marrow: true }; if (signUnder(x, y)) return { sign: true }; if (hedgeUnder(x, y)) return { hedge: true }; if (posterUnder(x, y)) return { poster: true }; if (benchUnder(x, y)) return { seat: benchUnder(x, y) };
  if (state.snowman) { const [a, b] = snowmanSpot(); if (Math.abs(x - a) < 13 && y < b + 4 && y > b - 38) return { snowman: true }; }
  const thing = builtAt(x, y); if (thing) return { thing }; const line = lineUnder(x, y); if (line) return { line }; const heap = heapUnder(x, y); if (heap) return heap;
  const yard = world.places.churchyard, gx = x - yard.x * CELL, gy = y - yard.y * CELL;
  if (gx > -26 && gx < 26 && gy > -10 && gy < 28) return { yard: true };
  if (x > 43 * CELL && x < 51 * CELL && y > 32 * CELL && y < 39 * CELL) return { plots: true };
  for (const p of Object.values(world.places)) if (!p.outdoors && x > p.x * CELL && x < (p.x + p.w) * CELL && y > p.y * CELL - 8 && y < (p.y + p.h) * CELL) return { place: p };
  for (const p of Object.values(world.places)) if (p.outdoors && Math.hypot((p.x + .5) * CELL - x, (p.y + .5) * CELL - y) < Math.max(2, p.radius) * CELL) return { place: p };
  return null;
}
canvas.addEventListener("pointerdown", e => { canvas.setPointerCapture(e.pointerId); touches.set(e.pointerId, e); drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false }; });
canvas.addEventListener("pointermove", e => {
  if (!world || !state) return;
  if (touches.size === 2) {
    const [a, b] = [...touches.values()], before = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); touches.set(e.pointerId, e);
    const [c, d] = [...touches.values()]; zoomAt((c.clientX + d.clientX) / 2, (c.clientY + d.clientY) / 2, Math.hypot(c.clientX - d.clientX, c.clientY - d.clientY) / before); drag.moved = true; return;
  }
  if (drag) {
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.hypot(dx, dy) > 5) { drag.moved = true; followed = null; canvas.classList.add("dragging"); }
    if (drag.moved) { view.x = drag.vx - dx / view.zoom; view.y = drag.vy - dy / view.zoom; clampView(); }
    return;
  }
  explain(e);
});
/* Says what is under the pointer, or under the ring in keys.js. */
function explain(e) {
  const hit = under(toMap(e)), tip = $("#tip"); canvas.classList.toggle("pointing", !!hit); tip.hidden = !hit;
  if (!hit) return;
  if (hit.place && seekGame && tab === "hideseek") tip.replaceChildren(el("b", {}, cap1(hit.place.name)), ". Click to look round the back");
  else if (hit.chat) tip.replaceChildren(el("b", {}, [hit.chat.a, hit.chat.b].map(i => (names.get(i) || "Somebody").split(" ")[0]).join(" and ")), " are talking. Click to listen in");
  else if (hit.cat !== undefined) tip.replaceChildren(el("b", {}, state.cats[hit.cat][0]), ", a cat. Click to see what it has been up to");
  else if (hit.river) tip.replaceChildren(el("b", {}, "The bridge"), ". Click to see what there is to do there");
  else if (hit.thing) tip.replaceChildren(el("b", {}, hit.thing[0].toUpperCase() + hit.thing.slice(1)), ", by order of the parish council");
  else if (hit.egg) tip.replaceChildren(el("b", {}, "An egg!"), " Click to pick it up");
  else if (hit.pig) tip.replaceChildren(el("b", {}, state.pig.name), hit.pig === "found" ? "! Click before she sees you" : state.pig.out ? "’s sty. She isn’t in" : ", the prize pig");
  else if (hit.tin) tip.replaceChildren(...(hit.tin === "tree" ? [el("b", {}, "A horse chestnut"), ". It grew out of the lid of a tin"] : [el("b", {}, state.tin.ready ? "Today is the day" : `Not until ${state.tin.until}`), state.tin.ready ? ". Click to dig up the tin" : ". There is a tin under here"]));
  else if (hit.hive) tip.replaceChildren(el("b", {}, "The hive"), ". Click to tell the bees what has happened");
  else if (hit.molehill) tip.replaceChildren(el("b", {}, "A molehill"), ". Click to listen for whoever made it");
  else if (hit.lamb) tip.replaceChildren(...(hit.lamb[1] ? [el("b", {}, hit.lamb[1]), hit.lamb[2] < 1 ? ", who was born today" : hit.lamb[2] < 2 ? ", who is one day old" : `, who is ${hit.lamb[2]} days old`] : [el("b", {}, "A lamb"), ", standing next to the wrong sheep. Click to help"]));
  else if (hit.ewe) tip.replaceChildren(el("b", {}, hit.ewe), ", a sheep. Click to fetch the dog");
  else if (hit.van) tip.replaceChildren(el("b", {}, `A van with ${hit.van.thing} in it`), ". Somebody is lost. Click to tell them the way");
  else if (hit.rafts) tip.replaceChildren(el("b", {}, "The raft race"), ". Click for a better view");
  else if (hit.beast) tip.replaceChildren(el("b", {}, "Beware of the Beast"), ". Click to see who has seen it");
  else if (hit.straw) tip.replaceChildren(el("b", {}, hit.straw.title), ", a scarecrow. Click for a closer look");
  else if (hit.rainbow) tip.replaceChildren(el("b", {}, "The end of the rainbow"), ". Click to go and look, before it moves");
  else if (hit.heap) tip.replaceChildren(el("b", {}, "A heap of leaves"), ". Click to borrow the broom");
  else if (hit.wheels) tip.replaceChildren(el("b", {}, { bus: "The bus", milk: "The milk float", bins: "The bin lorry", library: "The mobile library", ices: "The ice-cream van", tractor: "The tractor", gritter: "The gritter", car: "Somebody who is going to be late" }[hit.wheels.kind]), hit.wheels.kind === "bus" && hit.wheels.late ? `. It is ${hit.wheels.late} minute${hit.wheels.late === 1 ? "" : "s"} late. Click for the timetable` : hit.wheels.kind === "library" ? ". Click to look at the books" : ". Click for the timetable");
  else if (hit.line) tip.replaceChildren(el("b", {}, world.places[hit.line].name), " has got its washing out. Click to see some that came down");
  else if (hit.judge) tip.replaceChildren(state.tidy.judge[2]);
  else if (hit.mess) tip.replaceChildren(el("b", {}, "Somebody has left that there."), " Click to pick it up");
  else if (hit.maypole) tip.replaceChildren(el("b", {}, "The maypole"), ". Click to sort out the ribbons");
  else if (hit.concert) tip.replaceChildren(el("b", {}, "The bandstand"), state.concert.on ? ". Click to pick up the baton" : ". The band plays at three");
  else if (hit.guy) tip.replaceChildren(el("b", {}, state.guy.name), ". Click to see to him, and to the fireworks");
  else if (hit.marrow) tip.replaceChildren(el("b", {}, "The Flying Marrow"), ". Click to go up in it");
  else if (hit.seat) tip.replaceChildren(el("b", {}, `“${hit.seat.words}”`), `. ${benchTold(hit.seat)}`);
  else if (hit.hedge) tip.replaceChildren(el("b", {}, "The hedge"), ". Click to pick up the shears");
  else if (hit.poster) tip.replaceChildren(el("b", {}, "The travel poster"), `. ${state.poster.came}`);
  else if (hit.sign) tip.replaceChildren(el("b", {}, "The village sign"), state.sign ? state.sign.words ? `. It says “${state.sign.words}”` : ". It doesn’t say anything" : ". It says “Please drive slowly”. Click to paint a better one");
  else if (hit.snowman) tip.replaceChildren(el("b", {}, state.snowman.name), ". Click to see to its hat");
  else if (hit.plots) tip.replaceChildren(el("b", {}, "The allotments"), `. Click to see how the ${state.veg[0]}s are coming on`);
  else if (hit.yard) tip.replaceChildren(el("b", {}, "The churchyard"), ". Click to read the headstones");
  else if (hit.creature && hit.creature.ghost) tip.replaceChildren(el("b", {}, hit.creature.name), ", deceased");
  else if (hit.creature) tip.replaceChildren(el("b", {}, "Something is moving"), ". Click to look closer");
  else if (hit.person) tip.replaceChildren(el("b", {}, hit.person.full), state.nicks[hit.person.id] ? ` (“${state.nicks[hit.person.id]}”)` : "", `, ${hit.person.activity}`, hit.thought ? el("i", {}, ` “${hit.thought}”`) : "");
  else if (hit.place.outdoors) tip.replaceChildren(el("b", {}, cap1(hit.place.name)), ". Click to see what there is to do there");
  else { const n = [...figures.values()].filter(f => f.inside === hit.place.id).length; tip.replaceChildren(el("b", {}, hit.place.name[0].toUpperCase() + hit.place.name.slice(1)), n ? `, ${n} inside` : ", nobody in"); }
  const r = $("#stage").getBoundingClientRect(), half = tip.offsetWidth / 2;
  tip.style.left = Math.max(half + 4, Math.min(r.width - half - 4, e.clientX - r.left)) + "px"; tip.style.top = Math.max(34, e.clientY - r.top - 14) + "px";
}
function lift(e) {
  touches.delete(e.pointerId); canvas.classList.remove("dragging");
  if (drag && !drag.moved && e.type === "pointerup" && world) pick(e);
  drag = null;
}
/* Whatever is there has been clicked on. */
function pick(e) {
  const hit = under(toMap(e)); if (tab === "spy" && !chosen) thereItIs(toMap(e)).catch(() => {}); else if (tab === "hideseek" && !chosen && seekGame) lookBehind(toMap(e)); else if (hit && hit.marrow) drawBalloon().catch(() => {}); else if (hit && hit.seat) drawBenches("", hit.seat.spot).catch(() => {}); else if (hit && hit.hedge) drawTopiary().catch(() => {}); else if (hit && hit.poster) drawPoster().catch(() => {}); else if (hit && hit.tin) drawTin().catch(() => {}); else if (hit && hit.molehill) drawMole().catch(() => {}); else if (hit && hit.hive) drawBees().catch(() => {}); else if (hit && hit.lamb) drawLambs().catch(() => {}); else if (hit && hit.ewe) drawSheepdog().catch(() => {}); else if (hit && hit.rainbow) toTheEnd().catch(() => {}); else if (hit && hit.heap) drawSweeping().catch(() => {}); else if (hit && hit.wheels) (hit.wheels.kind === "library" ? drawLibrary : drawTraffic)().catch(() => {}); else if (hit && hit.line) drawWashing().catch(() => {}); else if (hit && hit.beast) drawBeastPage().catch(() => {}); else if (hit && hit.rafts) drawRaftPage().catch(() => {}); else if (hit && hit.van) drawAsking().catch(() => {}); else if (hit && hit.chat) drawListening(hit.chat).catch(() => {}); else if (hit && hit.cat !== undefined) drawCats(hit.cat).catch(() => {}); else if (hit && hit.river) showPlace(world.places.bridge); else if (hit && hit.egg) pickUpEgg(hit.egg).catch(() => {}); else if (hit && hit.pig) (hit.pig === "found" ? foundThePig() : drawPigPage()).catch(() => {}); else if (hit && hit.mess) pickUpMess(hit.mess).catch(() => {}); else if (hit && hit.straw) drawScarecrows(hit.straw.n).catch(() => {}); else if (hit && hit.judge) drawBestKept().catch(() => {}); else if (hit && hit.maypole) drawMaypole().catch(() => {}); else if (hit && hit.concert) drawConcert().catch(() => {}); else if (hit && hit.guy) drawBonfire().catch(() => {}); else if (hit && hit.sign) drawSignShed().catch(() => {}); else if (hit && hit.snowman) drawSnowman().catch(() => {}); else if (hit && hit.thing) drawCouncil().catch(() => {}); else if (hit && hit.plots) drawAllotments().catch(() => {}); else if (hit && hit.yard) drawChurchyard().catch(() => {}); else if (hit && hit.creature) spotCreature(hit.creature).catch(() => {}); else if (hit) hit.person ? showPerson(hit.person.id) : showPlace(hit.place);
}
canvas.addEventListener("pointerup", lift); canvas.addEventListener("pointercancel", lift);
canvas.addEventListener("pointerleave", () => { $("#tip").hidden = true; });
function zoomAt(cx, cy, by) {
  const r = canvas.getBoundingClientRect(), x = cx - r.left, y = cy - r.top, mx = x / view.zoom + view.x, my = y / view.zoom + view.y;
  view.zoom *= by; clampView(); view.x = mx - x / view.zoom; view.y = my - y / view.zoom; clampView();
}
canvas.addEventListener("wheel", e => { e.preventDefault(); if (painter) zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * .0015)); }, { passive: false });

function showPlace(p) {
  followed = null; chosen = null; tab = "place"; lastPlace = p; fromTheBoard = false; backWay = null;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", false);
  content.scrollTop = 0;
  fill(el("h2", {}, cap1(p.name)), p.outdoors ? outsideAt(p) : [lookInside(p), livesHere(p), el("button", { className: "action plain gap", onclick: () => goDownThere("", p.id).catch(() => {}) }, "Go in, in 3D")], aroundHere(p));
}

/* ---- keeping up with the village ------------------------------------------------------ */
const SKIES = { clear: "Clear", cloud: "Cloudy", drizzle: "Drizzle", rain: "Rain", storm: "Stormy", fog: "Fog", snow: "Snow", wind: "Windy" };
const names = new Map();
async function update() {
  const s = await get("state?since=" + lastLine + howIAm());
  if (state && s.seed !== world.seed) return location.reload();
  const first = !state, rose = state && s.haunted !== state.haunted, curtain = state && s.panto !== state.panto, midnight = state && s.day !== state.day; state = s;
  if (midnight && tab === "news" && !chosen && !s.lines.length) drawNews();
  if (curtain && s.panto === "on" && tab === "panto" && !chosen) drawPanto().catch(() => {});
  if (rose && tab === "churchyard" && !chosen) drawChurchyard().catch(() => {});
  if (s.people.some(p => !names.has(p[0])) || (s.lines.some(l => l.kind === "romance"))) for (const p of await get("people")) names.set(p.id, p.name);
  const present = new Set(), gone = new Set([...s.seaside ? s.seaside.away : [], ...s.town]);
  for (const [id, name, x, y, place, activity, coat, hat, height, age, dog] of s.people) {
    present.add(id);
    let f = figures.get(id);
    if (!f) { const n = Number(id.slice(1)); f = { id, seed: scatter(n, 3), ...coloursOf(n) }; figures.set(id, f); }
    const p = place && world.places[place];
    Object.assign(f, { full: names.get(id) || name, activity, coat, hat, height, age, dog, inside: gone.has(id) ? "seaside" : p && !p.outdoors ? place : "" });
    // Stand a little apart, so that a crowd looks like a crowd.
    f.tx = (x + .5 + (scatter(f.seed * 99, 1) - .5) * .7) * CELL; f.ty = (y + .6 + (scatter(f.seed * 99, 2) - .5) * .6) * CELL; if (state.concert) onStage(f, x, y); takeASeat(f, place); f.ax = f.tx; f.ay = f.ty; f.skates = place === "pond" && activity === "skating";
    if (f.x === undefined) { f.x = f.tx; f.y = f.ty; }
  }
  for (const id of figures.keys()) if (!present.has(id)) figures.delete(id);
  const about = new Set();
  for (const [id, kind, x, y] of s.wild) {
    about.add(id); let w = creatures.get(id);
    if (!w) creatures.set(id, w = { id, kind, face: scatter(id, 2) > .5 ? 1 : -1, x: (x + scatter(id, 4)) * CELL, y: (y + .3 + scatter(id, 5) * .6) * CELL }); if (kind === "geese") w.face = 1;
    w.tx = (x + scatter(id, 4)) * CELL; w.ty = (y + .3 + scatter(id, 5) * .6) * CELL;
  }
  for (const id of creatures.keys()) if (!about.has(id)) creatures.delete(id);
  const said = !first && s.you && s.lines.findLast(l => l.kind === "resident");
  if (said) {
    const note = $("#spotted"); note.textContent = said.text; note.onclick = () => { note.hidden = true; openTab("news"); }; note.hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => note.hidden = true, 9000);
  }
  if (s.lines.length) { news.push(...s.lines); news = news.slice(-200); lastLine = s.lines.at(-1).id; if (tab === "news" && !chosen) drawNews(); }
  $("#clock").textContent = s.clock; $("#date").textContent = s.date;
  $("#weather").textContent = `${SKIES[s.sky]}, ${s.temp}\u00b0`;
  const e = s.events[0]; $("#today").textContent = s.unsaved ? s.unsaved : e ? (e.on ? `Now: ${e.name}` : `Today: ${e.name}, ${e.at}`) : "";
  $("#twins").hidden = !s.twins.length; $("#twins").textContent = `Twinned with ${s.twins.slice(-2).join(" and ")}`;
  for (const b of document.querySelectorAll("#speeds button")) b.setAttribute("aria-pressed", Number(b.dataset.speed) === s.pressed);
  $("#waits").hidden = !s.waits;
  if (first) { seenPaper = Math.max(0, s.papers - 1); badges(); }
  if (tab === "you" && !chosen && $("#doing") && figures.has(s.you)) $("#doing").textContent = `Now: ${figures.get(s.you).activity}${figures.get(s.you).inside || figures.get(s.you).moving ? "" : ", out and about"}.`;
  badges(); sound.update(s); if (s.nap) napping();
}
let failures = 0;
async function heartbeat() {
  if (putToBed) return;
  try { await update(); failures = 0; } catch { if (++failures === 4) $("#weather").textContent = "The village has stopped. Start Little Slumber again."; }
  setTimeout(heartbeat, failures > 3 ? 2000 : 260);
}

function showIntroduction(v) {
  const box = $("#welcome"), go = (tab) => { box.close(); ({ presents: () => drawPresents(), churchyard: () => drawChurchyard(), stranger: () => toTheStranger() }[tab] || (() => openTab(tab)))(); };
  const mark = { case: "case", stranger: "stranger", presents: "presents", churchyard: "churchyard" }, some = [...figures.values()].filter(f => f.age >= 5).slice(0, 7);
  box.replaceChildren(el("h2", {}, `Welcome to ${v.name}`), el("div", { className: "somefaces", "aria-hidden": "true" }, some.map(f => smallFace(f))), el("p", {}, `There are ${v.people} people living here, and they’ve been getting on with it for a fortnight without you.`),
    ...v.going_on.map(g => el("div", { className: "line introduced" }, EMBLEMS.draw(mark[g.tab] || (g.tab === "gossip" ? "listening" : "board")), el("span", {}, g.text, g.see ? [" ", el("button", { className: "link", onclick: () => go(g.tab) }, g.see)] : null))),
    el("div", { className: "row" }, el("button", { className: "action", onclick: () => { box.close(); showMeRound().catch(() => {}); } }, "Show me round"), el("button", { className: "action plain", onclick: () => box.close() }, "I’ll find my own way")));
  box.showModal(); box.scrollTop = 0; box.querySelector(".action").focus({ preventScroll: true });
}

function showWelcome(away) {
  if (away.fresh) return showIntroduction(away);
  if (away.nap) return wokenUp(away);
  const box = $("#welcome"), close = el("button", { className: "action", onclick: () => box.close() }, "See for yourself");
  box.replaceChildren(...[el("h2", {}, "While you were away"), away.mended ? el("p", {}, "The file with your village in it was damaged, so this is the spare copy. The last day or so may have to happen again.") : null, el("p", { className: "quiet" }, away.days < .25 ? "Otherwise, not much has happened." : `${away.days} village day${away.days === 1 ? "" : "s"} went by since ${away.since}.`),
    ...away.lines.map(l => el("div", { className: "line" }, el("time", {}, l.when), l.text)), el("p", { className: "gap quiet" }, away.more ? `And ${away.more} smaller matters.` : ""), close].filter(Boolean));
  box.showModal(); box.scrollTop = 0;
}

async function begin() {
  world = await get("world"); painter = new Painter(world);
  document.title = $("#village-name").textContent = world.names.village;
  resize(); fitView();
  await update(); openTab("news"); requestAnimationFrame(frame); heartbeat();
  const away = await get("welcome"); if (changedOver()) await drawNewer(); else if (away) showWelcome(away);
  // Keep an open person's page up to date, without disturbing anybody mid-read.
  setInterval(() => { if (relist) relist().catch(() => {}); }, 4000);
  setInterval(() => { if (chosen && content.scrollTop < 40) drawPerson().catch(() => {}); }, 3000);
}
for (const b of document.querySelectorAll("nav button")) b.onclick = () => state && openTab(b.dataset.tab);
for (const b of document.querySelectorAll("#speeds button")) b.onclick = () => chooseSpeed(Number(b.dataset.speed));
$("#waits").onclick = () => drawHours().catch(() => {});
const flipSound = () => $("#sound").textContent = sound.toggle() ? "Turn sound off" : "Turn sound on"; $("#sound").onclick = flipSound;
$("#postcard").onclick = () => postcard().catch(() => {});
$("#walkabout").onclick = () => drawOnFoot().catch(() => {});
$("#recentre").onclick = () => { followed = null; fitView(); };
begin().catch(() => { $("#weather").textContent = "The village is not answering. Is village.py running?"; });
