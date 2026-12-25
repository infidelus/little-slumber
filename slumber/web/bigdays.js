/* The days that are worth starting a new village for, and when each of them is. */
"use strict";

/* The first such weekday (Sunday is 0) on or after a day of the year, and then so many days after that. */
function weekdayFrom(year, month, day, weekday, later = 0) { const d = new Date(Date.UTC(year, month - 1, day)); d.setUTCDate(day + (weekday - d.getUTCDay() + 7) % 7 + later); return d.toISOString().slice(0, 10); }

/* What to call it, the date, the hour, the card on the noticeboard that it belongs to, and what else to ask for. */
function bigDays() {
  const year = Number(state.date.split(" ").pop()), easter = (days) => new Date(Date.parse(state.easter) + days * 864e5).toISOString().slice(0, 10);
  return [
    ["Twelfth Night, at dusk", `${year + 1}-01-05`, 16, "wassail"],
    ["A winter evening, just before the lights go out", `${year + 1}-02-01`, 18.75, "powercut", "dark"],
    ["Pancake Day, before the race", easter(-47), 10, "pancakes"],
    ["March, with a tune going round", `${year}-03-11`, 10, "tune"],
    ["Easter Sunday, before the egg hunt", state.easter, 9, "eggs"],
    ["The morning that the pig gets out", `${year}-04-01`, 7.1, "", "pig"],
    ["The jumble sale, as the doors open", weekdayFrom(year, 4, 24, 6), 13.9, "jumble"],
    ["May Day morning", `${year}-05-01`, 9, "maypole"],
    ["Ascension Day, with sticks", easter(39), 9.9, "bounds"],
    ["June, with nine days until the judge comes", weekdayFrom(year, 6, 8, 3, -9), 9, "bestkept"],
    ["School sports day, before the whistle", weekdayFrom(year, 6, 8, 4), 13.4, "sportsday"],
    ["A wedding, with three days to get ready", weekdayFrom(year, 7, 8, 6, -24), 9, "", "wedding"],
    ["The day of the Village Fete", weekdayFrom(year, 7, 8, 6), 12, "fete"],
    ["A Sunday, with the band on the green", weekdayFrom(year, 7, 8, 6, 1), 14.5, ""],
    ["Two days before the raft race", weekdayFrom(year, 7, 25, 6, -2), 9, "raft"],
    ["Scarecrow week, on the Monday", weekdayFrom(year, 8, 8, 1), 8.2, "scarecrows"],
    ["The seaside outing, as the coach fills up", weekdayFrom(year, 8, 25, 1), 8.7, "seaside"],
    ["Autumn, with something out there in the dark", `${year}-10-03`, 17, "beast"],
    ["October, five days before the bake-off", weekdayFrom(year, 10, 8, 6, -5), 8, "bakeoff"],
    ["Hallowe'en, as it gets dark", `${year}-10-31`, 17.5, "callers"],
    ["Penny for the guy", `${year}-10-29`, 9, "bonfire"],
    ["The day the river comes up", `${year}-11-01`, 8.2, "flood", "flood"],
    ["Bonfire Night", `${year}-11-05`, 16, ""],
    ["Carols on the green", `${year}-12-23`, 17.75, ""],
    ["Christmas Eve", `${year}-12-24`, 16, ""],
    ["Christmas Day, as dinner is served", `${year}-12-25`, 12.75, ""],
    ["Boxing Day, before the football", `${year}-12-26`, 10, "football"],
    ["The night of the pantomime", `${year}-12-29`, 18.25, "panto"],
    ["New Year's Eve, just before midnight", `${year}-12-31`, 23.6, ""],
  ];
}

/* Put this village away, and begin another. */
async function foundVillage(date, hour, extra) {
  const box = $("#welcome"); box.replaceChildren(el("h2", {}, "Finding a valley...")); if (!box.open) box.showModal();
  try { await post("new", { date, hour, ...(extra ? { [extra]: true } : {}) }); location.reload(); } catch { box.close(); }
}

function newVillage() {
  const box = $("#welcome"), days = bigDays(), other = el("input", { type: "date", required: true, min: "1950-01-01", max: "2150-12-31", "aria-label": "Any other day" });
  // By season, and in the order that they happen, beginning with whatever season it is there now.
  const seasons = ["Winter", "Spring", "Summer", "Autumn"], seasonOf = (date) => Math.floor(Number(date.slice(5, 7)) % 12 / 3), when = (date) => (Number(date.slice(5, 7)) % 12) * 31 + Number(date.slice(8, 10)), nowThere = seasonOf(new Date(`${state.date.replace(/^\w+ /, "")} UTC`).toISOString());
  const inOrder = seasons.map((_, i) => (i + nowThere) % 4).map(n => [seasons[n], days.filter(d => seasonOf(d[1]) === n).sort((a, b) => when(a[1]) - when(b[1]) || a[2] - b[2])]);
  box.replaceChildren(el("h2", {}, "Found a new village"), el("p", {}, `${world.names.village} will be put away safely, and you can go back to it whenever you like, from the bottom of the News page.`),
    el("p", { className: "quiet" }, "When should the new one begin?"),
    el("div", { className: "line" }, el("button", { className: "link", onclick: () => foundVillage() }, "Today, whatever today is")),
    el("div", { className: "line row" }, other, el("button", { className: "link", onclick: () => other.reportValidity() && foundVillage(other.value) }, "Begin on this day")),
    ...inOrder.flatMap(([season, list]) => [el("h3", {}, season), ...list.map(([label, date, hour, , extra]) => el("div", { className: "line dated" }, el("button", { className: "link", onclick: () => foundVillage(date, hour, extra) }, label), el("span", { className: "quiet" }, ["pig", "dark", "flood"].includes(extra) ? "" : new Date(date).toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" }))))]),
    el("button", { className: "action plain", onclick: () => box.close() }, "Stay here"));
  box.showModal(); box.scrollTop = 0;
}

/* At the bottom of a page about something that is months away. */
function cannotWait(key, date) {
  const day = bigDays().find(d => d[3] === key); if (!day) return null;
  return el("div", { className: "cannotwait" }, el("h3", {}, "If you can’t wait"), el("p", {}, /^One /.test(date) ? `It comes round ${date.replace("One", "one")}. ` : `The next one is on ${date}. `, `You could begin another village just in time for it. ${world.names.village} would be put away safely, and you can come back to it from the bottom of the News page.`), el("button", { className: "action", onclick: () => foundVillage(day[1], day[2], day[4]) }, "Begin another village"));
}
