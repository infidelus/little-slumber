"""
The model village.

Somebody has made a model of the village, and it's in the hall, on a table. It took them eleven years, and it's right. It had
to have a model village in it, of course. That one was copied from the first one, and it's got one mistake in it. The model
village in that one was copied from that one, with the mistake, and with another one of its own. There are nine of them.

So each one is the same as the one before, except for one thing. This decides what's wrong with them, and web/modelvillage.js
does the drawing. All of the places are in squares of the map, and the model only shows the middle of the village.
"""
import random

from . import words

LEFT, TOP, WIDE, HIGH = 7, 9, 42, 28              # which part of the village it's a model of
NEXT = (30, 19), 28.4, 6, 4                       # where the next one is, and how big. It goes on the dry side of the green, and has to be the same shape as the piece above
WRONG = 8                                         # so there are nine models, and the first one is right

# What can be wrong. "where" is what sort of place it goes, "far" is how close to it you have to click, "up" is how far its middle is
# above where it stands, "easy" is how hard it is to
# see (the ones with a bigger number come later), "label" is for the list, and "said" is what you say when you've found it.
MISTAKES = {
    "dinosaur": dict(where="grass", far=2.8, up=1.6, easy=1, label="A dinosaur", said="There’s a dinosaur. {maker} says that the box just said “assorted animals”."),
    "saucer": dict(where="grass", far=2.6, up=1, easy=1, label="A flying saucer", said="There’s a flying saucer. {maker} says that it’s a bandstand."),
    "igloo": dict(where="grass", far=2.2, up=0.7, easy=1, label="An igloo", said="There’s an igloo. The planning committee is going to want to know about that."),
    "boat": dict(where="road", far=2.4, up=1.4, easy=1, label="A boat, on the road", said="There’s a boat on the road. {maker} was sure that it was a bus."),
    "custard": dict(where="pond", far=3.6, easy=1, label="The pond, which is full of custard", said="That isn’t water. {maker} had run out of blue, and it was nearly dinner time."),
    "duck": dict(where="pond", far=3.6, easy=1, label="The pond, which is full of duck", said="That duck’s as big as a house. It’s off the top of a sponge finger."),
    "big": dict(where="person", far=3, up=1.9, easy=1, label="{person}, who’s enormous", said="{person} is as tall as the pub. {maker} had one left over from the big one."),
    "present": dict(where="house", far=2.6, easy=2, label="{place}, done up with a ribbon", said="There’s a ribbon round {place}. {maker} used it to hold the glue together, and forgot."),
    "cow": dict(where="house", far=2.8, up=1.1, easy=2, label="{place}, with a cow on it", said="There’s a cow on the roof of {place}. It must have been a sticky cow."),
    "teacup": dict(where="grass", far=2, up=0.8, easy=2, label="A cup of tea", said="That’s a real cup of tea. {maker} has been looking for that."),
    "palm": dict(where="grass", far=2, up=1.5, easy=2, label="A palm tree", said="That’s a palm tree. {maker} says that you didn’t see the summer of 1976."),
    "thumb": dict(where="grass", far=2, easy=2, label="A thumbprint", said="That’s {maker}’s thumb. The paint can’t have been dry."),
    "snowman": dict(where="grass", far=1.8, up=1.2, easy=2, label="A snowman", said="There’s a snowman, and it’s June. It’s always June in there."),
    "pink": dict(where="tree", far=1.8, easy=3, label="A pink tree", said="That tree’s pink. {maker} says that they’re all pink, if you look at them properly."),
    "upside": dict(where="person", far=1.8, up=0.2, easy=3, label="{person}, who’s upside down", said="{person} is upside down. That’s how you find out which end the glue’s on."),
    "penguin": dict(where="grass", far=1.6, up=0.5, easy=3, label="A penguin", said="There’s a penguin. {maker} says that it’s the vicar."),
    "gone": dict(where="alone", far=2.8, easy=3, label="An empty plot", said="{place} has gone! {maker} looks under the table, and says a word."),
    "twice": dict(where="plot", far=2.8, easy=3, label="{place}, again", said="There are two of {place}. {maker} lost it, made another one, and then found it."),
}
FAULTLESS = ["No, that’s right.", "No, that’s how it looks in the one before.", "That’s just the same as in the last one.", "You look at it very hard. It’s perfect."]
CORNERS = (("top left", "top", "top right"), ("left", "middle", "right"), ("bottom left", "bottom", "bottom right"))


def _book(village):
    return dict(dict(go=0, now=None, done=0), **(village.miniature or {}))


def _grown_ups(village):
    return sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def _maker(village):
    """It's always the same person, for as long as they live here. It's somebody who has the time."""
    people = _grown_ups(village)
    if not people:
        raise ValueError("there’s nobody here to have made one")
    return min(people, key=lambda p: (not set(p.traits) & {"dreamy", "tidy", "shy"}, random.Random(f"model {village.seed} {p.id}").random()))


def _houses(village):
    """The buildings that are in it, all of them and not just half."""
    return [p for _, p in sorted(village.map.places.items()) if not p["outdoors"] and p["x"] >= LEFT + 1 and p["x"] + p["w"] <= LEFT + WIDE - 2 and p["y"] >= TOP + 1 and p["y"] + p["h"] <= TOP + HIGH - 1]


def _middle(place):
    return place["x"] + place["w"] / 2, place["y"] + place["h"] / 2


def _clear(rows, x, y, w, h, over=".g"):
    return all(0 <= b < len(rows) and 0 <= a < len(rows[b]) and rows[b][a] in over for b in range(y, y + h) for a in range(x, x + w))


def next_one(village):
    """Where the next model is, on the green: (x, y, width, height)."""
    places, (sides, y, w, h) = village.map.places, NEXT
    return sides[places["pond"]["x"] > places["green"]["x"]], y, w, h


def _away_from_the_next(village, x, y, gap):
    left, top, w, h = next_one(village)
    return not (left - gap < x < left + w + gap and top - gap - 1 < y < top + h + gap + 1)


def _spots(village, where):
    """Everywhere that a mistake of that sort could go: a list of (x, y, which building)."""
    rows, inside = village.map.rows(), [(x, y) for y in range(TOP + 2, TOP + HIGH - 1) for x in range(LEFT + 2, LEFT + WIDE - 2)]
    if where == "grass":
        spots = [(x + .5, y + .5, None) for x, y in inside if _clear(rows, x - 2, y - 2, 5, 4)]
    elif where == "road":
        spots = [(x + .5, y + .6, None) for x, y in inside if _clear(rows, x - 1, y, 3, 1, "#")]
    elif where == "tree":
        spots = [(x + .5, y + .1, None) for x, y in inside if rows[y][x] == "T"]
    elif where == "pond":
        pond = village.map.places["pond"]
        spots = [(pond["x"] + .5, pond["y"] - 1.5, None)]
    elif where == "plot":
        spots = [(x + 1.5, y + 1.5, None) for x, y in inside if _clear(rows, x - 1, y - 2, 6, 6)]
    else:
        spots = [(*_middle(p), p["id"]) for p in _houses(village) if p["w"] <= 5 and (where == "house" or p["kind"] == "home" and not any(
            other is not p and other["x"] < p["x"] + p["w"] + 2 and other["x"] + other["w"] + 2 > p["x"] and other["y"] < p["y"] + p["h"] + 2 and other["y"] + other["h"] + 2 > p["y"]
            for other in village.map.places.values() if not other["outdoors"]))]
    green = village.map.places["green"]
    return [s for s in spots if _away_from_the_next(village, s[0], s[1], 1.6) and abs(s[0] - green["x"] - 1.4) + abs(s[1] - green["y"]) > 3]


def _people(village, dice, maker):
    """Some little people to stand about in it. They're the same in all of them, or they're meant to be."""
    rows, folk, pond = village.map.rows(), [], village.map.places["pond"]
    who = [p for p in _grown_ups(village) if p is not maker]
    dice.shuffle(who)
    spots = [(x + .5, y + .8) for y in range(TOP + 3, TOP + HIGH - 2) for x in range(LEFT + 2, LEFT + WIDE - 2) if rows[y][x] in "#,g" and _away_from_the_next(village, x, y, 1.5) and not (abs(x - pond["x"]) < 5 and abs(y + 1.5 - pond["y"]) < 3)]
    dice.shuffle(spots)
    for p in who[:9]:
        spot = next((s for s in spots if all(abs(s[0] - f["x"]) + abs(s[1] - f["y"]) > 5 for f in folk)), None)
        if spot:
            folk.append(dict(id=p.id, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), x=spot[0], y=spot[1]))
    return folk


def start(village):
    book = _book(village)
    if book["now"] and book["now"]["found"] < WRONG:
        raise ValueError("you haven’t got to the bottom of this one yet")
    maker, go = _maker(village), book["go"] + 1
    dice = random.Random(f"miniature {village.seed} {go}")
    folk, wrong = _people(village, dice, maker), []
    kinds = list(MISTAKES)
    dice.shuffle(kinds)
    kinds = [k for k in kinds[:WRONG] if MISTAKES[k]["where"] == "pond"] + [k for k in kinds if MISTAKES[k]["where"] != "pond"] + list(kinds)      # the pond can't go anywhere else, so it goes first
    ponds = 0
    for kind in kinds:
        if len(wrong) == WRONG:
            break
        about = MISTAKES[kind]
        if about["where"] == "pond" and ponds or kind in [w["kind"] for w in wrong]:
            continue                                # there's only one pond, and it can't be full of both
        if about["where"] == "person":
            spots = [(f["x"], f["y"] - .5, f["id"]) for f in folk if kind != "big" or f["y"] > TOP + 5]         # or there wouldn't be room for the head
        else:
            spots = _spots(village, about["where"])
        taken = {w["which"] for w in wrong} - {None}                # only one thing can be wrong with anybody, or anywhere
        spots = [s for s in spots if s[2] not in taken and all((s[0] - w["x"]) ** 2 + (s[1] - w["y"]) ** 2 > (about["far"] + MISTAKES[w["kind"]]["far"] + .5) ** 2 for w in wrong)
                 and (about["where"] == "person" or all(abs(s[0] - f["x"]) + abs(s[1] - f["y"]) > 2.5 for f in folk))]
        if not spots:
            continue
        x, y, which = dice.choice(spots)
        if kind == "twice":
            which = dice.choice([p["id"] for p in _houses(village) if p["kind"] == "home" and p["id"] not in taken] or [None])
            if which is None:
                continue
        ponds += about["where"] == "pond"
        wrong.append(dict(kind=kind, x=round(x, 2), y=round(y, 2), which=which))
    if len(wrong) < WRONG:
        raise ValueError("there’s no room on the table")
    wrong.sort(key=lambda w: MISTAKES[w["kind"]]["easy"])
    village.miniature = dict(book, go=go, now=dict(maker=maker.id, folk=folk, wrong=wrong, found=0, misses=0, hints=0))
    return ""


def _now(village):
    book = _book(village)
    if not book["now"]:
        raise ValueError("you’ll have to go and look at it first")
    return book, book["now"]


def _worded(village, now, wrong, which):
    """The words for a mistake, with everybody's name in the right place."""
    maker, person = village.people.get(now["maker"]), next((f["first"] for f in now["folk"] if f["id"] == wrong["which"]), "")
    place = village.map.places[wrong["which"]]["name"] if wrong["which"] in village.map.places else ""
    text = MISTAKES[wrong["kind"]][which].format(maker=maker.first if maker else "Somebody", person=person, place=place)
    return text[0].upper() + text[1:]


def _mid(wrong):
    """How far down the middle of it is. Something tall isn't all at its own feet."""
    return round(wrong["y"] - MISTAKES[wrong["kind"]].get("up", 0), 2)


def _hit(wrong, x, y):
    return (wrong["x"] - x) ** 2 + (_mid(wrong) - y) ** 2 <= MISTAKES[wrong["kind"]]["far"] ** 2


def look(village, level, x, y):
    """You've pointed at something. "level" is how many models down you are, and the first one is nought."""
    book, now = _now(village)
    if type(level) is not int or not 0 <= level <= min(now["found"] + 1, WRONG):
        raise ValueError("you can’t see that far down yet")
    if type(x) not in (int, float) or type(y) not in (int, float) or not (LEFT <= x <= LEFT + WIDE and TOP <= y <= TOP + HIGH):
        raise ValueError("that’s off the edge of the table")
    if level == 0:
        return "There’s nothing wrong with the first one. It took eleven years."
    this = now["wrong"][level - 1]
    if _hit(this, x, y):
        if level <= now["found"]:
            return "You’ve found that one."
        found = now["found"] + 1
        said = _worded(village, now, this, "said")
        village.miniature = book = dict(book, now=dict(now, found=found, hints=0), done=book["done"] + (found == WRONG))
        if found == WRONG:
            said += " And that’s all eight of them. There’s one more model in there, and it’s about as big as a crumb."
            maker = village.people.get(now["maker"])
            if maker and maker.alive:
                maker.mood += 8
            if book["done"] == 1:
                village.tell(f"There’s a model village in the hall, with a model village in it, and so on. Somebody has been all the way to the bottom, and {maker.name if maker else 'whoever made it'} has had to lie down.", "village", 5, [maker] if maker and maker.alive else [])
        return said
    for before in now["wrong"][:level - 1]:
        if _hit(before, x, y):
            return "That’s wrong, but it was wrong in the last one, too. It’s been copied very faithfully."
    village.miniature = dict(book, now=dict(now, misses=now["misses"] + 1))
    place = next((p for p in _houses(village) if p["x"] <= x <= p["x"] + p["w"] and p["y"] - 1 <= y <= p["y"] + p["h"]), None)
    if place:
        return f"No, there’s nothing wrong with {place['name']}."
    return FAULTLESS[now["misses"] % len(FAULTLESS)]


def ask(village):
    """Whoever made it will give you a clue, and then a better one."""
    book, now = _now(village)
    if now["found"] == WRONG:
        raise ValueError("there’s nothing left to find")
    maker, wrong = village.people.get(now["maker"]), now["wrong"][now["found"]]
    hints = min(2, now["hints"] + 1)
    village.miniature = dict(book, now=dict(now, hints=hints))
    who = maker.first if maker else "The caretaker"
    if hints == 1:
        across, down = int((wrong["x"] - LEFT) / WIDE * 3), int((_mid(wrong) - TOP) / HIGH * 3)
        return f"{who} doesn’t like to say, but keeps looking at the {CORNERS[min(2, down)][min(2, across)]} of number {words.NUMBERS[now['found'] + 2]}."
    return f"{who} sighs, and points at it. There’s a ring round it, in number {words.NUMBERS[now['found'] + 2]}."


def tally(village):
    done = _book(village)["done"]
    return done, done > 0


def page(village):
    book = _book(village)
    now, people = book["now"], _grown_ups(village)
    maker = (village.people.get(now["maker"]) if now else None) or (_maker(village) if people else None)
    out = dict(maker=dict(id=maker.id, name=maker.name) if maker else None, crop=[LEFT, TOP, WIDE, HIGH], next=next_one(village), last=WRONG, done=book["done"], game=None)
    if now:
        seen = now["wrong"][:now["found"] + 1]
        out["game"] = dict(go=book["go"], folk=now["folk"], found=now["found"], wrong=[dict(w, mid=_mid(w), label=_worded(village, now, w, "label")) for w in seen],
                           ring=[now["wrong"][now["found"]]["x"], _mid(now["wrong"][now["found"]])] if now["hints"] == 2 and now["found"] < WRONG else None)
    return out
