"""Limericks.

Three times an evening, anybody can stand up in the pub and recite one about somebody else who's there. The first line
is about what they're really like, and so are the second and the last. The two short ones in the middle are about what
they do with their spare time. You choose from what's here, or write the last line yourself.

Last lines are kind, or cheeky, or daft, and which of them goes down well depends on who it's about. The book remembers
how it went. If you live here and somebody didn't care for theirs, they'll have written one about you by the next day.

People's names aren't all the same length, so _who() puts something in front of the short ones, and then it scans.
"""

import random
import re

from . import resident, words

DAY = 1440
EACH_DAY = 3
SEATS = 6                            # how many of the people in the pub you could do one about
LONGEST = 60                         # letters, in a last line of your own
KEEP = 40                            # limericks in the book
STAR = 6                             # different people who were delighted
QUIET = 5
TONES = ("kind", "cheeky", "daft")

# For each trait: how the first line ends, what it rhymes with, three second lines, and a kind, a cheeky and a daft last line.
ABOUT = {
    "chatty": ("fond of a chat", ("You sit down, and then that will be that.", "On the weather, the bins, or your hat.", "And can talk for an hour on a mat."),
               ("And the village, without it, falls flat.", "And by teatime your ears have gone flat.", "And the last one to leave was the cat.")),
    "nosy": ("taking a peek", ("Through the hedge, where the branches are weak.", "Round the curtain, nine times in a week.", "At your post, with the tip of a beak."),
             ("And is first through the door if you shriek.", "And is known, up the lane, as the Sneak.", "And the owl says it’s got quite a cheek.")),
    "kind": ("good to us all", ("With a pie, or a ladder, or shawl.", "Be we grumpy, or muddy, or small.", "And will come, day or night, if you call."),
             ("With a heart that’s the size of the hall.", "So we’ve emptied the shed, and the hall.", "And has knitted a coat for a wall.")),
    "grumpy": ("cross with the sun", ("And with bicycles, every one.", "And with Christmas, and children, and fun.", "And has written to say so. Page one."),
               ("But will carry your bags, when you’ve done.", "And the total of smiles is still none.", "And was last seen to shout at a bun.")),
    "shy": ("quiet, and shy", ("And will wave, as you’re both going by.", "And goes round by the wood. Don’t ask why.", "And says sorry to each passing fly."),
            ("But there’s nobody kinder nearby.", "And is under the table. Say hi.", "And was once served with chips, as a pie.")),
    "proud": ("proud of a cup", ("And will show it to you, as you sup.", "That was won against old Buttercup.", "For a marrow, a leek, and a pup."),
              ("And it’s earned, too, so fill the thing up.", "There was nobody else. Drink it up.", "And it’s now got some tea in it. Yup.")),
    "dreamy": ("watching a cloud", ("That’s a whale, or a duck, or a crowd.", "And was told that it wasn’t allowed.", "And has asked it a question, out loud."),
               ("And it’s one of our own. Aren’t we proud?", "And walked into the pond, and then bowed.", "And it’s followed {them} home. It’s been cowed.")),
    "tidy": ("tidy, and neat", ("And has ironed the doormat. And sheet.", "From the top of the stairs to the street.", "With a peg for each hat, and each beet."),
             ("And there’s always a cake, and a seat.", "And will hoover you, starting with feet.", "And the spiders wear socks on their feet.")),
    "daring": ("daring, and bold", ("And went into the pond, in the cold.", "And has never once done as {they’re} told.", "And went over the weir, uncontrolled."),
               ("And we’d follow, if we weren’t so old.", "And then had to be fetched, and then rolled.", "And once wrestled a cheese. It was old.")),
    "honest": ("honest, and true", ("And has told us what’s wrong with the stew.", "And has views on that haircut, on you.", "So don’t ask, if you don’t want it blue."),
               ("And the world could be doing with two.", "Which is why we’re all hid in the loo.", "And has told the whole truth to a ewe.")),
    "early": ("up with the lark", ("And goes whistling about in the dark.", "When it’s foggy, and freezing, and stark.", "And at five you can hear the dog bark."),
              ("And has lit all our fires, with a spark.", "And will tell you so, too. What a nark.", "And the lark’s asked for somewhere to park.")),
    "nightowl": ("up half the night", ("And thinks mornings a bit impolite.", "With a book, and a biscuit, and light.", "And has not seen a breakfast, not quite."),
                 ("And it’s good to see one window bright.", "And it shows, in the day. What a sight.", "And the owls have said, “Keep it down, right?”")),
}
MIDDLES = {
    "vegetables": (("With a leek that’s named Keith,", "And a marrow beneath,"), ("With a sprout in one shoe,", "And a beetle or two,"), ("{They} give{s} talks to the peas,", "With both hands on both knees,")),
    "fishing": (("All the fish know {their} name,", "And they laugh, all the same,"), ("{They} {have} sat by the brook,", "With a worm on a hook,"), ("{They} once brought home a boot,", "And a duck, and a flute,")),
    "birdwatching": (("With a wren in {their} hat,", "And an eye on the cat,"), ("{They} can do a good crow,", "In the rain, or the snow,"), ("{They} {have} sat in a tree,", "With a flask full of tea,")),
    "bell-ringing": (("When {they} pull{s} on a rope,", "All the rest of us hope,"), ("There’s a rope, and ten toes,", "And they lift, as it goes,"), ("With a ding, and a dong,", "And a bit that goes wrong,")),
    "darts": (("There’s a dart in the door,", "And there’s two in the floor,"), ("And {they} aim{s} for the top,", "But it ends in the pop,"), ("When {they} step{s} to the line,", "We all duck, and it’s fine,")),
    "painting": (("{They} {have} painted the pond,", "And the fields, and beyond,"), ("There is blue on {their} nose,", "And some more on {their} toes,"), ("{They} once painted a cow,", "It’s a hovercraft now,")),
    "knitting": (("There’s a scarf on the stair,", "And it’s still growing there,"), ("With a click, and a clack,", "And a hole in the back,"), ("{They} {have} knitted a sock,", "That would go round a clock,")),
    "baking": (("When {they} reach{es} for the flour,", "We get cake in an hour,"), ("There was sponge that went flat,", "So it’s now a straw hat,"), ("There is jam on the chair,", "And the cat, and the stair,")),
    "model trains": (("With a peep, and a toot,", "In a stationmaster’s suit,"), ("There’s a train in the bath,", "And it goes up the path,"), ("And the four-fifteen’s late,", "So we all have to wait,")),
    "metal detecting": (("With a bleep, and a bloop,", "And a spade like a scoop,"), ("{They} {have} dug up a spoon,", "Every March, May and June,"), ("There’s a hole in the green,", "It’s the best that we’ve seen,")),
    "poetry": (("{They’re} still stuck for a rhyme,", "And {have} been, for some time,"), ("{They} write{s} verse by the pool,", "And it scans, as a rule,"), ("{They} wrote forty-one lines,", "To a hedge, and some pines,")),
    "cribbage": (("“Fifteen two,” {they} will say,", "In {their} sleep, every day,"), ("With a peg in one ear,", "From a game late last year,"), ("{They} {have} two for {their} heels,", "Which is just how it feels,")),
}
# What they'd like: something kind, something cheeky, or something daft.
LIKES = dict(chatty=(1, 1, 1), nosy=(0, 1, 1), kind=(2, -2, 1), grumpy=(-1, 2, 0), shy=(1, -2, 1), proud=(2, -2, 0), dreamy=(0, -1, 2), tidy=(1, 0, -1), daring=(-1, 2, 1), honest=(0, 2, -1), early=(1, -1, 0), nightowl=(-1, 1, 2))
LOVED = ["{a} laughed so much that somebody had to hold the glass.", "{a} has asked for a copy, and for you to do it again, louder.", "{a} went pink, and then stood up, and bowed.", "{a} says that it’s all lies, and is telling everybody at the bar the last line.",
         "{a} banged on the table, and two dominoes fell off.", "{a} would like it on the headstone, though not yet.", "{a} is still saying the last line over and over, and wheezing."]
FAIR = ["{a} smiled, and said that it did rhyme. {hint}", "{a} clapped, but only with the one hand. {hint}", "{a} said, “Very good,” and went to see about the crisps. {hint}", "Everybody laughed, and {a} looked round to see who had started it. {hint}"]
CROSS = ["{a} didn’t laugh. {a} has finished that drink rather quickly. {hint}", "It went very quiet, and somebody coughed. {a} is looking at the ceiling. {hint}", "“Is that meant to be me?” said {a}. It was. {hint}", "{a} said that there was a word for people like you, and that it did rhyme. {hint}"]
HINTS = dict(kind="Something a bit kinder might have gone down better.", cheeky="{a} would sooner have been teased.", daft="It could have done with being sillier.")
OWN = ["{a} asked who’d written that last line, and looked at you with some respect.", "Nobody had heard that last line before. {a} is having it explained by the landlord.", "{a} says that the last line’s the best bit, and that you can tell it isn’t out of a book.", "There was a bit of a gap, and then everybody got it at once. {a} got it last."]
NEWS = dict(loved="{me} stood up in the pub and recited a limerick about {a}, who has asked for a copy.", cross="{me} stood up in the pub and recited a limerick about {a}, who has gone home.")

ONE = set("Gwen Joan Dot Mei Grace Nell Bea Wren Frank Jack Clive Raj Finn George Kit Ned Wilf".split())
LATE = set("Yvonne Samir Amina Matilda Lavinia".split())          # it's the second bit of the name that you lean on


# -- the verse ------------------------------------------------------------------
def _who(name):
    """The beginning of the first line, so that it goes de-dum-de, or near enough, whoever it is."""
    if name in LATE:
        return f"{name} here is" if name in ("Yvonne", "Samir") else f"{name} is"
    beats = 1 if name in ONE else len(re.findall("[aeiouy]+", re.sub("e$", "", name.lower())))
    return f"Now {name} here is" if beats < 2 else f"Our {name} is" if beats == 2 else f"Our {name}’s"


def _put_in(line, person):
    many = person.plural
    they = person.they
    are = f"{they}{'’re' if many else '’s'}"
    return line.format_map({"they": they, "They": they.capitalize(), "them": person.them, "their": person.their, "they’re": are, "They’re": are.capitalize(), "s": "" if many else "s", "es": "" if many else "es", "have": "have" if many else "has"})


def verse(person, trait, two, pair, last):
    """The five lines. `last` is one of the TONES, or else it's the line itself."""
    end, twos, lasts = ABOUT[trait]
    lines = [twos[two], *MIDDLES[person.hobby][pair]] + ([lasts[TONES.index(last)]] if last in TONES else [])
    return [f"{_who(person.first)} {end},"] + [_put_in(line, person) for line in lines] + ([] if last in TONES else [last])


def taste(person):
    """How they'd feel about each sort."""
    return {tone: sum(LIKES[trait][n] for trait in person.traits) for n, tone in enumerate(TONES)}


def _went(person, tone):
    likes = taste(person)
    if tone not in likes:
        return "own"
    if likes[tone] == max(likes.values()):
        return "loved"
    return "cross" if likes[tone] < 0 else "fair"


# -- the pub --------------------------------------------------------------------
def _book(village):
    return dict(dict(day=-1, goes=0, pages=[], pleased=[], back=[], told=-99, number=0), **(village.limericks or {}))


def here(village):
    """Who's in tonight. It's different people every day."""
    could = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    return random.Random(f"limericks {village.seed} {village.minute // DAY}").sample(could, min(SEATS, len(could)))


def _left(village, book):
    return EACH_DAY - (book["goes"] if book["day"] == village.minute // DAY else 0)


def _her_turn(village, person, me, book):
    """What somebody writes about you, when they didn't like theirs. It's as cheeky as they can make it."""
    dice = random.Random(f"limericks back {village.seed} {book['number']}")
    return dict(who=person.id, name=person.name, day=village.minute // DAY + 1, lines=verse(me, dice.choice(me.traits), dice.randrange(3), dice.randrange(3), "cheeky"))


def recite(village, who, trait, two, pair, last, own=None):
    person = next((p for p in here(village) if p.id == who), None) if type(who) is str else None
    if not person:
        raise ValueError("they aren’t in tonight")
    if type(trait) is not str or trait not in person.traits or any(type(n) is not int or not 0 <= n < 3 for n in (two, pair)) or last not in (*TONES, "own"):
        raise ValueError("that isn’t how it goes")
    if last == "own":
        if type(own) is not str or not own.isprintable():
            raise ValueError("nobody could read that")
        own = " ".join(own.split())
        if not own:
            raise ValueError("it still needs a last line")
        if len(own) > LONGEST:
            raise ValueError(f"that line’s too long to say in one breath. There’s room for {LONGEST} letters")
    book, today = _book(village), village.minute // DAY
    left = _left(village, book)
    if left < 1:
        raise ValueError("the landlord says that three’s plenty for one evening")
    how = _went(person, last)
    lines = verse(person, trait, two, pair, own if last == "own" else last)
    likes = taste(person)
    best = max(TONES, key=likes.get)
    number = book["number"] + 1
    bank = dict(loved=LOVED, fair=FAIR, cross=CROSS, own=OWN)[how]
    order = random.Random(f"limericks said {village.seed} {how}").sample(bank, len(bank))
    said = order[number % len(order)].format(a=person.first, hint=HINTS[best].format(a=person.first))
    book.update(day=today, goes=EACH_DAY - left + 1, number=number, pages=([dict(t=village.minute, who=who, name=person.name, lines=lines, how=how, said=said)] + book["pages"])[:KEEP])
    if how == "loved" and who not in book["pleased"]:
        book["pleased"] = book["pleased"] + [who]
    me = resident.you(village) if village.you else None
    resident.noticed(village, person, dict(loved=6, own=4, fair=2, cross=-5)[how], "{me} recited a limerick about them" if how != "cross" else "{me} recited that limerick about them, in front of everybody")
    if how == "cross" and me and me.alive:
        book["back"] = ([_her_turn(village, person, me, book)] + book["back"])[:3]
    if how in NEWS and today - book["told"] >= QUIET:
        book["told"] = today
        village.tell(NEWS[how].format(me=me.name if me else "A visitor", a=person.first), "village", 3, [p for p in (me, person) if p])
    village.limericks = book
    return dict(lines=lines, how=how, spoke=said)


def _date(village, minute):
    day = village.date_of(minute)
    return f"{day.day} {day.strftime('%B')} {day.year}"


def tally(village):
    book = _book(village)
    return book["number"], len(book["pleased"]) >= STAR


def page(village):
    book, today = _book(village), village.minute // DAY

    def about(person):
        dice = random.Random(f"limericks page {village.seed} {today} {person.id}")
        pairs = [[_put_in(line, person) for line in pair] for pair in MIDDLES[person.hobby]]
        return dict(id=person.id, name=person.name, first=person.first, like=[words.TRAITS[trait].replace("'", "’") for trait in person.traits], hobby=person.hobby, pairs=pairs,
                    starts=[dict(trait=trait, one=f"{_who(person.first)} {ABOUT[trait][0]},", rhyme=ABOUT[trait][0].split()[-1], twos=[_put_in(line, person) for line in ABOUT[trait][1]],
                                 lasts=[dict(key=TONES[n], text=_put_in(ABOUT[trait][2][n], person)) for n in dice.sample(range(3), 3)]) for trait in person.traits])
    return dict(here=[about(p) for p in here(village)], left=_left(village, book), longest=LONGEST, star=STAR, pleased=len(book["pleased"]), number=book["number"],
                book=[dict(who=one["who"], name=one["name"], lines=one["lines"], how=one["how"], date=_date(village, one["t"])) for one in book["pages"]],
                back=[dict(who=one["who"], name=one["name"], lines=one["lines"]) for one in book["back"] if one["day"] <= today])
