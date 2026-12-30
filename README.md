# Little Slumber

A small English village that lives on your computer.

![The village on a snowy morning, with the gossip tab open](docs/morning.jpg)

About forty people live here. They get up, go to work, walk the dog, fall in the
pond, make friends, fall out over ladders, get married, and talk about each
other. Nobody tells them what to do: it all comes from a few simple rules, a
clock, and their personalities.

It starts on today's date, with today's season. And when you close it, the
village carries on without you: one village day for every hour you are away. You can
change that, or have it wait for you, from *How time passes* on the News page.

You can also go down there yourself, and walk round it in 3D, or go up in a balloon:

![The whole village in autumn, from the basket of a balloon](docs/balloon3d.jpg)

## Starting it

You need Python 3.9 or newer, and nothing else. Most kinds of Linux have it already.
On Windows or a Mac, get it from [python.org](https://www.python.org/downloads/).

1. On the GitHub page, press the green **Code** button, then **Download ZIP**.
2. In your Downloads folder, right-click the ZIP and extract it.
3. Open the new folder in a terminal (on Linux Mint and Windows, right-click an empty
   part of the folder and choose **Open in Terminal**). Then type:

```bash
python3 village.py
```

On Windows, type `py village.py` instead. The same goes for the other commands below.

Your browser opens on the village. **You only have to do that once, on Linux.** Click on *Starting and stopping*, at the
top of the *News* page, and it will go in your applications menu, or on your desktop, without a terminal. You can stop it
from the same page, or by pressing `Ctrl+C` in the terminal, if there is one. The
village is saved in the `saves` folder, so keep the folder somewhere permanent.
A spare copy is made every day or so, and is used if the first one is ever damaged.

| Command | What it does |
| --- | --- |
| `python3 village.py` | Carry on with your village |
| `python3 village.py --new` | Found a different village (the old one is put away, not lost) |
| `python3 village.py --seed 1066` | Found a particular village; the same number on the same day makes the same place |
| `python3 village.py --date 2026-10-31` | Found a village on a particular day |
| `python3 village.py --version` | Say which version you have, which helps if something goes wrong |
| `python3 village.py --update` | Get the newest version, and keep your village |
| `python3 village.py --menu` | Add Little Slumber to your applications menu, under Games. There’s a button for it in the village, too |
| `python3 village.py --days 30` | No pictures, just thirty days of news in the terminal |

## What to do there

Not sure where to start? The *News* page begins with a few things worth doing at that moment,
and has a noticeboard with everything else on it, which remembers what you haven't tried yet, and what you've left half done.
Or just watch.

- **Be shown round.** Somebody who lives there will offer, the first time that you visit.
- **Watch.** Drag to move, scroll to zoom, click on anybody to follow them. *Gallop* gets
  through a day in sixteen seconds.
- **Have a nap.** The best days, such as the fete and the pantomime, come once a year. Go to sleep,
  and somebody will wake you in time.
- **Look in at the window.** Click on any building to see who is in there, and what they are up to.
- **Listen in.** Click on a speech bubble. The gossip in it is the real gossip, and if somebody
  has got it wrong you will be told what they actually heard.
- **Ask why.** Click on somebody, then on *Why?*, to see what they were choosing between and
  what the odds were.
- **Solve the mystery.** Every week or so something is stolen. Somebody really did get up in the
  night and take it. Everyone tells the truth about where they were, except one.
- **Move in yourself.** Choose a name, a hat and two failings, and you get a cottage. Then see
  what people say about you.
- **Bring somebody you know.** Put your friends and family in the village. Nothing big ever happens
  to them, unless you say that it can.
- **Join in.** Mind the shop, play cribbage in the pub, ring the church bells, conduct the band,
  grow an enormous leek, or sit on the parish council.
- **Follow the year.** There is a pantomime, a pancake race, a bake-off, a jumble sale, a school
  sports day, a scarecrow week and a good deal more, all on their proper dates. *Found a new village*,
  at the bottom of *News*, will start one on any of them, and keep the old one safe.

| | |
| --- | --- |
| ![The pub on quiz night](docs/inside.jpg) | ![Listening in on a story going wrong](docs/listening.jpg) |
| ![Christmas dinner, with crackers](docs/dinner.jpg) | ![The Village Fete in July, with one villager's page open](docs/fete.jpg) |
| ![A scarecrow holding an envelope, with a crow on its arm](docs/scarecrow.jpg) | ![A line of people with sticks, walking round the parish](docs/sticks.jpg) |
| ![The Milky Way in August, on the best night for shooting stars](docs/milkyway.jpg) | ![The noticeboard](docs/noticeboard.jpg) |

There is a great deal more than that. See [everything that there is to do](docs/GUIDE.md), or
[more pictures](docs/PICTURES.md).

## Fiddling with it

**If you know a little Python, start with `my_village.py`.** It is a short file for your own names, dogs, presents,
letters, mishaps and habits, with an example of each. At the bottom is an empty function called `what_next`, which the
village asks whenever somebody is at a loose end. Three lines of Python there will change what everybody does. Change it, then check it with:

```bash
python3 village.py --mine
```

A mistake is explained, and left out.

After that, look at `slumber/words.py`. It is nearly all lists: hobbies, small ads,
epitaphs, and the incidents that gossip grows from.

Everything else is described in [What is in each file](docs/INSIDE.md).

To check that everything still works after a change:

```bash
python3 -m tests
```

GitHub also runs these tests on Linux and Windows whenever something changes.

## Getting a newer version

On the News page, near the top, press **Look for a newer version**. It asks GitHub, tells you what is new,
and changes nothing unless you press **Update now**. Then it starts itself again, and the page comes back.

Your villages, and `my_village.py`, stay just as they are. The new version is tried on a copy of your village
first, and if it doesn't work, you keep the one that you have. The version that you had is kept in a folder
called `old-version`, and there is a button for going back to it. The village never does any of this by itself.
If you tick the box on that page, it will look when it starts, and once a day, and tell you when there is something newer, but that is all it does.

You can also do it from the terminal. Stop the village first, with `Ctrl+C`. Then, in the same folder, type:

```bash
python3 village.py --update
```

What is in each version is in [CHANGES.md](CHANGES.md).

If there is no button yet, do it that way once. If that tells you to use `git pull`, then type `git pull`, and there will be a button from then on. If it says that it doesn't know what `--update` is, then your copy is from before there was one. Just this once,
download the ZIP again, and copy your old `saves` folder into the new one (and `my_village.py` too, if
you have changed it). Older villages open in newer versions.

## Where it came from

The village was written by Claude, Anthropic's AI, mostly overnight, after
[infidelus](https://github.com/infidelus) had some credit to use up and said it could
make anything it liked. This is what it liked.

## The small print

The program only listens to your own computer and never uses the internet. Visits between
villages travel only in the messages you send yourself. A visitor's code holds a villager's
name, looks and habits, their village's name and a little gossip, and nothing about you or
your computer. (If you send yourself, it holds whatever name you moved in with.)
You may use, change and share it as you like, under the [MIT licence](LICENSE).
The stars come from the Yale Bright Star Catalogue, fifth edition (D. Hoffleit and W. H. Warren Jr, 1991).
The fonts are Alegreya and IM Fell English, both under the SIL Open Font Licence.
