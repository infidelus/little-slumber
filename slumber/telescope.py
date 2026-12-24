"""
The telescope.

Find five of the figures on the beer mats, and whoever drew them decides that you can be
trusted with it. Everything in it is where it really is and looks as it really does: the
Moon's craters, the phase of Venus, the tilt of Saturn's rings, and which side of Jupiter
its moons are on tonight. Galileo drew those moons every night for weeks, as a row of
dots, and that is how he found out what goes round what. There is a notebook, so that
you can do the same.

This says what there is to look at, and what somebody says about it. heavens.py does the
sums, and web/telescope.js draws the pictures.
"""
from . import heavens

FIRST = 5                      # how many figures you have to find before anybody lets you touch it
MOST_DRAWINGS = 40
LOW = 6                        # degrees up, or you are looking at somebody's chimney
LENT = "“You had better have a go of this,” says {first}, and goes to fetch the telescope."
MORE = "{first} has a telescope, but does not lend it to just anybody. Find {n} first."
ALL_SEEN = "{first} says that there is nothing left to show you, and that you had better start again from the Moon."

# What to look at: its key, its name, where it is (for those that stay put), and what is said about it.
THINGS = [
    ("moon", "The Moon", None, "Look along the edge of the shadow. It is early morning there, or else it is bedtime, and everything has a long shadow. When the Moon is full it is midday, and there is nothing like as much to see. Click on anything to find out what it is called."),
    ("venus", "Venus", None, "It has phases, like the Moon. Galileo noticed, and put it in a letter as an anagram, so that he could say afterwards that he had been first."),
    ("mars", "Mars", None, "It is a small orange dot. People have looked down telescopes at it and seen canals. They were joining up the dots, which you will understand."),
    ("jupiter", "Jupiter", None, "The little ones in a row are its moons. They will be somewhere else tomorrow. Draw them every night for a while and you can work out which is which, though it took Galileo two years to be sure."),
    ("saturn", "Saturn", None, "Yes. They are real. Everybody looks round the front of the telescope, to see whether somebody has stuck a picture on it."),
    ("albireo", "Albireo", (292.68, 27.96), "Without a telescope it is one star. It is an orange one and a blue one, and nobody is sure whether they are together or just happen to be standing next to each other."),
    ("mizar", "Mizar and Alcor", (201.1, 54.95), "Everybody knows that there are two of them. Look again at the brighter one. There are two of that as well."),
    ("orion", "The cloud in the Caretaker’s keys", (83.82, -5.39), "It is the Orion Nebula. New stars are being made in there, out of gas. The four in the middle have only just started, and are lighting up the rest of it."),
    ("cluster", "The ball of stars in Hercules", (250.42, 36.46), "There are several hundred thousand suns in it. In 1974 somebody sent it a message, by radio. It is 22,000 light years away, so there is no need to sit by the telephone."),
    ("ring", "The Ring Nebula", (283.4, 33.03), "It is what a star like the Sun leaves behind when it has finished. It looks exactly like a mint with a hole in it."),
    ("andromeda", "The Andromeda Galaxy", (10.68, 41.27), "It is disappointing. It is a smudge. But it is a smudge of a million million stars, and the light has been two and a half million years on the way, so it is only polite to look."),
    ("sun", "The Sun, on a piece of card", None, "Nobody ever looks at the Sun through a telescope. They would do it once. You point the telescope at it, stand well back, and hold a piece of card where your eye would go."),
]

# The Moon: the name, how far up from its middle, how far to the right, how many kilometres across, and what is said about it.
CRATERS = [
    ("Tycho", -43.3, -11.2, 85, "The white streaks that go half way round the Moon are what came out of it. There were dinosaurs at the time, and one of them may have looked up."),
    ("Copernicus", 9.6, -20.1, 96, "It has terraces round the inside, like a sports ground."),
    ("Kepler", 8.1, -38, 31, "It is next door to Copernicus, which is how Kepler would have wanted it."),
    ("Aristarchus", 23.7, -47.4, 40, "It is the brightest thing on the Moon. People keep thinking that somebody has left a light on."),
    ("Plato", 51.6, -9.4, 101, "The bottom of it is flat and dark, as if it had been filled in and rolled."),
    ("Clavius", -58.4, -14.4, 225, "It has smaller craters inside it, in a curve, and each is smaller than the last. Nobody arranged that."),
    ("Ptolemaeus", -9.3, -1.9, 153, "Leicestershire would fit into it, with room to walk round the outside."),
    ("Alphonsus", -13.4, -2.8, 119, "A spacecraft was crashed into it in 1965, on purpose, taking photographs all the way down."),
    ("Arzachel", -18.2, -1.9, 97, "It is the bottom one of a row of three, and has kept its shape the best."),
    ("Theophilus", -11.4, 26.4, 100, "It has a mountain in the middle. The ground splashed, and then stayed like that."),
    ("Cyrillus", -13.2, 24, 98, "Theophilus landed on the corner of it, and has never apologised."),
    ("Catharina", -18.1, 23.4, 100, "It is the oldest of the three, and looks it."),
    ("Langrenus", -8.9, 61.1, 132, "Langrenus drew the first proper map of the Moon, and named this one after Langrenus."),
    ("Petavius", -25.3, 60.4, 184, "There is a crack across the floor of it that you could lose this village in."),
    ("Archimedes", 29.7, -4, 83, "It has been filled nearly to the top, as if somebody had got into the bath."),
    ("Aristoteles", 50.2, 17.4, 87, "It is a little smaller than Plato, and Plato’s friends have mentioned it."),
    ("Eudoxus", 44.3, 16.3, 67, "It is next to Aristoteles, and is used to being the other one."),
    ("Posidonius", 31.8, 29.9, 95, "It is half sunk into the edge of the Sea of Serenity."),
    ("Eratosthenes", 14.5, -11.3, 58, "He measured the Earth with a stick and a well. They gave him a small one."),
    ("Gassendi", -17.5, -39.9, 110, "They nearly sent the last Apollo here, and then sent it somewhere else."),
    ("Grimaldi", -5.2, -68.6, 172, "It is one of the darkest things on the Moon. It was named by the man who drew the map, after the man who helped him."),
    ("Proclus", 16.1, 46.8, 28, "The streaks go out of it on all sides but one, because whatever hit it came in very low."),
    ("Maginus", -50, -6.2, 163, "It is very old, and when the Moon is full you can't find it at all."),
    ("Longomontanus", -49.5, -21.7, 145, "Nobody in the village can say it, though several have tried."),
    ("Maurolycus", -41.8, 14, 114, "It is in the rough part, where there is hardly room for another."),
    ("Stöfler", -41.1, 6, 126, "Something has taken a bite out of one side of it."),
    ("Albategnius", -11.3, 4.1, 136, "It is thought to be the one that Galileo drew, much too big, in 1609."),
    ("Hipparchus", -5.5, 5.2, 150, "It is worn nearly flat. It has had four thousand million years of this."),
]
SEAS = [
    ("The Sea of Tranquility", 8.5, 31.4, 435, "This is where they landed, in 1969. You can't see the flag. You would want a telescope two hundred yards across, and there would be nowhere to put the pond."),
    ("The Sea of Serenity", 28, 17.5, 350, "It is a sea in the sense that it is dark and flat, and in no other sense."),
    ("The Sea of Showers", 33, -16.5, 560, "It has never had one."),
    ("The Sea of Crises", 17, 59, 280, "It is quite separate from all the others. That may be the crisis."),
    ("The Sea of Fertility", -7.8, 51.3, 420, "Nothing has ever grown there."),
    ("The Sea of Nectar", -15.2, 35.5, 175, "There isn't any."),
    ("The Sea of Clouds", -21, -16.6, 340, "There has never been a cloud there."),
    ("The Sea of Moisture", -24.4, -38.6, 200, "It is drier than anywhere you have ever been, and that includes the vicar’s sherry party."),
    ("The Sea of Vapours", 13.3, 3.6, 120, "It is a small one, in the middle."),
    ("The Ocean of Storms", 14, -55, 520, "It is the biggest of them. The weather there is, and has always been, nothing."),
    ("The Known Sea", -10, -23, 180, "It was called that after they had crashed something into it and had a look."),
    ("The Sea of Cold", 57, 0, 170, "That one is fair."),
]


def _short(day):
    return f"{day.day} {day:%b}"


def _scope(state):
    return state.setdefault("scope", dict(seen=[], drawings=[]))


def allowed(state):
    return len(state["found"]) >= FIRST


def places(village, now, wanderers, light, solid):
    """Which of them you could point it at this minute, and where they are."""
    here = {"moon": heavens.moon(now)[:2], "sun": heavens.sun(now)}
    known = {w["name"].lower(): w for w in wanderers}
    out = []
    for key, name, at, text in THINGS:
        if key in known:
            at, up = list(known[key]["at"]), known[key]["up"]
        elif key == "moon":
            at, up = here[key], heavens.moon_above(now)[0] > LOW and heavens.moon_lit(now)[0] >= .03
        else:
            at = at or here[key]
            up = heavens.above(at, now)[0] > LOW and light == (key == "sun")
        out.append(dict(key=key, name=name, at=list(at), up=bool(up) and not solid, text=text))
    return out


def see(village, state, key, things):
    """You have had a look at something."""
    thing = next((t for t in things if t["key"] == key), None)
    if not allowed(state) or not thing:
        raise ValueError("that is not one of the things that it will point at")
    if not thing["up"]:
        raise ValueError("you can't see that at the moment")
    scope = _scope(state)
    new = key not in scope["seen"]
    if new:
        scope["seen"].append(key)
    return new and len(scope["seen"]) == len(THINGS)


def draw(village, state, night, now, things):
    """Put tonight's row of dots in the notebook. There is one row for each night."""
    scope = _scope(state)
    if not allowed(state) or not next(t for t in things if t["key"] == "jupiter")["up"]:
        raise ValueError("you can't see Jupiter at the moment")
    if any(d["night"] == night for d in scope["drawings"]):
        raise ValueError("you have drawn it once tonight")
    moons = [m[0] if m[2] or abs(m[0]) > 1 else None for m in heavens.jupiter_moons(now)]     # one that is round the back can't be drawn
    scope["drawings"] = (scope["drawings"] + [dict(night=night, t=village.minute, moons=moons)])[-MOST_DRAWINGS:]


def page(village, state, night, now, things, first):
    if not allowed(state):
        left = FIRST - len(state["found"])
        return dict(lent=False, said=MORE.format(first=first, n="one more figure" if left == 1 else f"{('', '', 'two', 'three', 'four', 'five')[left]} more figures" if state["found"] else "five of the figures"))
    scope = _scope(state)
    saturn = next(t for t in things if t["key"] == "saturn")["at"]
    return dict(lent=True, said=ALL_SEEN.format(first=first) if len(scope["seen"]) == len(THINGS) else "", things=[dict(t, seen=t["key"] in scope["seen"]) for t in things],
                moons=[list(m) for m in heavens.jupiter_moons(now)], names=heavens.JUPITERS, tilt=round(heavens.saturn_tilt(saturn), 2),
                drawn=any(d["night"] == night for d in scope["drawings"]),
                drawings=[dict(day=_short(village.date_of(d["t"])), moons=d["moons"]) for d in scope["drawings"]])
