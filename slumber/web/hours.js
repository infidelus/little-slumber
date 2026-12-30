/* How quickly time passes. While you are in the middle of something the clock waits, and while you are not looking it goes gently. See slumber/hours.py. */
"use strict";

/* The things to do that don't need the clock. The stars, the I-Spy book and the end of the rainbow aren't here, because it is the time going by that makes them what they are. */
const TAKE_YOUR_TIME = new Set(["lostproperty", "lardycake", "nicknames", "ferry", "tangram", "auction", "kaleidoscope", "ghostwalk", "bingo", "aeroplane", "foldedpaper", "wordsearch", "flickbook", "modelvillage", "clocks", "hideseek", "schoolphoto", "owls", "birdtable", "benches", "marbles", "library", "ancestors", "roast", "poster", "barndance", "locks", "sampler", "problems", "handbells", "quilt", "balloon", "bowls", "carpark", "fences", "asking", "bakeoff", "band", "batting", "bells", "bounds", "breakfast", "chorus", "company", "conkers", "cottage", "counter", "crib", "crossword", "darts", "desk", "dominoes", "drawing", "dreams", "dresser", "eggs", "exchange", "fishing", "flags", "flood", "fog", "football", "garden", "guessing", "hapenny", "hopes", "jigsaw", "jumble", "knitting", "lambs", "leaks", "letters", "marking", "marsh", "maypole", "milk", "mole", "morris", "pancakes", "passage", "patience", "presents", "pulpit", "quiz", "railway", "resolutions", "ride", "scarecrows", "skittles", "snails", "snowman", "sportsday", "sticks", "supper", "sweeping", "tin", "training", "villagesign", "golf", "pottery", "swaps", "maze", "robot", "paperround", "conjuror", "foxgeese", "adventure", "basic", "papercraft", "treasure", "tune", "valentines", "walling", "washing", "wassail", "window"]);
const whoAsks = Math.random().toString(36).slice(2, 12);
let letItRun = "";
/* There has to be something there to press, besides Back, and an offer of a nap, or of something else to do. A page that only says to come back at nine o'clock would wait for ever. */
const somethingToDo = () => [...content.querySelectorAll('button, input, textarea, select, canvas[tabindex="0"]')].some(one => one !== content.firstElementChild && !one.closest(".cannotwait, .meanwhile"));
const inTheMiddle = () => { if (letItRun !== tab) letItRun = ""; return !letItRun && !chosen && TAKE_YOUR_TIME.has(tab) && somethingToDo(); };
const howIAm = () => `&who=${whoAsks}${document.hidden ? "&away=1" : inTheMiddle() ? "&busy=1" : ""}`;
/* Say so straight away, because a browser hardly ever wakes up a page that nobody can see. */
document.addEventListener("visibilitychange", () => { if (world) fetch(`/api/state?since=${lastLine}${howIAm()}`, { keepalive: true }).catch(() => {}); });
/* Pressing one of the speeds means it, whatever you are in the middle of. */
function chooseSpeed(speed) { letItRun = speed ? tab : ""; return post("speed", { speed }).catch(() => {}); }

async function drawHours(said = "") {
  const d = await get("hours"), entering = tab !== "hours"; tab = "hours"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const send = async (change, id) => { const got = await post("hours", { stroll: d.stroll, away: d.away, waits: d.waits, ...change }).catch(() => ({ ok: false, said: "The village isn’t answering. Is it still running?" })); if (tab !== "hours") return; await drawHours(got.said); const box = document.getElementById(id); if (box) box.focus({ preventScroll: true }); };
  const pick = (name, title, about, options) => el("fieldset", { className: "timing" }, el("legend", {}, title), about ? el("p", { className: "quiet" }, about) : null, options.map(([value, text]) => { const id = `${name}-${value}`; return el("label", { className: "byitself" }, el("input", { type: "radio", id, name, checked: d[name] === value, onchange: () => send({ [name]: value }, id) }), el("span", {}, text)); }));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "How time passes"), el("p", { className: "answer", role: "status", hidden: !said }, said),
    pick("waits", "While you’re in the middle of something", "This is for the games and the puzzles, and anything that you’re making or writing. The clock starts again when you leave the page, or if you press one of the speeds.", [[true, "The clock waits for you"], [false, "It carries on"]]),
    pick("stroll", "While you’re watching", "This is how long a day takes at a Stroll. A Trot and a Gallop are always the same.", [[12, "12 minutes"], [24, "24 minutes"], [48, "48 minutes"]]),
    pick("away", "While you’re not looking", "This is for when the browser is closed, or you’re looking at something else, or the village isn’t running at all. If you’ve pressed Pause, it stays paused for as long as the village is running.", [["hour", "A day goes by every hour"], ["quarter", "A day goes by every six hours"], ["day", "A day goes by every day, the same as yours"], ["never", "Nothing happens until you come back"]]));
}
