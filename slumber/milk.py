"""The milk float that drives itself.

The dairy has a new milk float with nobody in it. It does exactly what it is told, which has been a shock to everybody.
You write its instructions, in real Python, but only a small corner of Python. There are twelve rounds to do, and
each of the early ones has one new thing in it. Later on, one set of instructions has to do for several mornings.

What you write is never run as a program. Python's own "ast" module takes it to pieces, and the Driver goes through
the pieces one at a time, and only knows how to do the few things that are in here. Anything else is politely refused.
"""

import ast
import difflib
import random

from . import resident

DAY = 1440
LONGEST = 2000                 # letters, in a set of instructions
BATTERY = 3000                 # things that it can do before it goes flat
DEEP = 30                      # how far a job can be inside another job
BIGGEST = 10 ** 6
QUIET = 9                      # days before the Gazette hears about the hedge again
WAYS = {">": 0, "v": 1, "<": 2, "^": 3}
STEP = [(1, 0), (0, 1), (-1, 0), (0, -1)]
WORDS = {"forward": "go on one square", "left": "turn left, on the spot", "right": "turn right, on the spot", "deliver": "leave one bottle here", "wanted": "how many bottles they still want here", "clear": "whether there is road in front",
         "clear_left": "whether there is road on the left", "clear_right": "whether there is road on the right", "bottles": "how many bottles are left on the float"}

# Dots are road, and hashes are not. A number is a doorstep, and how many bottles are wanted on it. The arrow is the
# float. "Best" is how few instructions it can be done in, and "answer" is one way of doing it, which the tests drive.
ROUNDS = [
    dict(name="Straight on", new=["forward", "deliver"], best=4, mornings=[["#####", ">..1#", "#####"]],
         text="It goes forward one square at a time, and it leaves a bottle when you tell it to. Get it to the cottage, and deliver one.",
         hint="Each instruction goes on a line of its own, with brackets after it, because that is how it knows that you mean it to be done now.",
         answer="forward()\nforward()\nforward()\ndeliver()"),
    dict(name="Round the corner", new=["left", "right"], best=7, mornings=[["#####", ">..##", "##.1#", "#####"]],
         text="It turns on the spot. Left and right are the float’s, and not yours.",
         hint="After two squares it has to turn right, to face down the picture. Then it has to turn left, to face along it again.",
         answer="forward()\nforward()\nright()\nforward()\nleft()\nforward()\ndeliver()"),
    dict(name="The long lane", new=["for"], best=3, mornings=[["##########", ">.......1#", "##########"]],
         text="Nobody wants to write that out eight times. “for” does the lines underneath it again and again. They have to be pushed in by four spaces, so that it knows which ones you mean.",
         hint="for n in range(8): and then forward() underneath, pushed in. The delivery isn’t pushed in, because that only happens once.",
         answer="for n in range(8):\n    forward()\ndeliver()"),
    dict(name="Every house", new=[], best=3, mornings=[["#########", ">1111111#", "#########"]],
         text="Everybody in the row wants one. More than one line can be pushed in under a “for”.",
         hint="Go forward, and deliver. Then do that seven times.",
         answer="for n in range(7):\n    forward()\n    deliver()"),
    dict(name="The square", new=[], best=6, mornings=[["#######", "#>.1..#", "#.###.#", "#1###1#", "#.###.#", "#..1..#", "#######"]],
         text="All the way round the green, with one bottle on each side. All four sides are the same, so you only have to explain one of them.",
         hint="One side is forward twice, deliver, forward twice, and turn right. All of that goes under one “for”, and it happens four times.",
         answer="for side in range(4):\n    forward()\n    forward()\n    deliver()\n    forward()\n    forward()\n    right()"),
    dict(name="Some of them are away", new=["if", "wanted"], best=4, mornings=[["#########", ">1011010#", "#########"], ["#########", ">0110111#", "#########"], ["#########", ">1000001#", "#########"]],
         text="One set of instructions for three different mornings. Some people are on holiday, and it’s not always the same ones. “if” only does what is underneath it when there is a reason to.",
         hint="if wanted(): means “if they want any here”. It goes inside the “for”, and the delivery goes inside the “if”.",
         answer="for n in range(7):\n    forward()\n    if wanted():\n        deliver()"),
    dict(name="How many today?", new=[], best=4, mornings=[["########", ">120313#", "########"], ["########", ">303021#", "########"], ["########", ">011123#", "########"]],
         text="Now some of them want two, or three. wanted() is a number, so it can go anywhere that a number can.",
         hint="for bottle in range(wanted()): and if they don’t want any, that is a “for” that does nothing at all.",
         answer="for n in range(6):\n    forward()\n    for bottle in range(wanted()):\n        deliver()"),
    dict(name="As far as it goes", new=["while", "clear"], best=4, mornings=[["##########", ">..1######", "##########"], ["##########", ">1.2..1..#", "##########"], ["##########", ">....3####", "##########"]],
         text="Three lanes, and they aren’t the same length. “while” keeps going for as long as something is true.",
         hint="while clear(): means “for as long as there is road in front”. Everything else you have done before.",
         answer="while clear():\n    forward()\n    for bottle in range(wanted()):\n        deliver()"),
    dict(name="The steps", new=[], best=7, mornings=[["#########", ">1#######", "#.1######", "##.1#####", "###.1####", "####.1###", "#########"]],
         text="Down the hill in a zigzag. It looks complicated, and it’s the same bit five times, or very nearly.",
         hint="Forward, deliver, right, forward, left. That does one step. There is nothing below the last cottage, so ask before going down.",
         answer="while clear():\n    forward()\n    deliver()\n    right()\n    if clear():\n        forward()\n    left()"),
    dict(name="Three closes", new=["def"], best=14, mornings=[["##########", "#1##2##1##", "#.##.##.##", ">.........", "##########"], ["##########", "#3##1##2##", "#.##.##.##", ">.........", "##########"]],
         text="Up a close, back down, and along to the next. “def” gives a name to a job, and after that the float knows how to do it.",
         hint="You keep having to go forward twice, so call that something: def go(): with two forwards under it. After that, go() does both. To turn round, turn left twice.",
         answer="def go():\n    forward()\n    forward()\n\nfor close in range(3):\n    forward()\n    left()\n    go()\n    for bottle in range(wanted()):\n        deliver()\n    left()\n    left()\n    go()\n    left()\n    go()"),
    dict(name="The winding lane", new=["clear_left", "clear_right", "bottles", "else"], best=8,
         mornings=[[">.1######", "##.###1.#", "##2.1##.#", "####.##1#", "####.2..#", "#########"], ["#####1.2#", ">1.##.#.#", "##.#1.#.#", "##.1.##3#", "#########", "#########"]],
         text="Two lanes, and they go wherever they like. While there are bottles left, look about, and turn if you have to.",
         hint="while bottles(): and then, if it’s clear in front go forward, or else turn whichever way there is some road.",
         answer="while bottles():\n    if clear():\n        forward()\n        for bottle in range(wanted()):\n            deliver()\n    elif clear_left():\n        left()\n    else:\n        right()"),
    dict(name="Everywhere", new=[], best=9, mornings=[["#########", "#......2#", "#.#.#####", "#.#.....#", "#.#.#.#.#", "#.#.#.#1#", "#.#.#.###", "#^#1#..3#", "#########"], ["#########", "#....1#3#", "#.#.###.#", "#.#.....#", "#.###.###", "#..<#...#", "#.#####.#", "#..2#3..#", "#########"],
                   ["#########", "#......1#", "#.###.###", "#^#...#1#", "###.#.#.#", "#2#.#...#", "#.#.###.#", "#...#3..#", "#########"]],
         text="Forks, dead ends, and somebody at the end of most of them. If you always keep to the left, you get to everything in the end. It’s true of mazes, too.",
         hint="Every time: if there is road on the left, turn left. Otherwise, if there is no road in front, turn right, and look again. Then go forward, if you can.",
         answer="while bottles():\n    if clear_left():\n        left()\n        forward()\n    elif clear():\n        forward()\n    else:\n        right()\n    for bottle in range(wanted()):\n        deliver()"),
]
MEANS = {"for": ("for n in range(4):", "do what is underneath, four times"), "if": ("if wanted():", "only do what is underneath if they want some"), "while": ("while clear():", "keep doing what is underneath, for as long as there is road"),
         "def": ("def close():", "give a name to the job underneath"), "else": ("else:", "what to do if the “if” wasn’t true")}

WELL_DONE = ["All delivered, and nobody waved, because there was nobody to wave at.", "Every bottle is on a doorstep. {who} came out to say thank you, and said it to the wing mirror.", "It’s all done, and the float has reversed into its shed by itself. Nobody told it to.",
             "Perfect. {who} says that it’s quieter than the old one, and the old one was very quiet.", "Done. {who} has left it a note, asking for a yoghurt."]
HEDGE = "The milk float that drives itself has been found in a hedge, with its lights on. {me} had told it to go forward, and it had."
FINISHED = "The milk float that drives itself can now do every round in the parish. {me} wrote the instructions. {who} still leaves the money out for a person."


class Trouble(Exception):
    """Something that the float can't do, and the line that it was on at the time."""
    def __init__(self, said, line=None):
        super().__init__(said)
        self.said, self.line = said, line


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


def _near(name, known):
    close = difflib.get_close_matches(name, sorted(known), 1, .6)
    return f" Did you mean {close[0]}?" if close else ""


class Driver:
    """Goes through the instructions, and keeps a film of what happened."""
    words = WORDS                  # what it can be told to do (the drawing robot, in robot.py, has some others)

    def __init__(self, morning):
        self.road, self.doors = set(), {}
        for y, row in enumerate(morning):
            for x, what in enumerate(row):
                if what != "#":
                    self.road.add((x, y))
                if what in WAYS:
                    self.x, self.y, self.way = x, y, WAYS[what]
                if what.isdigit():
                    self.doors[x, y] = int(what)
        self.film, self.names, self.jobs, self.used, self.deep, self.line = [], {}, {}, 0, 0, 1

    def tick(self, node=None):
        self.used += 1
        if node is not None:
            self.line = getattr(node, "lineno", self.line)
        if self.used > BATTERY:
            raise Trouble("The battery has gone flat. It was still doing that when it stopped, and it would have gone on doing it for ever.", self.line)

    def ahead(self, turn=0):
        dx, dy = STEP[(self.way + turn) % 4]
        return self.x + dx, self.y + dy

    def note(self, what):
        self.film.append([what, self.x, self.y, self.way, self.line])

    # -- what the float can do
    def forward(self):
        if self.ahead() not in self.road:
            self.note("crash")
            raise Trouble("It went straight into the hedge. There wasn’t any road there.", self.line)
        self.x, self.y = self.ahead()
        self.note("go")

    def left(self):
        self.way = (self.way - 1) % 4
        self.note("turn")

    def right(self):
        self.way = (self.way + 1) % 4
        self.note("turn")

    def deliver(self):
        if not self.doors.get((self.x, self.y)):
            self.note("oops")
            raise Trouble("It has left a bottle where nobody wanted one. A cat is looking at it." if (self.x, self.y) not in self.doors else "They didn’t want that one. They have come out in their slippers, to say so.", self.line)
        self.doors[self.x, self.y] -= 1
        self.note("bottle")

    def wanted(self):
        return self.doors.get((self.x, self.y), 0)

    def clear(self):
        return self.ahead() in self.road

    def clear_left(self):
        return self.ahead(-1) in self.road

    def clear_right(self):
        return self.ahead(1) in self.road

    def bottles(self):
        return sum(self.doors.values())

    # -- how it reads
    def lines(self, body):
        for node in body:
            self.tick(node)
            how = getattr(self, f"do_{type(node).__name__}", None)
            if not how:
                raise Trouble(f"That is real Python, but the float doesn’t know about “{type(node).__name__.lower()}”.", node.lineno)
            how(node)

    def do_Expr(self, node):
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return                                                # somebody has written a note
        if isinstance(node.value, ast.Name) and (node.value.id in self.words or node.value.id in self.jobs):
            raise Trouble(f"It needs its brackets: {node.value.id}(). Without them, you have only mentioned it.", node.lineno)
        self.value(node.value)

    def do_Pass(self, node):
        pass

    def do_Break(self, node):
        raise _Break

    def do_Continue(self, node):
        raise _Continue

    def do_If(self, node):
        self.lines(node.body if self.value(node.test) else node.orelse)

    def go_round(self, body):
        """Once round a loop. False if it was told to stop."""
        try:
            self.lines(body)
        except _Break:
            return False
        except _Continue:
            pass
        return True

    def do_While(self, node):
        if node.orelse:
            raise Trouble("The float has never heard of an “else” on a “while”, and nor have most people.", node.lineno)
        while self.value(node.test):
            self.tick(node)
            if not self.go_round(node.body):
                break

    def do_For(self, node):
        if node.orelse:
            raise Trouble("The float has never heard of an “else” on a “for”, and nor have most people.", node.lineno)
        call = node.iter
        if not (isinstance(node.target, ast.Name) and isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "range" and 1 <= len(call.args) <= 3 and not call.keywords):
            raise Trouble("The float only knows one sort of “for”, and it looks like this: for n in range(4):", node.lineno)
        numbers = [self.value(arg) for arg in call.args]
        if len(numbers) == 3 and numbers[2] == 0:
            raise Trouble("It can’t count in steps of nothing. It would never get there.", node.lineno)
        for n in range(*numbers):
            self.tick(node)
            self.names[self.name(node.target)] = n
            if not self.go_round(node.body):
                break

    def name(self, node):
        if node.id in self.words or node.id in self.jobs or node.id == "range":
            raise Trouble(f"“{node.id}” already means something. Call it something else.", node.lineno)
        return node.id

    def do_Assign(self, node):
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            raise Trouble("One name at a time, please, like this: total = 3", node.lineno)
        self.names[self.name(node.targets[0])] = self.value(node.value)

    def do_AugAssign(self, node):
        if not isinstance(node.target, ast.Name):
            raise Trouble("One name at a time, please, like this: total += 1", node.lineno)
        self.names[self.name(node.target)] = self.sum(node, self.value(ast.copy_location(ast.Name(node.target.id, ast.Load()), node)), self.value(node.value))

    def do_FunctionDef(self, node):
        a = node.args
        if a.vararg or a.kwarg or a.kwonlyargs or a.defaults or getattr(a, "posonlyargs", None) or node.decorator_list:
            raise Trouble("That is more of a job than the float can manage. Try it with plain names in the brackets, or with nothing.", node.lineno)
        if node.name in self.words or node.name == "range":
            raise Trouble(f"“{node.name}” already means something. Call it something else.", node.lineno)
        self.jobs[node.name] = node

    # -- how it works things out
    def value(self, node):
        how = getattr(self, f"on_{type(node).__name__}", None)
        if not how:
            raise Trouble(f"The float can’t work that out. It only knows numbers, and what it can see.", getattr(node, "lineno", self.line))
        return how(node)

    def on_Constant(self, node):
        if type(node.value) not in (int, bool) or abs(node.value) > BIGGEST:
            raise Trouble("The float only knows whole numbers, and not enormous ones.", node.lineno)
        return node.value

    def on_Name(self, node):
        if node.id in self.words or node.id in self.jobs:
            raise Trouble(f"It needs its brackets: {node.id}().", node.lineno)
        if node.id not in self.names:
            raise Trouble(f"The float doesn’t know what “{node.id}” is.{_near(node.id, set(self.names) | set(self.words) | set(self.jobs))}", node.lineno)
        return self.names[node.id]

    def on_UnaryOp(self, node):
        value = self.value(node.operand)
        if isinstance(node.op, ast.Not):
            return not value
        if isinstance(node.op, ast.USub):
            return -value
        raise Trouble("The float can’t work that out.", node.lineno)

    def on_BoolOp(self, node):
        value = None
        for part in node.values:
            value = self.value(part)
            if bool(value) == isinstance(node.op, ast.Or):
                break
        return value

    def on_Compare(self, node):
        left = self.value(node.left)
        for op, right in zip(node.ops, node.comparators):
            right = self.value(right)
            sums = {ast.Eq: left == right, ast.NotEq: left != right, ast.Lt: left < right, ast.LtE: left <= right, ast.Gt: left > right, ast.GtE: left >= right}
            if type(op) not in sums:
                raise Trouble("The float can’t compare things like that. It knows ==, !=, <, >, <= and >=.", node.lineno)
            if not sums[type(op)]:
                return False
            left = right
        return True

    def on_BinOp(self, node):
        return self.sum(node, self.value(node.left), self.value(node.right))

    def sum(self, node, a, b):
        if type(node.op) in (ast.FloorDiv, ast.Mod) and b == 0:
            raise Trouble("It can’t share something between nobody.", node.lineno)
        sums = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.FloorDiv: lambda: a // b, ast.Mod: lambda: a % b}
        if type(node.op) not in sums:
            raise Trouble("The float can add, take away, multiply, and divide with //. It draws the line at that one.", node.lineno)
        answer = sums[type(node.op)]()
        if abs(answer) > BIGGEST:
            raise Trouble("That number is too big. It won’t fit in a milk float.", node.lineno)
        return answer

    def on_Call(self, node):
        self.tick(node)
        if not isinstance(node.func, ast.Name) or node.keywords:
            raise Trouble("The float doesn’t understand that. It likes things like forward() and left().", node.lineno)
        name = node.func.id
        if name in self.jobs:
            return self.job(node, self.jobs[name])
        if name == "range":
            raise Trouble("range() only works after “for”, like this: for n in range(4):", node.lineno)
        if name not in self.words:
            raise Trouble(f"The float doesn’t know how to “{name}”.{_near(name, set(self.words) | set(self.jobs))}", node.lineno)
        if node.args:
            raise Trouble(f"There is nothing to put in the brackets for {name}(). To do it more than once, use “for”.", node.lineno)
        return getattr(self, name)()

    def job(self, node, job):
        wants = [arg.arg for arg in job.args.args]
        if len(wants) != len(node.args):
            raise Trouble(f"{job.name}() wants {len(wants) or 'nothing'} in its brackets, and it got {len(node.args) or 'nothing'}.", node.lineno)
        given = [self.value(arg) for arg in node.args]
        if self.deep >= DEEP:
            raise Trouble(f"{job.name}() has set off {job.name}(), which has set off another one. It would never have come back.", node.lineno)
        # What a job calls things is its own business, but it can see what everybody else does.
        outside, self.names, self.deep = self.names, dict(self.names, **dict(zip(wants, given))), self.deep + 1
        try:
            self.lines(job.body)
        except (_Break, _Continue):
            raise Trouble("“break” and “continue” only make sense inside a “for” or a “while”.", node.lineno) from None
        finally:
            self.names, self.deep = outside, self.deep - 1
        self.line = node.lineno
        return 0


def _read(code):
    """Take it to pieces, or say what is wrong with it."""
    try:
        return ast.parse(code)
    except SyntaxError as problem:                                # IndentationError is one of these as well
        line = min(problem.lineno or 1, code.count("\n") + 1)
        words, about = (code.split("\n") + [""])[line - 1].strip(), str(problem.msg).lower()
        if words.split("(")[0].split(" ")[0].rstrip(":") in ("for", "while", "if", "else", "elif", "def") and not words.split("#")[0].rstrip().endswith(":"):
            raise Trouble("There ought to be a colon at the end of that line. It means “here is what I want done”.", line) from None
        if words.startswith(("if", "while", "elif")) and "=" in words and not any(sign in words for sign in ("==", "!=", "<", ">")):
            raise Trouble("To ask whether two things are the same, it takes two: ==", line) from None
        if "indent" in about:
            raise Trouble("The spaces at the beginning of that line aren’t right. What goes underneath a “for” is pushed in by four, and everything else lines up." if not about.startswith("expected") else "Something ought to be pushed in underneath, by four spaces.", line) from None
        if code.count("(") != code.count(")"):
            raise Trouble("There is a bracket missing somewhere, or else there is one too many.", line) from None
        raise Trouble("The float has read that twice, and can’t make head or tail of it.", line) from None
    except (ValueError, RecursionError, MemoryError):
        raise Trouble("The float has read that twice, and can’t make head or tail of it.", 1) from None


def count(tree):
    """How many instructions there are, however they are spread out. “else” is free."""
    return sum(isinstance(node, ast.stmt) for node in ast.walk(tree))


def drive(morning, tree):
    """One morning. Gives the film, and what went wrong if anything did."""
    driver = Driver(morning)
    try:
        driver.lines(tree.body)
        left = driver.bottles()
        if left:
            raise Trouble(f"It has stopped, and there {'is one bottle' if left == 1 else f'are {left} bottles'} still on it.")
    except Trouble as trouble:
        return driver.film, trouble
    except (_Break, _Continue):
        return driver.film, Trouble("“break” and “continue” only make sense inside a “for” or a “while”.", driver.line)
    except RecursionError:
        return driver.film, Trouble("That is too many brackets inside other brackets.", driver.line)
    return driver.film, None


# -- the page ---------------------------------------------------------------------------------
def _book(village):
    return village.milk or dict(done={}, code={}, told=-99)


def _number(n):
    if type(n) is not int or not 0 <= n < len(ROUNDS):
        raise ValueError("there is no such round")
    return n


def go(village, n, code):
    """Send it out."""
    n = _number(n)
    if type(code) is not str or len(code) > LONGEST:
        raise ValueError("that is too much for one milk float to remember")
    if not code.strip():
        raise ValueError("it hasn’t moved. You haven’t told it anything")
    code = code.replace("\r\n", "\n").replace("\t", "    ").rstrip()
    book = village.milk = _book(village)
    book["code"][str(n)] = code
    try:
        tree = _read(code)
    except Trouble as trouble:
        return dict(films=[], won=False, said=trouble.said, line=trouble.line)
    films = []
    for morning in ROUNDS[n]["mornings"]:
        film, trouble = drive(morning, tree)
        films.append(film)
        if trouble:
            if film and film[-1][0] == "crash":
                _in_the_hedge(village, book)
            nth = f"On the {['first', 'second', 'third'][len(films) - 1]} morning: " if len(films) > 1 else ""
            return dict(films=films, won=False, said=nth + (trouble.said[0].lower() + trouble.said[1:] if nth else trouble.said), line=trouble.line)
    used, before, all_done = count(tree), book["done"].get(str(n)), len(book["done"]) == len(ROUNDS)
    book["done"][str(n)] = min(used, before or used)
    who = _somebody(village, n)
    if len(book["done"]) == len(ROUNDS) and not all_done:
        me = resident.you(village) if village.you else None
        village.tell(FINISHED.format(me=me.name if me else "A visitor", who=who.name if who else "The vicar"), "village", 6, [p for p in (me, who) if p])
    said = random.Random(f"milk {village.seed} {n} {used}").choice(WELL_DONE if who else WELL_DONE[:1]).format(who=who.name if who else "")
    return dict(films=films, won=True, said=f"{said} That took {used} instruction{'s' if used > 1 else ''}{_how_neat(used, ROUNDS[n]['best'])}", line=None)


def _how_neat(used, best):
    return ", which is fewer than anybody thought it could be done in." if used < best else ", and nobody has ever done it in fewer." if used == best else f". It has been done in {best}, by somebody with nothing else on."


def _somebody(village, n):
    grown = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    return random.Random(f"milk {village.seed} {n} thanks").choice(grown) if grown else None


def _in_the_hedge(village, book):
    today = village.minute // DAY
    if today - book["told"] >= QUIET:
        book["told"] = today
        me = resident.you(village) if village.you else None
        village.tell(HEDGE.format(me=me.name if me else "Somebody"), "incident", 4, [me] if me else [])


def tally(village):
    """How many rounds it can do, and whether that is all of them."""
    done = len(village.milk["done"]) if village.milk else 0
    return done, done >= len(ROUNDS)


def page(village):
    book = _book(village)
    known, rounds = [], []
    for n, one in enumerate(ROUNDS):
        known = known + [word for word in one["new"]]
        rounds.append(dict(name=one["name"], text=one["text"], hint=one["hint"], answer=one["answer"], best=one["best"], mornings=one["mornings"], code=book["code"].get(str(n), ""), done=book["done"].get(str(n)),
                           new=one["new"], words=[_word(word) for word in known]))
    return dict(rounds=rounds, longest=LONGEST)


def _word(word):
    """What to write, and what it does, for the buttons."""
    write, means = MEANS.get(word) or (f"{word}()", WORDS[word])
    return dict(key=word, write=write, means=means)
