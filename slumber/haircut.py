"""Haircuts, in your kitchen.

Somebody's sitting on the good chair with a towel round their neck, and they've cut a picture out of a magazine. You've got the
scissors. You can always take a bit more off. You can't put any back.

A head has 56 bits of hair on it: 41 from one ear to the other, over the top, and then 15 in the fringe. Each of them is a number,
which is how long it is. Whoever it is would like all of them to be as long as they are in the picture. Too long doesn't matter
very much, because you can always say that it'll settle. Too short matters twice as much.
"""
import math
import random

from . import gossip, resident

DAY = 1440
ROUND, FRINGE, STAR, A_DAY, GROWS, KEEPS = 41, 15, 5, 2, 28, 24
BITS = ROUND + FRINGE

# What they'd like: what they call it, what they say, how long it is at a place between -1 (one ear) and 1 (the other), and the
# same for the fringe. Only add new ones at the end.
WISHES = {
    "trim": ("Just the ends", "“Just the ends,” says {a}. “I don’t want anybody to notice.”", lambda x: 38, lambda x: 26),
    "short": ("Short", "“Short,” says {a}. “I don’t want to have to think about it again until August.”", lambda x: 9, lambda x: 6),
    "sides": ("Short at the sides", "“Off the sides, and leave the top,” says {a}. “I like to have something to comb.”", lambda x: 30 if abs(x) < .42 else 6, lambda x: 12),
    "fringe": ("Only the fringe", "“It’s only the fringe,” says {a}. “I’ve walked into the pond twice.”", lambda x: 60, lambda x: 11),
    "pudding": ("The pudding basin", "“My mother used a basin,” says {a}, “and I’ve never been so happy.”", lambda x: 16 if abs(x) < .8 else 7, lambda x: 20),
    "cockatoo": ("The cockatoo", "“I’ve seen a bird that I liked,” says {a}.", lambda x: 54 if abs(x) < .16 else 7, lambda x: 5),
    "ramp": ("Up at one end", "“Long at that side, and short at that side,” says {a}. “It’s so that I know which way I’m facing.”", lambda x: 28 - 21 * x, lambda x: 20 - 12 * x),
    "dandelion": ("The dandelion", "“Round,” says {a}. “As if you could blow on it.”", lambda x: 32, lambda x: 4),
    "flat": ("Flat on the top", "“Flat on the top,” says {a}. “So that I can put a cup of tea on it.”", lambda x: max(7, (74 / max(.2, math.cos(math.radians(115 * x))) - 56) if abs(x) < .5 else 7), lambda x: 6),
    "castle": ("The castle", "“Like that,” says {a}, pointing at a castle.", lambda x: 32 if int((x + 1) * 4.499) % 2 == 0 else 13, lambda x: 12),
    "ears": ("Round the ears", "“I’d only like to be able to hear,” says {a}. “It’s been very quiet since March.”", lambda x: 56 if abs(x) < .6 else 6, lambda x: 24),
    "curtains": ("Curtains", "“Open in the middle,” says {a}, “like at the pictures.”", lambda x: 24, lambda x: 7 + 29 * abs(x) ** 1.5),
    "horns": ("Two bits left", "“Leave me two bits sticking up,” says {a}. “They’re for a bet.”", lambda x: 50 if .24 < abs(x) < .46 else 9, lambda x: 8),
    "cat": ("Ears", "“I’d like to look a little bit like the cat,” says {a}. “Don’t say anything to the cat.”", lambda x: 52 - 260 * abs(abs(x) - .32) if abs(abs(x) - .32) < .16 else 9, lambda x: 10),
}
CHAT = {
    "chatty": "“I don’t like to talk while I’m having it done,” says {a}, and does, for eleven minutes.", "nosy": "“What’s in that cupboard?” says {a}, turning round. You nearly have an ear off.", "kind": "“You’re doing ever so well,” says {a}. “It looks lovely.” {a} can’t see it.",
    "grumpy": "“It was better when it was sixpence,” says {a}. You aren’t charging.", "shy": "{a} whispers something. You have to take your scissors out of it to hear. It was “sorry”.", "proud": "“People will ask where I had it done,” says {a}.",
    "dreamy": "“I went to sleep once,” says {a}, “and woke up as somebody else.”", "tidy": "{a} is catching the bits, and putting them in order of size.", "daring": "“You can shut your eyes if you like,” says {a}. “I have.”",
    "honest": "“I’ll tell you if I don’t like it,” says {a}. “I’m only saying.”", "early": "“I’ve been sitting here since six,” says {a}. “You were in your dressing gown.”", "nightowl": "“Is it still today?” says {a}.",
}
# What they say when the towel comes off.
LIKED = {
    "chatty": "“OH,” says {a}, and is gone before you’ve put the scissors down, to show everybody.", "nosy": "“Can I see the back?” says {a}. “Can I see the back of the back?”", "kind": "“You should be on the television,” says {a}, and gives you a jar of something.",
    "grumpy": "“It’ll do,” says {a}. {a} looks in every window on the way home.", "shy": "{a} goes pink, all the way up, and you can see all of it now.", "proud": "“Yes,” says {a}, to the mirror. “There you are.”",
    "dreamy": "“That’s who I thought I was,” says {a}.", "tidy": "{a} gets out a ruler, and puts it away again, smiling.", "daring": "“I look dangerous,” says {a}. “Do I look dangerous?”",
    "honest": "“I’ll be honest,” says {a}. “I thought that you’d make a mess of it. You haven’t.”", "early": "“I’ll be up at four, to look at it,” says {a}.", "nightowl": "“I’m going to stay up and look at it,” says {a}.",
}
HATED = {
    "chatty": "{a} doesn’t say anything. {a} has never not said anything before.", "nosy": "“I don’t want to know,” says {a}, who’s never said that before, either.", "kind": "“It’s very cool, round the back,” says {a}, kindly. “There’s a breeze.”",
    "grumpy": "“I see,” says {a}. “Right. I see.”", "shy": "{a} asks, very quietly, whether they could possibly keep the towel.", "proud": "“Turn it round,” says {a}. “The mirror. Turn it round.”",
    "dreamy": "“Perhaps it’s a dream,” says {a}, and goes and has a lie-down, in case.", "tidy": "{a} has picked up the bits, and would like to know whether they go back on.", "daring": "“Well,” says {a}, “I’ve jumped off the church roof, and that was better.”",
    "honest": "“I’ll be honest with you,” says {a}, and is, until quarter past.", "early": "“It’s early days,” says {a}. “It might settle by 2031.”", "nightowl": "“I’ll only go out when it’s dark,” says {a}. “I do anyway.”",
}
NEARLY = ["“It’ll settle,” says {a}. “They always do. How long does it take, to settle?”", "“It’s the right colour,” says {a}.", "{a} looks at the picture, and then at the mirror, and then at the picture upside down.", "“If I stand like this,” says {a}, with their head on one side.", "“It’s very nearly it,” says {a}. “It’s next door to it.”"]
HATS = ["{name} has got a hat on, indoors, and in the bath. Nobody’s to ask.", "{name} has had a haircut. The swallows have gone back to have another look at it.", "{name} has had a haircut, and has cancelled everything until it’s grown out."]


def wish(key, start=None):
    """How long every bit of it ought to be. It can't be longer than it is to begin with."""
    _, _, over, front = WISHES[key]
    want = [over(n / (ROUND - 1) * 2 - 1) for n in range(ROUND)] + [front(n / (FRINGE - 1) * 2 - 1) for n in range(FRINGE)]
    return [int(round(max(3, min(60, w, start[n] if start else 60)))) for n, w in enumerate(want)]


def grown(village, number):
    """What it's like when they sit down. It hasn't been cut since the spring."""
    dice = random.Random(f"hair {village.seed} {number}")
    return [dice.randint(50, 60) for _ in range(ROUND)] + [dice.randint(34, 44) for _ in range(FRINGE)]


def how_far(cut, want):
    """How far out it is, on average. Too short counts double."""
    return sum(max(got - ought, (ought - got) * 2) for got, ought in zip(cut, want)) / len(want)


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, cuts=[]), **(village.haircuts or {}))


def _now(village, book):
    now = book["now"]
    person = now and village.people.get(now["who"])
    return now if person and now["day"] == village.minute // DAY and person.alive and not person.left else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def start(village):
    """There's somebody at the kitchen door, and they've brought their own towel."""
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("there’s already somebody in the chair")
    lately = {one["who"] for one in book["cuts"] if one["day"] > day - GROWS}
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if p.age(village.today()) >= 5 and p.id not in lately and not (p.you or p.guest or p.visiting or p.left)]
    if _more(village, book) <= 0 or not folk:
        raise ValueError("nobody else wants one today. They’ve seen the last one")
    dice = random.Random(f"haircut {village.seed} {book['number']}")
    person, had = dice.choice(folk), [one["key"] for one in book["cuts"][:8]]
    key = dice.choice([k for k in WISHES if k not in had])
    known = [s for s in village.stories if person.id in s["heard"] and s["who"] != person.id and not village.people[s["who"]].you]
    chat = [CHAT[person.traits[0]].format(a=person.first), CHAT[person.traits[1]].format(a=person.first)]
    if known:
        story = known[-1]
        chat.insert(1, f"“Did you hear?” says {person.first}. “{gossip.wording(village.people, story['versions'][story['heard'][person.id]])}.”")
    village.haircuts = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                            now=dict(day=day, number=book["number"], who=person.id, key=key, chat=chat, over=False, cut=None, said="", how=""))


def finish(village, number, cut):
    """The towel comes off, and they have a look in the mirror."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("there’s nobody in the chair")
    before = grown(village, number)
    if type(cut) is not list or len(cut) != BITS or any(type(n) is not int or not 0 <= n <= was for n, was in zip(cut, before)):
        raise ValueError("you can’t put it back on")
    if cut == before:
        raise ValueError("you haven’t cut any of it")
    person, dice, out = village.people[now["who"]], random.Random(f"mirror {village.seed} {number}"), how_far(cut, wish(now["key"], before))
    how = "good" if out <= 6 else "nearly" if out <= 11 else "bad"
    said = (LIKED[person.traits[0]] if how == "good" else dice.choice(NEARLY) if how == "nearly" else HATED[person.traits[0]]).format(a=person.first)
    book.update(good=book["good"] + (how == "good"), now=dict(now, over=True, cut=cut, said=said, how=how),
                cuts=[dict(who=person.id, name=person.name, key=now["key"], cut=cut, how=how, day=now["day"]), *book["cuts"]][:KEEPS])
    village.haircuts = book
    person.mood = max(0, min(100, person.mood + dict(good=8, nearly=1, bad=-6)[how]))
    resident.noticed(village, person, dict(good=10, nearly=2, bad=-5)[how], dict(good="{me} cut my hair, and it was just like the picture", nearly="{me} cut my hair, and it was nearly like the picture", bad="{me} cut my hair, and I had to wear a hat until it grew")[how])
    if how == "bad":
        village.tell(dice.choice(HATS).format(name=person.name), "village", 2, [person])
    elif how == "good" and book["good"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has cut five people’s hair, and all five of them have been seen without a hat.", "village", 3, [me] if me else [])


def tally(village):
    got = _book(village)["good"]
    return got, got >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        person, name, before = village.people[now["who"]], WISHES[now["key"]], grown(village, now["number"])
        shown = dict(number=now["number"], who=dict(id=person.id, name=person.name, first=person.first), called=name[0], asks=name[1].format(a=person.first), grown=before, wish=wish(now["key"], before), chat=now["chat"],
                     over=now["over"], cut=now["cut"], said=now["said"], how=now["how"])
    got, star = tally(village)
    day = village.minute // DAY
    return dict(now=shown, more=_more(village, book), got=got, star=star, need=STAR,
                cuts=[dict(id=one["who"], name=one["name"], here=bool(village.people.get(one["who"]) and village.people[one["who"]].alive), called=WISHES[one["key"]][0], cut=one["cut"], how=one["how"], grown=day - one["day"] >= GROWS) for one in book["cuts"] if one["key"] in WISHES])
