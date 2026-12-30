"""
Chatter: what they are actually saying under those speech bubbles.

The village itself only decides who talks to whom, what gossip changes hands,
and what each thinks of the other afterwards. When somebody listens in, this
file turns that into words. It uses dice of its own, so listening in never
changes what happens.

Everything said comes from something real: the weather, what is on today, their
hobbies, what they hold against each other, and the story that was passed on.
"""
import random

from . import beast, gossip, mystery, seaside, theatre, tune, words

KEPT = 40                      # how many conversations can be listened to

HELLO = {
    "warm": ["{b}! Just the person.", "There you are, {b}. I've saved you a biscuit.", "{b}, you look well. Is that a new scarf?", "Oh good, it's you."],
    "plain": ["{time}, {b}.", "Ah. {b}.", "Hello, {b}. Keeping busy?", "{b}. Still here, then.", "{time}, {b}. Mind that puddle.", "{b}! I didn't recognise you without your umbrella."],
    "cold": ["Oh. It's you.", "I was just leaving, {b}.", "{b}. I didn't see you there. I was trying not to.", "I suppose we have to say hello."],
}
BACK = {
    "warm": ["Hello, {a}. I was hoping somebody sensible would turn up.", "All the better for seeing you, {a}.", "You're a sight for sore eyes, {a}.", "{a}! You always say that. Don't stop."],
    "plain": ["{a}.", "{time}, {a}. Not so bad, considering.", "Hello. Is it that time already?", "Mustn't grumble. I do, though."],
    "cold": ["{a}. How long are you staying?", "Don't let me keep you.", "Hm.", "Yes, well."],
}
AT_HOME = ["It's your turn to wash up.", "Shall I put the kettle on?", "Have you seen my other slipper?", "Budge up.", "Who's had the last biscuit?", "Your tea's going cold."]
BYE = {
    "warm": ["Come round. Bring nothing. Well, bring cake.", "You've cheered me up, you have.", "Same time tomorrow?", "Mind how you go, {o}."],
    "plain": ["Well. This won't get the washing in.", "Right. I'd better look busy.", "Anyway.", "Regards to the family, if they're speaking to you."],
    "cold": ["Lovely. Let's not do it again.", "I think I hear my kettle.", "I shan't keep you, {o}. I really shan't.", "Good day. I say that to everybody."],
}
WEATHER = {
    "clear": [["Not a cloud.", "We'll pay for it."], ["Lovely day.", "It won't last. Nothing does."]],
    "cloud": [["Bit grey.", "I'd call it pearl."], ["This weather can't make up its mind.", "It takes after my brother-in-law."]],
    "drizzle": [["It's that fine rain. The sort that gets you wet.", "As opposed to the other sort."], ["Is it raining?", "It's thinking about it."]],
    "rain": [["Nice weather for ducks.", "I asked one. It was fed up as well."], ["Wet enough for you?", "I've had drier baths."]],
    "storm": [["Did you hear the wind?", "Hear it? I met it."], ["My bin has gone.", "It's in our garden. It's made friends."]],
    "fog": [["You can't see your hand in front of your face.", "I know what it looks like."], ["Is that you, {b}?", "It was when I set out."]],
    "snow": [["It's settling.", "That's more than I am."], ["Pretty, isn't it?", "It's just rain showing off."]],
    "wind": [["Blowy.", "My hat's in the next parish."], ["Hold on to something.", "I am. It's you."]],
}
HOBBY = {
    "vegetables": ["How are the leeks?", "They know what's expected of them."], "fishing": ["Catch anything?", "A cold. And a boot, but I threw it back. Too small."],
    "birdwatching": ["Seen anything good?", "A brown one. I've put it in the book as a brown one."], "bell-ringing": ["Was that you on the bells?", "It was me on one of them. I can't answer for the rest."],
    "darts": ["How's the darts?", "I've stopped hitting the clock. The clock's been moved."], "painting": ["Are you still painting that pond?", "It keeps moving."],
    "knitting": ["What's the knitting going to be?", "Long."], "baking": ["Did the sponge rise?", "It rose. Then it saw me looking."],
    "model trains": ["Are the trains running?", "The 4.15 is late. There's a cat on the line."], "metal detecting": ["Any treasure?", "Ring-pull. But a very early ring-pull."],
    "poetry": ["How's the poem?", "I've got as far as 'duckweed'. I'm stuck there, like everybody else."], "cribbage": ["Fancy a game later?", "Only if you've learned to count since."],
}
TRAIT = {
    "chatty": "I said to them, I said, and they said to me, and so I said. Where was I?", "nosy": "I wasn't looking. I just happened to be standing on a box.",
    "kind": "You can borrow my ladder, you know. You only have to ask. You needn't even ask.", "grumpy": "And another thing. Bicycles.",
    "shy": "I came the long way round, so as not to bother anybody.", "proud": "I don't like to mention the cup. It's on the windowsill, if you're passing. It's the big one.",
    "dreamy": "There was a cloud just now exactly like a gravy boat.", "tidy": "You've a thread loose. No, stand still. No, I can't leave it.",
    "daring": "I could jump that, you know. I'm not going to. But I could.", "honest": "I'll be honest with you: that hat was a mistake.",
    "early": "I'd done the whole day by seven o'clock. I've been wandering about ever since.", "nightowl": "I'm not awake yet. This is just my outline.",
}
TRAIT_REPLY = ["I'm sure you're right.", "You've said.", "Is that the time?", "I'll bear it in mind.", "And how did that make the {thing} feel?", "I had an aunt like that.", "Go on. Actually, don't."]
THINGS = ["ladder", "vicar", "cat", "duck", "trombone", "neighbours"]
COURTING = [["I like your coat.", "It's just a coat.", "I know. I like it, though."], ["I was just passing.", "You live the other way.", "I was passing slowly."],
            ["Do you like ducks?", "They're all right.", "I think they're all right too."]]
TELLING = ["Now, I don't like to repeat things. {w}.", "You didn't get this from me, but {w}.", "Have you heard? {w}.", "I had this from somebody who knows. {w}.", "Sit down. {w}. I know."]
OWN_STORY = ["You'll hear this anyway, so: {w}. Yes. Me.", "People will tell you that {w}. I would like to say it isn't true.", "Before you ask: {w}. I don't want to talk about it. It was like this."]
HEARING = {
    "nosy": "No! And then what? Who was there? What were they wearing?", "grumpy": "I'm not surprised. Nothing surprises me. It's all bicycles.", "honest": "Are you sure? Are you quite sure? It doesn't sound very likely.",
    "kind": "Oh, the poor thing. I'll take a pie round.", "chatty": "No! Wait till I tell everybody.", "proud": "That would never have happened to me.",
    "shy": "Oh dear. I hope nobody ever tells you about me.", "dreamy": "How lovely. No, sorry, I was thinking of something else.", "tidy": "And who cleared it up? That's what I want to know.",
    "daring": "I've done that. Twice.", "early": "It'll have been after dark. Nothing good happens after eight.", "nightowl": "I always miss everything. When was this? Before noon? Well, then.",
}
DENIED = [["They're saying that {w}.", "Who is?", "Well. I am, at the moment.", "I never did!"], ["Is it true that {w}?", "It is not!", "It's just that everybody knows.", "Everybody can mind their own business."]]
GRUDGE = [["I've not forgotten {m}.", "You've not let anybody else forget it, either."], ["We'll say no more about {m}.", "You've said that every week since."], ["I hope you're proud of {m}.", "I'm not discussing it. I was in the right."]]
FOND = [["I still think about {m}.", "Do you? So do I. Usually in the bath."], ["You're a good sort. I always say so, after {m}.", "Anybody would have done the same. Nobody else did, mind."]]
FEUD = [["I'm not speaking to you. I'm only saying it so that you know.", "I'd noticed the quiet. I was enjoying it."], ["After {c}? I should think not.", "I haven't said anything!", "You were about to."]]
EVENT = [["Are you going to {e}?", "I'll look in. If there are sandwiches I'll look in for longer."], ["It's {e} today.", "Already? It was only that last year."], ["Will you be at {e}?", "Will there be chairs?", "There'll be some chairs.", "Then I'll be early."]]
MYSTERY = [["Any news of {i}?", "None. I've started looking at people's pockets."], ["Whoever has {i}, I hope it haunts them.", "It might. I never liked it myself."]]
PANTO_ACTOR = [["How are you getting on as {p}?", "I know all my lines. It's the order."], ["{p}! In front of everybody!", "Don't. I've started walking like it."]]
SHOW = [["Have you seen the {v}s down at the allotments?", "Seen them? One of them nodded to me."], ["They say somebody has been at the {v}s in the night.", "It wasn't me. Why, what have you heard?"]]
CHILD = [["Did you know a snail has fourteen thousand teeth?", "I didn't, {a}.", "They're all on its tongue.", "I was about to eat, {a}."], ["Why is that man's hat like that?", "Hush, {a}.", "But why is it?"],
         ["I'm a pirate.", "Are you, {a}? What sort?", "The tidy sort. I've got to be in by six."]]


def note(village, a, b, before, told):
    """Remember just enough about a conversation to be able to repeat it. Nothing here is saved."""
    after = a.relations.get(b.id, 0), b.relations.get(a.id, 0)
    village.overheard.append(dict(t=village.minute, a=a.id, b=b.id, place=a.place, before=before, change=[after[0] - before[0], after[1] - before[1]], told=told))
    del village.overheard[:-KEPT]


def _temper(liking):
    return "warm" if liking > 28 else "cold" if liking < -14 else "plain"


def _small_talk(village, rng, a, b, bond):
    """Everything these two might reasonably be talking about: (how likely, the lines)."""
    today, topics = village.today(), []

    def add(weight, lines, **more):
        lines = [line.format(a=a.first, b=b.first, **more) for line in lines]
        topics.append((weight, [[(a, b)[i % 2].id, line] for i, line in enumerate(lines)]))

    if a.age(today) < 13:
        add(12, rng.choice(CHILD))
    if bond and bond["kind"] == "feud":
        add(20, rng.choice(FEUD), c=bond.get("cause") or "last time")
    if bond and bond["kind"] in ("courting", "engaged"):
        add(20, rng.choice(COURTING))
    add(2, rng.choice(WEATHER[village.sky()]))
    if b.age(today) >= 16:
        add(2.5, HOBBY[b.hobby])
        add(1.6, [TRAIT[rng.choice(a.traits)], rng.choice(TRAIT_REPLY).format(thing=rng.choice(THINGS))])
    for amount, choices in ((-1, GRUDGE), (1, FOND)):
        held = [m for m in a.memories if m[1] == b.id and m[2] * amount > 0]
        if held:
            # Kept as "the time Percy laughed at the hat", whoever is speaking.
            add(6, rng.choice(choices), m=held[-1][3])
    coming = [e for e in village.events if village.minute % 1440 < e["start"] and e["key"] not in ("rehearsal", "tea")]
    if coming:
        add(1.5, rng.choice(EVENT), e=coming[0]["name"])
    case = mystery.open_case(village)
    if case:
        add(3, rng.choice(MYSTERY), i=case["item"])
    if village.plots and not village.plots["done"]:
        add(1.5, rng.choice(SHOW), v=village.plots["veg"])
    if seaside.talk(village):
        add(4, rng.choice(seaside.talk(village)))
    if tune.talk(village):
        add(4, rng.choice(tune.talk(village)))
    if beast.talk(village):
        add(4, rng.choice(beast.talk(village)))
    if theatre.cast(village) and not village.show["done"]:
        part = next((theatre.part_name(village.show, slot) for slot, who in village.show["cast"].items() if who == b.id), "")
        if part:
            add(6, rng.choice(PANTO_ACTOR), p=part)
    return topics


def _told(village, told):
    """The gossip, and whether it came out the way it went in."""
    people, teller, listener = village.people, village.people[told["by"]], village.people[told["to"]]
    said = gossip.wording(people, told["version"])
    rng = random.Random(f"{told['t']} {said}")
    if told["denied"]:
        lines = [line.format(w=said) for line in rng.choice(DENIED)]
        return [[(teller, listener)[i % 2].id, line] for i, line in enumerate(lines)], ""
    own = told["version"]["who"] == teller.id
    line = rng.choice(OWN_STORY if own else TELLING).format(w=said)
    slip = ""
    if told["heard"] and gossip.wording(people, told["heard"]) != said:
        slip = f"That is not quite what {teller.first} heard. {teller.first} heard that {gossip.wording(people, told['heard'])}."
    return [[teller.id, line], [listener.id, HEARING[rng.choice(listener.traits)]]], slip


def _effect(person, other, change):
    if abs(change) < 0.35:
        return ""
    much = "a good deal" if abs(change) > 5 else "a little"
    return f"{person.first} now likes {other.first} {much} {'more' if change > 0 else 'less'}."


def repeat(village, chat):
    """One conversation, in full."""
    a, b = village.people[chat["a"]], village.people[chat["b"]]
    rng = random.Random(f"{chat['t']} {a.id} {b.id}")
    bond = village.bonds.get("|".join(sorted((a.id, b.id))))
    moods = [_temper(liking) for liking in chat["before"]]
    lines, slips = [], []
    hour, together = chat["t"] % 1440 / 60, a.home == b.home
    time = "Morning" if hour < 12 else "Afternoon" if hour < 17.5 else "Evening"
    if not together and (rng.random() < 0.7 or not chat["told"]):
        lines += [[a.id, rng.choice(HELLO[moods[0]]).format(b=b.first, time=time)], [b.id, rng.choice(BACK[moods[1]]).format(a=a.first, time=time)]]
    if not chat["told"] or rng.random() < 0.35:
        topics = _small_talk(village, rng, a, b, bond)
        lines += rng.choices(topics, [t[0] for t in topics])[0][1]
    for told in chat["told"]:
        more, slip = _told(village, told)
        lines += more
        slips += [slip] if slip else []
    if rng.random() < 0.6:
        last = 1 if lines[-1][0] == a.id else 0
        speaker, other = (a, b)[last], (a, b)[1 - last]
        lines.append([speaker.id, rng.choice(AT_HOME if together else BYE[moods[last]]).format(o=other.first)])
    effects = [_effect(a, b, chat["change"][0]), _effect(b, a, chat["change"][1])]
    return dict(t=chat["t"], a=dict(id=a.id, name=a.name, first=a.first, coat=a.coat), b=dict(id=b.id, name=b.name, first=b.first, coat=b.coat),
                place=village.place_name(chat["place"]), where=chat["place"], at=village.clock(chat["t"]), lines=lines, slips=slips,
                effects=[e for e in effects if e] or ["Neither of them thinks any differently of the other."])


def listen(village, a="", b="", t=0, place=""):
    """The conversation asked for, or the latest, and who else has been talking in the last half hour."""
    heard = village.overheard[::-1]
    chosen = next((c for c in heard if (c["a"], c["b"], c["t"]) == (a, b, t)), None)
    if not chosen:
        nearby = [c for c in heard if a in (c["a"], c["b"]) or (place and c["place"] == place)]
        chosen = (nearby or heard or [None])[0]
    others = [dict(a=c["a"], b=c["b"], t=c["t"], names=[village.people[c["a"]].first, village.people[c["b"]].first], place=village.place_name(c["place"]),
                   gossip=bool(c["told"])) for c in heard if c is not chosen and village.minute - c["t"] <= 30][:10]
    return dict(chat=repeat(village, chosen) if chosen else None, others=others)
