"""The other half of the post: people who write to you first, and three more things that you can ask.

Nobody writes unless something has happened to them, and what they say is true. They write to somebody who has written to a
person here already, or who lives here, and never more than one of them at a time: until you've opened that one, nobody else
will. They have dice of their own, like the rest of the post.

You can send one of three things back. How it goes down depends on what they're like.
"""
import random

from . import gossip, lives, lostproperty, seaside, theircard, visiting, words

DAY = 1440
GAP = 4                        # how many days there are between them, at least
LATELY = 5                     # how many days ago it can have been
OLD = 7                        # nobody younger writes a letter without being told to

# What each of them says it's about, whether it's good news, and how it starts.
FIRST = {
    "glad": ["You are the first person I have told, apart from the ones who were there.", "I had to tell somebody, and you have a kind address.", "I have some news. It’s small, but it’s mine.", "Sit down, if you aren’t already.", "I have been smiling since yesterday, and people have crossed the road.", "I tried not telling anybody. I managed until lunch."],
    "sad": ["I would sooner that you heard it from me.", "You will have heard by now. They always leave out the reason, which is that it was windy.", "I am writing to put my side of it. I haven’t got one, but I am writing.", "I need to tell somebody who wasn’t there.", "Please read this with the curtains drawn.", "Nothing has gone right since breakfast, and I dropped breakfast."],
}
ABOUT = {
    "friends": "I have made a friend. It’s {name}. You would think that I would have noticed sooner, as we have both lived here the whole time.",
    "feud": "I am not speaking to {name}. It was over {cause}. I am enjoying the quiet, and I would like it to stop.",
    "courting": "{name} and I have been going for walks. We don’t say where we’re going, but everybody tells us how it was.",
    "engaged": "{name} and I are getting married. Nobody was surprised, apart from {first}, who had only asked if I was warm enough.",
}
BIRTHDAY = ["It is my birthday on {day}. I am not telling anybody. I am only telling you.", "I shall be {age} on {day}. I would like no fuss at all, and I would like people to notice how little there is."]
OWN = {"glad": ["I have gone over it several times, and it gets better.", "I don’t expect that it will be in the paper. I have written to them as well.", "If I had known, I would have worn the other hat.", "I would do it again, if anybody asked. Nobody has asked.", "There were witnesses, and I have written to all of them."],
       "sad": ["I would like to say that it could have happened to anybody. I looked round, and it was me.", "It is a small village, so please act surprised.", "The ducks have not looked at me in the same way since.", "I have decided to be proud of it, starting on Monday.", "I went back afterwards, to see if it had been as bad as that. It was worse."]}
KINDS = {"friends": "glad", "feud": "sad", "courting": "glad", "engaged": "glad", "birthday": "glad"}

# What you can send back: the button, what you wrote, and the sort of people who like it.
REPLIES = {
    "pleased": dict(past="said how pleased you were", label="Say how pleased you are", wrote="I was so pleased to hear it. I read it out to the kettle.", when="glad", likes=None),
    "sorry": dict(past="said that you were sorry to hear it", label="Say you’re sorry to hear it", wrote="I’m sorry to hear it. I’m sure that hardly anybody noticed.", when="sad", likes=None),
    "joke": dict(past="made a joke of it", label="Make a joke of it", wrote="I laughed so much that I had to sit down. Is there a photograph?", when="", likes={"chatty", "daring", "dreamy", "kind", "nightowl"}),
    "better": dict(past="said that something better had happened to you", label="Say that something better happened to you", wrote="That’s nothing. I once found a five-pound note in a library book.", when="glad", likes={"nosy", "chatty", "honest", "dreamy"}),
    "advise": dict(past="told them what they should have done", label="Tell them what they should have done", wrote="What you should have done, if you don’t mind my saying so, is nothing.", when="sad", likes={"honest", "tidy", "early", "nosy"}),
}
BACK = {
    "pleased": {True: ["Your letter is on the mantelpiece, facing out. I have moved the clock.", "I didn’t know that anybody would be so pleased. I have been pleased all over again.", "Thank you. I read it standing up, and then sat down and had another go."], False: []},
    "sorry": {True: ["That was kind of you. I had stopped minding, and I minded again, so as to enjoy it.", "Thank you. You are the only one who hasn’t done an impression of it.", "You say that hardly anybody noticed. I have shown that to everybody."], False: []},
    "joke": {True: ["I laughed as well, in the end. There isn’t a photograph. There’s a sketch.", "You are quite right, and I have started telling it your way.", "I read yours out at the pub, and got a round of applause for something that you wrote."],
             False: ["I have read your joke. I have read it to two other people, and we are all disappointed.", "I dare say it was funny from where you were sitting.", "I looked at the back for the rest of the joke."]},
    "better": {True: ["Which book? Is it still in the library? I am not asking for any reason.", "Five pounds! I have told everybody, and it’s up to twenty.", "I liked yours better than mine. I have been telling people yours."],
               False: ["I was telling you about mine.", "How nice for you. I have looked in all of my books.", "I had been going to say more about it, and now I won’t."]},
    "advise": {True: ["You are right, and I have written it on the back of my hand.", "That is just what I would have told somebody else.", "I tried doing nothing, all of Tuesday, and there’s a lot to be said for it."],
               False: ["I did not ask what I should have done. I looked at my letter again, and I didn’t.", "Thank you for your advice, which has gone where the others are.", "It is easy to do nothing from where you are."]},
}

# What you put in the envelope, for each of the things that there are to write about.
MINE = {
    "how": "How are you? I hope that you’re well. You needn’t say if you’re not, but I’d like to know.",
    "neighbour": "I wondered what you make of {name}. I won’t pass it on.",
    "admire": "I’ve heard about you and the {hobby}. I think that it’s marvellous, and I wanted somebody to have told you.",
    "advice": "What would you do, if you were me? I’d sooner not say what about.",
    "complain": "I wish to complain about the ducks. There are several of them, and they all look at me.",
    "yesterday": "What did you get up to yesterday? Leave out the dull bits, unless there’s nothing else.",
    "young": "What were you like when you were younger? Did you ever get into trouble?",
    "gossip": "Has anything been going on? I won’t say who told me.",
}

HEARD = {True: ["{it}. I was there, so you may believe it.", "{it}. I saw it with my own eyes, which are both very good."], False: ["I’m told that {it}. I wasn’t there, so I can’t see any reason to doubt it.", "They’re saying that {it}. I haven’t added anything to that."]}
NOTHING = ["Nothing has happened. Everybody is talking about it.", "I haven’t heard a thing, and I have had the window open."]
YOUNG = ["You will want to know about {what}.", "I suppose that somebody has told you about {what}.", "I was no trouble at all, apart from {what}."]
OTHER_SIDE = "{first} will tell you something different, and you are welcome to ask."


HERE = ("yesterday", "young", "gossip")       # the ones that are answered here, and not in letters.py


def knows_you(village):
    """Whether there's any reason to write to you: you live here, or you've written to somebody."""
    return bool(village.you and village.people[village.you["id"]].alive or village.post and village.post["next"] > 1)


def _bond_lately(village, person):
    for key, bond in sorted(village.bonds.items()):
        pair = key.split("|")
        if person.id in pair and bond["kind"] in ABOUT and 0 < bond["since"] and village.minute - bond["since"] < LATELY * DAY:
            other = village.people[pair[pair[0] == person.id]]
            if other.alive and not other.you and (bond["kind"] != "feud" or bond.get("cause")):
                return bond, other
    return None, None


def to_say(village, person):
    """What's happened to somebody that they'd write about: (which kind of thing it is, whether it's good, what they'd say), or nothing."""
    dice, today = random.Random(f"news {village.seed} {person.id} {village.minute // DAY}"), village.today()
    bond, other = _bond_lately(village, person)
    if bond:
        return bond["kind"], KINDS[bond["kind"]], ABOUT[bond["kind"]].format(name=other.name, first=other.first, cause=bond.get("cause", ""))
    for ahead in range(1, 6):
        day = village.date_of(village.minute + ahead * DAY)
        if (day.month, day.day) == tuple(int(n) for n in person.born.split("-")[1:]):
            return "birthday", "glad", dice.choice(BIRTHDAY).format(day=f"{day:%A}", age=person.age(day))
    for story in reversed(village.stories):
        if story["who"] == person.id and not story.get("invented") and village.minute - story["t"] < LATELY * DAY:
            said = theircard._in_my_words(person, gossip.wording(village.people, story["versions"][0]) + ".")
            if said:
                sort = "glad" if next(i for i in words.INCIDENTS if i["key"] == story["versions"][0]["key"])["mood"] > 0 else "sad"
                return "own", sort, f"{said} {dice.choice(OWN[sort])}"
    return None


def watch(village, box):
    """Called when the post comes. Perhaps there's one from somebody you haven't written to."""
    day = village.minute // DAY
    if box.setdefault("lately", day) + GAP > day or any(l["topic"] == "first" and not l["read"] for l in box["letters"]):
        return None
    dice, today, away = random.Random(f"first {village.seed} {day}"), village.today(), set(seaside.away(village)) | set(visiting.away(village))
    if dice.random() < .4:
        return None
    able = [(p, to_say(village, p)) for p in village.living() if p.age(today) >= OLD and not (p.you or p.guest or p.visiting) and p.id not in away and not any(l["to"] == p.id and not l["answer"] for l in box["letters"])]
    able = [(p, news) for p, news in able if news]
    if not able:
        return None
    # Somebody that you've been writing to is more likely to write.
    person, (kind, sort, text) = dice.choices(able, [1 + 3 * min(3, box["written"].get(p.id, 0)) for p, _ in able])[0]
    box["lately"] = day
    return person, kind, sort, [dice.choice(FIRST[sort]), text], dice


def replies(sort):
    return [key for key, one in REPLIES.items() if one["when"] in ("", sort)]


def goes_down_well(person, reply):
    likes = REPLIES[reply]["likes"]
    return likes is None or bool(likes & set(person.traits))


def answer_to(village, letter, person, dice):
    """What somebody says to what you said about their news."""
    return dice.choice(BACK[letter["about"]][goes_down_well(person, letter["about"])])


def on(village, topic, person, dice):
    """The three things that there are to ask about: yesterday, being young, and everybody else."""
    small = person.age(village.today()) < 11
    if topic == "yesterday":
        stops = [s for s in lostproperty.yesterday(village).get(person.id, []) if s[0] != person.home and not s[0].startswith("home") and s[2] - s[1] >= 15]
        longest = {}
        for stop in stops:
            if stop[2] - stop[1] > longest.get(stop[0], [0, 0, 0])[2] - longest.get(stop[0], [0, 0, 0])[1]:
                longest[stop[0]] = stop                 # nobody says that they were in the shop, and then in the shop
        stops = longest.values()
        stops = sorted(sorted(stops, key=lambda s: (s[1] - s[2], s[1]))[:3], key=lambda s: s[1])
        places = [f"{lostproperty._where(village, place)} at about {village.clock(round(start / 15) * 15 % DAY)}" for place, start, _ in stops]
        if not places:
            return dice.choice(["I stayed in. It was very well attended, by me.", "I didn’t go anywhere, and I got back late."])
        return f"I was {places[0]}" + "".join(f", and then {p}" for p in places[1:]) + ". " + dice.choice(["I have looked at it written down, and I can see why I was tired.", "I had meant to do something else entirely.", "In between I had a sit down. That was the best part."] if not small else ["Then it was bed. I wasn’t tired."])
    if topic == "young":
        if small:
            return ""
        told = [one["story"] for one in lives.of(village, person) if one["story"]]
        if not told:
            return "I was very well behaved, and there is nobody here who can say otherwise. I came from somewhere else."
        one = dice.choice(told)
        title = (one["title"][0].lower() + one["title"][1:]).replace("how they met", "how we met")
        return f"{dice.choice(YOUNG).format(what=title)} {one['mine']} {OTHER_SIDE.format(first=one['them']['name'].split()[0]) if village.people[one['them']['id']].alive else ''}".strip()
    heard = [s for s in village.stories[-40:] if person.id in s["heard"] and s["who"] != person.id and village.people[s["who"]].alive and village.minute - s["t"] < 14 * DAY]
    if not heard:
        return dice.choice(NOTHING)
    story = heard[-1 - dice.randrange(min(3, len(heard)))]
    version = story["versions"][story["heard"][person.id]]
    return dice.choice(HEARD[story["heard"][person.id] == 0 and not story.get("invented")]).format(it=gossip.wording(village.people, version))


def what_you_put(village, letter):
    """What was in the envelope that you sent."""
    if letter["topic"] == "first":
        return ""
    if letter["topic"] == "reply":
        return REPLIES[letter["about"]]["wrote"]
    other = village.people.get(letter["about"])
    return MINE[letter["topic"]].format(name=other.name if other else "", hobby=village.people[letter["to"]].hobby)
