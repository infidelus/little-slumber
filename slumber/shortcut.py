"""Starting the village without typing anything, and stopping it again.

On Linux an application is described by one small file, which can go in the applications menu, or on the desktop, or both.
Nothing is put anywhere until somebody presses the button, and the same page takes it away again. The village doesn't need a
terminal when it's started like this, so there has to be a way of stopping it from inside. That's on the same page.
"""

import os
import re
import sys
from pathlib import Path

NAME = "little-slumber.desktop"
PLACES = {"menu": "your applications menu", "desktop": "your desktop"}


def able():
    return sys.platform.startswith("linux")


def _menu():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "applications"


def _desktop():
    """Wherever the desktop is, which has a different name in every language. None if there isn't one."""
    settings = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "user-dirs.dirs"
    folder = Path.home() / "Desktop"
    try:
        found = re.search(r'^\s*XDG_DESKTOP_DIR="(.+)"', settings.read_text(encoding="utf-8"), re.M)
        if found:
            folder = Path(found.group(1).replace("$HOME", str(Path.home())))
    except (OSError, ValueError):
        pass                                                   # nobody has said, so it's in the usual place
    return folder if folder.is_dir() and folder != Path.home() else None


def _folders():
    return {"menu": _menu(), "desktop": _desktop()}


def _quoted(text):
    """In quotation marks, the way that these files like it."""
    for awkward in ("\\", '"', "`", "$"):
        text = text.replace(awkward, "\\" + awkward)
    return '"' + text.replace("\\", "\\\\").replace("%", "%%") + '"'


def _plain(path):
    """Without any quotation marks, which is how everything but the command is written."""
    return str(path).replace("\\", "\\\\")


def written(here, save=None):
    """What goes in the file. "here" is the folder that the program is in."""
    command = [sys.executable, str(here / "village.py")]
    if save and Path(save).resolve() != (here / "saves" / "village.json").resolve():
        command += ["--save", str(Path(save).resolve())]
    return f"""[Desktop Entry]
Type=Application
Name=Little Slumber
Comment=A small English village that lives on your computer
Exec={" ".join(_quoted(word) for word in command)}
Path={_plain(here)}
Icon={_plain(here / 'slumber' / 'web' / 'icon.svg')}
Terminal=false
Categories=Game;Simulation;
"""


def _state(folder, text):
    """Whether it's there: yes, no, or old, which is one from before that wanted a terminal, or that's looking in the wrong folder."""
    try:
        return "yes" if (folder / NAME).read_text(encoding="utf-8") == text else "old"
    except (OSError, ValueError):
        return "no"


def page(here, save, can_stop):
    text = written(here, save) if able() else ""
    return dict(able=able(), can_stop=can_stop, places={key: _state(folder, text) for key, folder in _folders().items() if folder} if able() else {})


def put(where, here, save=None):
    folder = _folder(where)
    entry = folder / NAME
    try:
        folder.mkdir(parents=True, exist_ok=True)
        entry.write_text(written(here, save), encoding="utf-8")
        entry.chmod(0o755)                                     # a desktop won't start anything that isn't allowed to be started
    except OSError as problem:
        raise ValueError(f"it can’t be put there ({problem.strerror})") from None
    return entry


def take_away(where):
    entry = _folder(where) / NAME
    try:
        entry.unlink()
    except FileNotFoundError:
        raise ValueError("it isn’t there") from None
    except OSError as problem:
        raise ValueError(f"it won’t come off ({problem.strerror})") from None


def _folder(where):
    if not able():
        raise ValueError("only Linux has the sort of menu this knows about")
    folder = _folders().get(where) if type(where) is str else None
    if not folder:
        raise ValueError("there isn’t one of those on this computer")
    return folder
