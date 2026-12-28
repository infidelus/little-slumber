"""The drawing robot, which belongs to the school.

It is a small thing on wheels with a pen in the middle of it. It goes about on a large sheet of paper, doing what it's
told, and if the pen is down when it goes then it has drawn a line. There are twelve pictures to copy, and after that it
will draw anything you like, and the teacher will put it on the wall.

The words that it knows are the real ones, out of the "turtle" that comes with Python, and it goes the same way as the
turtle does. So whatever you write for it is a real program, and can be taken away and run without a village.

The instructions are read by the same Driver that reads them for the milk float (see milk.py). They're never run.
"""

import math
import random

from . import milk, resident
from .milk import Trouble

WORDS = {
    "forward": "go forward, so far", "back": "go backwards, so far", "left": "turn left, so many degrees", "right": "turn right, so many degrees", "penup": "lift the pen, and go without drawing", "pendown": "put it down again",
    "color": "change the pen. It’s spelt like that because Americans made it", "width": "how thick the pen is", "dot": "make a blot, so far across", "randint": "a number from a hat, between these two",
}
WRITE = dict(forward="forward(100)", back="back(100)", left="left(90)", right="right(90)", penup="penup()", pendown="pendown()", color='color("red")', width="width(5)", dot="dot(20)", randint="randint(1, 6)")
MEANS = {"for": ("for n in range(4):", "do what is underneath, four times"), "if": ("if n % 2 == 0:", "only do what is underneath when that’s true. This is for even numbers"), "while": ("while n < 10:", "keep doing what is underneath, for as long as that’s true"),
         "def": ("def house():", "give a name to the job underneath"), "else": ("else:", "what to do if the “if” wasn’t true")}
# The names are Python's, and it knows several hundred more. The colours are the ones that the school has got.
PENS = {"black": "#2f2a28", "red": "#c4392f", "orange": "#e07b2c", "gold": "#dda838", "green": "#3f7d4c", "blue": "#33618f", "purple": "#70426a", "brown": "#7a5030", "pink": "#dc8f9c", "gray": "#8d8a86", "white": "#fffdf4"}
FAR, FULL, WALL = 1500, 1500, 8                         # how far off the paper it can wander, how many lines there can be, and how many pictures the wall will take
NEAR = 3                                                # how close a copy has to be

# A picture to copy is whatever its answer draws. "Best" is how few instructions it can be done in.
PICTURES = [
    dict(name="A line", new=["forward"], best=1, text="It starts in the middle of the paper, facing to the right. Tell it to go forward 100.",
         hint="How far to go is written in the brackets: forward(100).", answer="forward(100)"),
    dict(name="A corner", new=["left", "right"], best=3, text="It turns on the spot, by as many degrees as you say. A square corner is 90. Both of these lines are 100 long.",
         hint="Forward, turn left by 90, and forward again.", answer="forward(100)\nleft(90)\nforward(100)"),
    dict(name="A square", new=["for"], best=3, text="Four sides, all 100, and four corners. “for” does the lines underneath it again and again, and they’re pushed in by four spaces so that it knows which ones you mean.",
         hint="One side and one corner go under for n in range(4):", answer="for n in range(4):\n    forward(100)\n    left(90)"),
    dict(name="A triangle", new=[], best=3, text="Three sides of 100. You might expect to turn by 60, because that’s what is in the corner. Try it, and see what it does.",
         hint="It has to turn by the outside of the corner. All the way round is 360, and there are three corners, so each is a third of that.", answer="for n in range(3):\n    forward(100)\n    left(120)"),
    dict(name="A staircase", new=["back"], best=5, text="Five steps up, and each is 20 along and 20 up. It’s the same step five times.",
         hint="Forward, left, forward, right. After that it’s facing the way it began, and can do another.", answer="for step in range(5):\n    forward(20)\n    left(90)\n    forward(20)\n    right(90)"),
    dict(name="Down the middle of the road", new=["penup", "pendown"], best=5, text="Six dashes, each 20 long, with gaps of 20. For the gaps, it has to lift its pen up.",
         hint="Pen down, forward, pen up, forward. That’s one dash and one gap.", answer="for dash in range(6):\n    pendown()\n    forward(20)\n    penup()\n    forward(20)"),
    dict(name="A star", new=[], best=3, text="It doesn’t lift its pen once. There are five lines of 150, and the turns are sharp ones.",
         hint="By the time it’s finished it has gone all the way round twice, which is 720, in five turns. They go to the right.", answer="for n in range(5):\n    forward(150)\n    right(144)"),
    dict(name="A circle", new=[], best=3, text="It can only go in straight lines. But if they’re short, nobody will know. This one has 36 sides, and each is 10 long.",
         hint="All the way round is 360, and there are 36 turns.", answer="for n in range(36):\n    forward(10)\n    left(10)"),
    dict(name="A snail", new=[], best=3, text="Each time round the “for”, n is one more than it was before. So if it goes forward by n * 5, every line is longer than the last. There are 30 of them.",
         hint="forward(n * 5), and then left by 90. The first one goes nowhere, since n begins at nothing.", answer="for n in range(30):\n    forward(n * 5)\n    left(90)"),
    dict(name="A flower", new=["color", "width"], best=5, text="It’s eight squares. Each side is 60, and it turns a little between one square and the next. A “for” can go inside another “for”. Have it any colour you like.",
         hint="Draw a square, then turn by an eighth of the way round, which is 45. Do all of that eight times.", answer='color("red")\nfor petal in range(8):\n    for side in range(4):\n        forward(60)\n        left(90)\n    left(45)'),
    dict(name="A row of houses", new=["def"], best=10, text="Three of them, 50 wide and 50 high, with a gap of 20 between. The roof has three equal sides. “def” gives a name to a job, and after that the robot knows how to do it.",
         hint="Begin at the corner where the wall meets the roof. A square with right turns hangs down from there, and a triangle with left turns stands on top. Put both of them under def house(): and then do that three times, going 70 along with the pen up in between.",
         answer="def house():\n    for wall in range(4):\n        forward(50)\n        right(90)\n    for roof in range(3):\n        forward(50)\n        left(120)\n\nfor n in range(3):\n    house()\n    penup()\n    forward(70)\n    pendown()"),
    dict(name="A tree", new=["if", "else"], best=11, text="A branch is a line, with two smaller branches on the end of it. So the job can send for itself, as long as it knows when to stop. The trunk is 60, each branch is 12 shorter than the last, and they lean by 30 each way.",
         hint="def branch(size): if size is more than 0, go forward by size, turn left 30, branch(size - 12), turn right 60, branch(size - 12), turn left 30, and go back by size. Face upwards before you begin.",
         answer="def branch(size):\n    if size > 0:\n        forward(size)\n        left(30)\n        branch(size - 12)\n        right(60)\n        branch(size - 12)\n        left(30)\n        back(size)\n\nleft(90)\nbranch(60)"),
]
FREE = "for n in range(60):\n    color(\"blue\")\n    if n % 3 == 0:\n        color(\"orange\")\n    forward(n * 3)\n    left(121)"
RIGHT = ["“That’s it exactly,” says {who}, and holds it up for everybody to see.", "{who} has put a tick on it, and the robot has drawn round the tick.", "“Well, I couldn’t have done that,” says {who}, who teaches it.", "It’s right, down to the last corner. {who} has given the robot a biscuit, and has had to eat it."]
WALLS = ["{who} says that it’s very modern.", "{who} has hung it up, and then turned it the other way up, and then turned it back.", "{who} asked it what it was, and the robot said that it was a drawing.", "{who} has put it next to the fire drill, where people will see it.", "Somebody’s mother has asked whether she can buy it."]


class Artist(milk.Driver):
    """Goes through the instructions like the milk float does, but with a pen."""
    words = WORDS

    def __init__(self, throw=0):
        self.x = self.y = self.way = 0
        self.pen, self.colour, self.thick, self.dice = True, "black", 1, random.Random(f"robot {throw}")
        self.film, self.names, self.jobs, self.used, self.deep, self.line = [], {}, {}, 0, 0, 1

    def note(self, what, size=0):
        if len(self.film) >= FULL:
            raise Trouble("The pen has run out. That was a great deal of drawing.", self.line)
        self.film.append([what, round(self.x, 2), round(self.y, 2), round(self.way, 2) % 360, self.line, self.colour if self.pen or what == "dot" else "", size or self.thick])

    # -- what it can do
    def forward(self, far):
        x, y = self.x + far * math.cos(math.radians(self.way)), self.y + far * math.sin(math.radians(self.way))
        if abs(x) > FAR or abs(y) > FAR:
            raise Trouble("It has gone off the paper, across the floor, and out of the door.", self.line)
        self.x, self.y = x, y
        self.note("go")

    def back(self, far):
        self.forward(-far)

    def left(self, turn):
        self.way = (self.way + turn) % 360
        self.note("turn")

    def right(self, turn):
        self.left(-turn)

    def penup(self):
        self.pen = False

    def pendown(self):
        self.pen = True

    def color(self, name):
        if name not in PENS:
            raise Trouble(f"The school hasn’t got that one. It’s got {', '.join(list(PENS)[:-1])} and {list(PENS)[-1]}. They go in quotation marks, like this: color(\"red\")", self.line)
        self.colour = name

    def width(self, thick):
        if not 1 <= thick <= 40:
            raise Trouble("A pen can be from 1 to 40 thick, and after that it’s a brush.", self.line)
        self.thick = thick

    def dot(self, across):
        if not 1 <= across <= 300:
            raise Trouble("A dot can be from 1 to 300 across, and after that it’s a spillage.", self.line)
        self.note("dot", across)

    def randint(self, least, most):
        if type(least) is float or type(most) is float or least > most:
            raise Trouble("randint() wants two whole numbers, and the smaller one goes first.", self.line)
        return self.dice.randint(least, most)

    # -- and what it reads that a milk float wouldn't
    def on_Constant(self, node):
        if type(node.value) is str and len(node.value) < 40:
            return node.value
        if type(node.value) is float and abs(node.value) <= milk.BIGGEST:
            return node.value
        return super().on_Constant(node)

    def on_Name(self, node):
        if node.id in PENS and node.id not in self.names:
            raise Trouble(f"Colours go in quotation marks, like this: \"{node.id}\"", node.lineno)
        return super().on_Name(node)

    def number(self, value, node):
        if type(value) is str:
            raise Trouble("That’s a word, and it wanted a number.", node.lineno)
        return value

    def on_UnaryOp(self, node):
        if not isinstance(node.op, milk.ast.Not):
            self.number(self.value(node.operand), node)
        return super().on_UnaryOp(node)

    def on_Compare(self, node):
        try:
            return super().on_Compare(node)
        except TypeError:
            raise Trouble("It can’t tell whether a word is bigger than a number.", node.lineno) from None

    def sum(self, node, a, b):
        self.number(a, node), self.number(b, node)
        if isinstance(node.op, milk.ast.Div):
            if b == 0:
                raise Trouble("It can’t share something between nobody.", node.lineno)
            answer = a / b
            if abs(answer) > milk.BIGGEST:
                raise Trouble("That number is too big. It won’t fit in the robot.", node.lineno)
            return answer
        return super().sum(node, a, b)

    def do_For(self, node):
        try:
            super().do_For(node)
        except TypeError:
            raise Trouble("It can only do something a whole number of times. If you’ve divided, use // instead of /.", node.lineno) from None

    def on_Call(self, node):
        name = node.func.id if isinstance(node.func, milk.ast.Name) else ""
        if name not in WORDS or name in self.jobs or node.keywords:
            return super().on_Call(node)
        self.tick(node)
        given = [self.value(arg) for arg in node.args]
        wants = {"penup": 0, "pendown": 0, "randint": 2}.get(name, 1)
        if len(given) != wants:
            raise Trouble(f"{name}() doesn’t want anything in its brackets." if not wants else f"{name}() wants {'two numbers' if wants == 2 else 'a colour' if name == 'color' else 'to know how much' if name in ('left', 'right') else 'to know how far' if name in ('forward', 'back') else 'a number'} in its brackets, like this: {WRITE[name]}", node.lineno)
        if name != "color":
            for one in given:
                self.number(one, node)
        self.line = node.lineno
        return getattr(self, name)(*given) or 0


def _ours(trouble):
    """The milk float says most of this, and it only talks about itself."""
    said = trouble.said
    for theirs, ours in (("It won’t fit in a milk float", "It won’t fit in the robot"), ("It only knows numbers, and what it can see.", "It knows numbers, and the names of colours."), ("add, take away, multiply, and divide with //", "add, take away, multiply and divide"), ("things like forward() and left()", "things like forward(100) and left(90)"), ("The float", "The robot"), ("the float", "the robot")):
        said = said.replace(theirs, ours)
    return Trouble(said, trouble.line)


def draw(code, throw=0):
    """The film of it, and what went wrong if anything did, and how many instructions there were."""
    artist, used = Artist(throw), 0
    try:
        tree = milk._read(code)
        used = milk.count(tree)
        artist.lines(tree.body)
        if not lines(artist.film):
            raise Trouble("It has finished, and there’s nothing on the paper.")
    except Trouble as trouble:
        return artist.film, _ours(trouble), used
    except (milk._Break, milk._Continue):
        return artist.film, Trouble("“break” and “continue” only make sense inside a “for” or a “while”.", artist.line), used
    except RecursionError:
        return artist.film, Trouble("That is too many brackets inside other brackets.", artist.line), used
    return artist.film, None, used


def lines(film):
    """Only what ended up on the paper: from x, y to x, y, and the colour, and how thick."""
    out, x, y = [], 0, 0
    for what, a, b, _, _, colour, size in film:
        if colour and (what == "dot" or (what == "go" and (a, b) != (x, y))):
            out.append([x, y, a, b, colour, size] if what == "go" else [a, b, a, b, colour, size])
        x, y = a, b
    return out


def _specks(film):
    """The picture as a lot of specks, from its own bottom left corner, so that it doesn't matter where on the paper it was."""
    specks = []
    for x, y, a, b, _, _ in lines(film):
        many = max(1, int(math.hypot(a - x, b - y) / 2))
        specks += [(x + (a - x) * i / many, y + (b - y) * i / many) for i in range(many + 1)]
    left, low = min(x for x, _ in specks), min(y for _, y in specks)
    return [(x - left, y - low) for x, y in specks]


def alike(one, other):
    """Whether two films came out as the same picture. How it was done, and in what order, is nobody's business."""
    a, b = _specks(one), _specks(other)
    if len(a) > 60 * len(b) + 9000:
        return False
    for these, those in ((a, b), (b, a)):
        near = {}
        for x, y in those:
            near.setdefault((int(x // NEAR), int(y // NEAR)), []).append((x, y))
        for x, y in these:
            i, j = int(x // NEAR), int(y // NEAR)
            if not any((x - p) ** 2 + (y - q) ** 2 <= NEAR ** 2 for di in (-1, 0, 1) for dj in (-1, 0, 1) for p, q in near.get((i + di, j + dj), ())):
                return False
    return True


# -- the page ---------------------------------------------------------------------------------
def _book(village):
    return village.robot or dict(done={}, code={}, wall=[], hung=0)


def _teacher(village):
    grown = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    return next((p for p in grown if p.job == "teacher"), grown[0])


def _tidy(code):
    if type(code) is not str or len(code) > milk.LONGEST:
        raise ValueError("that is too much for one robot to remember")
    if not code.strip():
        raise ValueError("it hasn’t moved. You haven’t told it anything")
    return code.replace("\r\n", "\n").replace("\t", "    ").rstrip()


def go(village, n, code, throw=0):
    """Set it off. The last number, one after all the pictures, is for whatever you like."""
    if type(n) is not int or not 0 <= n <= len(PICTURES):
        raise ValueError("there is no such picture")
    if type(throw) is not int or not 0 <= throw < 10 ** 6:
        raise ValueError("that isn’t how dice work")
    code = _tidy(code)
    book = village.robot = _book(village)
    book["code"][str(n)] = code
    film, trouble, used = draw(code, throw)
    if trouble:
        return dict(film=film, won=False, said=trouble.said, line=trouble.line)
    if n == len(PICTURES):
        return dict(film=film, won=False, drawn=True, real=real(code), said=f"There. That took {used} instruction{'' if used == 1 else 's'}, and {_many(len(lines(film)))}.", line=None)
    if not alike(film, draw(PICTURES[n]["answer"])[0]):
        return dict(film=film, won=False, real=real(code), said="It’s a very nice drawing, but it isn’t the same as the dotted one.", line=None)
    before, all_done, who = book["done"].get(str(n)), len(book["done"]) == len(PICTURES), _teacher(village)
    book["done"][str(n)] = min(used, before or used)
    if len(book["done"]) == len(PICTURES) and not all_done:
        me = resident.you(village) if village.you else None
        village.tell(f"The school’s drawing robot can now do everything that’s asked of it. {me.name if me else 'A visitor'} wrote the instructions, and {who.name} is learning them.", "village", 5, [p for p in (me, who) if p])
    said = random.Random(f"robot {village.seed} {n} {used}").choice(RIGHT).format(who=who.name)
    return dict(film=film, won=True, real=real(code), said=f"{said} That took {used} instruction{'' if used == 1 else 's'}{milk._how_neat(used, PICTURES[n]['best'])}", line=None)


def _many(n):
    return "one line" if n == 1 else f"{n} lines"


def hang(village, code, throw, name):
    """On the wall of the school, with its name underneath."""
    if type(throw) is not int or not 0 <= throw < 10 ** 6:
        raise ValueError("that isn’t how dice work")
    code = _tidy(code)
    if type(name) is not str or len(name) > 200:
        raise ValueError("that isn’t what you would call a picture")
    name = " ".join(name.split()) or "Untitled"
    if len(name) > 30 or not all(letter.isalnum() or letter in " .,!?&'’-" for letter in name):
        raise ValueError("the label is only big enough for thirty letters, and nothing fancy")
    if draw(code, throw)[1]:
        raise ValueError("it isn’t finished yet")
    book = village.robot = _book(village)
    if any(one["code"] == code and one["throw"] == throw for one in book["wall"]):
        raise ValueError("that one is on the wall already")
    today = village.today()
    book["hung"] += 1
    book["wall"] = ([dict(n=book["hung"], name=name, code=code, throw=throw, when=f"{today.day} {today:%B %Y}")] + book["wall"])[:WALL]
    return "It’s on the wall. " + random.Random(f"wall {village.seed} {book['hung']}").choice(WALLS).format(who=_teacher(village).first)


def take_down(village, n):
    book = _book(village)
    if type(n) is not int or not any(one["n"] == n for one in book["wall"]):
        raise ValueError("that one isn’t on the wall")
    book["wall"] = [one for one in book["wall"] if one["n"] != n]
    return "You’ve taken it down, and there’s a clean patch where it was."


def real(code):
    """The same thing as a program that can be run by itself, on any computer that has Python on it."""
    more = "from random import randint\n" if "randint" in code else ""
    return f'"""Drawn in the village, by a robot. Save this as drawing.py, and run it with: python3 drawing.py"""\n{more}from turtle import *\n\nspeed(0)          # as fast as it will go. 1 is slow enough to watch\n\n{code}\n\nhideturtle()\ndone()            # wait for the window to be closed\n'


def tally(village):
    done = len(village.robot["done"]) if village.robot else 0
    return done, done >= len(PICTURES)


def page(village):
    book, known, pictures = _book(village), [], []
    for n, one in enumerate(PICTURES):
        known = known + one["new"]
        pictures.append(dict(name=one["name"], text=one["text"], hint=one["hint"], answer=one["answer"], best=one["best"], code=book["code"].get(str(n), ""), done=book["done"].get(str(n)), lines=lines(draw(one["answer"])[0]), words=[_word(word) for word in known]))
    pictures.append(dict(name="Anything you like", text="The paper’s empty, and the robot’s waiting. If you like what it does, it can go on the wall.", hint="", answer="", best=0, code=book["code"].get(str(len(PICTURES)), FREE), done=None, lines=[], words=[_word(word) for word in known + ["while", "dot", "randint"]]))
    return dict(pictures=pictures, longest=milk.LONGEST, pens=PENS, teacher=_teacher(village).first, wall=[dict(one, lines=lines(draw(one["code"], one["throw"])[0])) for one in book["wall"]])


def _word(word):
    write, means = MEANS.get(word) or (WRITE[word], WORDS[word])
    return dict(key=word, write=write, means=means)
