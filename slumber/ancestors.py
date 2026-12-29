"""
The long-lost cousin.

Somebody writes from a long way off, because their grandmother always said that the family came
from here. There's a box of old papers in the vestry, and an empty family tree. Each paper says
one small thing about two people, and between them they say just enough: there's never more than
one way of filling in the tree. The trees are grown here, and drawn in web/ancestors.js.
"""
import random

from .words import SURNAMES

MEN = ["Albert", "Arthur", "Cuthbert", "Ebenezer", "Edwin", "Ernest", "Harold", "Herbert", "Horace", "Isaac", "Jabez", "Josiah", "Obadiah", "Percival", "Septimus", "Silas", "Thomas", "Walter"]
WOMEN = ["Ada", "Agnes", "Bertha", "Clara", "Dorcas", "Edith", "Eliza", "Ethel", "Florence", "Hannah", "Hester", "Ivy", "Keziah", "Lavinia", "Mabel", "Martha", "Nell", "Tabitha"]
SIZES = [("small", 0), ("small", 0), ("small", 0), ("middling", 1), ("middling", 1), ("middling", 1), ("middling", 1), ("middling", 1), ("large", 2), ("large", 2), ("large", 2), ("large", 2)]
FAMILIES = [[None, 2], [None, 2, 1], [2, 1, 2]]     # one for each of the children: how many they had, or None if they never married
# Who has written, from where, what they do there, and how it begins.
WRITERS = [
    ("Darlene", "Winnipeg", "a dentist", "I have a photograph of a duck, and it says the name of your village on the back."), ("Bruce", "Wagga Wagga", "a sheep farmer", "We’ve got a teapot that came from there. Nobody’s allowed to use it."),
    ("Consuela", "Buenos Aires", "a conductor of trams", "My grandfather could only say one thing in English, and it was “Mind the step”."), ("Lars", "Bergen", "a maker of small boats", "In our family we all stand with our hands behind our backs, and I would like to know why."),
    ("Peggy-Sue", "Nebraska", "a judge of pies", "We were always told that we had left in a hurry."), ("Hamish", "Dunedin", "a postman", "I’m the only person here who apologises to furniture."),
    ("Ottoline", "Hull", "a librarian", "I know that it’s only Hull, but nobody has ever been back to look."), ("Rajiv", "Darjeeling", "a taster of tea", "My great-aunt left us a recipe for a pudding, and it’s illegal in three countries."),
    ("Mireille", "Quebec", "a judge", "We have a family motto. It’s “I wouldn’t, if I were you”."), ("Tuppence", "the Falkland Islands", "a counter of penguins", "There’s a lot of time to think here, and I have thought about this."),
    ("Wolfgang", "Vienna", "a clockmaker", "There’s a clock in the family that has been twenty minutes slow since 1880, and we would like to know whose fault it is."), ("Mary Lou", "Tennessee", "a player of the banjo", "Grandma always said that we came from quality. Then she used to laugh for quite a long time."),
]
# Where a thing was written down, and how it was put. {A} and {B} are names, and the rest of it depends on who they were.
PAPERS = {
    "married": [("A headstone", "{A}. Also {B}, {wife_b} of the above, who said that {he_b} wouldn’t be long."), ("The parish register", "Married, {A} and {B}. It rained. The vicar has written “naturally”.")],
    "child": [("The parish register", "Baptised, {A}, {son_a} of {B}. Cried throughout, as did the organist."), ("A school report", "{A} has asked to be moved away from the window. Signed by {his_a} {father_b}, {B}."), ("A letter", "{B} would like {his_b} ladder back. {He_b} says that {his_b} {son_a} {A} knows where it is.")],
    "older": [("The back of a photograph", "{A}, with {his_a} younger {brother_b} {B}, who has moved."), ("A diary", "{A} says that it was much quieter here before {his_a} little {brother_b} {B} was born."), ("A letter", "Our {A} can do it already, but {his_a} little {brother_b} {B} still has to be lifted up.")],
    "sibling": [("The back of a photograph", "{A}, and {his_a} {brother_b} {B}. They’re speaking, but only for the photograph."), ("A letter", "{A} and {his_a} {brother_b} {B} have fallen out over a wheelbarrow.")],
    "grandchild": [("A will", "To my {grandson_a} {A}, I leave my clock. It has never worked. Signed, {B}."), ("The family Bible", "{B} has written here that {his_b} {grandson_a} {A} has the family nose, and that it can’t be helped."), ("A diary", "{A} has asked {his_a} {granddad_b} {B} what it was like in the olden days. It took until Thursday."), ("A receipt", "Paid by {B}, for one window, broken by {his_b} {grandson_a} {A}, with a turnip.")],
    "nibling": [("A letter", "Dear {Uncle_b} {B}, thank you for the socks. I’m wearing both of them. Your loving {nephew_a}, {A}."), ("A diary", "{Uncle_b} {B} came to tea, and {his_b} {nephew_a} {A} hid in the coal shed until it was over."), ("The parish magazine", "{Uncle_b} {B} has asked us to say that the thing in the pond was put there by {his_b} {nephew_a} {A}."), ("A will", "To my {nephew_a} {A}, my second-best hat. {He_a} knows why. Signed, {B}.")],
    "cousin": [("The back of a photograph", "{A} and {his_a} cousin {B}, at the seaside, in all of their clothes."), ("The magistrates’ book", "{A} and {his_a} cousin {B}, for riding a pig on a Sunday. Fined a shilling. The pig was let off."), ("A letter", "I like {A}, and I like {his_a} cousin {B}. I don’t like them both at once.")],
    "inlaw": [("A letter", "I’ve nothing against {A}. But I do think that {B}’s {sister_c} could have married somebody with a horse."), ("A diary", "{A} has married {B}’s {sister_c}. {B} wore black, and says that it was the only one that was clean."), ("The back of a photograph", "The wedding of {A}, to {B}’s {sister_c}. That’s {B} behind the horse."), ("A postcard", "{B}’s {sister_c} has gone and married {A}. The weather is fair.")],
    "single": [("The census", "{A}. Never married. Under “occupation”, {he_a} has put “No, thank you”."), ("A headstone", "{A}, who never married, and was asked twice.")],
    "only": [("The parish register", "Baptised, {A}, who was an only child. Somebody has written “and that’s plenty”.")],
    "eldest": [("The family Bible", "{A} was the eldest of the children in that house, and was told to look after the others. {He_a} has never forgotten it.")],
    "youngest": [("The family Bible", "{A} was the youngest in that house, and never once had a new coat.")],
    "joined": [("A diary", "{A} has married one of the old couple’s children. {He_a} was told about the rest of the family afterwards.")],
    "kids1": [("The census", "{A}. Married, with one child, one goat, and no comment.")], "kids2": [("The census", "{A}. Married, with two children. The noise was mentioned.")], "kids3": [("The census", "{A}. Married, with three children, and a dog that’s down as a lodger.")],
}
PLAIN = ("married", "child", "older", "sibling", "single", "only", "eldest", "youngest")
EARS = ["the same ears", "the same laugh", "the same way of looking at a gate", "the same opinion of custard", "the same handwriting, which neither of them can read", "the same walk", "the same dislike of geese", "the same chin, more or less"]


def _grow(dice, size):
    """An empty tree: for each box whether it's a man, which row it's in, how far across it is, its parents, and who it's married to."""
    plan = dice.sample(FAMILIES[size], len(FAMILIES[size]))
    while True:
        men = lambda: dice.random() < .5
        first = men()
        boxes = [dict(man=first, row=0, x=0, parents=None, spouse=1), dict(man=not first, row=0, x=0, parents=None, spouse=0)]
        across, tops = 0, []
        for many in plan:
            wide = 1 if many is None else max(2, many)
            child = dict(man=men(), row=1, x=across + wide / 2 - (0 if many is None else .5), parents=[0, 1], spouse=None)
            boxes.append(child)
            tops.append(child["x"])
            if many is not None:
                a, b = len(boxes) - 1, len(boxes)
                child["spouse"] = b
                boxes.append(dict(man=not child["man"], row=1, x=child["x"] + 1, parents=None, spouse=a))
                for n in range(many):
                    boxes.append(dict(man=men(), row=2, x=across + wide / 2 + n - (many - 1) / 2, parents=[a, b], spouse=None))
            across += wide
        middle = min(max((tops[0] + tops[-1]) / 2, .5), across - .5)
        boxes[0]["x"], boxes[1]["x"] = middle - .5, middle + .5
        if abs(2 * sum(b["man"] for b in boxes) - len(boxes)) <= 2:
            return boxes, across


def _relations(boxes):
    """Everything that's so in a tree of that shape, whoever is in it: a set of pairs of boxes, or of single ones, for each sort of paper."""
    found = {sort: set() for sort in PAPERS}
    kin = {i: [j for j, other in enumerate(boxes) if j != i and b["parents"] and other["parents"] == b["parents"]] for i, b in enumerate(boxes)}
    for i, b in enumerate(boxes):
        if b["spouse"] is not None:
            found["married"].add((i, b["spouse"]))
            found[f"kids{sum(i in (o['parents'] or ()) for o in boxes)}"].add((i,))
            for j in kin[b["spouse"]]:
                found["inlaw"].add((i, j))
            if b["row"] == 1 and not b["parents"]:
                found["joined"].add((i,))
        else:
            found["single"].add((i,))               # and that's all of the bottom row, as well
        if not b["parents"]:
            continue
        for j in kin[i]:
            found["sibling"].add((i, j))
            if boxes[i]["x"] < boxes[j]["x"]:
                found["older"].add((i, j))
        if not kin[i]:
            found["only"].add((i,))
        elif all(b["x"] < boxes[j]["x"] for j in kin[i]):
            found["eldest"].add((i,))
        elif all(b["x"] > boxes[j]["x"] for j in kin[i]):
            found["youngest"].add((i,))
        for one in b["parents"]:
            found["child"].add((i, one))
            for old in boxes[one]["parents"] or ():
                found["grandchild"].add((i, old))
            for j in kin[one]:
                found["nibling"].add((i, j))
                for k, other in enumerate(boxes):
                    if other["parents"] and j in other["parents"]:
                        found["cousin"].add((i, k))
    return found


def _fits(boxes, so, names, papers, enough=2):
    """The ways of filling in the tree that every paper agrees with, up to as many as we need to know about."""
    about = {name: [] for name in names}
    for sort, *who in papers:
        for name in who:
            about[name].append((so[sort], who))
    order, left = [], list(names)
    while left:                                     # whoever is mentioned most with the people that we've already got
        name = max(left, key=lambda n: (sum(all(w == n or w in order for w in who) for _, who in about[n]), len(about[n]), n))
        order.append(name)
        left.remove(name)
    at, taken, found = {}, set(), []

    def go(i):
        if i == len(order):
            found.append(dict(at))
            return
        name = order[i]
        for box in range(len(boxes)):
            if box in taken or boxes[box]["man"] != names[name]:
                continue
            at[name] = box
            if all(tuple(at[w] for w in who) in fine for fine, who in about[name] if all(w in at for w in who)):
                taken.add(box)
                go(i + 1)
                taken.discard(box)
            del at[name]
            if len(found) >= enough:
                return
    go(0)
    return found


def _words(dice, boxes, answer, paper, used):
    sort, *who = paper
    said = {}
    for letter, name in zip("ab", who):
        man = boxes[answer[name]]["man"]
        said[letter.upper()] = name
        for him, her in (("he", "she"), ("his", "her"), ("son", "daughter"), ("father", "mother"), ("brother", "sister"), ("grandson", "granddaughter"), ("Uncle", "Aunt"), ("nephew", "niece"), ("granddad", "granny"), ("He", "She")):
            said[f"{him}_{letter}"] = him if man else her
        said[f"wife_{letter}"] = "husband" if man else "wife"
    said["sister_c"] = "sister" if boxes[answer[who[0]]]["man"] else "brother"
    if not used.get(sort):                          # all of the ways of putting it, before any of them comes round again
        used[sort] = dice.sample(PAPERS[sort], len(PAPERS[sort]))
    where, text = used[sort].pop()
    return [where, text.format(**said)]


GROWN = {}


def tree(seed, n):
    """One of the twelve. It's always the same in the same village, and it's only worked out once."""
    if (seed, n) in GROWN:
        return GROWN[seed, n]
    dice, size = random.Random(f"ancestors {seed} {n}"), SIZES[n][1]
    boxes, across = _grow(dice, size)
    men, women = iter(dice.sample(MEN, 8)), iter(dice.sample(WOMEN, 8))
    answer = {next(men if b["man"] else women): i for i, b in enumerate(boxes)}
    names, so, back = {name: boxes[i]["man"] for name, i in answer.items()}, _relations(boxes), {i: name for name, i in answer.items()}
    papers = [(sort, *(back[i] for i in who)) for sort in PAPERS for who in sorted(so[sort])]
    papers = [p for p in papers if p[0] not in ("married", "sibling", "cousin") or p[1] < p[2]]
    dice.shuffle(papers)
    # Take them out of the box one at a time, for as long as there's still only one answer. The small trees keep the plainer ones.
    papers.sort(key=lambda p: (p[0] in PLAIN) == (size > 0) or dice.random() < (.12 if size else .3), reverse=True)
    for paper in list(papers):
        rest = [p for p in papers if p != paper]
        if len(_fits(boxes, so, names, rest)) == 1:
            papers = rest
    dice.shuffle(papers)
    used = {}
    GROWN[seed, n] = dict(boxes=boxes, across=across, answer=answer, names=names, so=so, papers=papers, words=[_words(dice, boxes, answer, p, used) for p in papers],
                          forebear=dice.choice([back[i] for i, b in enumerate(boxes) if b["row"] == 2]), tray=sorted(names))
    return GROWN[seed, n]


def _book(village):
    return dict(dict(done=[], kin={}, last={}, at=None, put=[], crossed=[]), **(village.ancestors or {}))


def _now(village):
    book = _book(village)
    if book["at"] is None:
        raise ValueError("there’s no letter on the table yet")
    return book, tree(village.seed, book["at"])


def choose(village, n, again=False):
    if type(n) is not int or not 0 <= n < len(WRITERS):
        raise ValueError("there isn’t a letter like that")
    book, t = _book(village), tree(village.seed, n)
    last = dict(book["last"])
    if str(n) not in last:                          # it's somebody's who lives here, if that can be managed
        here = sorted({p.last for p in village.living() if not p.guest and not p.visiting and not p.you} - set(last.values())) or SURNAMES
        last[str(n)] = random.Random(f"surname {village.seed} {n}").choice(here)
    done = n in book["done"] and again is not True
    village.ancestors = dict(book, at=n, last=last, crossed=[], put=[next(name for name, i in t["answer"].items() if i == box) if done else "" for box in range(len(t["boxes"]))])
    return ""


def put(village, box, name):
    book, t = _now(village)
    if type(box) is not int or not 0 <= box < len(t["boxes"]):
        raise ValueError("there isn’t a place there")
    if type(name) is not str or name and name not in t["names"]:
        raise ValueError("nobody of that name is in the papers")
    if name and t["names"][name] != t["boxes"][box]["man"]:
        raise ValueError(f"{name} would have had something to say about that")
    new, old = [("" if one == name else one) for one in book["put"]], book["put"][box]
    if name in book["put"] and old and name:        # two people changing places
        new[book["put"].index(name)] = old
    new[box] = name
    village.ancestors = dict(book, put=new)
    return ""


def cross(village, n):
    """Cross out a paper that you've finished with, or change your mind."""
    book, t = _now(village)
    if type(n) is not int or not 0 <= n < len(t["papers"]):
        raise ValueError("there isn’t a paper like that")
    village.ancestors = dict(book, crossed=sorted(set(book["crossed"]) ^ {n}))
    return ""


def ask(village):
    """The verger has seen all of these before, and will put one of them in the right place."""
    book, t = _now(village)
    off = [name for name in t["tray"] if book["put"][t["answer"][name]] != name]
    if not off:
        return "The verger has looked at it for a long time, and says that it’s all right as it is."
    mentioned = {name: sum(name in p[1:] for p in t["papers"]) for name in off}
    name = max(off, key=lambda n: (mentioned[n], n))
    put(village, t["answer"][name], name)
    return f"“That’s {name},” says the verger. “I’ve been cutting the grass round {'him' if t['names'][name] else 'her'} for years.”"


def finish(village):
    """Send it off. If it's wrong, one of the papers will say so."""
    book, t = _now(village)
    if "" in book["put"]:
        left = book["put"].count("")
        raise ValueError(f"there {'is still an empty place' if left == 1 else 'are still some empty places'} in the tree")
    at = {name: box for box, name in enumerate(book["put"])}
    for n, (sort, *who) in enumerate(t["papers"]):
        if tuple(at[w] for w in who) not in t["so"][sort]:
            return dict(well=False, paper=n, said=f"It can’t have been like that. There’s a paper here that doesn’t agree with it. {t['words'][n][0]}: “{t['words'][n][1]}”")
    n, last = book["at"], book["last"][str(book["at"])]
    who, place, job, _ = WRITERS[n]
    if n in book["done"]:
        return dict(well=True, paper=None, said=f"It still all agrees. {who} has it framed.")
    dice = random.Random(f"cousin {village.seed} {n}")
    able = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.visiting and not p.you]
    kin = dice.choice([p for p in able if p.last == last] or able) if able else None
    kins, same = dict(book["kin"]), dice.choice(EARS)
    if kin:
        kins[str(n)] = [kin.id, kin.name, same]
        kin.mood += 8
        village.tell(f"It turns out that {kin.name} has a third cousin in {place}, who’s {job}. They’ve exchanged photographs, and they have {same}.", "village", 4, [kin])
    village.ancestors = dict(book, done=sorted(book["done"] + [n]), kin=kins)
    return dict(well=True, paper=None, said=f"All of the papers agree with it. It’s been sent to {place}, and {who} has cried on it." + (f" That makes {who} a third cousin of {kin.name}, and it’s been pointed out that they have {same}." if kin else ""))


def tally(village):
    done = len(_book(village)["done"])
    return done, done == len(WRITERS)


def page(village):
    book = _book(village)
    kin = lambda n: dict(id=book["kin"][str(n)][0], name=book["kin"][str(n)][1], same=book["kin"][str(n)][2]) if str(n) in book["kin"] and book["kin"][str(n)][0] in village.people else None
    out = dict(letters=[dict(who=w, place=place, job=job, size=SIZES[n][0], done=n in book["done"], kin=kin(n)) for n, (w, place, job, _) in enumerate(WRITERS)], star=tally(village)[1], game=None)
    if book["at"] is not None:
        n, t = book["at"], tree(village.seed, book["at"])
        out["game"] = dict(number=n, last=book["last"][str(n)], opening=WRITERS[n][3], forebear=t["forebear"], man=t["names"][t["forebear"]], across=t["across"], boxes=t["boxes"], put=book["put"], crossed=book["crossed"],
                           names=[[name, t["names"][name]] for name in t["tray"]], papers=t["words"], done=n in book["done"] and all(book["put"][i] == name for name, i in t["answer"].items()))
    return out
