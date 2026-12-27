"""Telling the bees.

It is an old custom, and people who keep bees will tell you that it isn't one. When something happens, somebody has
to go down to the hive and say so, politely, or the bees will take offence and leave. What this hive can't abide is
being told something that didn't happen.

Every morning there are three pieces of news to choose from. One of them is true, word for word. In the other two the
thing happened, but it happened to somebody else. The truth has been on the News page, for anybody who was listening.
Whatever the bees are told goes into the honey. It uses dice of its own, so that nothing else depends on it.
"""

import random
import re

from . import resident

DAY = 1440
OPENS, SHUTS = 7 * 60, 21 * 60
LATELY = 4 * DAY               # how far back counts as news
LONGEST = 170                  # letters. Bees have a good deal to get on with
JAR = 5                        # true things to a jar
SHELF = 12                     # jars that are kept
REMEMBERED = 40                # things that they won't want to hear twice

# What sort of news it is, going by the part of the village's records that it was written down in.
SORTS = dict(romance="love", friendship="love", birth="love", birthday="love", farewell="sad", departure="sad", feud="cross", gossip="cross",
             incident="daft", event="daft", sport="daft", village="daft", nature="wild", arrival="new")
SOLEMN = ("birth", "farewell", "departure", "arrival")       # nobody would make one of these up
# How the honey tastes, what the bees do when they hear it, and what is written on the jar, if there is mostly that in it.
TASTES = {
    "love": ("rose", "They liked that. They go up in one piece, and come round again as a heart.", "It is very sweet, and it has got on everything."),
    "sad": ("heather", "They go quiet, all of them, and then they come out slowly. It is a tear. Nobody taught them that.", "It is dark, and it takes its time. Have it by yourself."),
    "cross": ("nettle", "There is a different sort of hum. They come out in two halves, and cross.", "It has an edge to it. It goes with cheese, and with not speaking."),
    "daft": ("clover", "It goes round the hive twice, getting louder. Bees can’t laugh, but they can do this.", "It won’t stay on the toast."),
    "wild": ("lime blossom", "They knew that already, and are very polite about it. They do you a flower.", "It tastes of being outside. There is a bit of leaf in it."),
    "new": ("apple blossom", "They will want to go round and look. In the meantime, they have built it.", "It hasn’t made up its mind yet. Give it a year."),
}
LIED = ["The humming stops. It is surprising how loud that is.", "One bee comes out, looks at you, and goes in to tell the rest.", "They have all gone in, and something has been pushed across the door."]
BY_WHOM = "It wasn’t {a} at all."
NEWS = ["{you} has been telling the bees, and there is a jar of honey to show for it. The label says {label}.", "There is a jar of honey on the shelf in the shop, from the hive at the allotments. It is {label}, because of what {you} has been saying to them."]


def _dice(village, what):
    return random.Random(f"bees {village.seed} {village.minute // DAY} {what}")


def _short(line):
    """The first sentence, which is all that they have time for."""
    return re.split(r"(?<=[.!?])\s", line["text"])[0]


def _worth(village, line):
    """Whether this can be told to a bee: something that somebody did, in one sentence that makes sense by itself."""
    if line["kind"] not in SORTS or not line["who"] or village.minute - line["t"] > LATELY:
        return False
    person, text = village.people.get(line["who"][0]), _short(line)
    return bool(person) and person.name in text and len(text) <= LONGEST and text.count("“") == text.count("”") and text[-1] in ".!?”"


def _somebody_else(village, line, dice):
    """The same thing, as done by somebody who didn't do it. Nobody at all, if that can't be managed."""
    real, text = village.people[line["who"][0]], _short(line)
    could = [p for p in village.living() if p.id not in line["who"] and (p.she, p.plural, village.is_adult(p)) == (real.she, real.plural, village.is_adult(real))
             and not (p.guest or p.visiting or p.you) and p.first not in text and p.last != real.last]
    dice.shuffle(could)
    for p in could:
        said = re.sub(rf"\b{re.escape(real.first)}\b", lambda _: p.first, text.replace(real.name, p.name))
        if not any(one["text"].startswith(said) for one in village.chronicle):
            return dict(text=said, true=False, real=text, blamed=p.first)
    return None


def watch(village):
    """Every morning, find three things to say."""
    today, now = village.minute // DAY, village.minute % DAY
    if not OPENS <= now < SHUTS or village.bees and village.bees["day"] == today:
        return
    book = village.bees or dict(spoons=[], jars=[], made=0, right=0, wrong=0, told=[], clean=True, star=False)
    dice = _dice(village, "news")
    lines = [line for line in village.chronicle if line["id"] not in book["told"] and _worth(village, line)]
    seen, fresh = set(), []
    for line in lines:                                          # the same words twice would be giving it away
        if _short(line) not in seen:
            seen.add(_short(line))
            fresh.append(line)
    if len(fresh) < 3:
        return
    # A birth, or somebody going for good, has to be told before anything else does.
    solemn = [line for line in fresh if line["kind"] in SOLEMN]
    # After that the bees like a change, or it would all be about people dropping things, and the honey would be clover.
    had = book["spoons"][-2:]
    sorts = sorted({SORTS[line["kind"]] for line in fresh})
    sort = dice.choice([one for one in sorts if one not in had] or sorts)
    true = solemn[-1] if solemn else dice.choice([line for line in fresh if SORTS[line["kind"]] == sort])
    rest = [line for line in fresh if line is not true and line["kind"] not in SOLEMN]
    dice.shuffle(rest)
    wrong = []
    for line in rest:
        other = _somebody_else(village, line, dice)
        if other and len(wrong) < 2:
            wrong.append(other)
    if len(wrong) < 2:
        return
    news = [dict(text=_short(true), true=True, real="", blamed="")] + wrong
    dice.shuffle(news)
    village.bees = dict(book, day=today, news=news, sort=SORTS[true["kind"]], line=true["id"], picked=None, said="")


def current(village):
    """This morning's news, if there is any."""
    book = village.bees
    return book if book and book["day"] == village.minute // DAY else None


def is_open(village):
    return bool(current(village)) and village.bees["picked"] is None and OPENS <= village.minute % DAY < SHUTS


def label(spoons):
    """What to write on a jar: what there is most of, and what there is a little of."""
    order = sorted(set(spoons), key=lambda sort: (-spoons.count(sort), spoons.index(sort)))
    text = f"{TASTES[order[0]][0]} honey"
    return text if len(order) == 1 else f"{text}, with a little {TASTES[order[1]][0]} in it"


def tell(village, n):
    """Knock, and say it."""
    book = current(village)
    if not book or not is_open(village):
        raise ValueError("they don’t want to hear any more today" if book and book["picked"] is not None else "they are asleep, and it isn’t a good idea to wake them")
    if type(n) is not int or not 0 <= n < len(book["news"]):
        raise ValueError("that isn’t news")
    one, dice = book["news"][n], _dice(village, "told")
    book["picked"] = n
    book["told"] = (book["told"] + [book["line"]])[-REMEMBERED:]
    if not one["true"]:
        book["wrong"] += 1
        book["clean"] = False
        book["said"] = f"{dice.choice(LIED)} {BY_WHOM.format(a=one['blamed'])}"
        return book["said"]
    book["right"] += 1
    book["spoons"] = book["spoons"] + [book["sort"]]
    book["said"] = TASTES[book["sort"]][1]
    if len(book["spoons"]) >= JAR:
        name = label(book["spoons"])
        book["jars"] = ([dict(label=name, spoons=book["spoons"], date=f"{village.today().day} {village.today():%B %Y}")] + book["jars"])[:SHELF]
        book.update(spoons=[], made=book["made"] + 1, star=book["star"] or book["clean"], clean=True)
        you = resident.you(village) if village.you else None
        village.tell(dice.choice(NEWS).format(you=you.name if you else "a visitor", label=name), "nature", 4, [you] if you else [])
        book["told"] = (book["told"] + [village.chronicle[-1]["id"]])[-REMEMBERED:]       # they know about that
    return book["said"]


def page(village):
    """What there is to say, without saying which of it is true."""
    book, now = village.bees or dict(spoons=[], jars=[], made=0, right=0, wrong=0), village.minute % DAY
    today = current(village)
    out = dict(open=is_open(village), asleep=not OPENS <= now < SHUTS, winter=village.today().month in (11, 12, 1, 2), news=[], picked=None, said="", sort="", need=JAR,
               spoons=book["spoons"], made=book["made"], right=book["right"], wrong=book["wrong"], tastes={key: name for key, (name, _, _) in TASTES.items()},
               jars=[dict(jar, goes=TASTES[max(jar["spoons"], key=lambda s: (jar["spoons"].count(s), -jar["spoons"].index(s)))][2]) for jar in book["jars"]])
    if today:
        done = today["picked"] is not None
        out.update(news=[dict(text=one["text"], **(dict(true=one["true"], real=one["real"]) if done else {})) for one in today["news"]], picked=today["picked"], said=today["said"])
        if done:
            out["sort"] = today["sort"] if today["news"][today["picked"]]["true"] else ""
            out["filled"] = bool(out["sort"]) and not book["spoons"]
    return out
