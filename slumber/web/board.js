/* The noticeboard outside the shop: everything that there is to do, what it is, and whether you have tried it. */

/* The word in front is what each page calls itself, which is how the board knows where you have been. */
const NOTICES = [
  ["Things to do", [
    ["stars", "The night sky", "Join up the stars, and earn the telescope.", () => drawStars()],
    ["supper", "The seating plan", "Ten people, one long table, and a lot of history.", () => drawSupper()],
    ["breakfast", "The wedding breakfast", "Seats, a cake and a speech. If nobody is getting married, just the cake.", () => drawBreakfast()],
    ["treasure", "The treasure map", "It was behind a picture in the museum. You will need a spade.", () => drawTreasure()],
    ["drawing", "The drawing class", "Draw somebody from the village. Then work out who drew the others.", () => drawDrawing()],
    ["band", "The village band", "Write a tune. Five people will play it.", () => drawBand()],
    ["desk", "The editor’s desk", "From Thursday until Saturday, somebody has to choose the front page.", () => drawDesk()],
    ["crossword", "The crossword", "A new one every week, and some of it is about the village.", () => drawCrossword()],
    ["darts", "Darts in the pub", "Down from 301. Mind the clock.", () => drawDarts()],
    ["dominoes", "Dominoes in the pub", "Fives and threes, against whoever is in. Watch the pegs.", () => drawDominoes()],
    ["crib", "Cribbage in the pub", "Once round the board, and somebody will always tell you what to throw.", () => drawCrib()],
    ["counter", "Mind the shop", "Work out what people have come in for. They won't remember.", () => drawCounter()],
    ["asking", "Asking the way", "Three lost drivers a day. They will do exactly what you say.", () => drawAsking()],
    ["sheep", "The sheepdog", "Seven sheep, one pen and two minutes. One of the sheep has ideas.", () => drawSheepdog()],
    ["walling", "The gap in the wall", "A heap of stones, and no cement. They did all fit once.", () => drawWalling()],
    ["marsh", "Across the marsh", "Find the way over without losing a boot.", () => drawMarsh()],
    ["allotments", "The allotments", "Grow something enormous, and have it weighed.", () => drawAllotments()],
    ["council", "The parish council", "Lean on people before the vote. It gets built if you win.", () => drawCouncil()],
    ["fishing", "Fish from the bridge", "Wait for the float to go under. Not everything is a fish.", () => drawFishing()],
    ["bells", "The bell tower", "There is a spare rope, and it has your name on it.", () => drawBells()],
    ["jigsaw", "The jigsaw in the pub", "It is the village, in bits. Other people have been at it.", () => drawJigsaw()],
    ["quiz", "The quiz", "Every question is about the people who live here.", () => drawQuiz()],
    ["you", "Move in yourself", "Take a cottage, get a dog, and be talked about.", () => drawYou()],
  ]],
  ["Things to read, or overhear", [
    ["wireless", "The wireless", "Turn the dial. There are things on it that aren't marked.", () => drawWireless()],
    ["horoscope", "Your stars", "They come true, unless you interfere.", () => drawHoroscope()],
    ["hopes", "The jar in the porch", "Wishes that nobody has signed. You could see to one.", () => drawHopes()],
    ["letters", "The post", "People here will write to you, and they like an answer.", () => drawLetters()],
    ["listening", "Listen in", "Stand near two people, and look at a tree.", () => drawListening()],
    ["diaries", "Other people's diaries", "You know that you shouldn't.", () => drawDiaries()],
    ["museum", "The museum", "One cabinet. All of it was found in the village.", () => drawMuseum()],
    ["churchyard", "The churchyard", "Everybody who was here before, and what became of them.", () => drawChurchyard()],
    ["visits", "Other people's villages", "Twin with a friend's village, and swap visitors.", () => drawVisits()],
  ]],
  ["Things to look up", [
    ["pig", "The prize pig", "She has a sty of her own, and doesn't always stay in it.", () => drawPigPage()],
    ["album", "The photograph album", "Weddings, babies, and somebody's thumb.", () => drawAlbum()],
    ["map", "A map to keep", "To print, and put on the wall.", () => openWallMap()],
    ["league", "The league", "How the football or the cricket is going, and who to blame.", () => drawLeague()],
    ["notebook", "Nature notebook", "Everything with fur, feathers or fins that has been seen.", () => drawNotebook()],
    ["register", "Parish register", "Who has arrived, who has married, and who has gone.", () => drawRegister()],
    ["cats", "The cats", "Where they really have their dinner, and how often.", () => drawCats()],
    ["annual", "The year", "What happened, month by month, with prizes.", () => drawAnnual()],
  ]],
];
/* What only happens once a year. The dates come from yearahead.py, and so does the order. */
const ANNUALS = [
  ["wassail", "The Twelfth Night wassail", "Sing to three apple trees. One of them prefers to be threatened.", () => drawWassail()],
  ["pancakes", "The Pancake Race", "There is a spare frying pan.", () => drawPancakes()],
  ["eggs", "The Easter egg hunt", "Twelve eggs, twelve clues, and some very quick children.", () => drawEggs()],
  ["maypole", "The maypole", "Decide who holds which ribbon, and see what comes of it.", () => drawMaypole()],
  ["bestkept", "The Best Kept Village", "Nine days to get ready, and then somebody comes with a clipboard.", () => drawBestKept()],
  ["fete", "The Village Fete", "Coconuts, a cake to guess the weight of, and a dog show.", () => drawFete()],
  ["callers", "Hallowe'en, at your front door", "Eight people, dressed as something else, who can't keep quiet.", () => drawCallers()],
  ["bonfire", "The guy, and the fireworks", "Make him look like somebody. You light the fireworks yourself.", () => drawBonfire()],
  ["powercut", "The night the lights go out", "Candles, a story, and a man on the telephone who needs some help.", () => drawPowercut()],
  ["football", "The Boxing Day football", "Everybody is too full to take the penalties, so you do.", () => drawFootball()],
  ["panto", "The pantomime", "The village has cast it badly. You may put that right.", () => drawPanto()],
  ["scarecrows", "Scarecrow week", "Seven scarecrows. None of them is meant to be anybody, and they all are.", () => drawScarecrows()],
  ["bounds", "Beating the bounds", "Everybody walks round the edge of the parish and hits it with sticks.", () => drawBounds()],
  ["jumble", "The jumble sale", "Nearly everything on the stall was once a present from somebody in the room.", () => drawJumble()],
  ["sportsday", "School sports day", "Somebody has to hold the tape, and say who won.", () => drawSportsDay()],
  ["flood", "When the river comes up", "Three lanes, and only just enough sandbags.", () => drawFlood()],
  ["bakeoff", "The bake-off", "Four practice cakes, and a recipe that somebody has spilt something on.", () => drawBakeoff()],
];
const noticed = (() => { try { const was = JSON.parse(localStorage.getItem("noticeboard")); return { tried: new Set(was.tried), lately: was.lately.slice(0, 4) }; } catch { return { tried: new Set(), lately: [] }; } })();
let fromTheBoard = false;          // which way Back goes

const everyNotice = () => NOTICES.flatMap(([, list]) => list), notTried = () => everyNotice().filter(([key]) => !noticed.tried.has(key));
const anyNotice = (key) => [...everyNotice(), ...ANNUALS].find(n => n[0] === key);
/* The name on the card, for the few that change. */
const noticeName = ([key, name]) => key === "you" && state.you ? "Your life here" : key === "letters" && state.post ? `The post (${state.post} new)` : key === "churchyard" && state.haunted ? "The churchyard is restless" : name;

/* Called whenever a page is open. Nothing leaves your own browser. */
function beenTo(key) {
  if (!anyNotice(key) || noticed.lately[0] === key && noticed.tried.has(key)) return;
  noticed.tried.add(key); noticed.lately = [key, ...noticed.lately.filter(k => k !== key)].slice(0, 4);
  try { localStorage.setItem("noticeboard", JSON.stringify({ tried: [...noticed.tried], lately: noticed.lately })); } catch { /* it will have to rely on its memory */ }
}
setInterval(() => { if (!chosen) beenTo(tab); }, 1000);

/* Where the Back at the top of a page goes. */
function goBack() { if (fromTheBoard) drawBoard(true); else openTab("news"); }

/* Things that will not last, while there are any of them. */
const passing = () => [state.asking && ["Somebody is lost", () => drawAsking()], state.straw.length && ["Scarecrow week", () => drawScarecrows()], state.bounds && ["Beating the bounds", () => drawBounds()], state.jumble && ["The jumble sale", () => drawJumble()], state.sportsday && ["School sports day", () => drawSportsDay()], state.flood.on && ["The river is coming up", () => drawFlood()], state.treasure.on && ["A treasure map", () => drawTreasure()], state.baking && ["The bake-off", () => drawBakeoff()], state.pig.out && [`${state.pig.name} the pig has got out`, () => drawPigPage()], (state.dark.out || state.dark.story || state.dark.past) && ["The night the lights went out", () => drawPowercut()], (state.tidy.on || state.tidy.plaque) && ["The Best Kept Village", () => drawBestKept()], state.wedding.name && [`The wedding of ${state.wedding.name}`, () => drawBreakfast()], state.callers && ["Hallowe'en, at your front door", () => drawCallers()], state.concert && [state.concert.on ? "The band is on the green" : "The band on the green", () => drawConcert()], state.mayday && ["The maypole", () => drawMaypole()], state.guy && ["The guy, and the fireworks", () => drawBonfire()], state.panto && [state.panto === "on" ? "The pantomime has started" : "The pantomime", () => drawPanto()], state.presents && ["Under the tree", () => drawPresents()], state.wassail && ["The Twelfth Night wassail", () => drawWassail()],
  state.football && ["The Boxing Day football", () => drawFootball()], state.pancakes && ["The Pancake Race", () => drawPancakes()], state.eggs.length && ["The Easter egg hunt", () => drawEggs()], state.fete && ["The Village Fete", () => drawFete()], state.frozen && ["Skating", () => drawSkating()], state.snowman && ["The snowman", () => drawSnowman()]].filter(Boolean);

let boardWas = 0;                  // how far down it you were
async function drawBoard(back = false) {
  const { coming } = await get("yearahead").catch(() => ({ coming: [] }));
  if (tab !== "board") { tab = "board"; chosen = null; } fromTheBoard = false;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const go = (key, open) => () => { boardWas = content.scrollTop; fromTheBoard = true; if (key) beenTo(key); Promise.resolve(open()).catch(() => {}); if (key === "map") drawBoard(true); }, left = notTried().length;
  const card = ([key, name, about, open], n) => { const fresh = !noticed.tried.has(key); return el("button", { className: `notice${fresh ? " fresh" : ""} lean${n % 5}`, onclick: go(key, open) }, el("b", {}, noticeName([key, name])), el("span", {}, about), fresh ? el("i", {}, "Not tried yet") : null); };
  const now = passing();
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "The noticeboard"), el("p", { className: "quiet" }, left === everyNotice().length ? "Everything that there is to do in the village. You can start anywhere, at any time of year, and nothing here can be broken. What only happens once a year is at the bottom, with a date on it." : left ? `Everything that there is to do in the village. What only happens once a year is at the bottom. There ${left === 1 ? "is one thing" : `are ${left} things`} that you haven't tried yet.` : "You have tried everything on here at least once. There is talk of a medal."),
    now.length ? [el("h3", {}, "Only for now"), el("div", { className: "cork" }, now.map(([name, open], n) => el("button", { className: `notice soon lean${n % 5}`, onclick: go("", open) }, el("b", {}, name))))] : null,
    NOTICES.map(([title, list]) => [el("h3", {}, title), el("div", { className: "cork" }, list.map(card))]),
    coming.length ? [el("h3", {}, "Once a year"), el("p", { className: "quiet" }, "The next one is first. If you can't wait, ", el("button", { className: "link", onclick: () => newVillage() }, "found a new village"), " on whichever day you like. This one will be kept for you."), el("div", { className: "cork" }, coming.map(({ key, date }, n) => { const it = anyNotice(key); return it && el("button", { className: `notice lean${n % 5}${date === "Today" ? " soon" : ""}`, onclick: go(key, it[3]) }, el("b", {}, it[1]), el("span", {}, it[2]), el("i", {}, date)); }).filter(Boolean))] : null);
  content.scrollTop = back === true ? boardWas : 0;
}
