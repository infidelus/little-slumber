"""
The editor's desk. From Thursday morning until it goes to press on Saturday, somebody else
has to choose the front page of the Gazette, because the usual editor has gone to lie down.

You pick three stories out of the week's news, write the headlines, and choose the
photograph. On Saturday people decide whether it is worth a biscuit. They want to read about
themselves, and then about people they know, and then about whatever it is that they care
about, which depends on who they are. The first story counts for more than the others.

There is a cat in the office, which will choose three stories by sitting on them. It is always
possible to say how many copies the cat would have sold, and how many was the most that
anybody could. If you leave it all alone, the paper comes out as it always does.

It uses dice of its own, so that nothing else depends on it.
"""
import itertools
import random

from . import words

DAY = 1440
OPENS = 9 * 60                 # on a Thursday
PRESS = 6 * 60                 # on a Saturday
THURSDAY, SATURDAY = 3, 5
FRONT = 3
SHARE = (1.5, 1, 1)            # how much more people look at the top of the page
LONGEST = 44                   # letters in a headline
MOST = 14                      # stories to choose from
OWN_COPIES = 3                 # how many somebody buys if they are in it
PICTURES = ("green", "pond", "bridge", "wood", "field", "allotments", "churchyard", "church", "pub", "shop", "bakery", "school", "hall", "surgery", "farm")

# What sort of story it is, in a word or two.
SORTS = dict(romance="love", farewell="funerals", birth="babies", mystery="crime", event="outings", feud="quarrels", friendship="people being nice", departure="people leaving", arrival="people arriving", gossip="gossip",
             incident="mishaps", birthday="birthdays", village="village news", christmas="Christmas", ghost="ghosts", resident="newcomers", quiz="quizzes", postcard="postcards", visitor="visitors", panto="the pantomime", cat="cats",
             council="the council", fishing="fishing", annual="looking back", veg="vegetables", stranger="the stranger", nature="wildlife", sport="sport", tea="tea", pie="pies", beast="the Beast", tune="the tune")

# What people like to read about.
HOBBIES = {"vegetables": ("veg",), "fishing": ("fishing",), "birdwatching": ("nature",), "bell-ringing": ("event",), "darts": ("sport",), "painting": ("village",), "knitting": ("birth", "tea"),
           "baking": ("pie", "event"), "model trains": ("arrival", "departure"), "metal detecting": ("mystery",), "poetry": ("romance", "ghost"), "cribbage": ("quiz", "sport")}
TRAITS = {"chatty": ("gossip",), "nosy": ("stranger", "gossip"), "kind": ("friendship", "birth"), "grumpy": ("feud", "council"), "shy": ("nature", "cat"), "proud": ("resident", "event"),
          "dreamy": ("ghost", "stranger"), "tidy": ("council",), "daring": ("incident", "fishing"), "honest": ("mystery",), "early": ("village",), "nightowl": ("ghost", "mystery")}
ABOUT = ["{a}: THE FACTS", "{a} SPEAKS OUT", "NOT {a} AGAIN", "IS IT {a}?", "{a}, IN FULL", "WE NEED TO TALK ABOUT {a}", "{a} DID WHAT?", "'NO COMMENT,' SAYS {a}", "{a}: OUR VERDICT"]
SPARE = ["IT HAS COME TO THIS", "MAKE OF IT WHAT YOU WILL", "WELL, WELL", "NOBODY IS SURPRISED", "WHAT NEXT?", "WE WERE THERE", "WE WEREN'T THERE", "THIS IS NOT A DRILL"]

PLEASED = ["{a} bought three copies, and has left one open on the bus.", "{a} has cut it out, and is pretending that it was for the crossword.", "{a} has framed it, slightly crooked.", "{a} has read it aloud to a cat."]
CROSS = ["{a} bought all three copies in the shop, so that nobody else could.", "{a} would like a word with whoever chose the front page.", "{a} has asked for a correction, an apology and a biscuit.", "{a} says that it didn’t happen, and that it wasn’t as bad as that."]
UNMOVED = ["{a} read it in the shop, all of it, and put it back.", "{a} says that there was nothing in it, and there usually isn’t.", "{a} has borrowed next door’s.", "{a} only wanted something to put the chips in."]
READERS = ["{a} turned straight to the front page, which is where it was.", "{a} says that it is the best one since the one about the goose.", "{a} missed the bus, and didn’t mind."]


def is_open(village):
    today, now = village.today().weekday(), village.minute % DAY
    return today == THURSDAY and now >= OPENS or today == THURSDAY + 1 or today == SATURDAY and now < PRESS


def _press_day(village):
    return village.minute // DAY + (SATURDAY - village.today().weekday()) % 7


def _week(village):
    """This week's news, with the most important first. The usual editor has never got any further than this."""
    since = _press_day(village) * DAY + PRESS - 7 * DAY
    news = [l for l in village.chronicle if l["t"] >= since and l["kind"] != "paper" and l["weight"] >= 4]
    kinds, found = {}, []
    for line in sorted(news, key=lambda l: (-l["weight"], -l["t"])):
        kinds[line["kind"]] = kinds.get(line["kind"], 0) + 1
        if kinds[line["kind"]] <= 3:
            found.append(line)
    return found[:MOST]


def _headlines(village, line):
    """Something to be going on with, for anybody who can't think of one."""
    from .gazette import HEADLINES
    dice = random.Random(f"headline {village.seed} {line['id']}")
    about = [h.format(a=village.people[line["who"][0]].first.upper()) for h in dice.sample(ABOUT, 3)] if line["who"] and line["who"][0] in village.people else []
    usual = list(HEADLINES.get(line["kind"], ["NEWS"]))
    dice.shuffle(usual)
    return (about + usual[:3 if about else 2] + dice.sample(SPARE, 3))[:6]


def _tidy(text):
    if type(text) is not str or not text.isprintable():
        raise ValueError("the printer can’t read that headline")
    text = " ".join(text.split())
    if not text:
        raise ValueError("every story needs a headline")
    if len(text) > LONGEST:
        raise ValueError("that headline would go off the edge of the page")
    return text.upper()


def send(village, picks, photo):
    """Send it to the printer. You can change your mind until Saturday."""
    if not is_open(village):
        raise ValueError("the editor is back, and has the chair")
    week = {l["id"]: l for l in _week(village)}
    most = min(FRONT, len(week))
    if type(picks) is not list or len(picks) != most or not most:
        raise ValueError(f"the front page has room for {words.NUMBERS[FRONT]} stories, and it looks odd with any other number")
    chosen = []
    for pick in picks:
        if type(pick) is not list or len(pick) != 2 or type(pick[0]) is not int or pick[0] not in week or pick[0] in [c[0] for c in chosen]:
            raise ValueError("that is not one of this week’s stories")
        chosen.append([pick[0], _tidy(pick[1])])
    if type(photo) is not str or photo not in PICTURES or photo not in village.map.places:
        raise ValueError("nobody has a photograph of that")
    book = village.desk or dict(issues=0, beaten=0, best=0, last=None)
    village.desk = dict(book, press=_press_day(village), picks=chosen, photo=photo)
    return dict(said="It has gone to the printer, who sighed. It comes out at six o’clock on Saturday morning.")


def _likes(person):
    return {kind for kind in HOBBIES.get(person.hobby, ())} | {kind for t in person.traits for kind in TRAITS.get(t, ())}


def _wants(village, person, line):
    """How much somebody would like to read a story, or None if they are in it."""
    if person.id in line["who"]:
        return None
    known = any(q in village.people and (village.related(person, village.people[q]) or person.relations.get(q, 0) > 45) for q in line["who"])
    return line["weight"] / 25 + 1.5 * (line["kind"] in _likes(person)) + 1.5 * known


def sales(village, week, day):
    """Something that says how many copies any three of this week's stories would sell, given their places in the list."""
    readers = _readers(village)
    wants = [[_wants(village, p, line) for line in week] for p in readers]
    fussy = [random.Random(f"biscuit {village.seed} {day} {p.id}").uniform(1, 5) for p in readers]

    def buys(n, front):
        """Most people buy one or none."""
        mine = [wants[n][i] for i in front]
        return OWN_COPIES if None in mine else int(sum(share * want for share, want in zip(SHARE, mine)) > fussy[n])

    return lambda front: [buys(n, front) for n in range(len(readers))]


def _readers(village):
    return sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def front_page(village):
    """What you chose, if you did, for gazette.py to print: the stories, their headlines, and the photograph."""
    book = village.desk
    if not book or book.get("press") != village.minute // DAY or not book["picks"]:
        return [], None
    lines = {l["id"]: l for l in village.chronicle}
    return [(lines[i], head) for i, head in book["picks"] if i in lines], book["photo"]


def on_sale(village, chosen):
    """Saturday morning, and it is in the shop. Returns something to go at the bottom of the paper."""
    book, day, lines = village.desk, village.minute // DAY, [line for line, _ in chosen]
    readers, dice, said = _readers(village), random.Random(f"readers {village.seed} {day}"), []
    week = lines + [line for line in _week(village) if line not in lines]
    selling, size = sales(village, week, day), len(lines)
    bought = {p.id: n for p, n in zip(readers, selling(range(size)))}
    sold, cat = sum(bought.values()), sum(selling(dice.sample(range(len(week)), size)))
    most = max(sum(selling(front)) for front in itertools.permutations(range(len(week)), size))
    you = village.people.get(village.you["id"]) if village.you else None
    named = {i: line for line in reversed(lines) for i in line["who"]}

    def remark(people, lines_to_say):
        if people:
            person = dice.choice(people)
            said.append([person.id, dice.choice(lines_to_say).format(a=person.first)])

    sore = [p for p in readers if p.id in named and named[p.id]["kind"] in ("incident", "gossip", "feud", "mystery")]
    glad = [p for p in readers if p.id in named and p not in sore]
    remark(sore, CROSS)
    remark(glad, PLEASED)
    remark([p for p in readers if bought[p.id] == 1], READERS)
    remark([p for p in readers if not bought[p.id]], UNMOVED)
    for person in sore + glad:
        person.mood += 5 if person in glad else -4
        if you:
            village.recall(person, you, 7 if person in glad else -7, f"{you.first} put {person.first} on the front page")
    result = dict(sold=sold, cat=cat, most=most, said=said[:3], editor=you.name if you else "a visitor", record=sold > book["best"] and book["issues"] > 0)
    village.desk = dict(issues=book["issues"] + 1, beaten=book["beaten"] + (sold > cat), best=max(book["best"], sold), last=dict(result, day=day), press=-1, picks=[], photo=None)
    return result


def page(village):
    book, open_now = village.desk or dict(issues=0, beaten=0, best=0, last=None, press=-1, picks=[], photo=None), is_open(village)
    last = book["last"]
    found = dict(open=open_now, issues=book["issues"], beaten=book["beaten"], best=book["best"], longest=LONGEST, front=FRONT, title=f"The {village.names['village']} Gazette",
                 last=dict(last, said=[text for _, text in last["said"]]) if last else None)
    if open_now:
        sent = book["press"] == _press_day(village)
        found.update(stories=[dict(id=l["id"], text=l["text"], when=f"{village.date_of(l['t']):%A}", sort=SORTS.get(l["kind"], "news"), heads=_headlines(village, l)) for l in _week(village)], sent=sent, key=_press_day(village),
                     picks=book["picks"] if sent else [], photo=book["photo"] if sent else None, photos=[[k, village.map.places[k]["name"]] for k in PICTURES if k in village.map.places], today=village.today().weekday() - THURSDAY,
                     taste=_taste(village))
    return found


def _taste(village):
    """What the readers say that they like, with the most popular first."""
    fond = {}
    for person in _readers(village):
        for kind in _likes(person):
            fond[kind] = fond.get(kind, 0) + 1
    return [[SORTS[kind], n] for kind, n in sorted(fond.items(), key=lambda f: (-f[1], f[0]))]
