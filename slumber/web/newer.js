/* A newer version of the program. Nobody is asked anything until you press the button. slumber/update.py does the work. */
"use strict";

const NEWER_KEY = "slumber-changed-over";
/* Whether the page has just been opened again because the program was changed. It is only said once. */
function changedOver() { try { return sessionStorage.getItem(NEWER_KEY); } catch { return null; } }

async function drawNewer(said = "") {
  const d = await get("update"), entering = tab !== "newer"; tab = "newer"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const made = (day) => new Date(`${day}T12:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }), was = changedOver(); try { sessionStorage.removeItem(NEWER_KEY); } catch { /* It will say so twice. */ }
  const send = async (body) => { const got = await post("update", body).catch(() => ({ ok: false, said: "The village isn’t answering. Is it still running?" })); if (tab === "newer") await drawNewer(got.ok ? "" : got.said); };
  const button = (label, body, plain) => el("button", { className: `action${plain ? " plain" : ""}`, onclick: (e) => { e.target.disabled = true; send(body); } }, label), f = d.found, news = f && f.news.length ? el("ul", {}, f.news.map(line => el("li", {}, line))) : null, busy = Boolean(d.doing);
  const doing = { look: "Asking GitHub…", get: "Getting it, and trying it on a copy of your village. This can take a minute…", back: "Changing back, and trying it on a copy of your village…", restart: "Starting again. This page will come back by itself…" }[d.doing];
  const box = el("input", { type: "checkbox", checked: d.by_itself, onchange: () => { box.disabled = true; send({ do: "by itself", yes: box.checked }); } });
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "A newer version"),
    was ? el("p", { className: "answer", role: "status" }, was === "back" ? "Done. This is the version that you had before, and your village is just as you left it." : "Done. This is the new version, and your village is just as you left it.") : null,
    was === "get" ? el("div", { className: "row" }, el("button", { className: "action", onclick: () => drawBoard() }, "See what’s on the noticeboard")) : null,
    said || d.said ? el("p", { className: "answer", role: "status" }, said || d.said, d.said && !said ? " Nothing has been changed." : "") : null,
    was ? null : el("p", {}, "Little Slumber gets added to now and then. ", el("b", {}, "Nothing changes unless you say so."), " If you like the one that you’ve got, keep it."), el("p", { className: "quiet" }, `Yours is version ${d.number}${d.made ? `, from ${made(d.made)}` : ""}.`),
    busy ? el("p", { className: "answer", role: "status" }, doing) : null,
    !busy && f && !f.version ? el("p", { className: "answer", role: "status" }, "You have the newest version already.") : null,
    !busy && f && f.version ? [el("h3", { className: "gap" }, f.known ? `There is a newer one${f.number && f.number !== d.number ? `: version ${f.number}` : ""}. This is what’s new` : "There may be a newer one. These are the latest things in it"), news, f.more ? el("p", {}, `And ${f.more} more.`) : null,
      d.able ? [el("p", {}, "Your villages and my_village.py will stay as they are. The new version is tried on a copy of your village first, and if it doesn’t work, you keep the one that you have."), d.git ? null : el("p", { className: "quiet" }, "The version that you have now is kept in a folder called old-version, so that you can go back to it. If you have changed any of the other files yourself, your changes will be in there."),
        el("div", { className: "row gap" }, button("Update now", { do: "get", version: f.version }), el("button", { className: "action plain", onclick: goBack }, "Keep the one I’ve got"), el("button", { className: "link", onclick: (e) => { e.target.disabled = true; send({ do: "look" }); } }, "Look again"))] : el("p", {}, "To get it, stop the village, and type this in its folder: ", el("code", {}, "python3 village.py --update"))] : null,
    !busy && !(f && f.version) ? el("div", { className: "row gap" }, button(f ? "Look again" : "Look for a newer version", { do: "look" }, Boolean(was))) : null, !busy && !f ? el("p", { className: "quiet" }, "This asks GitHub, where the program is kept. It doesn’t send anything about you or your village.") : null,
    !busy && d.back && d.able ? [el("h3", { className: "gap" }, "The version before"), el("p", {}, `You still have the version that you had before this one${d.before ? `, which is from ${made(d.before)}` : ""}. Your village will come with you, but anything that only the newer version knows about, such as how you did in a new game, will be forgotten.`), el("div", { className: "row" }, button("Go back to it", { do: "back" }, true))] : null,
    !busy ? el("label", { className: "byitself" }, box, el("span", {}, "Look for me, when the village starts and once a day. It will say so on the News page if there is one, and it still won’t change anything.")) : null,
    !busy && !(f && f.version) && d.whats_in.length ? [el("h3", { className: "gap" }, `What’s new in version ${d.number}`), el("ul", {}, d.whats_in.map(line => el("li", {}, line)))] : null,
    !busy ? [el("h3", { className: "gap" }, "If something goes wrong"), el("p", {}, "Say this when you tell somebody about it. It saves a lot of questions."), el("p", { className: "answer" }, d.about)] : null);
  if (busy) waitForIt(d);
}

/* Keep asking until it's done. While the program is starting again there is nobody to ask, so be patient. */
let waitingForIt = false;
async function waitForIt(d) {
  if (waitingForIt) return; waitingForIt = true; const began = Date.now(); let now = d, quiet = 0, last = d.doing;
  while (true) {
    await new Promise(done => setTimeout(done, 600)); const got = await get("update").catch(() => null);
    // An older version may never have heard of this page. If the village answers and this doesn't, it has been changed over.
    if (!got && await get("world").catch(() => null)) return location.reload();
    if (!got) { if (++quiet === 75 && tab === "newer") { waitingForIt = false; return fill(el("h2", { className: "gap" }, "A newer version"), el("p", { className: "answer", role: "status" }, "The village hasn’t come back. Look in the terminal where it was running, and start it again from there with python3 village.py. Your village is safe.")); } continue; }
    quiet = 0; if (got.started !== d.started) { try { sessionStorage.setItem(NEWER_KEY, last === "back" ? "back" : "get"); } catch { /* It just won't say so. */ } return location.reload(); }
    if (got.doing && got.doing !== "restart") last = got.doing; now = got; if (!now.doing) break; if (Date.now() - began > 9e5) break;
  }
  waitingForIt = false; if (tab === "newer") await drawNewer().catch(() => {});
}
