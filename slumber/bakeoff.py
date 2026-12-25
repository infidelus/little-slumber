"""
The bake-off, in the village hall on the second Saturday in October.

On the Monday somebody finds the recipe for a cake that has not been tasted for forty
years, and something has been spilt on it. There are six things to get right, and only
some of them can still be read. You have four practice cakes. Each comes out of the oven
looking like whatever is wrong with it, and two people can taste it. Nobody tells you a
lie, but each of them only notices one sort of thing.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import almanac, words

DAY = 1440
OPENS = 7 * 60
PRACTICE, TASTERS, MOST = 4, 2, 10          # how many cakes, how many people can taste each, and the most marks from one judge
KEYS = ("flour", "butter", "eggs", "sweet", "flavour", "oven")
CAKES = [dict(name="Ginger Cake", sweet="treacle", flavour="ginger"), dict(name="Honey Cake", sweet="honey", flavour="cinnamon"),
         dict(name="Seed Cake", sweet="sugar", flavour="caraway seeds"), dict(name="Lemon Cake", sweet="sugar", flavour="lemon peel"),
         dict(name="Apple Cake", sweet="brown sugar", flavour="apple")]
AUNTS = ["Great-Aunt Ada", "Old Mrs Pottle", "Nurse Bracket", "Great-Aunt Hepzibah", "The Widow Tansy", "Cook, at the big house", "Miss Quince, who taught the infants"]
OVEN = ["hardly warm", "warm", "hot", "very hot", "as hot as it goes"]
OUNCES = dict(flour=(6, 8, 10, 12, 14), butter=(2, 4, 6, 8, 10))

# What anybody can see, when something is two or more out: too little of it, and then too much.
LOOKS = dict(flour=("It has run all over the plate.", "It has cracks in it that you could lose a spoon down."),
             butter=("It is coming apart in crumbs.", "It is sitting in a puddle of butter."),
             eggs=("It is as flat as a doormat.", "It has risen so far that it is leaning."),
             sweet=("It is very pale, and somebody who licked the spoon pulled a face.", "It is so sticky that a wasp has had to be helped."),
             flavour=("You can’t see any {flavour} in it at all.", "It has {flavour} sticking out of it in every direction."),
             oven=("The middle of it has sunk, and wobbles.", "The top is black, and there is smoke."))

# The five people who will taste things. Each has a sort of palate: what suits it, and how it is described.
PALATES = dict(
    count=(("honest", "shy"), "will say how many of the six are right, but not which"),
    wrong=(("grumpy", "proud"), "will tell you about the worst thing in it, and nothing else"),
    right=(("kind", "early"), "will find something nice to say, if there is anything"),
    dry=(("tidy", "dreamy"), "only notices the flour, the butter and the eggs"),
    more=(("daring", "chatty", "nosy", "nightowl"), "will say how many things there are too much of, and how many too little"))
WORST = ["Too {much} {thing}. I shan’t say it again.", "Not enough {thing}. You were being careful, and it shows."]
OVEN_WORST = ["That oven was too hot. You could shoe a horse in it.", "That oven wasn’t hot enough. This is a pudding."]
NICE = ["Oh, but the {thing} {is_} just right.", "I wouldn’t touch the {thing}. That is how it ought to be.", "Whoever thought of the {thing} should be proud of themselves."]
KIND = "It’s a lovely plate, isn’t it?"
PERFECT = "I haven’t got anything to say. That is it. That is the one."
COMMENTS = [(28, "“That is it,” said the judge, and had to sit down. “That is how she made it.”"), (24, "“Very nearly,” said the judge, and had another slice to make sure."),
            (18, "“There is a good cake in here somewhere,” said the judge."), (10, "“I have had worse,” said the judge, and thought about it, and left it there."), (0, "The judge asked whether anybody had lost a hat.")]
THEIRS = ["{a} has put a flower on it, to hide something.", "{a} says that it is meant to be that shape.", "{a} was up at four.", "{a} has made it exactly as they always make it, which is not how the recipe goes.",
          "{a} dropped it on the way, and has been very brave about it.", "{a} used a bigger tin, on purpose.", "{a} did not measure anything, and told everybody so.", "{a} says that the oven was looking at them."]


def show_day(day):
    while not almanac.is_baking_day(day):
        day = day.fromordinal(day.toordinal() + 1)
    return day


def _thing(now, key):
    return now["cake"][key] if key in ("sweet", "flavour") else key


def _able(village):
    return [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]


def _begin(village, day):
    today = village.minute // DAY
    dice = random.Random(f"bake-off {village.seed} {day.isoformat()}")
    people = _able(village)
    dice.shuffle(people)
    if len(people) < 11:
        return
    tasters = []
    for palate, (suits, _) in PALATES.items():
        who = next((p for t in suits for p in people if t in p.traits), people[0])
        people.remove(who)
        tasters.append(dict(who=who.id, palate=palate))
    people.sort(key=lambda p: (p.hobby != "baking", p.job != "baker"))           # and otherwise in the order that they were dealt
    right, known, maybe = {}, [], None
    while not right or all(right[key] == 3 for key in KEYS if key not in known and key != maybe):    # threes are what the bowl starts with
        right = {key: dice.randint(1, 5) for key in KEYS}
        known = dice.sample(KEYS, 3)
        maybe = known.pop()
    pair = sorted((right[maybe], right[maybe] + 1 if right[maybe] < 5 and (right[maybe] == 1 or dice.random() < 0.5) else right[maybe] - 1))
    past = village.baking["past"] if village.baking else []
    village.baking = dict(past=past, now=dict(day=today + (day - village.today()).days, cake=dict(dice.choice(CAKES)), aunt=dice.choice(AUNTS), right=right, known=known, maybe=[maybe, pair],
                                              tasters=tasters, bakers=[p.id for p in people[:5]], tries=[], entry=None))
    now = village.baking["now"]
    village.tell(f"Somebody has found the recipe for {_title(now)}, which nobody has tasted for forty years. The bake-off is on Saturday, and there is a stain on most of it.", "village", 5)


def _title(now):
    aunt = now["aunt"].split(",")[0]
    aunt = aunt[0].lower() + aunt[1:] if aunt.startswith("The ") else aunt
    return f"{aunt}’s {now['cake']['name']}"


def current(village):
    return village.baking["now"] if village.baking else None


def is_open(village):
    now = current(village)
    return bool(now) and village.minute < now["day"] * DAY + 14 * 60


def watch(village):
    """Called every ten minutes."""
    today = village.today()
    if current(village) and village.minute // DAY > current(village)["day"]:
        village.baking["now"] = None
    if not current(village) and today.month == 10 and village.minute % DAY >= OPENS:
        day = show_day(today)
        ahead = (day - today).days
        if day.year == today.year and ahead <= 5 and (ahead or village.minute % DAY < 12 * 60) and not any(p["year"] == today.year for p in (village.baking or {"past": []})["past"]):
            _begin(village, day)


def begin(village):
    """The bakers go to the hall, and so does whoever fancies some cake."""
    now = current(village)
    return [i for i in now["bakers"] if village.people[i].alive] if now and now["day"] == village.minute // DAY else []


# -- a practice cake ------------------------------------------------------------------
def _check(mix):
    if type(mix) is not dict or sorted(map(str, mix)) != sorted(KEYS) or any(type(mix[k]) is not int or not 1 <= mix[k] <= 5 for k in KEYS):
        raise ValueError("there is something missing from the bowl")
    return {key: mix[key] for key in KEYS}


def looks(now, mix):
    """What anybody can see is wrong with it, worst first."""
    out = {key: mix[key] - now["right"][key] for key in KEYS}
    return [dict(key=key, much=out[key] > 0, text=LOOKS[key][out[key] > 0].format(flavour=now["cake"]["flavour"]))
            for key in sorted(KEYS, key=lambda k: -abs(out[k])) if abs(out[key]) >= 2]


def _says(now, mix, palate, dice):
    out = {key: mix[key] - now["right"][key] for key in KEYS}
    good, bad = [k for k in KEYS if not out[k]], [k for k in KEYS if out[k]]
    if not bad:
        return PERFECT
    if palate == "count":
        return f"{words.NUMBERS[len(good)].capitalize()} of the six {'is' if len(good) == 1 else 'are'} right." if good else "Not one thing in this is right, and I am sorry to have to say it."
    if palate == "wrong":
        worst = max(abs(out[k]) for k in bad)
        key = dice.choice([k for k in bad if abs(out[k]) == worst])
        return (OVEN_WORST if key == "oven" else WORST)[out[key] < 0].format(thing=_thing(now, key), much="many" if _thing(now, key).endswith("s") else "much")
    if palate == "right":
        fresh = [k for k in good if k not in now["known"]] or good
        thing = _thing(now, dice.choice(fresh)) if good else ""
        return dice.choice(NICE).format(thing=thing, is_="are" if thing.endswith("s") else "is") if good else KIND
    if palate == "dry":
        n = sum(k in good for k in ("flour", "butter", "eggs"))
        return ["The flour, the butter and the eggs are all wrong.", "One of the flour, the butter and the eggs is right.", "Two of the flour, the butter and the eggs are right.",
                "The flour, the butter and the eggs are all just so."][n]
    much, little = sum(v > 0 for v in out.values()), sum(v < 0 for v in out.values())
    how = lambda n: "nothing" if not n else "one thing" if n == 1 else f"{words.NUMBERS[n]} things"
    return f"There is too much of {how(much)}, and too little of {how(little)}. I am counting the oven."


def bake(village, mix, tasters):
    now = current(village)
    if not is_open(village):
        raise ValueError("the oven is off")
    mix = _check(mix)
    if len(now["tries"]) >= PRACTICE:
        raise ValueError("there are no more eggs. The next cake has to be the real one")
    known = {t["who"]: t["palate"] for t in now["tasters"]}
    if type(tasters) is not list or len(tasters) != TASTERS or any(type(t) is not str or t not in known for t in tasters) or len(set(tasters)) != TASTERS:
        raise ValueError("two people have to taste it")
    dice = random.Random(f"taste {village.seed} {now['day']} {len(now['tries'])}")
    now["tries"].append(dict(mix=mix, said=[dict(who=who, text=_says(now, mix, known[who], dice)) for who in tasters]))


def enter(village, mix):
    now = current(village)
    if not is_open(village):
        raise ValueError("it is too late to put a cake in")
    now["entry"] = _check(mix)


# -- the show ---------------------------------------------------------------------------
def marks(now, mix):
    """Out of thirty. One thing slightly out costs three."""
    return max(1, 3 * MOST - 3 * sum(abs(mix[k] - now["right"][k]) for k in KEYS))


def result(village):
    """Four o'clock. Everybody has had some of everything."""
    now = current(village)
    if not now or now["day"] != village.minute // DAY:
        return None
    dice, table = random.Random(f"judge {village.seed} {now['day']}"), []
    lines = dice.sample(THEIRS, 5)
    for i, line in zip(now["bakers"], lines):
        p = village.people[i]
        if p.alive:
            score = dice.randint(17, 26) if p.hobby == "baking" or p.job == "baker" else dice.randint(5, 21)
            table.append(dict(id=i, name=p.name, score=score, text=line.format(a=p.first)))
    mix = now["entry"] or (now["tries"][-1]["mix"] if now["tries"] else None)
    if mix:
        you = village.people[village.you["id"]] if village.you else None
        score = marks(now, mix)
        table.append(dict(id="you", name=you.name if you else "You", score=score, text=next(t for least, t in COMMENTS if score >= least)))
    table.sort(key=lambda t: (-t["score"], t["id"] != "you"))
    mine = next((n for n, t in enumerate(table) if t["id"] == "you"), None)
    today, first = village.today(), table[0]
    village.baking["past"] = (village.baking["past"] + [dict(year=today.year, title=_title(now), table=table, place=mine + 1 if mine is not None else 0, mix=mix,
                                                             looks=[x["text"] for x in looks(now, mix)] if mix else [], card=_card(now, True), cake=now["cake"], bad=looks(now, mix) if mix else [])])[-12:]
    village.baking["now"] = None
    if first["id"] == "you":
        who = first["name"] if village.you else "somebody who does not even live here"
        return f"The bake-off has been won by {who}, with {first['score']} marks out of thirty. {first['text']}", [village.people[village.you["id"]]] if village.you else []
    winner = village.people[first["id"]]
    winner.mood += 12
    return f"{winner.name} won the bake-off, with {first['score']} marks out of thirty. {first['text']}", [winner]


# -- the page -----------------------------------------------------------------------------
def amount(now, key, n):
    if key in OUNCES:
        return f"{OUNCES[key][n - 1]} ounces of {key}"
    if key == "eggs":
        return "1 egg" if n == 1 else f"{n} eggs"
    if key == "oven":
        return f"an oven that is {OVEN[n - 1]}"
    return f"{n} spoonful{'s' if n > 1 else ''} of {_thing(now, key)}"


def _card(now, plain=False):
    """The recipe, as far as it can be read. The stains stay stains until the show is over."""
    card = []
    for key in KEYS:
        n = now["right"][key]
        if plain or key in now["known"]:
            card.append(dict(key=key, text=amount(now, key, n), state="clear"))
        elif key == now["maybe"][0]:
            a, b = (amount(now, key, m) for m in now["maybe"][1])
            card.append(dict(key=key, text=f"{a}, or it might be {b}", state="smudged"))
        else:
            card.append(dict(key=key, text={"flour": "ounces of flour", "butter": "ounces of butter", "eggs": "eggs", "oven": "an oven that is"}.get(key, f"spoonfuls of {_thing(now, key)}"), state="gone"))
    return card


def page(village):
    now, past = current(village), list(reversed(village.baking["past"])) if village.baking else []
    if not now:
        today = village.today()
        done = any(p["year"] == today.year for p in past)
        day = show_day(today.replace(year=today.year + 1, month=1, day=1) if done else today)
        return dict(on=False, day=f"{day:%A} {day.day} {day:%B %Y}", past=past)
    ahead = now["day"] - village.minute // DAY
    people = village.people
    known = {key: now["right"][key] for key in now["known"]}
    first = {key: known.get(key, now["maybe"][1][0] if key == now["maybe"][0] else 3) for key in KEYS}
    return dict(on=True, open=is_open(village), ahead=ahead, title=_title(now), cake=now["cake"], card=_card(now), known=now["known"], past=past, practice=PRACTICE, entry=now["entry"],
                start=now["tries"][-1]["mix"] if now["tries"] else first, choices=[dict(key=key, name=_thing(now, key), amounts=[amount(now, key, n) for n in range(1, 6)]) for key in KEYS],
                tasters=[dict(id=t["who"], first=people[t["who"]].first, about=PALATES[t["palate"]][1]) for t in now["tasters"]],
                bakers=[dict(id=i, name=people[i].name) for i in now["bakers"]],
                tries=[dict(mix=t["mix"], bad=looks(now, t["mix"]), said=[dict(id=s["who"], first=people[s["who"]].first, text=s["text"]) for s in t["said"]]) for t in now["tries"]])
