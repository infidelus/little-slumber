"""Side two of the tape: BASIC, on the old computer.

This is a whole small programming language, of the sort that home computers used to have when you switched them on. The
lines have numbers, GOTO goes to one of them, and there's a screen with 128 dots across it, 64 dots down it, and eight
colours. There are five listings out of a magazine, which have all got something wrong with them, and some blank tape.

A program can't do anything but print, draw and beep. It's read here, turned into a list of steps, and then gone through
one step at a time, and it's only allowed so many of them, so one that would go on for ever is stopped.

INPUT doesn't wait. A program that needs an answer stops, and says so. When there is an answer, the whole program is run
again from the beginning with all of the answers so far, and with the same luck, and so it gets a bit further each time.
"""

import math
import random
import re

from . import resident

WIDE, TALL = 128, 64
STEPS = 30000                        # before it's decided that a program is never going to stop
EVENTS = 4000                        # things that it can print, draw or play
LONGEST, LINES, LETTERS = 120, 200, 6000
STRING = 255
DEEP = 20                            # brackets inside brackets
STACK = 50
ANSWERS = 200
TAPES = ("tape1", "tape2", "tape3")


class Mistake(Exception):
    """Something wrong with somebody's program. line is where."""
    def __init__(self, said, line=None):
        super().__init__(said)
        self.said, self.line = said, line


class _Waiting(Exception):
    """It has got as far as an INPUT, and nobody has answered yet."""


# -- reading a program -------------------------------------------------------------
TOKEN = re.compile(r'\s*(?:(\d+\.?\d*|\.\d+)|"([^"]*)"|([A-Za-z][A-Za-z0-9]*\$?)|(<=|>=|<>|[-+*/^=<>(),;:?]))')
COMMANDS = "PRINT LET INPUT IF THEN ELSE GOTO GOSUB RETURN FOR TO STEP NEXT REM END STOP CLS PLOT LINE BOX CIRCLE BEEP PAUSE READ DATA RESTORE".split()
FUNCTIONS = {"RND": "n", "INT": "n", "ABS": "n", "SQR": "n", "SIN": "n", "COS": "n", "LEN": "s", "ASC": "s", "VAL": "s", "CHR$": "n", "STR$": "n", "LEFT$": "sn", "RIGHT$": "sn", "MID$": "snn", "PERSON$": "n"}
RESERVED = set(COMMANDS) | set(FUNCTIONS) | {"AND", "OR", "NOT", "MOD", "PI", "VILLAGE$"}


def _tokens(text):
    found, at = [], 0
    text = text.rstrip().replace("“", '"').replace("”", '"').replace("’", "'")
    while at < len(text):
        match = TOKEN.match(text, at)
        if not match:
            rest = text[at:].strip()
            raise Mistake("there’s a \" missing" if rest.startswith('"') else f"I don’t know what {rest[0]} means")
        number, words, name, sign = match.groups()
        if number is not None:
            found.append(("number", float(number)))
        elif words is not None:
            found.append(("words", words))
        elif name:
            found.append(("name", name.upper()))
            if name.upper() == "REM":                                            # and nothing after it matters
                break
        else:
            found.append(("sign", sign) if sign != "?" else ("name", "PRINT"))
        at = match.end()
    return found


def _show(value):
    if isinstance(value, str):
        return value
    if value == int(value) and abs(value) < 1e9:
        return str(int(value))
    return f"{value:.7g}"


def _numbers(*values):
    for value in values:
        if isinstance(value, str):
            raise Mistake(f"that needs a number, and “{value[:20]}” is words")


def _safe(value):
    if isinstance(value, complex) or value != value or abs(value) > 1e30:
        raise Mistake("that number is too big, or isn’t a number at all")
    return float(value)


def _divide(a, b, mod=False):
    if b == 0:
        raise Mistake("you can’t divide by nothing")
    return a % b if mod else a / b


def _power(a, b):
    try:
        return a ** b
    except (OverflowError, ZeroDivisionError):
        raise Mistake("that number is too big, or isn’t a number at all") from None


def _call(machine, name, values):
    for value, kind in zip(values, FUNCTIONS[name]):
        if isinstance(value, str) != (kind == "s"):
            raise Mistake(f"{name} needs {'words' if kind == 's' else 'a number'} there")
    a = values[0]
    if name == "RND":
        return float(machine.dice.randint(1, max(1, int(a))))
    if name == "SQR" and a < 0:
        raise Mistake("you can’t have the square root of less than nothing")
    if name == "ASC" and not a:
        raise Mistake("ASC needs at least one letter")
    if name == "CHR$":
        if not 32 <= a < 127:
            raise Mistake("CHR$ needs a number from 32 to 126")
        return chr(int(a))
    if name == "VAL":
        match = re.match(r"\s*-?\d*\.?\d+", a)
        return _safe(float(match.group())) if match else 0.0
    if name == "PERSON$":
        return machine.people[(int(a) - 1) % len(machine.people)] if machine.people else "NOBODY"
    if name in ("LEFT$", "RIGHT$", "MID$"):
        n = max(0, int(values[1]))
        if name == "MID$":
            return a[max(0, n - 1):][:max(0, int(values[2]))]
        return a[:n] if name == "LEFT$" else a[len(a) - n:] if n < len(a) else a
    return {"INT": lambda: float(math.floor(a)), "ABS": lambda: abs(a), "SQR": lambda: math.sqrt(a), "SIN": lambda: math.sin(a), "COS": lambda: math.cos(a), "LEN": lambda: float(len(a)), "ASC": lambda: float(ord(a[0])), "STR$": lambda: _show(a)}[name]()


class _Reader:
    """Goes through one line, and turns each piece of it into something that can be done."""
    def __init__(self, tokens):
        self.tokens, self.at, self.deep = tokens, 0, 0

    def peek(self):
        return self.tokens[self.at] if self.at < len(self.tokens) else ("end", "")

    def take(self):
        token = self.peek()
        self.at += 1
        return token

    def is_next(self, *what):
        return self.peek()[1] in what and self.peek()[0] in ("sign", "name")

    def maybe(self, *what):
        return self.take()[1] if self.is_next(*what) else None

    def must(self, what, why):
        if not self.maybe(what):
            raise Mistake(why)

    def variable(self):
        kind, name = self.take()
        if kind != "name":
            raise Mistake("there should be the name of something there, such as N or A$")
        if name in RESERVED:
            raise Mistake(f"{name} is a word that I use, so you’ll have to call it something else")
        return name

    # Each of these gives something that works out the answer when the program is running.
    def sum(self):
        self.deep += 1
        if self.deep > DEEP:
            raise Mistake("that’s too complicated. Do it in two goes")
        got = self._or()
        self.deep -= 1
        return got

    def _or(self):
        left = self._and()
        while self.maybe("OR"):
            left = self._join(left, self._and(), lambda a, b: float(bool(a) or bool(b)))
        return left

    def _and(self):
        left = self._not()
        while self.maybe("AND"):
            left = self._join(left, self._not(), lambda a, b: float(bool(a) and bool(b)))
        return left

    def _not(self):
        turns = 0
        while self.maybe("NOT"):
            turns += 1
        got = self._compare()
        return (lambda m: float(bool(got(m)) == (turns % 2 == 0))) if turns else got

    def _compare(self):
        left = self._add()
        sign = self.maybe("=", "<>", "<", ">", "<=", ">=")
        if not sign:
            return left
        right = self._add()

        def compare(m):
            a, b = left(m), right(m)
            if isinstance(a, str) != isinstance(b, str):
                raise Mistake("you can’t compare words with a number")
            return float({"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[sign])
        return compare

    @staticmethod
    def _join(left, right, how):
        def both(m):
            a, b = left(m), right(m)
            _numbers(a, b)
            return _safe(how(a, b))
        return both

    def _add(self):
        left = self._times()
        while self.is_next("+", "-"):
            sign = self.take()[1]
            left = self._plus(left, self._times()) if sign == "+" else self._join(left, self._times(), lambda a, b: a - b)
        return left

    @staticmethod
    def _plus(left, right):
        def add(m):
            a, b = left(m), right(m)
            if isinstance(a, str) and isinstance(b, str):
                return (a + b)[:STRING]
            if isinstance(a, str) or isinstance(b, str):
                raise Mistake("you can’t add words to a number. PRINT them with a ; in between, or use STR$")
            return _safe(a + b)
        return add

    def _times(self):
        left = self._minus()
        while self.is_next("*", "/", "MOD"):
            sign = self.take()[1]
            left = self._join(left, self._minus(), {"*": lambda a, b: a * b, "/": _divide, "MOD": lambda a, b: _divide(a, b, True)}[sign])
        return left

    def _power(self):
        left = self._one()
        while self.maybe("^"):
            left = self._join(left, self._minus(), _power)
        return left

    def _minus(self):
        minus = 0
        while self.is_next("-", "+"):
            minus += self.take()[1] == "-"
        got = self._power()
        return self._join(lambda m: 0.0, got, (lambda a, b: -b) if minus % 2 else (lambda a, b: b)) if minus else got

    def _one(self):
        kind, what = self.take()
        if kind in ("number", "words"):
            return lambda m: what
        if what == "(":
            got = self.sum()
            self.must(")", "there’s a ) missing")
            return got
        if kind == "name" and what == "PI":
            return lambda m: math.pi
        if kind == "name" and what == "VILLAGE$":
            return lambda m: m.village
        if kind == "name" and what in FUNCTIONS:
            self.must("(", f"{what} needs a ( after it")
            values = [self.sum()]
            while self.maybe(","):
                values.append(self.sum())
            self.must(")", "there’s a ) missing")
            if len(values) != len(FUNCTIONS[what]):
                raise Mistake(f"{what} needs {('one thing', 'two things', 'three things')[len(FUNCTIONS[what]) - 1]} in its brackets")
            return lambda m: _call(m, what, [value(m) for value in values])
        if kind == "name" and what not in RESERVED:
            return lambda m: m.look_up(what)
        raise Mistake("it stops in the middle" if kind == "end" else f"I wasn’t expecting {what} there")


class _Step:
    """One thing to do. how gives the number of the step to do next, or None for the one after."""
    def __init__(self, line, kind, how, name=""):
        self.line, self.kind, self.how, self.name = line, kind, how, name


class Program:
    def __init__(self, text):
        self.steps, self.starts, self.data, lines = [], {}, [], {}
        for typed in text.split("\n"):
            if not typed.strip():
                continue
            match = re.match(r"\s*(\d{1,5})(?!\d)\s*(.*)$", typed)
            if not match:
                raise Mistake(f"every line needs a number at the beginning, and “{typed.strip()[:24]}” hasn’t got one")
            number = int(match.group(1))
            if len(typed) > LONGEST:
                raise Mistake(f"that line is too long. Keep it under {LONGEST} letters", number)
            if number in lines:
                raise Mistake("there are two lines with that number", number)
            lines[number] = match.group(2)
        if len(lines) > LINES:
            raise Mistake(f"there’s only room for {LINES} lines")
        for number in sorted(lines):
            self.line, self.starts[number], self.ends = number, len(self.steps), []
            try:
                reader = _Reader(_tokens(lines[number]))
                self._some(reader)
            except Mistake as problem:
                raise Mistake(problem.said, problem.line or number) from None
            for label in self.ends:
                label.append(len(self.steps))

    def _add(self, kind, how, name=""):
        self.steps.append(_Step(self.line, kind, how, name))

    def _some(self, r, inside=False):
        """Everything up to the end of the line, or up to an ELSE."""
        while r.peek()[0] != "end" and not (inside and r.is_next("ELSE")):
            if r.maybe(":"):
                continue
            self._one(r)
            if r.peek()[0] != "end" and not r.is_next(":") and not (inside and r.is_next("ELSE")):
                raise Mistake(f"I wasn’t expecting {_show(r.peek()[1])} there")

    def _jump(self, r, kind):
        what, number = r.take()
        if what != "number":
            raise Mistake(f"{kind} needs the number of a line")
        number = int(number)

        def go(m):
            if number not in self.starts:
                raise Mistake(f"there isn’t a line {number} to go to")
            if kind == "GOSUB":
                if len(m.back) >= STACK:
                    raise Mistake("there have been too many GOSUBs without a RETURN")
                m.back.append(m.at + 1)
            return self.starts[number]
        self._add(kind, go)

    def _one(self, r):
        kind, word = r.take()
        if kind != "name":
            raise Mistake(f"I wasn’t expecting {_show(word)} there")
        if word not in RESERVED:
            if not r.is_next("="):
                raise Mistake(f"I don’t know the word {word}")
            r.at -= 1
            word = "LET"
        does = getattr(self, "_" + word.lower().replace("$", ""), None) if word in COMMANDS else None
        if not does:
            raise Mistake(f"a line can’t begin with {word}")
        does(r)

    def _rem(self, r):
        r.at = len(r.tokens)

    def _let(self, r):
        name = r.variable()
        r.must("=", f"there should be an = after {name}")
        value = r.sum()
        self._add("LET", lambda m: m.put(name, value(m)))

    def _print(self, r):
        pieces, ended = [], True
        while r.peek()[0] != "end" and not r.is_next(":", "ELSE"):
            if r.is_next(";", ","):
                pieces.append(r.take()[1])
                ended = False
            else:
                if not ended or not pieces:
                    pieces.append(r.sum())
                else:
                    raise Mistake("there should be a ; between the things that you PRINT")
                ended = True

        def go(m):
            out = ""
            for piece in pieces:
                out += "" if piece == ";" else " " * (8 - (m.across + len(out)) % 8) if piece == "," else _show(piece(m))
            m.print(out, ended)
        self._add("PRINT", go)

    def _input(self, r):
        prompt = ""
        if r.peek()[0] == "words":
            prompt = r.take()[1]
            if not r.maybe(";", ","):
                raise Mistake("there should be a ; after the question")
        name = r.variable()
        self._add("INPUT", lambda m: m.ask(prompt, name))

    def _if(self, r):
        test = r.sum()
        if not r.maybe("THEN") and not r.is_next("GOTO"):
            raise Mistake("there should be a THEN after an IF")
        otherwise = []
        self._add("IF", lambda m: None if m.true(test(m)) else otherwise[0])
        self._then(r)
        if r.maybe("ELSE"):
            end = []
            self.ends.append(end)
            self._add("SKIP", lambda m: end[0])
            otherwise.append(len(self.steps))
            self._then(r)
        else:
            self.ends.append(otherwise)

    def _then(self, r):
        if r.peek()[0] == "number":
            self._jump(r, "GOTO")
        elif r.peek()[0] == "end":
            raise Mistake("there’s nothing after the THEN")
        else:
            self._some(r, True)

    def _goto(self, r):
        self._jump(r, "GOTO")

    def _gosub(self, r):
        self._jump(r, "GOSUB")

    def _return(self, r):
        def go(m):
            if not m.back:
                raise Mistake("there’s a RETURN, and nothing had gone to GOSUB")
            return m.back.pop()
        self._add("RETURN", go)

    def _for(self, r):
        name = r.variable()
        if name.endswith("$"):
            raise Mistake("FOR can only count with numbers")
        r.must("=", f"there should be an = after {name}")
        first = r.sum()
        r.must("TO", "there should be a TO in that")
        last, step = r.sum(), r.sum() if r.maybe("STEP") else None

        def go(m):
            a, b, by = first(m), last(m), step(m) if step else 1.0
            _numbers(a, b, by)
            if not by:
                raise Mistake("a STEP of nothing would take for ever")
            m.put(name, a)
            m.loops = m.loops[:next((n for n, loop in enumerate(m.loops) if loop[0] == name), len(m.loops))]
            if (a > b) if by > 0 else (a < b):                                   # it isn't going to happen even once
                inside = 0
                for n in range(m.at + 1, len(self.steps)):
                    inside += self.steps[n].kind == "FOR"
                    if self.steps[n].kind == "NEXT":
                        if not inside:
                            return n + 1
                        inside -= 1
                raise Mistake("there’s a FOR without a NEXT")
            if len(m.loops) >= STACK:
                raise Mistake("there are too many FORs without a NEXT")
            m.loops.append((name, b, by, m.at + 1))
        self._add("FOR", go)

    def _next(self, r):
        name = r.variable() if r.peek()[0] == "name" and not r.is_next("ELSE") else ""

        def go(m):
            while m.loops and name and m.loops[-1][0] != name:
                m.loops.pop()
            if not m.loops:
                raise Mistake("there’s a NEXT without a FOR")
            counter, last, by, begin = m.loops[-1]
            now = _safe(m.look_up(counter) + by)
            m.put(counter, now)
            if now <= last + 1e-9 if by > 0 else now >= last - 1e-9:
                return begin
            m.loops.pop()
        self._add("NEXT", go)

    def _end(self, r):
        self._add("END", lambda m: len(self.steps))
    _stop = _end

    def _cls(self, r):
        self._add("CLS", lambda m: m.clear())

    def _list(self, r, most, kind):
        values = [r.sum()]
        while r.maybe(","):
            values.append(r.sum())
        if not most - 1 <= len(values) <= most:
            raise Mistake(f"{kind} needs {most} numbers, with commas between them")

        def work_out(m):
            got = [value(m) for value in values]
            _numbers(*got)
            got = [int(math.floor(n + .5)) for n in got] if kind != "BEEP" else got
            if any(abs(n) > 1000 for n in got):
                raise Mistake("that’s a long way off the edge of the screen" if kind not in ("BEEP", "PAUSE") else f"that’s too much for a {kind}")
            return got
        return work_out

    def _draws(self, r, most, kind, shapes):
        """The colour comes last, and it's white if there isn't one."""
        values = self._list(r, most, kind)

        def go(m):
            got = values(m)
            colour = got.pop() if len(got) == most else 7
            if not 0 <= colour <= 7:
                raise Mistake("the colours are 0 to 7")
            m.draw(colour, shapes(*got))
        self._add(kind, go)

    def _plot(self, r):
        self._draws(r, 3, "PLOT", lambda x, y: [(x, y, 1, 1)])

    def _box(self, r):
        self._draws(r, 5, "BOX", lambda x, y, w, h: [(x, y, w, h)])

    def _line(self, r):
        def dots(x, y, to_x, to_y):
            far = max(abs(to_x - x), abs(to_y - y), 1)
            return [(math.floor(x + (to_x - x) * n / far + .5), math.floor(y + (to_y - y) * n / far + .5), 1, 1) for n in range(far + 1)] if y != to_y else [(min(x, to_x), y, abs(to_x - x) + 1, 1)]
        self._draws(r, 5, "LINE", dots)

    def _circle(self, r):
        def rows(x, y, size):
            if size < 0:
                raise Mistake("a circle can’t be smaller than nothing")
            return [(x - w, y + n, 2 * w + 1, 1) for n in range(-min(size, 200), min(size, 200) + 1) for w in [int(math.sqrt(max(0, (size + .4) ** 2 - n * n)))]]
        self._draws(r, 4, "CIRCLE", rows)

    def _beep(self, r):
        values = self._list(r, 2, "BEEP")

        def go(m):
            pitch, long = (values(m) + [2.0])[:2]
            if not -36 <= pitch <= 48 or not 0 < long <= 50:
                raise Mistake("BEEP wants a note from -36 to 48, and a length from 1 to 50")
            m.event(["beep", pitch, long])
        self._add("BEEP", go)

    def _pause(self, r):
        values = r.sum()

        def go(m):
            long = values(m)
            _numbers(long)
            m.event(["pause", min(100, max(1, int(long)))])
        self._add("PAUSE", go)

    def _data(self, r):
        while True:
            minus = -1 if r.maybe("-") else 1
            kind, value = r.take()
            if kind not in ("number", "words"):
                raise Mistake("DATA can only have numbers in it, and words in quotation marks")
            self.data.append(minus * value if kind == "number" else value)
            if not r.maybe(","):
                return

    def _read(self, r):
        names = [r.variable()]
        while r.maybe(","):
            names.append(r.variable())

        def go(m):
            for name in names:
                if m.card >= len(self.data):
                    raise Mistake("it has run out of DATA")
                m.put(name, self.data[m.card])
                m.card += 1
        self._add("READ", go)

    def _restore(self, r):
        def go(m):
            m.card = 0
        self._add("RESTORE", go)


# -- running it ---------------------------------------------------------------------
class Machine:
    def __init__(self, village="", people=(), luck=0, answers=()):
        self.village, self.people, self.dice, self.answers = village, list(people), random.Random(f"basic {luck}"), list(answers)
        self.at, self.across, self.card, self.answered, self.steps = 0, 0, 0, 0, 0
        self.names, self.back, self.loops, self.events, self.dots, self.notes, self.text = {}, [], [], [], {}, [], ""
        self.state, self.said, self.line, self.prompt = "done", "", None, ""

    def look_up(self, name):
        if name not in self.names:
            raise Mistake(f"nobody has said what {name} is yet")
        return self.names[name]

    def put(self, name, value):
        if isinstance(value, str) != name.endswith("$"):
            raise Mistake(f"{name} is for {'words' if name.endswith('$') else 'a number'}, and that’s {'a number' if name.endswith('$') else 'words. For words, it would have to be ' + name + '$'}")
        if name not in self.names and len(self.names) >= 200:
            raise Mistake("it can’t remember that many things")
        self.names[name] = value

    @staticmethod
    def true(value):
        _numbers(value)
        return value != 0

    def event(self, what):
        if len(self.events) >= EVENTS:
            raise OverflowError
        self.events.append(what)
        if what[0] == "beep":
            self.notes.append(what[1])

    def print(self, words, ended):
        words = words[:STRING]
        self.event(["print", words + ("\n" if ended else "")])
        self.text += words + ("\n" if ended else "")
        self.across = 0 if ended else self.across + len(words)

    def ask(self, prompt, name):
        if self.answered >= len(self.answers):
            self.prompt = prompt
            raise _Waiting
        answer = self.answers[self.answered]
        self.answered += 1
        self.print(f"{prompt}? {answer}", True)
        if not name.endswith("$"):
            try:
                answer = _safe(float(answer))
            except ValueError:
                self.print("THAT ISN'T A NUMBER. HAVE ANOTHER GO.", True)
                return self.at
        self.put(name, answer)
        return None

    def clear(self):
        self.event(["cls"])
        self.dots, self.across = {}, 0

    def draw(self, colour, shapes):
        kept = []
        for x, y, w, h in shapes:
            left, top, right, bottom = max(0, x), max(0, y), min(WIDE, x + w), min(TALL, y + h)
            if left < right and top < bottom:
                kept += [left, top, right - left, bottom - top]
                for down in range(top, bottom):
                    for across in range(left, right):
                        self.dots[across, down] = colour
                self.steps += (right - left) * (bottom - top) // 200             # the big ones take longer
        self.event(["draw", colour, kept])

    def run(self, program):
        steps = program.steps
        try:
            while self.at < len(steps):
                self.steps += 1
                if self.steps > STEPS:
                    raise OverflowError
                onward = steps[self.at].how(self)
                self.at = self.at + 1 if onward is None else onward
        except _Waiting:
            self.state = "input"
        except OverflowError:
            self.state, self.said = "endless", "It was never going to stop, so somebody has pressed BREAK."
        except Mistake as problem:
            self.state, self.said, self.line = "mistake", problem.said, steps[self.at].line
        return self


def run(text, village="", people=(), luck=0, answers=()):
    """Runs a program, and says what happened. This never raises anything because of what's in the program."""
    machine = Machine(village, people, luck, answers)
    try:
        program = Program(text)
    except Mistake as problem:
        machine.state, machine.said, machine.line = "mistake", problem.said, problem.line
        return machine
    return machine.run(program)


# -- the five in the magazine ----------------------------------------------------------
def _hello(text):
    got = run(text)
    return got.state == "done" and got.text.split() == ["HELLO"] * 10


def _table(text):
    got = run(text)
    lines = [re.findall(r"\d+", line) for line in got.text.split("\n")]
    return got.state == "done" and [line for line in lines if line] == [[str(n), "7", str(n * 7)] for n in range(1, 13)]


def _guess(text):
    for luck in range(5):
        up, down = (run(text, luck=luck, answers=[str(n) for n in order]) for order in (range(1, 21), range(20, 0, -1)))
        small, big = up.text.upper().count("TOO SMALL"), down.text.upper().count("TOO BIG")
        if up.state != "done" or down.state != "done" or "TOO BIG" in up.text.upper() or "TOO SMALL" in down.text.upper() or small + big != 19 or "YES" not in up.text.upper():
            return False
    return True


def _picture(text):
    got = run(text)
    return got.state == "done" and sum(colour == 6 and y < 40 for (_, y), colour in got.dots.items()) >= 40 and sum(colour == 7 for colour in got.dots.values()) >= 400


def _tune(text):
    got = run(text)
    return got.state == "done" and got.notes == [0, 2, 4, 5, 7, 9, 11, 12]


MAGAZINE = {
    "hello": dict(name="Hello", check=_hello, text='10 REM THE FIRST ONE THAT ANYBODY WRITES\n20 PRINT "HELLO"\n30 GOTO 20\n',
                  about="This says hello, and it never stops saying it. Make it say it ten times, and then stop.",
                  hint="FOR and NEXT do something so many times. You need FOR N = 1 TO 10 before the PRINT, and NEXT N after it, in place of the GOTO.",
                  python='for n in range(1, 11):\n    print("HELLO")', learnt="In Python, range(1, 11) stops just before it gets to 11. Everybody forgets that at least once."),
    "table": dict(name="Seven times", check=_table, text='10 PRINT "MY SEVEN TIMES TABLE"\n20 FOR N = 1 TO 12\n30 PRINT N; " TIMES 7 IS "; N + 7\n40 NEXT N\n',
                  about="It’s supposed to be the seven times table. Run it, and see whether you agree with it.",
                  hint="Line 30 adds the numbers together. A computer uses * for times.",
                  python='print("MY SEVEN TIMES TABLE")\nfor n in range(1, 13):\n    print(n, "TIMES 7 IS", n * 7)', learnt="There’s no NEXT in Python. Whatever is pushed in from the edge is what gets done again."),
    "guess": dict(name="Guess my number", check=_guess, text='10 LET S = RND(20)\n20 PRINT "I\'M THINKING OF A NUMBER, FROM 1 TO 20"\n30 INPUT "WHAT IS IT"; G\n40 IF G = S THEN GOTO 80\n50 IF G > S THEN PRINT "TOO SMALL"\n60 IF G < S THEN PRINT "TOO BIG"\n70 GOTO 30\n80 PRINT "YES!"\n',
                  about="This one tells lies. Play it for a while, and you’ll see what they are. Then stop it.",
                  hint="G is your guess, and S is the secret. If G is more than S, then your guess was too big. Look at lines 50 and 60.",
                  python='import random\n\nsecret = random.randint(1, 20)\nprint("I\'M THINKING OF A NUMBER, FROM 1 TO 20")\nguess = 0\nwhile guess != secret:\n    guess = int(input("WHAT IS IT? "))\n    if guess < secret:\n        print("TOO SMALL")\n    if guess > secret:\n        print("TOO BIG")\nprint("YES!")', learnt="Python hasn’t got a GOTO. It has while, which keeps going round for as long as something is true."),
    "picture": dict(name="A house", check=_picture, text='10 BOX 0, 0, 128, 64, 5\n20 BOX 0, 46, 128, 18, 4\n30 BOX 40, 24, 44, 26, 7\n40 BOX 57, 36, 10, 14, 1\n50 FOR I = 0 TO 12\n60 LINE 36 + I * 2, 23 - I, 88 - I * 2, 23 - I, 2\n70 NEXT I\n',
                    about="The person who typed this in was called to their tea before the last line. There should be a big yellow sun in the sky.",
                    hint="CIRCLE needs how far across, how far down, how big, and what colour. Yellow is 6. So you could add 80 CIRCLE 108, 14, 8, 6.",
                    python='from turtle import *\n\nspeed(0)\npenup()\ngoto(108, -14)\ncolor("yellow")\ndot(80)\nhideturtle()\ndone()', learnt="That’s only the sun. In Python you’d draw it with a turtle, which is what the robot at the school is pretending to be."),
    "tune": dict(name="Up the stairs", check=_tune, text='10 REM EIGHT NOTES, GOING UP\n20 FOR N = 1 TO 8\n30 READ P\n40 BEEP P, 3\n50 NEXT N\n60 DATA 0, 2, 4, 5, 7, 9, 12, 11\n',
                 about="Eight notes, going up, like somebody climbing the stairs. One of them trips. Turn the sound on for this, or look at the numbers.",
                 hint="The numbers in line 60 are the notes, and each one should be higher than the one before. Two of them are the wrong way round.",
                 python='notes = [0, 2, 4, 5, 7, 9, 11, 12]\nfor note in notes:\n    print("beep", note)', learnt="Python would keep the notes in a list, with square brackets, and go through it. It doesn’t beep by itself, so this one only says so."),
}
BLANK = {
    "tape1": '10 PRINT "THE NEWS FROM "; VILLAGE$\n20 FOR N = 1 TO 4\n30 PRINT PERSON$(RND(40)); " HAS FALLEN OUT WITH "; PERSON$(RND(40))\n40 NEXT N\n',
    "tape2": '10 LET X = 10 : LET Y = 10 : LET T = 0\n20 LET A = 5 : LET B = 3\n30 CLS\n40 CIRCLE X, Y, 4, 6\n50 PAUSE 1\n60 LET X = X + A : LET Y = Y + B\n70 IF X < 6 OR X > 120 THEN LET A = -A\n80 IF Y < 6 OR Y > 57 THEN LET B = -B\n90 LET T = T + 1\n100 IF T < 120 THEN GOTO 30\n',
    "tape3": "",
}
NEWS = "{me} has mended all five of the programs in an old computer magazine. The magazine has been told, but it closed in 1991."


# -- keeping them -------------------------------------------------------------------------
def _record(village):
    if not village.basic:
        village.basic = dict(done=[], typed={})
    return village.basic


def _check(tape, text):
    if type(tape) is not str or tape not in MAGAZINE and tape not in TAPES:
        raise ValueError("there isn’t a tape like that")
    if type(text) is not str or len(text) > LETTERS or not all(letter.isprintable() or letter == "\n" for letter in text):
        raise ValueError("that’s too long, or there’s something odd in it")


def keep(village, tape, text):
    """Remember what has been typed. If it's what was there in the first place, then there's nothing to remember."""
    _check(tape, text)
    first = MAGAZINE[tape]["text"] if tape in MAGAZINE else BLANK[tape]
    if text.strip() == first.strip():
        if village.basic:
            village.basic["typed"].pop(tape, None)
    else:
        _record(village)["typed"][tape] = text


def go(village, tape, text, luck, answers):
    """Run it. If it's one of the five, and it's right now, then that counts."""
    if type(luck) is not int or not 0 <= luck < 10 ** 9:
        raise ValueError("that isn’t the sort of luck that it understands")
    if type(answers) is not list or len(answers) > ANSWERS or not all(type(answer) is str and len(answer) <= 60 and answer.isprintable() for answer in answers):
        raise ValueError("it can’t remember that many answers")
    keep(village, tape, text)
    got = run(text, village.names["village"].upper(), sorted(p.first.upper() for p in village.living()), luck, answers)
    mended = False
    if tape in MAGAZINE and got.state in ("done", "input") and tape not in (village.basic or {}).get("done", []) and MAGAZINE[tape]["check"](text):
        record, mended = _record(village), True
        record["done"].append(tape)
        if len(record["done"]) == len(MAGAZINE):
            me = resident.you(village)
            village.tell(NEWS.format(me=me.name if me else "A visitor"), "village", 5, [me] if me else [])
    return dict(events=got.events, state=got.state, said=got.said, line=got.line, prompt=got.prompt, mended=mended)


def tally(village):
    done = len((village.basic or {}).get("done", []))
    return done, done == len(MAGAZINE)


def page(village):
    record = village.basic or dict(done=[], typed={})
    tapes = [dict(key=key, name=one["name"], about=one["about"], hint=one["hint"], first=one["text"], text=record["typed"].get(key, one["text"]), done=key in record["done"], python=one["python"] if key in record["done"] else "", learnt=one["learnt"] if key in record["done"] else "") for key, one in MAGAZINE.items()]
    tapes += [dict(key=key, name=f"Tape {n + 1}", about="", hint="", first=BLANK[key], text=record["typed"].get(key, BLANK[key]), done=False, python="", learnt="") for n, key in enumerate(TAPES)]
    return dict(tapes=tapes, done=len(record["done"]), all=len(MAGAZINE), longest=LETTERS)
