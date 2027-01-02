"""The suggestion box.

People put slips in a box by the shop door, and every one of them wants a day: a day when everybody has a moustache, or a day for balloons.
You choose one, and it's today. Whoever asked for it starts. Nearly everybody else would join in, but nobody wants to be first, so each
of them is waiting for one particular person, who's somebody that they really do get on with. There are a few who won't at any price.

You can talk three people into it. After that it's up to their friends, and their friends' friends. It's all over by midnight.
"""
import random
from itertools import combinations

from . import resident

DAY = 1440
GOES, STAR, YOUNGEST, FRIENDS, OFFERED, KEPT = 3, 3, 5, 3, 3, 5

# What it's called, what everybody has, what it says on the slip, who won't, and why they won't.
DAYS = {
    "moustache": ("Moustache Day", "a moustache", "Everybody ought to have a moustache for one day, and that includes the people who’ve got one.", "tidy", "It’ll get in the soup."),
    "balloon": ("Balloon Day", "a balloon", "I had a balloon when I was four, and nothing has been as good since.", "grumpy", "And when they all go bang?"),
    "crown": ("Crown Day", "a crown", "Why’s it always the same family? We should all have a go.", "shy", "People would look."),
    "wizard": ("Wizard Day", "a wizard’s hat", "You’d only need a hat. Most of it is in the hat.", "honest", "I’m not a wizard."),
    "nose": ("Clown Day", "a red nose", "I’ve got forty red noses in the loft. Please don’t ask.", "proud", "I have been complimented on this nose."),
    "flower": ("Sunflower Day", "a sunflower to go on your head", "Bees have a hard life. It would cheer them up.", "nightowl", "It’ll be dark when I get up."),
    "glasses": ("Enormous Glasses Day", "enormous glasses", "We might all see each other’s point of view.", "daring", "Couldn’t we do something with a cliff?"),
    "umbrella": ("Umbrellas Up Day", "an umbrella", "Umbrellas up, all day, indoors as well. Somebody has to stand up to the weather.", "early", "I’ve been out already. It’s dry."),
}
NEWS = "It’s {day} in {village}, because {who} put it in the suggestion box. Nobody has been told when to stop."
DONE = ["{many} people out of {all} joined in with {day}. {who}, who thought of it, has had to sit down.", "{day} got to {many} people out of {all}. The other {rest} say that they were busy."]
STARRED = "That’s three days that couldn’t have gone better. Somebody has put a slip in the box that only says “More.”"


def _book(village):
    return {**dict(now=None, past=[], full=0), **(village.sillydays or {})}


def _able(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and p.age(today) >= YOUNGEST]


def _today(village, book):
    return book["now"] if book["now"] and book["now"]["day"] == village.minute // DAY else None


def _offer(village, book):
    """Today's three slips, and who wrote them. Nobody asks for a day that they wouldn't join in with."""
    dice, people = random.Random(f"suggestions {village.seed} {village.minute // DAY}"), _able(village)
    had = [one["kind"] for one in book["past"][-2:] + [book["now"] or {}] if one]
    offers, used = [], set()
    for kind in dice.sample([k for k in DAYS if k not in had], OFFERED):
        who = [p for p in people if p.id not in used and DAYS[kind][3] not in p.traits]
        if who:
            offers.append((kind, dice.choice(who).id))
            used.add(offers[-1][1])
    return offers


def spread(follows, joined):
    """Everybody who'd join in, in the order that they'd do it, once these people have."""
    order = list(joined)
    for one in order:                                       # it gets longer as it goes along
        order += [p for p in sorted(follows) if follows[p] == one and p not in order]
    return order


def most(follows, author, goes=GOES):
    """The most people that there could be, with this many of them talked into it."""
    everybody = sorted(follows)
    place = {p: 1 << n for n, p in enumerate(everybody)}
    start = sum(place[p] for p in spread(follows, [author]))
    each = {sum(place[q] for q in spread(follows, [p])) | start for p in everybody}
    # Nobody is worth asking if there's somebody else who'd bring all the same people, and more.
    each = sorted(one for one in each if not any(one != other and one & other == one for other in each))
    if len(each) <= goes:
        whole = start
        for one in each:
            whole |= one
        return bin(whole).count("1")
    best = 0
    for some in combinations(each, goes):
        whole = start
        for one in some:
            whole |= one
        best = max(best, bin(whole).count("1"))
    return best


def choose(village, kind):
    book = _book(village)
    if _today(village, book):
        raise ValueError("you’ve already had one today. They’ve only got so many pockets")
    author = dict(_offer(village, book)).get(kind) if type(kind) is str else None
    if not author:
        raise ValueError("there isn’t a slip that says that")
    day, people = village.minute // DAY, _able(village)
    dice = random.Random(f"waiting for {village.seed} {day} {kind}")
    never = [p.id for p in people if DAYS[kind][3] in p.traits]
    follows = {}
    for p in people:
        friends = sorted((q for q in people if q is not p), key=lambda q: (-p.relations.get(q.id, 0), q.id))[:FRIENDS]
        if p.id not in never and friends:
            follows[p.id] = dice.choice(friends).id
    now = dict(day=day, kind=kind, author=author, never=never, follows=follows, joined=spread(follows, [author]), asked=[], best=most(follows, author), names={p.id: p.first for p in people})
    _cheer(village, now["joined"])
    who = village.people[author]
    resident.noticed(village, who, 4, "{me} picked my slip out of the suggestion box")
    village.tell(NEWS.format(day=DAYS[kind][0], village=village.names["village"], who=who.name), "village", 2, [who])
    village.sillydays = dict(book, now=now, past=[*book["past"], *([_short(book["now"])] if book["now"] else [])][-KEPT:])


def _short(now):
    return dict(kind=now["kind"], author=now["author"], first=now["names"][now["author"]], many=len(now["joined"]), all=len(now["names"]), best=now["best"], asked=len(now["asked"]))


def _cheer(village, ids):
    for i in ids:
        if i in village.people:
            village.people[i].mood = min(100, village.people[i].mood + 3)


def persuade(village, who):
    """Talk one person into it, whoever they were waiting for."""
    book = _book(village)
    now = _today(village, book)
    if not now:
        raise ValueError("it’s all over, and it’s just an ordinary day")
    if len(now["asked"]) >= GOES:
        raise ValueError("you’ve talked as many people into it as you can")
    if type(who) is not str or who not in now["names"]:
        raise ValueError("there’s nobody like that here")
    if who in now["never"]:
        raise ValueError(f"{now['names'][who]} won’t, and that’s that")
    if who in now["joined"]:
        raise ValueError(f"{now['names'][who]} has already joined in")
    joined = spread(now["follows"], [*now["joined"], who])
    new = joined[len(now["joined"]):]
    _cheer(village, new)
    now = dict(now, joined=joined, asked=[*now["asked"], who])
    full = book["full"]
    if len(now["asked"]) == GOES or len(joined) == len(now["names"]) - len(now["never"]):
        author, everybody = village.people.get(now["author"]), len(now["names"])
        text = random.Random(f"silly news {village.seed} {now['day']}").choice(DONE)
        village.tell(text.format(day=DAYS[now["kind"]][0], many=len(joined), all=everybody, rest=everybody - len(joined), who=now["names"][now["author"]]), "village", 2, [author] if author else [])
        if len(joined) >= now["best"]:
            full += 1
            if full == STAR:
                village.tell(STARRED, "village", 3, [])
    village.sillydays = dict(book, now=now, full=full)
    return new


def on_the_map(village):
    """What everybody's wearing today, and who's wearing it."""
    now = _today(village, _book(village)) if village.sillydays else None
    return dict(kind=now["kind"], who=now["joined"]) if now else None


def tally(village):
    full = _book(village)["full"]
    return full, full >= STAR


def page(village):
    book, people = _book(village), village.people
    now = _today(village, book)

    def about(kind):
        name, thing, says, trait, why = DAYS[kind]
        return dict(kind=kind, name=name, thing=thing, says=says, trait=trait, why=why)

    past = [_short(book["now"])] if book["now"] and not now else []
    found = dict(full=book["full"], star=book["full"] >= STAR, need=STAR, goes=GOES, past=[dict(one, name=DAYS[one["kind"]][0]) for one in past + book["past"][::-1]], now=None, offers=[])
    if not now:
        return dict(found, offers=[dict(about(kind), id=who, first=people[who].first, name_of=people[who].name) for kind, who in _offer(village, book)])
    left = GOES - len(now["asked"])
    over = not left or len(now["joined"]) == len(now["names"]) - len(now["never"])
    return dict(found, now=dict(about(now["kind"]), author=now["author"], left=left, over=over, best=now["best"] if over else None, asked=now["asked"], joined=now["joined"],
                                people=sorted((dict(id=i, first=first, name=people[i].name if i in people else first, never=i in now["never"], after=now["follows"].get(i)) for i, first in now["names"].items()), key=lambda p: (p["first"], p["id"]))))
