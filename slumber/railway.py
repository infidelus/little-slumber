"""
The model railway, which is on somebody's dining table and has been since 1987.

There are three sidings, one small engine, and not enough room. The wagons for the next train
have to be put together in the long siding, in the right order, and the engine can only get at
whatever is nearest to the points. It is a very old puzzle, and it can always be done.

Every wagon is a number, which says what is in it. A siding is a list of them, beginning with
the one nearest to the points, and so is whatever the engine has got behind it, although there
the last one in the list is the nearest. It uses dice of its own.
"""
import random
from functools import lru_cache

DAY = 1440
GOODS = ["coal", "milk", "fish", "sheep", "logs", "letters", "marrow", "hay", "beer", "piano", "jam", "bricks"]          # railway.js draws them, in this order
CALLED = ["the coal", "the milk", "the fish", "the sheep", "the logs", "the post", "the marrow", "the hay", "the beer", "the piano", "the jam", "the bricks"]
# How many wagons each siding will hold, how many the engine can manage, and how many there are altogether. The train always fills the first siding.
SIZES = [dict(sidings=(3, 2, 2), engine=2, wagons=5), dict(sidings=(4, 3, 2), engine=3, wagons=6), dict(sidings=(5, 3, 3), engine=3, wagons=8)]
NAMES = ["the long siding", "the middle siding", "the bottom siding"]
TRAINS = ["the 4.15 to Paddington", "the 9.40 to Crewe", "the 11.05 to Penzance", "the 2.22 to Little Hampton", "the 7.10 milk train", "the 5.51, which stops everywhere", "the 12.30 to Upper Shelf",
          "the night mail", "the 3.33 to the Skirting Board", "the 10.18 to Carlisle", "the 6.45 by way of the fruit bowl", "the 1.07, which is the 12.52"]
PERFECT = ["“{moves} moves,” says {who}. “It can’t be done in fewer. I have been trying since 1987.”", "{who} looks at the watch, and then at you, and shakes your hand. {moves} moves is as few as there are."]
GOOD = ["“Away on time,” says {who}, and blows a very small whistle. It took {moves} moves, and the fewest is {least}.", "{who} has waved the flag. {moves} moves. “I’ve seen it done in {least},” says {who}, “but not by a visitor.”"]
SLOW = ["“And away,” says {who}, “before anybody writes to the newspapers.” It took {moves} moves. It can be done in {least}.", "{who} has put up a notice apologising for the delay. {moves} moves, and it can be done in {least}."]
NEWS = ["{train} left {who}’s dining table exactly on time. There were no survivors among the crumbs.", "{who}’s railway has carried its first {n} trains without anybody sitting on it.", "{train} went out on time from {who}’s table, and the cat was moved in good time."]


def size_of(number):
    return SIZES[0] if number < 2 else SIZES[1] if number < 4 else SIZES[2]


def moves_from(engine, sidings, size):
    """Everything that could be done next, as (siding, how many, whether it is being fetched), with how things would be afterwards."""
    for n, siding in enumerate(sidings):
        for many in range(1, min(len(siding), size["engine"] - len(engine)) + 1):
            yield (n, many, True), engine + siding[:many], sidings[:n] + (siding[many:],) + sidings[n + 1:]
        for many in range(1, min(len(engine), size["sidings"][n] - len(siding)) + 1):
            yield (n, many, False), engine[:-many], sidings[:n] + (engine[-many:] + siding,) + sidings[n + 1:]


@lru_cache(maxsize=200)
def shortest(engine, sidings, order, which):
    """The fewest moves that will do it, by searching from both ends until they meet. Wagons that aren't wanted all count as the same."""
    size = SIZES[which]
    plain = lambda wagons: tuple(w if w in order else -1 for w in wagons)
    start = (plain(engine), tuple(plain(s) for s in sidings))
    spare = size["wagons"] - len(order)
    ends = [((-1,) * e, (order, (-1,) * b, (-1,) * (spare - e - b))) for e in range(min(spare, size["engine"]) + 1) for b in range(min(spare - e, size["sidings"][1]) + 1) if spare - e - b <= size["sidings"][2]]
    if start in ends:
        return ()
    ahead, behind = {start: None}, {end: None for end in ends}
    near, far = [start], ends
    while near and far:
        forwards = len(near) <= len(far)
        seen, others, fresh = (ahead, behind, []) if forwards else (behind, ahead, [])
        for state in near if forwards else far:
            for (n, many, fetch), engine, sidings in moves_from(state[0], state[1], size):
                after = (engine, sidings)
                if after in seen:
                    continue
                # Going backwards, what was fetched has to be left there, and the other way about.
                seen[after] = (state, (n, many, fetch if forwards else not fetch))
                if after in others:
                    return _joined(ahead, behind, after)
                fresh.append(after)
        near, far = (fresh, far) if forwards else (near, fresh)
    return None


def _joined(ahead, behind, middle):
    path, at = [], middle
    while ahead[at]:
        at, move = ahead[at]
        path.append(move)
    path.reverse()
    at = middle
    while behind[at]:
        at, move = behind[at]
        path.append(move)
    return tuple(path)


def _solve(now):
    return shortest(tuple(now["engine"]), tuple(tuple(s) for s in now["sidings"]), tuple(now["order"]), SIZES.index(size_of(now["number"])))


@lru_cache(maxsize=50)
def _laid_out(seed, number):
    """The wagons for one train, and where they have been left. It is never nearly finished already."""
    size, dice = size_of(number), random.Random(f"points {seed} {number}")
    wagons = dice.sample(range(len(GOODS)), size["wagons"])
    long, worst = size["sidings"][0], [4, 7, 9][SIZES.index(size)]
    order = tuple(wagons[:long])
    for _ in range(60):
        dice.shuffle(wagons)
        sidings = (tuple(wagons[:long]), tuple(wagons[long:long + size["sidings"][1]]), tuple(wagons[long + size["sidings"][1]:]))
        if len(shortest((), sidings, order, SIZES.index(size))) >= worst:
            break
    return order, sidings


def _owner(village):
    """Whoever the railway belongs to. If nobody here has got one, then somebody has been left it."""
    folk = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.you and not p.guest]
    return next((p for p in folk if p.hobby == "model trains"), None) or max(folk, key=lambda p: (p.born, p.id))


def _fresh(village, number, book):
    order, sidings = _laid_out(village.seed, number)
    return dict(number=number, order=list(order), engine=[], sidings=[list(s) for s in sidings], moves=0, asked=0, done=False,
                sent=book.get("sent", 0), neat=book.get("neat", 0), told=book.get("told", -99))


def _now(village):
    """How things stand on the table. Looking at it changes nothing: it is only written down when something has moved."""
    return village.trains or _fresh(village, 0, {})


def _train(village, number):
    names = list(TRAINS)
    random.Random(f"timetable {village.seed} {number // len(names)}").shuffle(names)
    return names[number % len(names)]


def _check(village, number):
    now = _now(village)
    if type(number) is not int or number != now["number"]:
        raise ValueError("that train has gone")
    return now


def move(village, number, siding, many, fetch):
    """The engine goes into a siding, and either comes out with some wagons or leaves some there."""
    now = _check(village, number)
    if now["done"]:
        raise ValueError("it’s all ready to go. Don’t touch it")
    if type(siding) is not int or type(many) is not int or type(fetch) is not bool:
        raise ValueError("it only goes along the rails")
    size, sidings = size_of(number), tuple(tuple(s) for s in now["sidings"])
    for step, engine, after in moves_from(tuple(now["engine"]), sidings, size):
        if step == (siding, many, fetch):
            break
    else:
        raise ValueError(f"the engine can only manage {('two', 'three')[size['engine'] - 2]}" if fetch else "they won’t fit in there")
    now = dict(now, engine=list(engine), sidings=[list(s) for s in after], moves=now["moves"] + 1)
    village.trains = now
    if now["sidings"][0] != now["order"]:
        return ""
    least, who, dice = _least(village, number), _owner(village), random.Random(f"whistle {village.seed} {number}")
    now.update(done=True, sent=now["sent"] + 1, neat=now["neat"] + (now["moves"] <= least))
    who.mood += 6
    day, train = village.minute // DAY, _train(village, number)
    if day - now["told"] >= 5:
        now["told"] = day
        said = dice.choice(NEWS[1:] if train.startswith("the night") else NEWS) if now["sent"] > 3 else NEWS[2]
        village.tell(said.format(train=train, who=who.name, n=now["sent"]), "village", 4, [who])
    from . import resident
    resident.noticed(village, who, 10, f"{{me}} sent out {train.split(',')[0]}")
    lines = PERFECT if now["moves"] <= least else GOOD if now["moves"] <= least * 1.6 + 1 else SLOW
    return dice.choice(lines).format(who=who.first, moves=now["moves"], least=least)


def _least(village, number):
    order, sidings = _laid_out(village.seed, number)
    return len(shortest((), sidings, order, SIZES.index(size_of(number))))


def again(village, number):
    """Put everything back where it was. The owner does it, by hand, with a sigh."""
    now = _check(village, number)
    if now["done"]:
        raise ValueError("it’s all ready to go. Don’t touch it")
    village.trains = _fresh(village, number, now)
    return ""


def send(village, number):
    """Off it goes, and here are the wagons for another."""
    now = _check(village, number)
    if not now["done"]:
        raise ValueError("it isn’t ready yet, and people have paid")
    village.trains = _fresh(village, number + 1, now)
    return ""


def ask(village, number):
    """What the owner would do next, which is always right."""
    now, who = _check(village, number), _owner(village).first
    if now["done"]:
        raise ValueError("it’s all ready to go. Don’t touch it")
    path = _solve(now)
    siding, many, fetch = path[0]
    village.trains = now = dict(now, asked=now["asked"] + 1)
    wagons = now["sidings"][siding][:many] if fetch else now["engine"][-many:]
    # The furthest one says it all: everything in front of it has to come as well.
    names = [CALLED[w] for w in wagons]
    what = names[0] if many == 1 else " and ".join([", ".join(names[:-1]), names[-1]])
    left = f"There {'is one move' if len(path) == 1 else f'are {len(path)} moves'} in it, from here."
    return f"“I’d {'fetch' if fetch else 'leave'} {what} {'out of' if fetch else 'in'} {NAMES[siding]},” says {who}. “{left}”"


def page(village):
    now, who = _now(village), _owner(village)
    size, day = size_of(now["number"]), village.minute // DAY
    return dict(number=now["number"], train=_train(village, now["number"]), order=now["order"], engine=now["engine"], sidings=now["sidings"], room=list(size["sidings"]), pulls=size["engine"], moves=now["moves"],
                done=now["done"], least=_least(village, now["number"]) if now["done"] else 0, sent=now["sent"], neat=now["neat"], goods=CALLED, names=NAMES,
                cat=village.cats[(village.seed + day) % len(village.cats)]["colour"] if day % 3 == 0 and village.cats else "",
                who=dict(id=who.id, name=who.name, first=who.first, coat=who.coat, hat=who.hat, height=who.height, age=who.age(village.today())))
