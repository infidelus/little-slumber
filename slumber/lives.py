"""The stories of people's lives.

Whatever the village has a record of is what really happened: when they were born, who they married, when the children came,
and everything that's been in the news. What came before that is filled in with dice that always fall the same way for the same
village, so nothing has to be saved, and it's never any different the next time that you ask.

Some of it happened to two people at once. It's in both of their lives, in the same year, and they don't agree about it. There
was generally somebody else there, who'll tell you what really happened.
"""
import random
import re
from datetime import date

from . import neighbour, people, words

TELLING = 5                          # how much something has to matter before it goes in somebody's life
LATELY = 6                           # how many things like that there's room for
OPENED = re.compile(r"with (\d+) names in it")

BIRTH = ["in the back bedroom, during a power cut", "on the number 9 bus, which was only four minutes late", "at the cottage hospital, facing the wrong way", "in the middle of the Harvest Supper. Pudding was held back",
         "three weeks late, and nothing’s changed", "at twenty to four in the morning. The milkman held the torch", "in the snow. The midwife came on a tractor", "at the pictures. They never saw how it ended",
         "in a hurry, on the stairs", "weighing the same as a good-sized marrow, and there’s a photograph of both", "in the back of the bread van. There were still some rolls in it", "during the football. Nobody will say what the score was", "a fortnight early, and has been early for everything since. Ask anybody who’s had to wait outside with them",
         "in a tent, which hadn’t been the plan", "on the very day that the new bath came. They were both very heavy", "in the hall, half way through a talk about drains", "at breakfast. The toast was all right", "on a boat, in the harbour. It had been going to go somewhere"]
WORD = ["“No”", "“biscuit”", "“tractor”, and everybody was pleased, apart from the tractor", "“mine”", "“why”. It’s still in use", "the dog’s name", "one that the vicar pretended not to hear", "“more”", "“Tuesday”, on a Friday", "“goose”. It was a warning", "“again”", "“cheese”, and there was a photograph", "“oh dear”, in just the right place", "“left a bit”", "“bus”. There wasn’t one", "“not me”"]
HOBBY = {
    "vegetables": ["Planted a bean in a jam jar for school. Everybody else threw theirs away afterwards.",
        "Grew a carrot with two legs. It was given a name, and then nobody could eat it."],
    "fishing": ["Was given a rod by an uncle who wanted some peace and quiet. They both got it.",
        "Caught an umbrella on the first morning, and it was open."],
    "birdwatching": ["Saw a kingfisher for about a second. Has been looking at the same spot ever since.",
        "Counted eleven sparrows out of the bedroom window, and then went to look for the twelfth."],
    "bell-ringing": ["Went up the tower to fetch a ball down, and was handed a rope.",
        "Rang a bell at the wrong time, and everybody came out to see who’d got married."],
    "darts": ["Threw a dart for the first time. It’s still in the ceiling, and people are shown it.",
        "Hit a treble twenty by mistake, while aiming for the door."],
    "painting": ["Painted a picture of the church. It was hung in the church, behind a pillar.",
        "Did a painting of a horse. It won second prize, as a dog."],
    "knitting": ["Learned to knit from a book with the last page missing, so didn’t find out how to stop.",
        "Knitted a hat for a teapot, and then had to knit one for the other teapot."],
    "baking": ["Baked a cake that was used as a doorstop until the spring. The next one was better.",
        "Made a sponge that didn’t sink. There are witnesses. It’s been downhill ever since, and in the middle."],
    "model trains": ["Was given an engine and four pieces of track. That was going to be the end of it.",
        "Built a tunnel under the stairs, and lost a train in it. It’s still running, and you can hear it when it’s quiet."],
    "metal detecting": ["Borrowed a metal detector to look for a ring, and found a different ring.",
        "Dug up half a spoon, and has been looking for the other half."],
    "poetry": ["Had a poem printed in the Gazette. It had been sent in as a small ad.",
        "Wrote a poem to somebody, and got it back with the spelling corrected."],
    "cribbage": ["Was taught cribbage by somebody who had nobody to play with. There were eleven rainy days in a row.",
        "Won a game of cribbage against the vicar, who said something. It’s never been repeated."],
}
WORK = {
    "vicar": "Took on the parish. The first sermon was four minutes long, and there was applause, so they’ve been longer since.", "landlord": "Got the keys to the pub, and forty-one glasses. There are thirty-eight.",
    "shopkeeper": "Took over the shop. There was a tin on the top shelf that nobody could explain, and it’s still there.", "baker": "Lit the ovens at the bakery for the first time, and slept through the second time.",
    "farmer": "Took on the farm. The sheep had a meeting about it.", "teacher": "Started at the school. Was sent to stand in the corridor by mistake.", "doctor": "Took on the surgery, and was shown eleven rashes before lunch.",
    "postie": "Was given a bag, a round and a stick for the dogs. Has never used the stick. Has thought about it.", "constable": "Was made constable. There was a crime that year, as well.",
    "barstaff": "Started behind the bar “for the summer”.", "teacher2": "Started with the little ones at the school. Had never met a hamster.", "gardener": "Was asked to do something about a hedge, and one thing led to another.",
    "farmhand": "Went up to the farm to ask for directions, and was given a bucket.", "nurse": "Started at the surgery. Can take your temperature from across the road.", "caretaker": "Was handed the keys to the hall. There were sixty of them, and one door.",
    "baker2": "Started at the bakery, and has smelled of buns ever since. Nobody minds.", "novelist": "Had a book published. The library’s got it. It’s out, and it’s overdue, and it’s the author who’s got it.",
    "computers": "Went into computers. Has been asked to look at everybody’s printer.", "potter": "Bought a wheel, and a ton of clay. The clay was delivered to next door.", "shop2": "Went into the shop to get out of the rain, and was given an apron.",
}
WORKED = ["a piano tuner", "a stationmaster, until they took the station away", "a lighthouse keeper, forty miles from the sea", "a dance teacher", "a clock mender. It was never the right time", "a tester of umbrellas", "a school cook. People still go quiet when there’s cabbage",
          "a long-distance lorry driver, over quite short distances", "a librarian. It was very loud when nobody was in"]
COAT = {"red": "Bought the red coat, so as to be easy to find. Regretted it by the Wednesday.", "green": "Bought the green coat, and stood next to a hedge. Nobody saw either of them for an hour.", "blue": "Bought the blue coat. It was in the sale, on account of the other sleeve.",
        "mustard": "Bought the mustard coat. It’s called that because of what it was next to on the shelf.", "plum": "Was left the plum coat by an aunt, along with whatever was in the pockets.", "grey": "Bought the grey coat. It had been white in the shop window."}
AWAY = ["Grew up in {place}, and won’t hear a word against it. Doesn’t say many for it.", "Grew up in {place}. There was a swing.", "Grew up in {place}, next to the glue factory. It sticks with you."]
CHILD = ["{name} was born. Nobody’s had a whole night’s sleep since.", "{name} was born, and was the image of everybody who came to look.", "{name} was born. The cot had been put together upside down.", "{name} was born, at the very moment that the kettle boiled."]
SCHOOL = ["First day at the school. Came home at half past nine, having seen it.", "First day at the school. Cried a bit, and then it was time for {their} mum to go, and she cried a lot.", "First day at the school. Was sick in a wellington. It was somebody else’s."]

# Things that happened to two of them when they were small. What it was, how one tells it, how the other does, and what somebody else saw.
SMALL = [
    ("The raft", "{b} said that it’d float. I was the captain, and I went down with it. It was up to my knees.", "I never said that it’d float. I said that it’d be interesting. {a} jumped on it.", "There wasn’t a raft. It was my mum’s kitchen door. They were both on it, and she was still cooking."),
    ("The school goat", "{b} let it into the headmistress’s office. I only held the door.", "{a} is the one who told it that there were biscuits.", "It was already in there. It had been in there since the Tuesday. They took it a chair."),
    ("The egg-and-spoon race", "I won. {b} will tell you about the glue. There wasn’t any glue.", "There was glue. I’ve still got the spoon, and it’s still got the egg.", "They were both glued. It was my glue. I made one and six."),
    ("The haunted shed", "We heard a ghost, and {b} ran all the way home and left me there.", "I ran to get help. I got my tea first, as it was on the table.", "It was me. I was in the shed. I only wanted my bucket back."),
    ("The Nativity", "I was a king, and {b} was the back of a donkey, and trod on my cloak in front of everybody.", "I couldn’t see anything. I was the back of a donkey. {a} knew that when {a} put a cloak there.", "The baby’s head came off, and they both caught it. Nobody ever remembers that. It was a lovely catch."),
    ("The tree house", "I built it. {b} passed me the nails.", "There weren’t any nails. That’s what I kept telling {a}.", "It lasted for eleven minutes. It was very good for nine of them."),
    ("Who broke the church window", "{b} threw it. I’ve never told anybody. I’ve only told you, and the vicar, and the pub.", "It was a bad throw by me, but it was {a} who ducked.", "The window was open. It was a greenhouse that they broke, and it was mine, and I’m still waiting."),
    ("The great conker of that year", "It was a forty-niner, and {b} trod on it.", "It was a nineteen-er, and it rolled under my foot. I’ve had nightmares about it.", "It was a walnut. Nobody had the heart to say."),
    ("Running away to sea", "We’d got sandwiches and a map. {b} wanted to go home at the crossroads.", "I didn’t want to go home. I wanted the sandwiches, and {a} had eaten them by the gate.", "They got as far as my garden. I told them that it was France, and they were very polite about it."),
    ("The snowball", "It was the size of a cow by the time that it got to the bottom. I shouted. {b} says I didn’t.", "{a} shouted “Look at that!” It isn’t the same as “Mind out!”", "It went straight through the wall of the pub. It’s how they got the side door."),
    ("The swap", "I gave {b} a perfectly good penknife for a tortoise.", "{a} said “tortoise”. I said “It’s a sort of tortoise”. It was a pie.", "I had the penknife in the end. I swapped it for a real tortoise. He’s called Norman, and he’s outlived two sheds."),
    ("The night in the tent", "{b} said that there was a bear.", "I said “Is that a pear?” It was. It was in {a}’s sleeping bag.", "I could hear them from here. Everybody could. I took them some cocoa, and they screamed at that as well."),
    ("The talent show", "We did a magic act. I sawed {b} in half, and {b} wouldn’t lie still.", "It was a real saw.", "Third place. There were three acts, and one of them was a dog."),
    ("The day of the pea-shooter", "It was the best shot that anybody’s ever made in that school, and {b} got told off for it.", "I’d like it written down that it wasn’t me. It’s been a long time.", "It was {a}. I saw it. It hit the inspector, and he thought that it was a wasp, and we all got the afternoon off."),
]
# Things that happened to two of them once they were old enough to know better.
GROWN = [
    ("The borrowed ladder", "I lent {b} a ladder. I’d like that to be written down.", "{a} gave it to me. You don’t lend somebody a ladder with a bow on it.", "It was my ladder. I lent it to the pair of them. There was a rope tied to it, and it wasn’t a bow."),
    ("The car in the pond", "{b} was meant to be watching the handbrake.", "I was watching it. I watched it the whole way in.", "It was very dignified. It had its lights on. The ducks got straight in."),
    ("The marrow", "Somebody sat on my marrow the night before the show, and I’ve always known who.", "I didn’t sit on it. I leaned. {a} left it on a chair.", "It would’ve come fourth. There were four."),
    ("The surprise anniversary", "We hid behind the sofa for two hours, and then {b} sneezed.", "I sneezed because of the sofa. And it was the wrong house.", "They came to my house. I’d only gone out for some milk. I thought that it was very kind of them, and I still do."),
    ("The shortcut", "{b} had the map. We were gone for nine hours. We were going to the bus stop.", "It was a map of Wales. {a} packed it.", "I saw them go past four times. The last time, they asked me the way, and I didn’t like to say that I’d been waving."),
    ("The new gate", "I measured it twice, and {b} cut it once, and it’s a very nice gate for a rabbit.", "I cut what I was told to. {a} was holding the tape at the other end, and it was the wrong other end.", "I’ve got it. It’s a tea tray. You’ve had your tea off it."),
    ("The duet", "{b} came in early, and I had to come in early to catch up.", "I came in when it said. {a} was on the next page. It was the next hymn.", "They finished at the same time, and that’s all that you can ask."),
    ("The wasps", "I said not to poke it. I said it out loud.", "What {a} said was “Go on, poke it.” I was there. I was the one with the stick.", "I heard two people going past, very fast, and neither of them was saying anything at all."),
    ("The two left boots", "We bought a pair each at the same sale. {b} has got mine.", "I’ve got two left ones and they’re very comfortable. {a} ought to have looked.", "I’ve got both of the right ones. I’ve been keeping quiet about it."),
    ("The great jam disagreement", "It’s my recipe. {b} was in the kitchen when I made it up, and was very quiet, and was writing.", "I was doing the crossword. {a} got it from the back of a packet. Everybody got it from the back of the packet.", "It’s my recipe. I wrote it for the packet."),
    ("Being locked in the hall", "We were in there all night, with one packet of crisps. {b} had more than half.", "There’s an odd number of crisps in a packet. That’s not my fault.", "It wasn’t locked. It says “Pull”."),
    ("The scarecrow", "I had a long talk with somebody at the top of the field. {b} let me go on for forty minutes.", "It would’ve been rude to interrupt. {a} was telling it about me.", "I was behind the hedge. The scarecrow came out of it better than either of them."),
]
# How two people met, when it was before anybody was writing it down. The same as those.
MET = [
    ("How they met", "{b} was sitting in my seat on the bus. I stood next to it all the way to town, so that it was clear.", "I’d never seen anybody so cross. I went past my stop on purpose.", "They got off together at the depot, and had to walk back. It took them until the Thursday."),
    ("How they met", "I knocked on the wrong door, and {b} was in, and there was a pie.", "{a} says that it was the wrong door. It was the third time that week.", "It was my pie. It was the right door."),
    ("How they met", "At a dance. {b} asked me, and I said yes, and then I found out about the feet.", "I didn’t ask. I said “Excuse me”. I was trying to get to the sausage rolls.", "I’ve never seen two people apologise so much in time to the music."),
    ("How they met", "{b} fell off a bicycle, right in front of me.", "I was going very well until {a} waved.", "It was a stationary bicycle. It was in the hall, for charity."),
    ("How they met", "We both reached for the same cabbage.", "I’d already got hold of it. I let {a} have it. That was the last time.", "Neither of them bought it. I had to put it back. I put it back for months, and they’d both come in and look at it."),
    ("How they met", "In a queue. I said that I was before {b}, and I was.", "I let it go. I’ve been letting it go ever since.", "It was the queue for complaints. They’d forgotten what they’d come about by the time that they got to me."),
    ("How they met", "{b} answered an advertisement. It was for a wardrobe.", "I’d got the wrong page. I took the wardrobe as well, as it seemed only fair.", "I helped to carry it. They talked all the way up the stairs, and I was underneath."),
    ("How they met", "On a walking holiday. {b} was the only other one who wanted to sit down.", "{a} had a flask. I’d have followed that flask anywhere.", "They saw forty yards of the Pennines, and they both say it’s the best view in England."),
    ("How they met", "It was foggy. I said “Is that you, Margaret?”, and it was {b}.", "I said yes. I don’t know why. I kept it up for an hour and a half.", "The real Margaret was right behind them, with me. She said that she’d never been so interested in her life."),
    ("How they met", "{b} was being chased by a goose, and I opened my gate.", "It wasn’t chasing me. We were both running. Then {a} shut the gate, with the goose on the inside.", "The goose came to the wedding. Nobody had asked it."),
]
WED = ["Married {b}. It rained on everybody but the cake.", "Married {b}. The best man had the ring on, and it had to be sawn off.", "Married {b}, at the second attempt. There’d been a misprint, and half of them went to {place}.", "Married {b}. An uncle did a speech, and he may still be doing it."]
WEEKDAY = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _dice(village, *what):
    return random.Random(" ".join(["life", str(village.seed), *map(str, what)]))


def _founders(village):
    """The ones who were here when the register was opened. Everybody else has come since, and there's a record of it."""
    many = next((int(m.group(1)) for m in (OPENED.search(line["text"]) for line in village.annals[:3]) if m), 0)
    return sorted((p for p in village.people.values() if int(p.id[1:]) <= many and not (p.guest or p.visiting or p.you)), key=lambda p: int(p.id[1:]))


def _opened(village):
    return village.date_of(0)


def _pairs(village, what, stories, able):
    """Two by two, until there's nobody left, or nothing left to have happened to them: {id: (the other one, story, year, who goes first)}."""
    here, found = _founders(village), {}
    every = [(_dice(village, what, a.id, b.id).random(), a, b) for i, a in enumerate(here) for b in here[i + 1:] if able(a, b)]
    left = _dice(village, what).sample(stories, len(stories))
    for _, a, b in sorted(every, key=lambda one: one[0]):
        if left and a.id not in found and b.id not in found:
            found[a.id] = found[b.id] = (a, b, left.pop())
    return found


def _year(iso):
    return int(iso[:4])


def _at_school(village):
    """Who was small with who, and what they did."""
    opened = _opened(village).year
    return _pairs(village, "small", SMALL, lambda a, b: abs(_year(a.born) - _year(b.born)) <= 3 and max(_year(a.born), _year(b.born)) + 8 <= opened - 1)


def _old_enough(village):
    opened = _opened(village).year
    return _pairs(village, "grown", GROWN, lambda a, b: max(_year(a.born), _year(b.born)) + 24 <= opened)


def _who_saw(village, a, b, year, what):
    """Somebody who's still here, and who was old enough at the time to have been looking."""
    able = [p for p in _founders(village) if p.alive and p not in (a, b) and 5 <= year - _year(p.born)]
    able = [p for p in able if year - _year(p.born) >= 17] or able              # a grown-up, if there was one
    return _dice(village, "saw", a.id, b.id, what).choice(able) if able else None


def _story(village, p, a, b, story, year, what):
    """One of those, from where p was standing."""
    title, one, other, saw = story
    say = lambda text: text.format(a=a.first, b=b.first)
    mine, theirs, them = (say(one), say(other), b) if p is a else (say(other), say(one), a)
    who = _who_saw(village, a, b, year, what)
    return dict(title=title, mine=mine, theirs=theirs, them=dict(id=them.id, name=them.name), saw=dict(id=who.id, name=who.name, text=say(saw)) if who else None)


def _wedding(village, p):
    """The day that they were married, if it's in the register: (minute, what it says)."""
    other = village.people.get(p.partner)
    return next(((line["t"], line["text"]) for line in village.annals[::-1] if other and line["kind"] == "romance" and "married today" in line["text"] and p.first in line["text"] and other.first in line["text"]), None)


def of(village, p):
    """Everything that's happened to somebody, the oldest first: dict(year, age, text, who, story, real)."""
    today, founders, found = village.today(), _founders(village), []
    first, last = p in founders, village.date_of(p.left) if p.left and not p.alive else today
    born = date.fromisoformat(p.born)

    def add(year, text, who=(), story=None, real=False, when=None):
        age = year - born.year - (1 if when and (when.month, when.day) < (born.month, born.day) else 0)
        if born.year <= year <= last.year:
            found.append(dict(year=year, age=max(0, age), text=text, who=[dict(id=q.id, name=q.name) for q in who], story=story, real=real, day=f"{when.day} {when:%B}" if when and real else "", order=(when or date(year, 7, 1)).toordinal() if year > born.year else 0))

    def when_they_were(young, old, what):
        """A year that they were about that old in, but not after the register was opened."""
        old = min(old, _opened(village).year - 1 - born.year)
        return born.year + _dice(village, what, p.id).randint(young, old) if young <= old else None

    def dealt(what, lines):
        """One each, going round again if there aren't enough, so that people who live next door to each other don't have the same."""
        return _dice(village, what).sample(lines, len(lines))[int(p.id[1:]) % len(lines)]

    if first or born >= _opened(village):
        parents = [village.people[i] for i in p.parents if i in village.people]
        add(born.year, f"Born on a {WEEKDAY[born.weekday()]}, {dealt('birth', BIRTH)}." if first else f"Born on a {WEEKDAY[born.weekday()]}. It was in the paper.", parents, real=True, when=born)
        year = when_they_were(1, 1, "word")
        if year:
            add(year, f"Said something for the first time. It was {dealt('said', WORD)}.")
    else:
        add(born.year, f"Born on a {WEEKDAY[born.weekday()]}, somewhere else.", real=True, when=born)
        if not neighbour.brought(village, p):            # nobody ought to be making things up about somebody that you know
            add(born.year + 9, _dice(village, "away", p.id).choice(AWAY).format(place=_dice(village, "from", p.id).choice(words.RIVALS)))
    if first:
        year = when_they_were(4, 4, "school")
        if year and _dice(village, "went", p.id).random() < .4:
            add(year, dealt("day", SCHOOL).format(their=p.their))
        small, grown = _at_school(village).get(p.id), _old_enough(village).get(p.id)
        if small:
            a, b, story = small
            year = max(_year(a.born), _year(b.born)) + _dice(village, "small year", a.id, b.id).randint(6, 8)
            add(year, "", story=_story(village, p, a, b, story, year, "small"))
        if grown:
            a, b, story = grown
            opened = _opened(village).year
            year = _dice(village, "grown year", a.id, b.id).randint(max(max(_year(a.born), _year(b.born)) + 20, opened - 25), opened - 1)
            add(year, "", story=_story(village, p, a, b, story, year, "grown"))
        year = when_they_were(7, 45, "hobby") if born.year + 9 <= _opened(village).year else None
        if year:
            add(year, HOBBY[p.hobby][[q.id for q in founders if q.hobby == p.hobby].index(p.id) % len(HOBBY[p.hobby])])
        year = when_they_were(17, 60, "coat")
        if year:
            add(year, COAT[p.coat])
        started = next((l for l in village.chronicle if p.id in l["who"] and "has started work as" in l["text"]), None)
        year = when_they_were(20, 38, "work")
        if p.job in WORK and year and not started:
            add(year, WORK[p.job])
        elif not p.job and p.age(today) >= 66 and born.year + 66 <= _opened(village).year:
            add(born.year + 66, f"Retired, having been {_dice(village, 'worked', p.id).choice(WORKED)}. There was a clock.")
    other = village.people.get(p.partner)
    if other and _wedding(village, p):
        minute, text = _wedding(village, p)
        add(village.date_of(minute).year, text, [other], real=True, when=village.date_of(minute))
    elif other and first and other in founders:
        a, b = sorted((p, other), key=lambda q: int(q.id[1:]))
        between = _dice(village, "met", a.id, b.id)
        children = [_year(q.born) for q in village.people.values() if a.id in q.parents or b.id in q.parents]
        young, latest = max(_year(a.born), _year(b.born)) + 20, min(children + [_opened(village).year]) - 1
        wed = min(young, _opened(village).year - 1) if latest <= young else between.randint(max(young, latest - 6), latest) if children else between.randint(young, min(latest, young + 22))
        together = _at_school(village).get(a.id)
        if together and b in together[:2]:
            add(wed, f"Married {other.first}. They’d known each other ever since the business with {together[2][0][0].lower() + together[2][0][1:]}.", [other])
        else:
            couples = sorted((q.id for q in founders if q.partner and int(q.id[1:]) < int(q.partner[1:])), key=lambda i: int(i[1:]))
            stories = _dice(village, "all met").sample(MET, len(MET))
            add(wed - 1, "", story=_story(village, p, a, b, stories[couples.index(a.id) % len(MET)] if a.id in couples else stories[0], wed - 1, "met"))
            add(wed, _dice(village, "wed", a.id, b.id).choice(WED).format(b=other.first, place=_dice(village, "misprint", a.id).choice(words.RIVALS)), [other])
    for child in sorted((q for q in village.people.values() if p.id in q.parents), key=lambda q: q.born):
        when = date.fromisoformat(child.born)
        add(when.year, _dice(village, "child", child.id).choice(CHILD).format(name=child.first), [child], real=True, when=when)
    news = [l for l in village.chronicle if p.id in l["who"] and l["weight"] >= TELLING and l["kind"] not in ("birth", "birthday", "paper", "gossip") and "married today" not in l["text"]]
    for line in sorted(sorted(news, key=lambda l: (-l["weight"], -l["t"]))[:LATELY], key=lambda l: l["t"]):
        add(village.date_of(line["t"]).year, line["text"], [village.people[i] for i in line["who"] if i != p.id and i in village.people][:2], real=True, when=village.date_of(line["t"]))
    found.sort(key=lambda one: one["order"])
    for one in found:
        del one["order"]
    return found


def _has_one(p):
    return not (p.guest or p.visiting or p.you)


def page(village, who=""):
    p = village.people.get(who)
    if p and _has_one(p):
        year = village.today().year
        end = "The rest hasn’t happened yet." if p.alive else f"Went {p.moved}." if p.moved else "Much missed."
        return dict(one=dict(id=p.id, name=p.name, first=p.first, alive=p.alive, age=p.age(village.today() if p.alive or not p.left else village.date_of(p.left)), born=_year(p.born), year=year,
                             coat=p.coat, hat=p.hat, height=p.height, events=of(village, p), end=end), people=[])
    small, grown, founders = _at_school(village), _old_enough(village), {p.id for p in _founders(village)}
    out = []
    for p in village.living():
        if _has_one(p):
            told = [found[p.id][2][0] for found in (small, grown) if p.id in found]
            out.append(dict(id=p.id, name=p.name, age=p.age(village.today()), told=told or (["Hardly started"] if p.age(village.today()) < 12 else ["From somewhere else"] if p.id not in founders else ["Keeps it quiet"])))
    return dict(one=None, people=sorted(out, key=lambda q: (-q["age"], q["name"])))
