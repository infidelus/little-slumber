"""
Scarecrow week: the second Monday in August until dinner time on the Saturday.

There are seven of them round the village. Six were made by somebody who will tell you
that it isn't meant to be anybody, and it always is. The coat, the hat and whatever it is
holding are enough to say who. The seventh was not made by anybody. The crows know.

You can make one as well, out of what people will lend you. The prize goes to the best
likeness, which is not the same as the one that the person likes best.

(There has always been a scarecrow in the field, all year round. It doesn't enter.)

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
OPENS, JUDGED = 8 * 60, 12 * 60
PLACES = ("shop", "pub", "bakery", "school", "hall", "surgery", "church", "farm")
MADE, CHOICES = 6, 4
HOLDING = {"vegetables": ("a marrow", "marrow"), "fishing": ("an old boot, on a line", "boot"), "birdwatching": ("a feather", "feather"), "bell-ringing": ("a bell", "bell"), "darts": ("a dart", "dart"), "painting": ("a painting of the pond", "painting"),
           "knitting": ("a very long scarf", "scarf"), "baking": ("a loaf", "loaf"), "model trains": ("a railway timetable", "book"), "metal detecting": ("something round and rusty", "lid"), "poetry": ("an envelope with a poem in it", "envelope"), "cribbage": ("a playing card", "card")}
HEADS = ("turnip", "sack", "bucket", "pumpkin")
TITLES = ["Worzel Something", "Nobody in Particular", "Straw Poll", "The Outstanding One", "Hay Presto", "Stuffed Shirt", "A Friend", "Not Who You Think", "Barley There", "The Last Straw"]
CROW = ["A crow is sitting on its arm, and has been all morning.", "There are two crows on it. One of them is asleep.", "A crow has started to take its hat to pieces.", "A crow is wiping its beak on it.", "A crow has brought its lunch here."]
NO_CROW = "Four crows are sitting on the nearest wall in a row, looking at it. They won’t go any closer."
PLEASED = {"proud": "“It’s very like,” said {b}. “I would have made it taller.”", "grumpy": "“That’s nothing like me,” said {b}, standing next to it, in the same coat, with the same expression.", "shy": "{b} has been going the long way round all week, so as not to be seen with it.",
           "chatty": "{b} has had several good talks with it, and says that it listens.", "kind": "{b} has given it a cushion.", "nosy": "“Who’s that meant to be?” said {b}. Nobody liked to say.", "tidy": "{b} has combed it."}
PLAIN = ["“I don’t see it,” said {b}. Everybody else does.", "{b} shook it by the hand, and has still got the hand.", "{b} has asked whether they really stand like that. They do.", "{b} has had their photograph taken with it, and nobody can tell which is which.", "{b} says that the straw is about right, but the coat is wrong. It is the same coat."]
SPOKE = ["You said good morning to it. It is a {head} on a stick, and two people saw you.", "You said that you knew it was in there. It wasn’t. It is a {head}.", "You asked it how it was keeping. A crow laughed, or did something very like it."]
WHY = "“Ah,” said the scarecrow, and got down. It is somebody from {rival}. They have been there all night, to see how we do it. They have written down eleven things, and nine of them are about sandwiches."


def _monday(year):
    from datetime import date, timedelta
    first = date(year, 8, 8)
    return first + timedelta(days=(7 - first.weekday()) % 7)


def is_week(day):
    return 0 <= (day - _monday(day.year)).days <= 5


def current(village):
    return village.straw["now"] if village.straw else None


def _looks(person):
    return person.coat, person.hat, person.hobby


def _spot(village, key, taken):
    """Somewhere on the grass by a door, but not in anybody's way."""
    x, y = village.map.places[key]["door"]
    near = sorted((abs(abs(dx) - 2) + dy, dx, dy) for dx in range(-5, 6) for dy in (0, 1, 2) if dx)
    kind = "g" if key == "green" else "."
    for _, dx, dy in near:
        at = [x + dx, y + dy]
        if village.map.get(*at) == kind and at not in taken:
            return at
    return [x, y]


def _put_up(village):
    today = village.today()
    dice = random.Random(f"straw {village.seed} {today.year}")
    people = [p for p in village.living() if village.is_adult(p) and p.hobby in HOLDING and p.hat in words.HATS and p.coat in words.COATS and not (p.guest or p.visiting or p.you)]
    dice.shuffle(people)
    seen, subjects = set(), []
    for p in people:
        if _looks(p) not in seen and len(subjects) < MADE:
            seen.add(_looks(p))
            subjects.append(p)
    if len(subjects) < MADE or len(people) < MADE + 2:
        return
    # Nobody at all in the village looks like the seventh.
    everybody = {(p.coat, p.hat) for p in village.living()}
    spare = [(c, h) for c in words.COATS for h in words.HATS if (c, h) not in everybody] or [(c, h) for c in words.COATS for h in words.HATS]
    crows, stands, taken = CROW[:], dice.sample(PLACES, MADE + 1), []
    dice.shuffle(crows)
    figures = []
    for n, p in enumerate(subjects):
        makers = [q for q in people if q is not p]
        known = [q for q in makers if village.related(p, q)] or makers
        # The wrong answers have as much in common with it as they can, but never everything.
        others = sorted((q for q in people if q is not p and _looks(q) != _looks(p)), key=lambda q: (-sum(a == b for a, b in zip(_looks(p), _looks(q))), q.id))[:6]
        wrong = dice.sample(others, min(CHOICES - 1, len(others)))
        choices = [q.id for q in wrong + [p]]
        dice.shuffle(choices)
        figures.append(dict(like=p.id, maker=dice.choice(known).id, coat=p.coat, hat=p.hat, holds=p.hobby, height=p.height, choices=choices, guess="", spoken=False, crow=crows[n % len(crows)]))
    coat, hat = dice.choice(spare)
    stranger = dict(like="", maker="", coat=coat, hat=hat, holds=dice.choice(sorted(HOLDING)), height=dice.choice(words.HEIGHTS), choices=sorted(dice.sample([p.id for p in people], CHOICES)), guess="", spoken=False, crow=NO_CROW)
    figures.append(stranger)
    dice.shuffle(figures)
    titles = dice.sample(TITLES, len(figures))
    for figure, place, title in zip(figures, stands, titles):
        figure.update(place=place, at=_spot(village, place, taken), title=title, head=dice.choice(HEADS))
        taken.append(figure["at"])
    village.straw = dict(past=village.straw["past"] if village.straw else [], year=today.year, now=dict(figures=figures, mine=None, rival=dice.choice(words.RIVALS), said=""))
    village.tell("It is scarecrow week. There are seven of them round the village, and nobody will say who any of them is meant to be.", "village", 6)


def watch(village):
    """Called every ten minutes."""
    today, now = village.today(), village.minute % DAY
    if current(village):
        if not is_week(today) or (today.weekday() == 5 and now >= JUDGED):
            _judge(village)
    elif is_week(today) and now >= OPENS and not (today.weekday() == 5 and now >= JUDGED) and (not village.straw or village.straw["year"] != today.year):
        _put_up(village)


def _judge(village):
    now, people = current(village), village.people
    dice = random.Random(f"judge {village.seed} {village.straw['year']}")
    made, mine = [f for f in now["figures"] if f["like"]], now["mine"]
    right = sum(f["guess"] == f["like"] for f in made)
    found = next(f["spoken"] for f in now["figures"] if not f["like"])
    if mine and mine["score"] == 3:
        who, by = mine["like"], "you"
        said = f"First prize in scarecrow week went to {mine['title']}, which was the image of {people[who].name}. "
    else:
        best = dice.choice(made)
        who, by = best["like"], people[best["maker"]].name
        said = f"First prize in scarecrow week went to {best['title']}, by {by}, who still says that it isn’t anybody. It is {people[who].name}. "
    said += "The prize was a bag of straw. " + ("" if found else f"When they were taken down, one of them said that it could manage by itself, and walked home to {now['rival']}.")
    village.tell(said.strip(), "village", 7, [people[who]])
    village.straw["past"] = (village.straw["past"] + [dict(year=village.straw["year"], right=right, of=len(made), found=found, won=by == "you", mine=mine["title"] if mine else "", text=said.strip())])[-12:]
    village.straw["now"] = None


def _figure(village, n):
    now = current(village)
    if not now:
        raise ValueError("they have all been taken in")
    if type(n) is not int or not 0 <= n < len(now["figures"]):
        raise ValueError("there is only grass there")
    return now, now["figures"][n]


def _reaction(village, person, dice):
    return dice.choice([PLEASED[t] for t in person.traits if t in PLEASED] + PLAIN).format(b=person.first)


def guess(village, n, who):
    """Says who it is meant to be. You get one go at each."""
    now, f = _figure(village, n)
    if f["guess"] or (not f["like"] and f["spoken"]):
        raise ValueError("everybody knows about that one now")
    if type(who) is not str or who not in f["choices"]:
        raise ValueError("nobody thinks that it looks like that")
    f["guess"] = who
    if not f["like"]:
        now["said"] = f"Nobody will own up to having made this one. {village.people[who].first} came to have a look, and says that they have never worn a coat like that."
        return
    dice = random.Random(f"likeness {village.seed} {village.straw['year']} {n}")
    person, maker = village.people[f["like"]], village.people[f["maker"]]
    if who == f["like"]:
        person.mood += 3
        now["said"] = f"It is! {maker.name} made it, and has stopped pretending. {_reaction(village, person, dice)}"
    else:
        now["said"] = f"It isn’t {village.people[who].first}, who has gone home to look in the mirror. {maker.name} made it, and it is {person.name}."
        if village.you:
            village.recall(village.people[who], village.people[village.you["id"]], -2, "they thought that a scarecrow was me")


def speak(village, n):
    """Says good morning to it, in case."""
    now, f = _figure(village, n)
    if f["spoken"]:
        raise ValueError("you have said good morning to that one")
    f["spoken"] = True
    dice = random.Random(f"morning {village.seed} {village.straw['year']} {n}")
    if f["like"]:
        now["said"] = dice.choice(SPOKE).format(head=f["head"])
        return
    now["said"] = WHY.format(rival=now["rival"])
    village.tell(f"One of the scarecrows has turned out to be somebody from {now['rival']}, standing very still. They have been given a cup of tea, and sent home.", "village", 7)


def build(village, head, coat, hat, holds, title):
    now = current(village)
    if not now:
        raise ValueError("it isn’t scarecrow week")
    if now["mine"]:
        raise ValueError("you have made one, and there is no more straw")
    for value, allowed, wrong in ((head, HEADS, "it can’t have that for a head"), (coat, words.COATS, "nobody has a coat like that to lend"), (hat, words.HATS, "nobody has a hat like that to lend"), (holds, HOLDING, "it can’t hold that"), (title, TITLES, "it has to have a proper name")):
        if type(value) is not str or value not in allowed:
            raise ValueError(wrong)
    people = [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]
    likest = max(people, key=lambda p: (sum(a == b for a, b in zip((coat, hat, holds), _looks(p))), p.id))
    score = sum(a == b for a, b in zip((coat, hat, holds), _looks(likest)))
    dice = random.Random(f"mine {village.seed} {village.straw['year']}")
    now["mine"] = dict(head=head, coat=coat, hat=hat, holds=holds, title=title, height=likest.height, like=likest.id if score == 3 else "", score=score, place="green", at=_spot(village, "green", [f["at"] for f in now["figures"]]))
    if score == 3:
        likest.mood += 4
        now["said"] = f"It is on the green, and people are laughing already. It is {likest.name}, to the life. {_reaction(village, likest, dice)}"
        if village.you:
            village.recall(likest, village.people[village.you["id"]], 4 if "grumpy" not in likest.traits else -4, "they made a scarecrow that was me all over")
    elif score == 2:
        now["said"] = f"It is on the green. It looks a bit like {likest.first} from behind, but something isn’t right."
    else:
        now["said"] = "It is on the green. It doesn’t look like anybody, and people find that it follows them round with its eyes."


def page(village):
    now, past = current(village), list(reversed(village.straw["past"])) if village.straw else []
    if not now:
        return dict(on=False, past=past)
    people, figures = village.people, []
    for n, f in enumerate(now["figures"]):
        known = bool(f["guess"])
        about = dict(n=n, title=f["title"], place=village.map.places[f["place"]]["name"], head=f["head"], coat=f["coat"], hat=f["hat"], height=f["height"], holds=HOLDING[f["holds"]][0], drawing=HOLDING[f["holds"]][1],
                     crow=f["crow"], roost=f["crow"] != NO_CROW, spoken=f["spoken"], guess=f["guess"], gone=not f["like"] and f["spoken"], choices=[dict(id=i, name=people[i].name) for i in f["choices"]])
        if known and f["like"]:
            about.update(like=dict(id=f["like"], name=people[f["like"]].name), maker=dict(id=f["maker"], name=people[f["maker"]].name), right=f["guess"] == f["like"])
        figures.append(about)
    mine = now["mine"] and dict(now["mine"], holds=HOLDING[now["mine"]["holds"]][0], drawing=HOLDING[now["mine"]["holds"]][1], place="the green")
    return dict(on=True, figures=figures, mine=mine, said=now["said"], past=past, heads=list(HEADS), coats=list(words.COATS), hats=list(words.HATS), titles=TITLES, holds=[dict(key=k, name=name, drawing=drawing) for k, (name, drawing) in HOLDING.items()])


def on_the_map(village):
    """Where they are, and what they have on, for the big map. Whoever has gone home has gone."""
    now = current(village)
    if not now:
        return []
    return [dict(at=f["at"], coat=f["coat"], hat=f["hat"], head=f["head"], height=f["height"], title=f["title"], n=n) for n, f in enumerate(now["figures"] + ([now["mine"]] if now["mine"] else [])) if n >= len(now["figures"]) or f["like"] or not f["spoken"]]
