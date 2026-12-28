"""The camera club: two dozen things to photograph, when you're down there on foot.

The page works out what's in the picture (web/camera.js), and this decides whether it could have been, says something about it,
and sticks it in. The pictures are kept with the village, so they're small ones: SMALL letters at the most, which is about
twenty thousand dots of a duck.
"""
import random
import re

from . import concert, kite, raft, rainbow, stars

DAY = 1440
STAR = 12                                      # half of them is a gold star
SMALL = 30000
PICTURE = re.compile(r"data:image/jpeg;base64,[A-Za-z0-9+/]{100,}={0,2}")

# What it is, a hint, and two things that might be said about it. The easy ones are first. Only ever add to the end.
SUBJECTS = {
    "sign": ("The village sign", "It’s by the crossroads, and it keeps very still.", ["You can read it, which puts it ahead of last year’s winner.", "It’s straight. Either that, or the village isn’t."]),
    "duck": ("A duck", "There’s a pond, and there are ducks on it. They don’t freeze well.", ["That’s a duck. Nobody’s going to argue.", "It’s looking the wrong way, but so did mine."]),
    "clock": ("The church clock", "Stand in front of the church. It’s on the tower.", ["That’s the right time, or it was when you took it.", "We’ve had eleven of the clock this year, and yours is the only one with all of the clock in it."]),
    "sheep": ("A sheep", "There’s a field of them, by the farm.", ["It has a nice expression. It’s the only one it’s got.", "A sheep is all about the exposure, and this one’s been exposed."]),
    "cat": ("A cat", "They’re all over the place, until you’ve got a camera.", ["It knew.", "You’ve got the whole cat, both ends. That’s very hard."]),
    "bench": ("Somebody on the bench", "It’s on the green, and people sit on it when it’s fine.", ["They look as if they’ve just been told something.", "I like how the bench draws you in."]),
    "gnome": ("A gnome", "Nine have walked out, and they can’t be seen from the map.", ["It’s very lifelike. That’s what worries me.", "He held the pose for you. He held it for years."]),
    "marrow": ("The Flying Marrow", "It’s tied up on the green, unless it’s blowing a gale.", ["It’s a lot of marrow for one picture.", "First prize for a vegetable, and second for transport."]),
    "pub": ("Three people in the pub", "Go in, in the evening, and stand well back.", ["Everybody has their eyes open. In there, that’s remarkable.", "You can nearly smell it."]),
    "crowd": ("Six people in one picture", "You want an occasion, or a fine day on the green.", ["Six people, and only four of them have their backs to you.", "You didn’t ask them to say cheese. You can always tell."]),
    "asleep": ("Somebody asleep", "Nobody locks a door here, and they all go to bed in the end.", ["It’s very peaceful. We’d better not tell them.", "I don’t know what this says about you, but it’s in focus."]),
    "above": ("The village from the air", "You’ll have to go up for it. Look down when you get there.", ["You can see my house, and I’ve left the washing out.", "It’s just like the map. Somebody had to check."]),
    "moon": ("The Moon", "Look up on a clear night. Some nights it doesn’t come.", ["It’s come out very well, considering how far away you were standing.", "Mine always looks like a button. This looks like a better button."]),
    "stars": ("A picture in the stars", "Find one on the star map first, and then find it in the sky. Get all of it in.", ["It says here that you have to imagine the rest. I have, and it’s good.", "You held that very steady."]),
    "stick": ("A dog bringing something back", "You need a dog, and you need to have thrown something.", ["Is that the same stick? Nobody ever asks.", "There’s real joy in that. The dog looks happy as well."]),
    "wild": ("Something wild", "They come and go. Early in the morning is good, and so is standing still.", ["You must have been very quiet, which nobody here would have guessed.", "It isn’t blurred! Mine was a brown smear, and I called it ‘Freedom’."]),
    "puddle": ("Somebody jumping in a puddle", "Wait until it’s stopped raining, and look for wellingtons.", ["You can see the exact moment that it went over the top of the boot.", "Both feet off the ground. That’s timing, or luck, and we don’t ask which."]),
    "kite": ("A kite", "They come out on the green when it’s windy.", ["There’s a lot of sky in that, but you need it.", "You’ve got the tail in. People cut off the tail."]),
    "rainbow": ("A rainbow", "You’ll want rain and sun, in that order, and your back to the sun.", ["Seven colours. I’ve counted.", "Somebody will say that you painted it on. Don’t rise to it."]),
    "snowman": ("The snowman", "You can’t hurry this one.", ["Look at that. White on white, and you can still see him.", "He’s lost a bit of weight since, so I’m glad that somebody took one."]),
    "raft": ("A raft, with somebody still on it", "The race is on the last Saturday in July. Don’t be late.", ["They’re all afloat. You must have been standing near the start.", "You can see the exact moment that they began to have doubts."]),
    "band": ("The band, playing", "They’re on the green one Sunday in June.", ["You can almost hear it. It’s a mercy that you can’t.", "You’ve caught the trombone at full stretch, and the person in front finding out."]),
    "tree": ("The lights on the Christmas tree", "December, after dark.", ["Oh, that’s lovely. That’s going on the front of something.", "All of the bulbs are working. This is a historical document."]),
    "rocket": ("A firework, going off", "Bonfire Night, or a very late one on the last night of the year.", ["I’ve been trying to get that for nineteen years, and I’ve got nineteen pictures of smoke.", "Ooh. And, if I may, aah."]),
}


def _wrong(village, key):
    """Why there can't have been one in the picture, if there can't. It only stops things that couldn't have happened."""
    day, now = village.today(), village.minute % DAY
    fine = village.sky() in stars.CLEAR
    return {
        "duck": lambda: village.weather["frozen"], "cat": lambda: not village.cats, "snowman": lambda: not village.snowman, "wild": lambda: not village.wild,
        "moon": lambda: not (fine and village.is_dark()), "stars": lambda: not (fine and village.is_dark()),
        "stick": lambda: not (village.you and village.people[village.you["id"]].dog), "kite": lambda: not kite.on_the_map(village)["flying"],
        "rainbow": lambda: not rainbow.on_the_map(village), "raft": lambda: not raft.on_the_map(village), "band": lambda: not concert.is_on(village),
        "tree": lambda: day.month != 12, "rocket": lambda: (day.month, day.day) not in ((11, 5), (1, 1)) or (day.month == 1 and now > 120),
    }.get(key, bool)()


def secretary(village):
    """Whoever runs it. It's the same person every time, for as long as they last."""
    grown = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    keen = [p for p in grown if p.hobby in ("painting", "birdwatching")] or grown
    return min(keen, key=lambda p: random.Random(f"camera {village.seed} {p.id}").random()) if keen else None


def _who(village, who):
    if who is None:
        return None
    if type(who) is not str or who not in village.people or not village.people[who].alive:
        raise ValueError("nobody knows who that is")
    return village.people[who].name


def take(village, key, picture, who=None, again=False):
    """Stick a picture in. There's one of each, so if you've got one, you have to say that you like this one better."""
    if type(key) is not str or key not in SUBJECTS:
        raise ValueError("there isn’t a page for one of those")
    if type(picture) is not str or len(picture) > SMALL or not PICTURE.fullmatch(picture):
        raise ValueError("it hasn’t come out")
    name = _who(village, who)
    if _wrong(village, key):
        raise ValueError("it’s gone now")
    had = village.snaps or {}
    if key in had and again is not True:
        raise ValueError("you’ve got one of those")
    day, new = village.today(), key not in had
    took = had[key]["n"] + 1 if key in had else 0
    village.snaps = {**had, key: dict(picture=picture, on=f"{day.day} {day:%B} {day.year}", at=village.clock(village.minute), who=name, n=took)}
    many = len(village.snaps)
    if new and many == len(SUBJECTS):
        me = village.people[village.you["id"]].name if village.you else "A visitor"
        village.tell(f"{me} has filled every page of the camera club’s album. The camera club has had to buy another album, and is very pleased, and a bit cross.", "village", 6, [village.people[village.you["id"]]] if village.you else [])
    return dict(name=SUBJECTS[key][0], says=_says(village, key), by=getattr(secretary(village), "first", None), many=many, all=len(SUBJECTS), star=new and many == STAR)


def _says(village, key):
    return SUBJECTS[key][2][(village.snaps[key]["n"] + random.Random(f"snap {village.seed} {key}").randrange(2)) % 2]


def had(village):
    return list(village.snaps or {})


def tally(village):
    many = len(village.snaps or {})
    return many, many >= STAR


def page(village):
    snaps, runs = village.snaps or {}, secretary(village)
    pages = [dict(key=key, name=name, hint=hint, **(dict(picture=snaps[key]["picture"], on=snaps[key]["on"], at=snaps[key]["at"], who=snaps[key]["who"], says=_says(village, key)) if key in snaps else {})) for key, (name, hint, _) in SUBJECTS.items()]
    return dict(pages=pages, many=len(snaps), star=STAR, secretary=dict(id=runs.id, name=runs.name, first=runs.first) if runs else None)
