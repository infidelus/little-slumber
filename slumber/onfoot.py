"""Going down into the village on foot, what people say when you say hello, and the nine gnomes who can only be seen from there.

All of the drawing is in web/onfoot.js. This knows where the gnomes have got to, which never changes in any one village,
and which of them you've found.
"""

import random

from . import gossip

GNOMES = [                           # what they're called, their hats, and what they say when they've been found
    ("Clive", "red", "I’m not lost. I’m between gardens."),
    ("Big Trevor", "blue", "You haven’t seen me. I haven’t seen you. That’s how it works."),
    ("Maureen", "green", "Eleven years I stood by that rockery. Eleven. Nobody ever asked me about it."),
    ("Little Trevor", "yellow", "Has Big Trevor sent you? Don’t say you’ve seen me."),
    ("Sandra", "purple", "I came out for a breath of air in 1987."),
    ("The Colonel", "red", "Excellent spot, this. You can see everybody’s knees."),
    ("Doreen", "blue", "If it’s about the fishing rod, I was only borrowing it."),
    ("Keith", "green", "I’ve been in this field so long that somebody has watered me."),
    ("Pauline", "yellow", "I was going to see the world. Then it went all white at the edges."),
]
SKIES = {
    "clear": ["Lovely day. I don’t trust it.", "You want to make the most of this. I’m going to stand in it."],
    "cloud": ["It’s trying to brighten up. It’s been trying since Tuesday.", "Nice bit of cloud. You know where you are with cloud."],
    "drizzle": ["This isn’t rain. This is only air with ideas.", "It’s that fine rain, that gets you wet."],
    "rain": ["Good for the leeks.", "I’d stop and talk, but I’m filling up."],
    "storm": ["If you see a hat go by, it’s mine.", "I only came out to see if it was as bad as it looked. It’s worse."],
    "fog": ["Who’s that? Oh, it’s you. I’ve been talking to a bush.", "I can’t see my own feet. I’m taking them on trust."],
    "snow": ["I’m not cold. I’ve just stopped being able to feel anything.", "Mind that bit there. I found it with my back."],
    "wind": ["I was going the other way when I set out.", "Hold on to something. I’m holding on to you."]}
MANNER = {
    "chatty": ["Oh, good, somebody. Have you got forty minutes?", "I was only just saying to myself. And then I said something back, and we were off."],
    "nosy": ["And where are you going? And who with? And what’s in the bag?", "I’m not looking in at that window. I’m looking at the curtains."],
    "kind": ["Are you warm enough? Have my scarf. No, have it.", "You look well. I’d say so even if you didn’t."],
    "grumpy": ["What’s good about it?", "I came out for some peace. There was some, a minute ago."],
    "shy": ["Oh! Hello. That’s all I had ready.", "I’d nearly got past without anybody noticing."],
    "proud": ["You’ll have heard about my marrow.", "Do take a good look. Most people like to."],
    "dreamy": ["Is it today? I thought that it was later on.", "That cloud’s been following me. I think that it likes me."],
    "tidy": ["Somebody’s left a leaf here. I’ve written it down.", "You’ve one lace longer than the other. I expect you knew."],
    "daring": ["Do you think that you could get up on that roof? I do.", "I’m going to jump the river one day. I’ve told the river."],
    "honest": ["I don’t remember your name. I thought that I’d say so.", "I saw you coming, and I nearly went the other way. But here we are."],
    "early": ["I’ve had two breakfasts and I’m thinking about lunch.", "You’ve missed the best of it. The best of it was at five."],
    "nightowl": ["I’m not really up yet. This is only the outside of me.", "Is it always this bright?"]}
SMALL = ["Are you a giant?", "I can hop. Watch. I did it before you looked.", "My tooth’s come out. It’s in here somewhere.", "I’m not lost. The others are lost."]
HINTS = ["There’s a gnome {clue}. I didn’t like to ask.", "Don’t look now, but there’s somebody very short {clue}.", "I raised my hat to somebody {clue}, and it turned out to be a gnome."]
SECRETS = ["You didn’t hear it from me, but {story}.", "Have you heard? {story}. That’s what I was told.", "I’m not one to talk. {story}. But I’m not one to talk."]
BEHIND = ("church", "pub", "farm", "school")
NEXT_TO = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _reach(village):
    """Everywhere that you can walk to from the green, one square at a time."""
    rows, green = village.map.rows(), village.map.places["green"]
    start = (green["x"], green["y"])
    seen, edge = {start: 0}, [start]
    while edge:
        ahead = []
        for x, y in edge:
            for dx, dy in NEXT_TO:
                spot = x + dx, y + dy
                if spot in seen or not (1 <= spot[0] < len(rows[0]) - 1 and 1 <= spot[1] < len(rows) - 1) or rows[spot[1]][spot[0]] in "~TB":
                    continue
                seen[spot] = seen[(x, y)] + 1
                ahead.append(spot)
        edge = ahead
    return seen, rows


def _places(village):
    seen, rows = _reach(village)
    dice, places, taken, out = random.Random(f"gnomes {village.seed}"), village.map.places, [], []

    def next_to(x, y, what):
        return sum(rows[y + dy][x + dx] == what for dx, dy in NEXT_TO)

    def stand(clue, wanted):
        """Any of the best squares, by how much each is wanted, as long as nobody else is near."""
        free = [spot for spot in sorted(seen) if all(abs(spot[0] - x) + abs(spot[1] - y) > 4 for x, y in taken)]
        best = max(wanted(*spot) for spot in free)
        x, y = dice.choice([spot for spot in free if wanted(*spot) == best])
        taken.append((x, y))
        out.append(dict(x=x + .5, y=y + .5, clue=clue))

    for key in BEHIND:
        place = places[key]
        middle, back = place["x"] + place["w"] / 2, place["y"] - 1
        stand(f"round the back of {place['name']}", lambda x, y: -abs(x + .5 - middle) - 3 * abs(y - back))
    pond, bridge, field = places["pond"], places["bridge"], places["field"]

    def by_the_pond(x, y):
        return next_to(x, y, "~") * (abs(x - pond["x"]) < 8 and abs(y - pond["y"]) < 6)

    def by_the_river(x, y):
        return min(1, next_to(x, y, "~")) * (abs(y - bridge["y"]) > 9 and abs(x - pond["x"]) > 8)

    stand("in among the trees, being a toadstool", lambda x, y: next_to(x, y, "T"))
    stand("by the duck pond, with a fishing rod", by_the_pond)
    stand("on the bank of the river, a good long way from the bridge", by_the_river)
    stand(f"standing about in {field['name']}, like a crop", lambda x, y: (rows[y][x] == "f") * (abs(x - field["x"]) < 7) * (abs(y - field["y"]) < 7))
    stand("at the very edge of the map, a long way from anybody", lambda x, y: seen[(x, y)] if min(x, y, len(rows[0]) - 1 - x, len(rows) - 1 - y) <= 1 else 0)
    return out


def where(village):
    """Worked out once, and kept with the map."""
    if not hasattr(village.map, "gnomes"):
        village.map.gnomes = _places(village)
    return village.map.gnomes


def page(village):
    found, here = village.gnomes or [], {p.id for p in village.living() if not (p.guest or p.visiting or p.you)}
    return dict(met=len(here.intersection(village.hellos or [])), folk=len(here), gnomes=[dict(n=n, x=spot["x"], y=spot["y"], hat=GNOMES[n][1], clue=spot["clue"], found=n in found, name=GNOMES[n][0] if n in found else "", says=GNOMES[n][2] if n in found else "")
                        for n, spot in enumerate(where(village))])


def find(village, n):
    """You've walked up to one of them."""
    if type(n) is not int or not 0 <= n < len(GNOMES):
        raise ValueError("there isn’t a gnome there")
    found = village.gnomes or []
    if n not in found:
        village.gnomes = found + [n]
        if len(village.gnomes) == len(GNOMES):
            village.tell("All nine of the missing gnomes have been found. None of them wants to come home.", "village", 2, [])
    return dict(name=GNOMES[n][0], says=GNOMES[n][2], left=len(GNOMES) - len(village.gnomes))


def hello(village, who):
    """
    Say hello to somebody who's out and about.

    What they say back may be something they've heard, which is what they really have heard, or where they've seen a
    gnome, or only what sort of weather it is. If you live here, you'll have heard it too, and it counts.
    """
    person = village.people.get(who) if type(who) is str else None
    me = village.people.get(village.you["id"]) if village.you else None
    if not person or not person.alive or person is me:
        raise ValueError("there’s nobody there")
    if person.activity == "asleep":
        raise ValueError(f"{person.first} is asleep")
    met = village.hellos or []
    if who not in met:
        village.hellos = met + [who]
    age, dice = person.age(village.today()), random.Random(f"hello {village.seed} {who} {village.minute // 20}")
    if age < 2:
        return dict(says="Ba.")
    if age < 8:
        return dict(says=dice.choice(SMALL))
    if dice.random() < 0.45:
        known = [s for s in village.stories if who in s["heard"] and s["who"] != who and not (me and s["who"] == me.id)
                 and village.minute - s["t"] < gossip.SHELF_LIFE]
        if known:
            story = dice.choice(known)
            version = story["heard"][who]
            if me:
                story["heard"].setdefault(me.id, version)
            return dict(says=dice.choice(SECRETS).format(story=gossip.wording(village.people, story["versions"][version])))
    missing = [spot["clue"] for n, spot in enumerate(where(village)) if n not in (village.gnomes or [])]
    if missing and dice.random() < 0.3:
        return dict(says=dice.choice(HINTS).format(clue=dice.choice(missing)))
    manner = [line for trait in person.traits for line in MANNER.get(trait, [])]
    return dict(says=dice.choice(manner if manner and dice.random() < 0.65 else SKIES.get(village.sky(), SKIES["cloud"])))


def tally(village):
    found = len(village.gnomes or [])
    return found, found == len(GNOMES)
