"""
The board outside the church, and the word that belongs on it.

The vicar puts a notice up every morning, and leaves one word out, so that people
stop and look. The word has five letters, and you have six goes. After each go you
are told which of your letters are in the right place, and which are in the word
but somewhere else. After three goes you may see the rest of the notice, which is
usually a help. When it is over the word goes up, whether you got it or not.

The word is kept in the book from your first go until you have finished with it, so
adding more of them to the end of the list never changes one that you are in the
middle of. Only the browser is never told what it is.
"""
import random

from . import resident

DAY = 1440
PUT_UP = 7 * 60                # when the new one goes on the board
GOES = 6
HELP = 3                       # goes, before the rest of the notice is put up
STAR = 5                       # as many of these as get a gold star
WRONG, ELSEWHERE, RIGHT = 0, 1, 2

NOTICES = [
    ("BREAD", "Man shall not live by {} alone, but there is cake afterwards."),
    ("BELLS", "The {} will not be rung on Tuesday. The rope is being used for something."),
    ("ANGEL", "Be kind to strangers. One of them may be an {}, and all of them have to park."),
    ("CHOIR", "The {} is short of tenors. One of them is only five foot two."),
    ("TOWER", "Do not feed the pigeons in the {}. They have started to queue."),
    ("ALTAR", "Whoever left a marrow on the {}: thank you. It is August. Please stop."),
    ("FUDGE", "It is Lent. The vicar can see your {}."),
    ("GRACE", "Amazing {}, how sweet the sound. Practice is on Thursday, when it will be sweeter."),
    ("PEACE", "{} be with you, and also with whoever moved the hymn books."),
    ("FAITH", "{} can move mountains. It has not yet moved the skip."),
    ("PSALM", "The {} on Sunday has forty-eight verses. There will be an interval."),
    ("HERON", "The bird on the roof is a {}, and not a sign."),
    ("STOLE", "Somebody has borrowed the vicar’s {}. We will not say what it sounds like."),
    ("CRYPT", "The {} is damp. So was Noah, and he did not write to the parish council."),
    ("SAINT", "Every {} was a sinner once. We have plenty of room for beginners."),
    ("LIGHT", "Let there be {}. We are waiting for a man from Bristol."),
    ("WATER", "He walked on {}. You may not, and it is only November."),
    ("SHEEP", "The Lord is my shepherd. The {} on the lawn belong to somebody else."),
    ("GHOST", "The Holy {} is not the one that you have been seeing in the churchyard."),
    ("TITHE", "A {} was a tenth of everything you had. The roof fund would take a pound."),
    ("ROOFS", "People who live under leaking {} should bring a hat."),
    ("CLOCK", "The church {} is right twice a day, and we are proud of both."),
    ("HYMNS", "Request your favourite {}. We know four."),
    ("CANON", "The {} is coming to lunch. It is a person. Please stop hiding."),
    ("ORGAN", "The {} is out of tune, and whoever plays it says that it is you."),
    ("FLOCK", "The vicar would like to thank the {} for coming. Both of you."),
    ("CROSS", "Come in if you are happy. Come in if you are {}."),
    ("SMILE", "Give somebody a {}. It is free, and it worries them."),
    ("HAPPY", "Are you {}? The vicar has a leaflet."),
    ("QUIET", "Come in for some {}. Not on Wednesday, which is the toddlers."),
    ("PRIDE", "{} comes before a fall. The path is icy as well."),
    ("GREED", "{} is a sin, and there were supposed to be two biscuits each."),
    ("SLOTH", "{} is a sin. We will do the other six when we get round to it."),
    ("ANGRY", "Do not let the sun go down while you are {}. In June that gives you until half past nine."),
    ("TRUTH", "The {} will set you free. The raffle is on Saturday."),
    ("HEART", "The Lord looks on the {}. The rest of us can see your shoes."),
    ("PLATE", "Buttons in the collection {} will be sewn on to the vicar."),
    ("COINS", "We take {}, notes, and jam."),
    ("ROBIN", "The {} in the porch was here first."),
    ("MOUSE", "Poor as a church {}? Ours has put on weight."),
    ("SPIRE", "We are often asked about the {}. It is meant to lean."),
    ("PORCH", "The {} is for sheltering in, and not for bicycles, or for the thing with the horn."),
    ("GRAVE", "Mowing the churchyard is a {} business. We need two people and a strimmer."),
    ("BRIDE", "Here comes the {}. There goes the bus."),
    ("RINGS", "The best man had the {}. The duck has them now."),
    ("CAROL", "A {} is a song that everybody knows the first verse of."),
    ("MERRY", "God rest you {}, gentlemen. The rest of you can stack the chairs."),
    ("STARS", "They followed one of the {}. They did not ask the way until it was nearly too late."),
    ("CAMEL", "It is easier for a {} to go through the eye of a needle than for a van to get down Church Lane."),
    ("WHALE", "Jonah was three days in a {}. The sermon is twenty minutes."),
    ("APPLE", "It all began with an {}. Please take some. They are by the gate."),
    ("SNAKE", "It was only a grass {}, and the flower ladies can come down now."),
    ("FLOOD", "Noah was six hundred when the {} came, so you are not too old for the working party."),
    ("GIANT", "David beat a {} with a pebble. The new glass is on order."),
    ("BREAK", "Do not {} your heart over it. It was a cheap vase."),
    ("HONEY", "The land of milk and {} is a fortnight on Wednesday. Bring a spoon."),
    ("MIRTH", "There is a time for {}, and it was not during the second reading."),
    ("DANCE", "There is a time to mourn, and a time to {}. The second one is at half past seven, in the hall."),
    ("THREE", "Faith, hope and charity, these {}. The greatest of these is by the door, with a tin."),
    ("KNEEL", "Please {} on the hassocks. Do not sit on them, throw them, or take them to the football."),
    ("STAND", "Please {} for the hymn, unless you would sooner not, in which case sing."),
    ("LEARN", "Live and {}. The tea urn is hot."),
    ("GUEST", "Be our {} this Sunday. It is your turn to read."),
    ("THIEF", "Like a {} in the night, somebody has weeded the path. Thank you."),
    ("STONE", "Let whoever is without sin throw the first {}. Not near the window."),
    ("PEARL", "Do not cast your {} before swine. She has been looking for it since the harvest supper."),
    ("MITRE", "The bishop has left his {} behind. It is not a tea cosy. It has been washed."),
    ("SERVE", "You cannot {} two masters. You can run the tombola and the tea tent."),
    ("WORDS", "The vicar is sometimes lost for {}. It does not make the sermon any shorter."),
    ("DOUBT", "If in {}, come in. If certain, come in, and help the rest of us."),
    ("ALARM", "Do not be afraid. It is only the {}, and nobody knows how to turn it off."),
    ("EARLY", "Come {} for a good seat at the back."),
    ("TODAY", "Tomorrow may never come. The flower rota is {}."),
]
WORDS = dict(NOTICES)

GOT = ["In one. The vicar would like a word with you, and it isn’t that one.", "In two! The vicar is looking behind the board.", "In three. The vicar is impressed.", "In four. That’s very respectable.",
       "In five. You had the vicar worried.", "With your last go. The vicar had begun to pray."]
MISSED = "That’s six goes. The vicar puts it up for you, gently."


def _order(village):
    order = list(range(len(NOTICES)))
    random.Random(f"pulpit {village.seed}").shuffle(order)
    return order


def _today(village):
    """Which morning's notice it is. Before seven, it is still yesterday's."""
    return (village.minute - PUT_UP) // DAY


def current(village):
    """The one that you are in the middle of, if there is one."""
    book = village.pulpit
    return book if book and book["goes"] and not book["done"] else None


def _book(village):
    """How things are, without writing anything down."""
    book, day = village.pulpit, _today(village)
    if book and (not book["done"] or book["day"] >= day):
        return book
    book = book or dict(number=0, won=0, lost=0, counts=[0] * GOES)
    order = _order(village)
    return dict(book, number=book["number"] + 1, day=day, word=NOTICES[order[book["number"] % len(order)]][0], goes=[], done=False)


def marks(word, guess):
    """For each letter: in the right place, somewhere else, or not there. A letter is only counted as often as it is in the word."""
    found, left = [WRONG] * len(word), []
    for n, (a, b) in enumerate(zip(word, guess)):
        if a == b:
            found[n] = RIGHT
        else:
            left.append(a)
    for n, b in enumerate(guess):
        if found[n] == WRONG and b in left:
            found[n] = ELSEWHERE
            left.remove(b)
    return found


def guess(village, n, word):
    book = _book(village)
    if book["done"]:
        raise ValueError("there will be another one in the morning")
    if type(n) is not int or n != len(book["goes"]):
        raise ValueError("you’ve had that go")
    word = word.upper() if type(word) is str and len(word) == 5 and word.isascii() else ""
    if len(word) != 5 or not all("A" <= letter <= "Z" for letter in word):
        raise ValueError("it has to have five letters")
    if not set(word) & set("AEIOUY"):
        raise ValueError("the vicar would never be able to say that")
    if word in book["goes"]:
        raise ValueError("you’ve tried that one")
    book = dict(book, goes=book["goes"] + [word])
    won, said = word == book["word"], ""
    if won:
        book.update(done=True, won=book["won"] + 1, counts=[c + (i == n) for i, c in enumerate(book["counts"])])
        said = GOT[n]
        me = resident.you(village) if village.you else None
        if book["won"] == STAR:
            village.tell(f"{me.name if me else 'Somebody'} has now finished five of the vicar’s notices, and the vicar has bought a dictionary.", "village", 3, [me] if me else [])
    elif len(book["goes"]) == GOES:
        book.update(done=True, lost=book["lost"] + 1)
        said = MISSED
    village.pulpit = book
    return said


def tally(village):
    won = village.pulpit["won"] if village.pulpit else 0
    return won, won >= STAR


def page(village):
    book = _book(village)
    shown = book["done"] or len(book["goes"]) >= HELP
    before, after = WORDS.get(book["word"], "{}").split("{}") if shown else ("", "")
    return dict(number=book["number"], goes=[dict(word=word, marks=marks(book["word"], word)) for word in book["goes"]], most=GOES, help=HELP, shown=shown, before=before, after=after, done=book["done"],
                word=book["word"] if book["done"] else "", got=book["done"] and book["goes"][-1] == book["word"], won=book["won"], lost=book["lost"], counts=book["counts"], need=STAR, star=book["won"] >= STAR)
