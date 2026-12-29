"""
The problem page. Dorothea did it for forty years, and has gone on a cruise with a reader.

The letters are about things that are really so: a quarrel, a story that has got out of
hand, somebody by themselves. Nobody signs them. There are always three answers, which are
to speak up, to do something kind, or to leave it alone, and which of those is any good
depends upon who's asking. They can't help giving that away, if you read the letter.

Then they go and do as you said. What comes of it is real: a feud that ends has ended, and
a hobby that somebody takes up is the one they have. It uses dice of its own, and nothing
happens to anybody unless you answer.
"""
import random

from . import gossip, hopes, words

DAY = 1440
POST = 7 * 60 + 30             # when the letters come
LETTERS = 3                    # on the desk at once
KEPT = 10                      # days before somebody gives up, and asks their mother
STAR = 10                      # people who are better off
WAYS = ("speak", "kindness", "patience")

# How each sort of person gets on with speaking up, with doing something kind, and with leaving it alone.
SUITS = {"chatty": (2, 0, -2), "nosy": (1, 0, -1), "kind": (0, 2, -1), "grumpy": (1, -2, 1), "shy": (-2, 1, 1), "proud": (-1, -1, 2), "dreamy": (-1, 2, 0), "tidy": (1, 0, -2),
         "daring": (2, 0, -2), "honest": (2, -1, 0), "early": (1, 0, -1), "nightowl": (-1, 0, 2)}

# What gives them away
TELLS = {
    "chatty": ["I’ve only told eleven people about this.", "I was going to keep this short, and I said so to everybody in the shop.", "There’s more, but the envelope only came in one size."],
    "nosy": ["I happen to know that you’ve had two other letters today.", "I couldn’t help seeing that you’ve got a new typewriter in there.", "I see that you had the soup at lunchtime."],
    "kind": ["I hope you’re warm enough in that office. I’ve put a biscuit in.", "Please don’t answer this one if somebody else needs it more.", "I’m sorry to add to your pile. I’ve sent a card to the postman as well."],
    "grumpy": ["I don’t hold with writing to newspapers.", "I dare say you’ll print it wrong.", "This pen’s terrible. So is the paper."],
    "shy": ["I would have asked you in person, but there was somebody in the room. It was you.", "I’ve walked past your letterbox six times with this.", "You needn’t print this. You needn’t read it, if you’re busy."],
    "proud": ["I don’t usually need any help, as my certificates will show.", "I should say that this is really about a friend, who has won several things.", "I’ve asked for this to be framed when you’ve finished with it."],
    "dreamy": ["I began this letter on Tuesday, and then there was a cloud.", "I’ve drawn a small boat at the bottom, because there was room.", "I forget what I was going to say here, but it was about swallows."],
    "tidy": ["I’ve numbered the pages. There’s one page.", "Please find a stamp enclosed, and a second stamp in case the first one’s crooked.", "I’ve written this out three times, because of a blot."],
    "daring": ["I’m writing this at the top of a tree.", "I’d have rung you up, but I was halfway across the river.", "Excuse the writing. I’m on a bicycle."],
    "honest": ["I’ll be honest with you. I’m honest with everybody, and it hasn’t helped.", "I thought last week’s page was very poor, and I’m telling you because nobody else will.", "Your last answer was wrong, by the way, but it was nicely put."],
    "early": ["It’s ten to five in the morning, and I’ve already done the windows.", "I’d like an answer by breakfast. Mine, not yours.", "I was going to post this yesterday, but the postman wasn’t up."],
    "nightowl": ["It’s a quarter past two in the morning, and there’s an owl who agrees with me.", "I’d have posted this sooner, but it was light.", "The moon’s very good tonight, if you’re reading this straight away."],
}
# And why it went the way it did
WHY = {"chatty": "I can’t keep quiet", "nosy": "I have to know", "kind": "I’d always sooner do something nice", "grumpy": "I can’t be doing with niceness", "shy": "I can’t say things out loud", "proud": "I don’t go first",
       "dreamy": "I’d sooner leave something on a doorstep, and imagine the rest", "tidy": "I can’t leave a thing undone", "daring": "I don’t wait", "honest": "I have to say it straight out", "early": "I like to get things done",
       "nightowl": "I have to sleep on things, and I don’t sleep"}

NOISES = ["hums at breakfast. It’s always the same four notes", "reads bits out of the paper to me while I’m reading the paper", "has an alarm clock that goes off, and is then agreed with", "eats toast as if it owed them money",
          "puts the milk back with nothing in it", "says “anyway” and then goes on for another half an hour"]
LURKING = ["a troll under the bridge", "a pike in the pond that can open doors", "a hand in the churchyard, just the one", "a bear in the wood, and he’s seen its hat"]

# For each sort of trouble: what they sign it, how it goes, the three answers, what is in the news if it went well or badly for each, what is in it if neither,
# and what the paper says about it.
TROUBLES = {
    "feud": dict(pen="Not Speaking", short="has fallen out with somebody",
        text=["I’ve fallen out with somebody. It was about {cause}, and now it’s about everything. We use the same shop, and I’ve been living on whatever is left at four o’clock.",
              "There’s somebody that I’m not speaking to, because of {cause}. I’ve run out of ways to not say it."],
        say=["Go up to them and say that you’re sorry, where people can hear.", "Leave a cake on their doorstep, ring the bell, and run.", "Leave it alone. Nod when you go past. They’ll come round."],
        well=["{a} went up to {b} in the shop, and said sorry in front of the tins. They are speaking again.", "Somebody left a cake on {b}’s doorstep, and {b} has been round to {a}’s with the empty plate. They are speaking again.", "{a} nodded to {b} every day until {b} nodded back. They are speaking again, though not about it."],
        badly=["{a} tried to say sorry to {b}, and it came out as something else. It was about {b}’s hedge.", "{a} left a cake on {b}’s doorstep. {b} sat on it.", "{a} has been waiting for {b} to come round. {b} came round, and then went past."],
        soso="{a} and {b} were seen to be not quite glaring at each other."),
    "crush": dict(pen="Pink, by the Bread", short="can’t stop thinking about somebody",
        text=["Whenever a certain person comes into the shop, I forget what I went in for. I’ve got nine tins of peaches. I don’t like peaches.",
              "There’s somebody that I’d like to know better. I said “good morning” to them on Friday, and it was the evening."],
        say=["Tell them. Use words, and not many of them.", "Find out what they like, and leave them some of it, with a note.", "Do nothing. Stand near them now and then, and be nice."],
        well=["{a} asked {b} whether they would like to go for a walk, and {b} was already putting a coat on.", "Somebody has left {b} a bunch of flowers. {b} says that it could have been anybody, and has gone to thank {a}.", "{a} and {b} have been standing near each other a good deal. Nobody has mentioned it, and everybody has mentioned it."],
        badly=["{a} went up to {b}, said “peaches”, and left.", "Somebody has left {b} a bunch of nettles, with a card. {a} says that they looked nicer in the dark.", "{a} has been waiting for {b} to notice. {b} has noticed the weather, a duck, and a different duck."],
        soso="{a} spoke to {b} on the green. It was about drains, but it was a start."),
    "lonely": dict(pen="One Cup", short="would like a friend",
        text=["I’ve got a teapot that does six, and I’ve only ever had one cup out of it. I’m not complaining. The teapot is.",
              "Everybody here seems to have somebody to stand next to. I stood next to the postbox on Sunday, and it was very pleasant, but it’s not the same."],
        say=["Knock on somebody’s door, and ask them to tea.", "Take somebody a jar of something. People have to bring the jar back.", "It takes time. Go to the same bench every day, and see who else does."],
        well=["{a} knocked on {b}’s door and asked them to tea. They were still talking when the milk came.", "{a} took {b} a jar of chutney. {b} brought the jar back with something else in it, and it’s been going to and fro ever since.", "{a} has been sitting on the same bench every day. On the third day, so was {b}."],
        badly=["{a} knocked on {b}’s door and forgot what to say. They have both agreed that it was the wind.", "{a} took {b} a jar of chutney. It was {b}’s chutney.", "{a} sat on a bench for three days. It had been painted."],
        soso="{a} and {b} had quite a long talk about a gate."),
    "rumour": dict(pen="It Wasn’t Like That", short="is being talked about",
        text=["People are saying “{wild}”, and they mean me. It was only “{truth}”. I did tell somebody at the time, and I think that’s what did it.",
              "I’ve heard it said that somebody here “{wild}”. That’s me. All that happened was “{truth}”, and I’d like it to stop."],
        say=["Stand up in the pub, and say what really happened.", "Laugh about it. Buy the person who says it best a bun.", "Say nothing. It’ll be about somebody else by Thursday."],
        well=["{a} stood up in the pub and told everybody what really happened. They were disappointed, but they believed it.", "{a} has bought a bun for whoever tells the story best. {a} won it.", "{a} didn’t say a word about the story, and now nobody can remember who it was about."],
        badly=["{a} stood up in the pub to say what really happened. There are now two stories.", "{a} tried to laugh about it. People have asked whether there was something the matter.", "{a} has refused to talk about it, so it must be true."],
        soso="People have stopped talking about {a}, but only while {a} is in the room."),
    "hobby": dict(pen="Bored of It", short="has gone off a hobby",
        text=["I’ve been doing {hobby} for years, and I’ve gone off it. There, I’ve said it. I’ve got a cupboard full of the things that go with it, and it looks at me.",
              "How does anybody stop doing {hobby}? I only started because of the biscuits."],
        say=["Tell everybody that you’ve finished with it, and take up {thing}.", "Give all the things to somebody who’d love them, and try {thing} for a week.", "Give it another month. It might come back."],
        well=["{a} has given up {hobby}, in a loud voice, and has taken up {thing}.", "{a} has given a whole cupboard of things away, and has taken up {thing}.", "{a} had nearly given up {hobby}, and then there was a very good evening of it. The cupboard is open again."],
        badly=["{a} told everybody that {hobby} was over. They have made {a} the president of it.", "{a} gave away all the things for {hobby}, and has bought them back.", "{a} has gone on with {hobby}, and with sighing."],
        soso="{a} has moved the things for {hobby} to a different cupboard."),
    "hat": dict(pen="Is It the Hat?", short="has a hat, and doubts",
        text=["Nobody has ever said anything about my hat. That’s what worries me.", "Somebody looked at my hat on Monday, and then looked at a wall, and seemed to like the wall more."],
        say=["Ask somebody what they think of it, straight out.", "Treat yourself to {thing}.", "Keep it on. A hat needs time."],
        well=["{a} asked everybody in the shop about the hat. They all like it, and had thought that it was rude to say.", "{a} has a new hat. It is {thing}, and it has already been admired by a stranger.", "{a} has kept the same hat on, and somebody else has now bought one like it."],
        badly=["{a} asked somebody about the hat, and was told.", "{a} went to buy a new hat, and came home with the same one.", "{a} has kept the hat on. A bird has shown some interest."],
        soso="{a} has been seen carrying the hat."),
    "home": dict(pen="Wide Awake", short="lives with somebody who makes a noise",
        text=["Somebody that I live with {thing}. I’m fond of them. I’d just like to be fond of them from a bit further off.",
              "I share a house with a person who {thing}. I’ve started going out to look at the bins, for the peace."],
        say=["Tell them. They may not know.", "Do something nice for them, so that you feel better about it.", "Let it go. You’ll be doing something that annoys them."],
        well=["{a} told {b} about the noise. {b} had thought that it was {a}. They’ve laughed about it, and it has stopped.", "{a} brought {b} breakfast in bed. It was very peaceful in the kitchen.", "{a} hasn’t said anything about {b}, and has found out that {b} hasn’t said anything about {a} either."],
        badly=["{a} told {b} about the noise. It’s now being done on purpose.", "{a} did something nice for {b}, who has asked what’s been broken.", "{a} said nothing about it to {b}, very loudly, for two days."],
        soso="{a} and {b} have agreed to blame the pipes."),
    "child": dict(pen="Aged {age} and a Bit", short="has heard that there’s something out there",
        text=["My friend says that there’s {thing}. I’m not scared. I just want to know which way to walk home.", "Is there {thing}? Please say yes or no, and draw a map."],
        say=["Go and look, in the daytime, and take somebody bigger.", "Leave it a biscuit. It might only be hungry.", "Take no notice. It’ll go and frighten somebody else."],
        well=["{a} went to look for the monster, and it was a bag. {a} has kept the bag.", "{a} left a biscuit out for the monster. It was gone in the morning, and so was a duck’s appetite.", "{a} has stopped worrying about the monster, and says that it’s the monster’s turn."],
        badly=["{a} went to look for the monster, and met the vicar coming the other way. They have both been given cocoa.", "{a} left a biscuit out for the monster. There were eleven ducks at the door by morning.", "{a} took no notice of the monster at all, for a whole night, with the light on."],
        soso="{a} thinks that the monster has probably moved."),
}
WELL = ["“It worked! I’ve told nobody that it was your idea, and I won’t be going to.”", "“That was just what I needed. I’ve cut you out, and put you on the wall.”", "“I did as you said, and I haven’t been so pleased since the raffle.”", "“You were right. Dorothea would have told me to wash my hair.”"]
SOSO = ["“It was all right. It could have been worse, and it’s been worse before.”", "“I did half of it, and about half of it worked.”", "“Well, nobody was hurt.”"]
BADLY = ["“I did exactly as you said, and I’d like Dorothea back.”", "“I’ve taken your advice. Would you like it returned?”", "“Next time, I’ll ask the cat.”"]
OVER = "It had all sorted itself out before the paper came."


def _key(a, b):
    return "|".join(sorted((a, b)))


def _able(village, p):
    return p and p.alive and not (p.you or p.guest or p.visiting) and p.age(village.today()) >= 8


def _wild(village, person):
    """What is being said about something that they did, and what they really did, if those are far enough apart."""
    for story in village.stories[::-1]:
        if story["who"] == person.id and village.minute - story["t"] < 12 * DAY and not story.get("invented"):
            version = story["versions"][gossip.wildest(story)]
            if version["who"] == person.id and gossip.how_wrong(version) >= 2:
                return [gossip.wording(village.people, v)[len(person.name) + 1:] for v in (version, story["versions"][0])]
    return None


def _friend(village, person):
    """Whoever they would get on with, if either of them said anything."""
    near = [q for q in village.living() if _able(village, q) and not village.related(person, q) and village.is_adult(q) == village.is_adult(person) and _key(person.id, q.id) not in village.bonds and person.relations.get(q.id, 0) > -5]
    return max(near, key=lambda q: (person.relations.get(q.id, 0), q.id), default=None)


def _sweetheart(village, person):
    if any(b["kind"] in ("courting", "engaged") and person.id in k.split("|") for k, b in village.bonds.items()):
        return None
    near = [q for q in village.living() if q is not person and _able(village, q) and village._might_court(person, q) and person.relations.get(q.id, 0) > 15 and village.bonds.get(_key(person.id, q.id), dict(kind="friends"))["kind"] == "friends"
            and not any(b["kind"] in ("courting", "engaged") and q.id in k.split("|") for k, b in village.bonds.items())]
    return max(near, key=lambda q: (person.relations.get(q.id, 0), q.id), default=None)


def _troubles(village, person, dice):
    """Everything that is the matter with somebody, as [kind, somebody else, something, another thing]."""
    found, adult = [], village.is_adult(person)
    if not adult:
        return [["child", "", dice.choice(LURKING), ""]] if person.age(village.today()) < 13 else []
    feud, wild, sweet = hopes._feud(village, person), _wild(village, person), _sweetheart(village, person)
    if feud:
        found.append(["feud", feud.id, village.bonds[_key(person.id, feud.id)].get("cause") or "something", ""])
    if wild:
        found.append(["rumour", "", wild[0], wild[1]])
    if sweet:
        found.append(["crush", sweet.id, "", ""])
    if hopes._friendless(village, person) and _friend(village, person):
        found.append(["lonely", _friend(village, person).id, "", ""])
    house = [q for q in village.living() if q.home == person.home and q is not person and _able(village, q) and village.is_adult(q)]
    if house:
        found.append(["home", dice.choice(house).id, dice.choice(NOISES), ""])
    found.append(["hobby", "", dice.choice([h for h in words.HOBBIES if h != person.hobby]), person.hobby])
    if person.hat != "no hat at all":
        found.append(["hat", "", dice.choice([h for h in words.HATS if h not in (person.hat, "no hat at all")]), ""])
    return found


def _still(village, letter):
    """Whether it is still the matter. Quarrels end by themselves, and people move away."""
    person, other = village.people.get(letter["who"]), village.people.get(letter["other"])
    if not _able(village, person) or letter["other"] and not _able(village, other):
        return False
    kind = letter["kind"]
    if kind == "feud":
        return village.bonds.get(_key(person.id, other.id), {}).get("kind") == "feud"
    if kind == "crush":
        return village._might_court(person, other) and not any(b["kind"] in ("courting", "engaged") and {person.id, other.id} & set(k.split("|")) for k, b in village.bonds.items())
    if kind == "lonely":
        return _key(person.id, other.id) not in village.bonds
    if kind == "home":
        return person.home == other.home
    if kind == "hobby":
        return person.hobby == letter["also"]
    return True


def suits(person):
    """How well each of the three answers would go down with somebody: 2 is well, 0 is badly, and 1 is neither."""
    scores = [sum(SUITS[t][way] for t in person.traits) for way in range(3)]
    return [2 if s == max(scores) else 0 if s == min(scores) else 1 for s in scores]


def _why(person, way, how):
    """The one thing about them that made the difference."""
    trait = (max if how == 2 else min)(person.traits, key=lambda t: SUITS[t][way])
    if how == 1 or (SUITS[trait][way] <= 0 if how == 2 else SUITS[trait][way] >= 0):
        return ""
    return f"“It suited me, you see. {WHY[trait]}.”" if how == 2 else f"“I should have said. {WHY[trait]}.”"


def _write(village, book, day):
    """Somebody pushes one under the door."""
    dice = random.Random(f"problem {village.seed} {book['number'] + 1}")
    busy, lately = [l["who"] for l in book["letters"]], [l["who"] for l in book["done"][:8]]
    kinds = [l["kind"] for l in book["letters"]] + [l["kind"] for l in book["done"][:2]]
    able = [p for p in village.living() if _able(village, p) and p.id not in busy and p.id not in lately]
    dice.shuffle(able)
    found = [(p, t) for p in able for t in _troubles(village, p, dice) if t[0] not in kinds]
    if not found:
        return
    # The ones that only happen to some people go to the front, most of the time.
    rare = [f for f in found if f[1][0] in ("feud", "rumour", "crush", "lonely", "child")]
    person, (kind, other, thing, also) = dice.choice(rare if rare and dice.random() < .75 else found)
    book["number"] += 1
    tells = [dice.choice(TELLS[t]) for t in person.traits]
    dice.shuffle(tells)
    book["letters"].append(dict(n=book["number"], kind=kind, who=person.id, other=other, thing=thing, also=also, line=dice.randrange(2), tells=tells, age=person.age(village.today()), since=day, way=-1, due=-1))


def _carried_out(village, book, letter):
    """They've read it, and gone and done it."""
    person, other, way, kind = village.people.get(letter["who"]), village.people.get(letter["other"]), letter["way"], letter["kind"]
    done, dice = dict(letter, how=-1, news=OVER, said="", why="", name=person.name if person else ""), random.Random(f"answer {village.seed} {letter['n']}")
    if _still(village, letter):
        how = suits(person)[way]
        trouble = TROUBLES[kind]
        news = _fill(village, letter, trouble["soso"] if how == 1 else trouble["well" if how else "badly"][way])
        done.update(how=how, news=news, said=dice.choice((BADLY, SOSO, WELL)[how]), why=_why(person, way, how))
        person.mood += (-6, 2, 14)[how]
        if other:
            for one, two in ((person, other), (other, person)):
                before = one.relations.get(two.id, 0)
                least = dict(feud=12, crush=50, lonely=48, home=30)[kind]
                one.relations[two.id] = max(-100, min(100, max(before + 10, least) if how == 2 else before + (-4, 8)[how]))
            if kind == "feud" and how == 2:
                village.bonds.pop(_key(person.id, other.id), None)
        elif kind == "hobby" and how == 2 and way < 2:
            person.hobby = letter["thing"]
        elif kind == "hat" and how == 2 and way == 1:
            person.hat = letter["thing"]
        village.tell(news, "friendship" if how == 2 and kind in ("feud", "lonely") else "village", 4, [person] + ([other] if other else []))
        book["well"] += how == 2
        book["many"] += 1
    book["letters"].remove(letter)
    book["done"] = ([done] + book["done"])[:20]


def watch(village):
    """Once a day, when the post comes."""
    day, now = village.minute // DAY, village.minute % DAY
    if village.problems and (village.problems["day"] >= day or now < POST):
        return
    first = not village.problems
    if first:
        village.problems = dict(day=day, number=0, letters=[], done=[], many=0, well=0)
    book = village.problems
    book["day"] = day
    for letter in list(book["letters"]):
        if letter["way"] >= 0:
            if day >= letter["due"]:
                _carried_out(village, book, letter)
        elif not _still(village, letter) or day - letter["since"] >= KEPT:
            book["letters"].remove(letter)
    for _ in range(LETTERS if first else 1):
        if sum(l["way"] < 0 for l in book["letters"]) < LETTERS:
            _write(village, book, day)


def answer(village, number, way):
    book = village.problems
    letter = next((l for l in book["letters"] if type(number) is int and l["n"] == number), None) if book else None
    if not letter:
        raise ValueError("that one isn’t on the desk any more")
    if type(way) is not int or not 0 <= way < len(WAYS):
        raise ValueError("nobody could read your writing")
    if letter["way"] >= 0:
        raise ValueError("that one has gone to the printer")
    letter["way"], letter["due"] = way, village.minute // DAY + 1 + random.Random(f"due {village.seed} {number}").randrange(3)
    return dict(said=f"“{_fill(village, letter, TROUBLES[letter['kind']]['say'][way])}” It’s gone to the printer. You’ll hear what came of it in a day or two.")


def _fill(village, letter, text):
    person, other = village.people.get(letter["who"]), village.people.get(letter["other"])
    return text.format(a=person.name if person else "", b=other.name if other else "", cause=letter["thing"], thing=letter["thing"], wild=letter["thing"], truth=letter["also"], hobby=letter["also"], age=letter["age"])


def _letter(village, l):
    trouble = TROUBLES[l["kind"]]
    return dict(n=l["n"], pen=_fill(village, l, trouble["pen"]), text=f"{l['tells'][0]} {_fill(village, l, trouble['text'][l['line']])} {' '.join(l['tells'][1:])}".strip(), say=[_fill(village, l, s) for s in trouble["say"]], way=l["way"])


def in_the_paper(village, since):
    """What has been answered this week, for the Gazette."""
    if not village.problems:
        return []
    book, day = village.problems, since // DAY
    return [f"“{l['pen']}” {TROUBLES[k]['short']}. We say: {l['say'][l['way']]}" for k, l in [(one["kind"], _letter(village, one)) for one in book["letters"] + book["done"] if one["way"] >= 0 and one["since"] >= day][:4]]


def tally(village):
    book = village.problems
    return (book["many"], book["well"] >= STAR) if book else (0, False)


def page(village):
    book, me = village.problems or dict(letters=[], done=[], many=0, well=0), village.people
    return dict(letters=[_letter(village, l) for l in book["letters"] if l["way"] >= 0 or _still(village, l)], many=book["many"], well=book["well"], star=STAR,
                done=[dict(_letter(village, l), how=l["how"], news=l["news"], said=l["said"], why=l["why"], who=dict(id=l["who"], name=me[l["who"]].name) if l["who"] in me and l["how"] >= 0 else None) for l in book["done"]])
