"""Getting a newer version, without losing the village.

This only ever happens when somebody types "village.py --update". It fetches the ZIP from GitHub, has a look at it,
and changes the program over. The saves folder and my_village.py stay exactly where they are. The version that you had
is put in a folder called old-version, in case the new one is no good.
"""

import io
import shutil
import stat
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

NEWEST = "https://github.com/infidelus/little-slumber/archive/refs/heads/main.zip"
BIGGEST = 300 * 1024 * 1024
YOURS = {"saves", "my_village.py"}               # these belong to whoever lives here
BEFORE, AFTER = "old-version", "new-version"     # the folders that it uses. The second is only there for a moment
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
            shutil.rmtree(old)
        old.mkdir()
        for top in sorted({name.split("/")[0] for name in files}):
            had = (here / top).exists()
            if had:
                (here / top).rename(old / top)
            moved.append((top, had))
            (new / top).rename(here / top)
    except OSError as problem:
        for top, had in reversed(moved):
            if (here / top).is_dir():
                shutil.rmtree(here / top, ignore_errors=True)
            elif (here / top).exists():
                (here / top).unlink()
            if had:
                (old / top).rename(here / top)
        raise NoGood(f"This computer wouldn't let the files be changed ({problem}). Everything has been put back.") from None
    finally:
        shutil.rmtree(new, ignore_errors=True)
    return True
