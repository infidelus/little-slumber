"""Getting a newer version, without losing the village.

It only ever happens when somebody asks for it, either on the page called "A newer version" or by typing
"village.py --update". It looks at GitHub, says what is new, and changes the program over. The saves folder and
my_village.py stay exactly where they are. The version that you had is put in a folder called old-version, and there is
a button for going back to it.

A copy that came from git is brought up to date by git instead. Nothing here is asked for until a button is pressed, or
until somebody has ticked the box that says that it may look by itself, when it starts and once a day. Even then it only ever looks.
"""

import io
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from . import VERSION

HOME = "infidelus/little-slumber"
NEWEST = f"https://github.com/{HOME}/archive/refs/heads/main.zip"
NUMBER = f"https://raw.githubusercontent.com/{HOME}/{{0}}/slumber/__init__.py"
ONE = f"https://github.com/{HOME}/archive/{{0}}.zip"
CHANGES = f"https://api.github.com/repos/{HOME}/commits?sha=main&per_page=100"
PASSED = f"https://api.github.com/repos/{HOME}/actions/runs?branch=main&status=success&per_page=1"
BIGGEST = 300 * 1024 * 1024
YOURS = {"saves", "my_village.py"}               # these belong to whoever lives here
BEFORE, AFTER = "old-version", "new-version"     # the folders that it uses. The second is only there for a moment
EVERY = 24 * 60 * 60                             # seconds between one look and the next, if it has been told to look by itself
MOST_NEWS = 12                                   # things to say about what is new
TRIES = 9 if os.name == "nt" else 1              # see patiently()
NEEDED = {"village.py", "slumber/sim.py", "slumber/server.py", "slumber/web/index.html"}


class NoGood(Exception):
    """Why nothing has been changed."""


def fetch(address=NEWEST):
    request = urllib.request.Request(address, headers={"User-Agent": "little-slumber"})
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            data = reply.read(BIGGEST + 1)
    except (OSError, ValueError) as problem:
        raise NoGood(f"GitHub isn't answering ({problem}). Is this computer online?") from None
    if len(data) > BIGGEST:
        raise NoGood("What came back was enormous, and can't be right.")
    return data


def unpack(data):
    """What is in the ZIP: {the path, inside the folder that GitHub puts everything in: what is in it, and whether it can be run}."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as box:
            entries = [one for one in box.infolist() if not one.is_dir()]
            if sum(one.file_size for one in entries) > BIGGEST:
                raise NoGood("What came back was enormous, and can't be right.")
            files = {}
            for one in entries:
                path = PurePosixPath(one.filename)
                if path.is_absolute() or ".." in path.parts or "\\" in one.filename or ":" in one.filename or len(path.parts) < 2:
                    raise NoGood("There was something odd in the ZIP, so it has been thrown away.")
                files["/".join(path.parts[1:])] = (box.read(one), bool(one.external_attr >> 16 & stat.S_IXUSR))
    except (zipfile.BadZipFile, EOFError, RuntimeError, NotImplementedError):
        raise NoGood("It didn't arrive in one piece. Try again in a minute.") from None
    if not NEEDED <= set(files):
        raise NoGood("Whatever that was, it wasn't Little Slumber.")
    for name, (text, _) in files.items():
        if name.endswith(".py"):
            try:
                compile(text, name, "exec")
            except (SyntaxError, ValueError):
                raise NoGood("The new version needs a newer Python than this one.") from None
    return files


def patiently(do, *what):
    """Windows won't let you move anything that somebody else is looking at, and as soon as a file is new the virus checker has a look at it.
    It's only ever for a moment, so wait for a moment. Nobody else has to: if they're told no, then it means no."""
    for go in range(TRIES):
        try:
            return do(*what)
        except PermissionError:
            if go == TRIES - 1:
                raise
            time.sleep(.05 * 2 ** min(go, 5))             # six seconds or so altogether


def install(here, data):
    """Change it over. Returns False if there was nothing newer. If anything goes wrong, everything goes back."""
    here = Path(here)
    if (here / ".git").exists():
        raise NoGood("This copy came from git, so the way to update it is: git pull")
    files = {name: one for name, one in unpack(data).items() if name.split("/")[0] not in YOURS or not (here / name.split("/")[0]).exists()}
    if all((here / name).is_file() and (here / name).read_bytes() == text for name, (text, _) in files.items()):
        return False
    new, old = here / AFTER, here / BEFORE
    moved = []
    try:
        shutil.rmtree(new, ignore_errors=True)
        for name, (text, runs) in files.items():
            path = new / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text)
            if runs:
                path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        if old.exists():
            patiently(shutil.rmtree, old)
        old.mkdir()
        for top in sorted({name.split("/")[0] for name in files}):
            had = (here / top).exists()
            if had:
                patiently((here / top).rename, old / top)
            moved.append((top, had))
            patiently((new / top).rename, here / top)
    except OSError as problem:
        for top, had in reversed(moved):
            if (here / top).is_dir():
                shutil.rmtree(here / top, ignore_errors=True)
            elif (here / top).exists():
                (here / top).unlink()
            if had:
                patiently((old / top).rename, here / top)
        raise NoGood(f"This computer wouldn't let the files be changed ({problem}). Everything has been put back.") from None
    finally:
        shutil.rmtree(new, ignore_errors=True)
    return True


# -- what is new ------------------------------------------------------------------
def version(here):
    """Which one this is, and the day it was made. Git knows, or GitHub writes it in the file when it makes the ZIP. Otherwise nobody knows."""
    if from_git(here):
        try:
            return tuple(_git(here, "log", "-1", "--format=%H %cs").split()[:2])
        except NoGood:
            return "", ""
    try:
        found = re.match(r"([0-9a-f]{40}) (\d{4}-\d\d-\d\d)", (Path(here) / "slumber" / "version.txt").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        found = None
    return found.groups() if found else ("", "")


def number(text):
    """The number of a version, from the file that it is written in. There isn't one in the oldest."""
    found = re.search(r'^VERSION = "(\d+(?:\.\d+){1,3})"', text, re.M)
    return found.group(1) if found else ""


def _number_of(here, which):
    """The number of one that hasn't been fetched yet. It's nice to know, but nothing depends on it."""
    try:
        return number(_git(here, "show", f"{which}:slumber/__init__.py") if from_git(here) else fetch(NUMBER.format(which)).decode("utf-8", "replace"))
    except NoGood:
        return ""


def about(here):
    """Everything about this copy that would help somebody to find out what is wrong with it. There is nothing private in it."""
    sha, made = version(here)
    exactly = ", ".join(part for part in (sha[:7], made) if part)
    kind = "from git" if from_git(here) else "from the ZIP"
    return f"Little Slumber {VERSION}{f' ({exactly})' if exactly else ''}, {kind}. Python {platform.python_version()}, on {platform.system() or 'something'} {platform.release()}".strip() + "."


def _titles(messages):
    """The first line of each, newest first, and how many there wasn't room for."""
    titles = [message.strip().split("\n")[0][:140] for message in messages if message.strip()]
    return dict(news=titles[:MOST_NEWS], more=max(0, len(titles) - MOST_NEWS))


def _passed():
    """The last one that passed all of its tests, if GitHub will say. The newest one may still be having them run, and might not pass."""
    try:
        good = json.loads(fetch(PASSED))["workflow_runs"][0]["head_sha"]
        return good if re.fullmatch("[0-9a-f]{40}", good) else ""
    except (NoGood, ValueError, KeyError, TypeError, IndexError):
        return ""


def _has(here, which):
    """Whether a copy from git has got this one in it already."""
    try:
        return bool(which) and _git(here, "merge-base", "--is-ancestor", which, "HEAD") == ""
    except NoGood:
        return False


def whats_in(here):
    """What CHANGES.md says about the version that this is."""
    try:
        text = (Path(here) / "CHANGES.md").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return []
    part = re.search(rf"^## {re.escape(VERSION)} .*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return [" ".join(re.sub(r"[*`]", "", line).split()) for line in re.split(r"^- ", part.group(1), flags=re.M)[1:]] if part else []


def look(here):
    """What there is to be had: dict(version, news, more). There is no version if this is the newest already."""
    if from_git(here):
        _git(here, "fetch", "--quiet")
        newer, good = _git(here, "rev-list", "HEAD..@{upstream}").split(), _passed()
        newest = good if good in newer else newer[0] if newer else ""
        if newest and newest != good and _has(here, good):                       # this one has passed, and whatever comes after it hasn't yet
            newest = ""
        news = _git(here, "log", "--format=%s", f"HEAD..{newest}").splitlines() if newest else []
        return dict(version=newest, number=_number_of(here, newest) if newest else "", known=True, **_titles(news))
    try:
        changes = [(one["sha"], one["commit"]["message"]) for one in json.loads(fetch(CHANGES))]
        order = [sha for sha, _ in changes]
        if not order or not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in order) or not all(isinstance(message, str) for _, message in changes):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        raise NoGood("GitHub said something that didn't make sense. Try again later.") from None
    good = _passed()
    at, mine = order.index(good) if good in order else 0, version(here)[0]
    if mine in order and order.index(mine) <= at:
        return dict(version="", number="", known=True, news=[], more=0)
    new = changes[at:order.index(mine)] if mine in order else changes[at:at + 6]
    return dict(version=order[at], number=_number_of(here, order[at]), known=mine in order, **_titles([message for _, message in new]))


# -- a copy that came from git ---------------------------------------------------------
def from_git(here):
    return (Path(here) / ".git").exists()


def _git(here, *words):
    quiet = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="ssh -o BatchMode=yes", LC_ALL="C")
    try:
        done = subprocess.run(["git", *words], cwd=str(here), env=quiet, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except FileNotFoundError:
        raise NoGood("This copy came from git, and git isn't on this computer any more.") from None
    except (OSError, subprocess.TimeoutExpired):
        raise NoGood("Git isn't answering. Is this computer online?") from None
    if done.returncode:
        why = done.stderr.decode("utf-8", "replace").strip().splitlines()
        raise NoGood(f"Git wouldn't do it ({why[0][:200] if why else 'and would not say why'}).")
    return done.stdout.decode("utf-8", "replace")


# -- changing over, and changing back ---------------------------------------------------
def get(here, which, try_it=lambda: None):
    """Change to this one, and try it. If it doesn't work, change back. Returns False if it was the same all along."""
    here = Path(here)
    if from_git(here):
        was = _git(here, "rev-parse", "HEAD").strip()
        _git(here, "merge", "--ff-only", "--quiet", which)
        undo = lambda: _git(here, "reset", "--keep", "--quiet", was)
    else:
        if not install(here, fetch(ONE.format(which))):
            return False

        def undo():
            _swap(here)
            shutil.rmtree(here / BEFORE, ignore_errors=True)                     # that is the one that didn't work
    _or_else(try_it, undo)
    return True


def _or_else(try_it, undo):
    try:
        try_it()
    except NoGood:
        undo()
        raise


def can_go_back(here):
    old = Path(here) / BEFORE
    return not from_git(here) and all((old / name).is_file() for name in NEEDED)


def go_back(here, try_it=lambda: None):
    """Change places with the version in old-version. So doing it twice does nothing, slowly."""
    here = Path(here)
    if not can_go_back(here):
        raise NoGood("There isn't an older version to go back to.")
    _swap(here)
    _or_else(try_it, lambda: _swap(here))


def _swap(here):
    """Change what is in old-version with what is here, whatever it is."""
    old, aside, done = here / BEFORE, here / AFTER, []
    try:
        shutil.rmtree(aside, ignore_errors=True)
        aside.mkdir()
        for top in sorted(path.name for path in old.iterdir() if path.name not in YOURS):
            if (here / top).exists():
                patiently((here / top).rename, aside / top)
                done.append((aside / top, here / top))
            patiently((old / top).rename, here / top)
            done.append((here / top, old / top))
        for path in list(old.iterdir()):         # there shouldn't be anything, but it might be somebody's
            patiently(path.rename, aside / path.name)
            done.append((aside / path.name, path))
        patiently(old.rmdir)
        patiently(aside.rename, old)
    except OSError as problem:
        old.mkdir(exist_ok=True)
        for now, was in reversed(done):
            patiently(now.rename, was)
        raise NoGood(f"This computer wouldn't let the files be changed ({problem}). Everything has been put back.") from None


TRIAL = """
import json, sys
sys.path.insert(0, sys.argv[1])
import slumber.server
from slumber.sim import Village
with open(sys.argv[2], encoding="utf-8") as file:
    village = Village.from_dict(json.load(file)["village"])
village.run(1440)
json.dumps(village.to_dict())
"""


def trial(here, save_file):
    """See whether what is in the folder now can open this village, and get through a day of it. Nothing is saved."""
    try:
        done = subprocess.run([sys.executable, "-c", TRIAL, str(here), str(Path(save_file).resolve())], cwd=str(here), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        done = None
    if not done or done.returncode:
        raise NoGood("That version couldn't open your village, so you still have the one that you had.")


class Updater:
    """Does it in the background, so that the page can ask how it is getting on. The village carries on meanwhile."""

    def __init__(self, here, save_file, save):
        self.here, self.save_file, self.save = Path(here), save_file, save
        self.restart = None                      # what to call when it is time to start again. village.py sets this
        self.doing = self.said = ""
        self.found = None
        self.started = f"{os.getpid()} {id(self)} {os.urandom(4).hex()}"       # so that the page can tell when it has been changed over
        self.lock = threading.Lock()
        self.note = Path(save_file).parent / "looking.txt"                      # if this is there, it may look by itself
        self.looked = None                       # when it last did, since the village was started
        self.about, self.made, self.whats_in = about(self.here), version(self.here)[1], whats_in(self.here)          # it can't change without starting again

    def page(self):
        return dict(doing=self.doing, said=self.said, found=self.found, git=from_git(self.here), made=self.made, number=VERSION, about=self.about, whats_in=self.whats_in, by_itself=self.may_look(), back=can_go_back(self.here), before=version(self.here / BEFORE)[1], able=bool(self.restart), started=self.started)

    def may_look(self):
        return self.note.exists()

    def let_it(self, yes):
        """Whether it may look by itself. It may not, until somebody says so."""
        if type(yes) is not bool:
            raise ValueError("yes or no")
        try:
            if yes and not self.may_look():
                self.note.parent.mkdir(parents=True, exist_ok=True)
                self.note.write_text("Little Slumber looks for a newer version when it starts, and then once a day, because somebody ticked the box.\nTake this file away, and it won't.\n", encoding="utf-8")
            elif not yes and self.may_look():
                self.note.unlink()
        except OSError:
            raise ValueError("this computer wouldn’t let that be written down") from None
        if yes:
            self.look_if_it_is_time()

    def look_if_it_is_time(self):
        """Have a look, if it has been told to, and it hasn't for a day. If it can't, it says nothing, and tries again tomorrow."""
        if not self.may_look() or self.doing or self.looked is not None and time.monotonic() - self.looked < EVERY:
            return None
        try:
            worker = self.begin("look", quietly=True)
        except ValueError:                       # somebody pressed the button just then
            return None
        self.looked = time.monotonic()
        return worker

    def keep_looking(self, stop):
        """This goes on for as long as the village does."""
        while not stop.wait(8 if self.looked is None else 600):
            self.look_if_it_is_time()

    def begin(self, do, which="", quietly=False):
        """Look for a newer version, get the one that was found, or go back to the one before."""
        if do not in ("look", "get", "back"):
            raise KeyError(do)
        if do != "look" and not self.restart:
            raise ValueError("this village can’t start itself again, so you will have to do it from the terminal")
        if do == "get" and (type(which) is not str or not self.found or not which or which != self.found["version"]):
            raise ValueError("have a look first, to see what there is")
        with self.lock:
            if self.doing:
                raise ValueError("one thing at a time")
            self.doing, self.said = do, ""
        worker = threading.Thread(target=self._work, args=(do, which, quietly), daemon=True)
        worker.start()
        return worker

    def _work(self, do, which, quietly=False):
        try:
            if do == "look":
                self.found = look(self.here)
            else:
                self.save()
                try_it = lambda: trial(self.here, self.save_file)
                if do == "get" and not get(self.here, which, try_it):
                    self.found = dict(version="", number="", known=True, news=[], more=0)
                else:
                    if do == "back":
                        go_back(self.here, try_it)
                    self.doing = "restart"
                    return self.restart()
        except NoGood as problem:
            self.said = "" if quietly else str(problem)
            self.found = None                    # there may be a better one by the time that anybody looks again
        except Exception:
            traceback.print_exc()
            self.said = "Something went wrong, and the details are in the terminal."
        self.doing = ""
