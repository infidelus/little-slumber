"""Welly wanging.

It's done on the green, and there isn't much to it. You take a wellington boot, and throw it as far as you can. Everybody gets three
goes, and only the best one counts.

There are two things to decide: how hard to throw it, and when to let go. Let go too early, and it goes along the ground. Too late, and it
goes straight up, or behind you. Every day there's a different welly, and a different wind. Some wellies slip in your hand when you pull
hard, so that you let go later than you meant to, and there's a point with all of them where pulling any harder only pulls you over.
That's what the practice throws are for. Nothing here is down to luck, and it doesn't matter how quick you are. If you throw it in just
the same way twice, then it lands in just the same place.
"""
import math
import random

from . import resident

DAY = 1440
PRACTICE, THROWS, RIVALS, NEED = 3, 3, 5, 3             # and how many wins there have to be for the star
HARDEST, LATEST = 10, 15
# What it's like: how well it flies, how many degrees it slips for each notch that you pull over four, how much the wind minds about it, and
# how hard you can pull before you start to go with it.
WELLIES = {
    "green": ("a green one, left foot, size nine", .95, 1.5, 1.0, 8, "It’s a perfectly ordinary welly. There’s nothing to blame."),
    "wet": ("a wet one", 1.08, 4.0, .8, 6, "It’s been in the pond, and it’s slippery. The harder you pull, the later it’ll leave your hand."),
    "child": ("a small red one, with a ladybird on it", .9, 0.0, 1.9, 7, "It’s very light. The wind can do what it likes with it."),
    "full": ("one with something in the toe", .72, 2.5, .3, 10, "Nobody’s looked to see what it is. It’s heavy, and the wind won’t bother with it."),
    "wader": ("a wader, all the way up to the thigh", .88, 3.0, 1.5, 7, "There’s a lot of it, and it flaps."),
    "sticky": ("one that’s been mended with tape", .88, -2.0, 1.0, 9, "The tape’s sticky. The harder you pull, the sooner it’s off."),
}
# How each sort of person goes about it: how good they are, and what it looked like.
STYLES = {
    "chatty": (.72, "{a} is still talking when it leaves the hand, and goes on until it lands."), "nosy": (.70, "{a} is watching how everybody else does it, and throws in the middle of doing so."), "kind": (.68, "{a} lets go gently, in case it hurts."),
    "grumpy": (.84, "{a} is thinking about somebody in particular."), "shy": (.66, "{a} waits until nobody’s looking, and then does it very well, or says so."), "proud": (.80, "{a} bows first."),
    "dreamy": (.62, "{a} forgets to let go for a bit."), "tidy": (.74, "{a} wipes it first, inside and out."), "daring": (.86, "{a} spins round twice, and everybody lies down."),
    "honest": (.75, "{a} says that it isn’t going to be a good one, and it’s {a} who’d know."), "early": (.76, "{a} has been practising since six."), "nightowl": (.67, "{a} has only just got up."),
}
# What happens to it, by how far it goes, in metres. The first one that it gets as far as, counting down.
LANDS = [
    (52, "It goes over the hedge. Somebody says “Oi!” a long way off."), (46, "It comes down by the far flag, and bounces. People make a noise that they don’t often make."), (40, "It lands in the long grass, where the good ones go."),
    (34, "A very decent throw. Somebody’s grandfather nods."), (27, "It lands on its sole, and stands there, as if it was waiting for somebody."), (20, "It lands on a picnic. There’s less picnic now."), (13, "Not far, but it was very straight."), (6, "It flops. The dog goes and gets it."), (0, "It’s landed on your other foot."),
]
ALONG = "It goes along the ground, and takes the top off a molehill."
UP = "It goes straight up. Everybody looks up, and then everybody runs."
BEHIND = ["It goes behind you, into the crowd, and somebody says thank you, because they’ve been looking for that.", "It goes behind you, and through the window of the tea tent. It was open.", "It goes behind you. The vicar catches it. Nobody had known that about the vicar."]
TOO_HARD = "You pulled so hard that you very nearly went with it."
STARRED = "{a} has won the welly wanging three times, and been asked to stop practising near the greenhouse."


def _book(village):
    return {**dict(number=0, day=-1, now=None, won=0, best=0.0), **(village.welly or {})}


def fly(welly, wind, hard, late):
    """How far it goes, in metres, which is less than nothing if it goes behind you. Also how steeply, and how long it's in the air."""
    _, flies, slip, minds, grip, _ = WELLIES[welly]
    angle = 5 + 7 * (late - 1) + slip * max(0, hard - 4)
    speed = (9 + 1.8 * min(hard, grip) - 1.5 * max(0, hard - grip)) * flies
    up = speed * math.sin(math.radians(angle))
    air = (up + math.sqrt(up * up + 2 * 9.8 * 1.6)) / 9.8                  # it starts from about as high as your shoulder
    return round(speed * math.cos(math.radians(angle)) * air + wind * minds * air * .5, 1), round(angle, 1), round(air, 2)


def furthest(welly, wind):
    return max(fly(welly, wind, hard, late)[0] for hard in range(1, HARDEST + 1) for late in range(1, LATEST + 1))


def _words(far, angle, dice):
    if far < 0:
        return dice.choice(BEHIND)
    if angle > 78:
        return UP
    if angle < 13 and far < 30:
        return ALONG
    return next(words for least, words in LANDS if far >= least)


def begin(village):
    book, day = _book(village), village.minute // DAY
    if book["day"] == day:
        raise ValueError("there’s only one a day. They’ve got to find the welly first")
    dice = random.Random(f"welly {village.seed} {book['number']}")
    welly = dice.choice([w for w in WELLIES if w != (book["now"] or {}).get("welly")])
    wind = dice.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])
    able = [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and p.age(village.today()) >= 10]
    best, rivals = furthest(welly, wind), []
    for p in dice.sample(able, min(RIVALS, len(able))):
        good, _ = STYLES[dice.choice(p.traits)]
        throws = [round(best * min(.95, max(.2, dice.gauss(good, .07))), 1) for _ in range(THROWS)]
        if dice.random() < .2:
            throws[dice.randrange(THROWS)] = -round(dice.uniform(1, 9), 1)
        rivals.append(dict(id=p.id, first=p.first, name=p.name, throws=throws, style=dice.choice(p.traits)))
    village.welly = dict(book, number=book["number"] + 1, day=day, now=dict(number=book["number"], welly=welly, wind=wind, rivals=rivals, throws=[], over=False))


def throw(village, number, turn, hard, late):
    book = _book(village)
    now = book["now"]
    if not now or now["over"] or type(number) is not int or number != now["number"] or type(turn) is not int or turn != len(now["throws"]):
        raise ValueError("that welly’s been thrown already")
    if type(hard) is not int or not 1 <= hard <= HARDEST or type(late) is not int or not 1 <= late <= LATEST:
        raise ValueError("nobody’s arm does that")
    far, angle, air = fly(now["welly"], now["wind"], hard, late)
    said = _words(far, angle, random.Random(f"landed {village.seed} {number} {turn}"))
    if hard > WELLIES[now["welly"]][4]:
        said = TOO_HARD + " " + said
    throws = [*now["throws"], dict(hard=hard, late=late, far=far, angle=angle, air=air, said=said)]
    over, won, best = len(throws) == PRACTICE + THROWS, book["won"], book["best"]
    if over:
        mine = max(t["far"] for t in throws[PRACTICE:])
        best = max(best, mine)
        if mine > 0 and all(mine > max(r["throws"]) for r in now["rivals"]):
            won += 1
            for r in now["rivals"]:
                p = village.people.get(r["id"])
                if p and p.alive and "grumpy" not in p.traits:
                    resident.noticed(village, p, 1, "{me} won the welly wanging, and was nice about it")
            if won == NEED:
                me = next((p for p in village.living() if p.you), None)
                village.tell(STARRED.format(a=me.first if me else "Somebody"), "village", 3, [me] if me else [])
    village.welly = dict(book, won=won, best=best, now=dict(now, throws=throws, over=over))


def tally(village):
    won = _book(village)["won"]
    return won, won >= NEED


def page(village):
    book = _book(village)
    now, day = book["now"], village.minute // DAY
    won, star = tally(village)
    if now:
        # The others take their turns after yours, so you don't know what you'll need until they've done it.
        real = max(0, len(now["throws"]) - PRACTICE)
        name, *_, about = WELLIES[now["welly"]]
        now = dict(number=now["number"], welly=now["welly"], length=math.ceil(furthest(now["welly"], 4) / 10) * 10, name=name, about=about, wind=now["wind"], throws=now["throws"], over=now["over"], real=real,
                   rivals=[dict(id=r["id"], first=r["first"], name=r["name"], throws=r["throws"][:real], said=STYLES[r["style"]][1].format(a=r["first"])) for r in now["rivals"]])
    return dict(now=now, fresh=book["day"] != day, won=won, star=star, need=NEED, best=book["best"], practice=PRACTICE, goes=THROWS, hardest=HARDEST, latest=LATEST)
