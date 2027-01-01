"""
The villagers: who they are, and how a village's worth of them is invented.
"""
from dataclasses import asdict, dataclass, field, fields
from datetime import date

from . import words

# job: (title, workplace, days worked, start hour, finish hour). Monday is day 0.
# The order matters: the village fills the jobs at the top of the list first.
JOBS = {
    "vicar":      ("vicar", "church", [1, 2, 3, 5, 6], 9.5, 13),
    "landlord":   ("pub landlord", "pub", [0, 1, 2, 3, 4, 5, 6], 11, 23),
    "shopkeeper": ("shopkeeper", "shop", [0, 1, 2, 3, 4, 5], 8.5, 17.5),
    "baker":      ("baker", "bakery", [1, 2, 3, 4, 5], 5.5, 14),
    "farmer":     ("farmer", "farm", [0, 1, 2, 3, 4, 5, 6], 6.5, 16),
    "teacher":    ("head teacher", "school", [0, 1, 2, 3, 4], 8, 16.5),
    "doctor":     ("doctor", "surgery", [0, 1, 2, 3, 4], 9, 17),
    "postie":     ("postie", "rounds", [0, 1, 2, 3, 4, 5], 7, 13),
    "constable":  ("village constable", "rounds", [0, 1, 2, 3, 4], 10, 18),
    "barstaff":   ("barkeep", "pub", [2, 3, 4, 5, 6], 17, 23),
    "teacher2":   ("teacher", "school", [0, 1, 2, 3, 4], 8.25, 16),
    "gardener":   ("gardener", "rounds", [0, 1, 2, 3, 4], 8, 15),
    "farmhand":   ("farmhand", "farm", [0, 1, 2, 3, 4, 5], 7, 16),
    "nurse":      ("nurse", "surgery", [0, 1, 2, 3, 4], 8.5, 16),
    "caretaker":  ("hall caretaker", "hall", [0, 1, 2, 3, 4], 9, 15),
    "baker2":     ("baker's assistant", "bakery", [1, 2, 3, 4, 5], 7, 14),
    "novelist":   ("novelist (unpublished)", "home", [0, 1, 2, 3, 4], 10, 15),
    "computers":  ("something in computers", "home", [0, 1, 2, 3, 4], 9, 17),
    "potter":     ("potter", "home", [1, 2, 3, 4, 5], 9.5, 15.5),
    "shop2":      ("shop assistant", "shop", [0, 1, 2, 3, 4, 5], 12, 17.5),
}
ESSENTIAL = list(JOBS)[:9]


@dataclass
class Person:
    id: str
    first: str
    last: str
    she: bool
    born: str                      # an ISO date, such as "1956-03-14"
    home: str
    traits: list
    hobby: str
    coat: str
    height: str
    hat: str
    job: str = ""
    fancies: str = "either"        # "she", "he" or "either"
    dog: str = ""
    partner: str = ""
    parents: list = field(default_factory=list)
    alive: bool = True             # False for anybody no longer in the village, for whatever reason
    moved: str = ""                # where they went, if they left on their own two feet
    left: int = 0                  # the minute they went
    guest: bool = False            # staying at the pub, purpose unknown (see stranger.py)
    visiting: str = ""             # the village they have come from, if that is why they are here (see visiting.py)
    you: bool = False              # the villager who is you, if you have moved in (see resident.py)
    plural: bool = False           # "they" rather than "she" or "he"
    relations: dict = field(default_factory=dict)    # person id -> -100 (loathing) to 100 (devotion)
    # Where they are and what they are up to.
    x: int = 0
    y: int = 0
    place: str = ""                # empty while walking
    going: str = ""
    spot: list = field(default_factory=list)
    activity: str = "asleep"
    until: int = 0
    mood: float = 10
    wake: float = 7
    bed: float = 22.5
    diary: list = field(default_factory=list)        # [minute, sentence]
    memories: list = field(default_factory=list)     # [minute, person id, how good or bad, "the time ..."]
    log: list = field(default_factory=list)          # [minute, place], for alibis

    @property
    def name(self):
        return f"{self.first} {self.last}"

    @property
    def they(self):
        return "they" if self.plural else "she" if self.she else "he"

    @property
    def them(self):
        return "them" if self.plural else "her" if self.she else "him"

    @property
    def their(self):
        return "their" if self.plural else "her" if self.she else "his"

    def age(self, today):
        born = date.fromisoformat(self.born)
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))

    def turn(self, age, today):
        """Be exactly this old today. Anybody made up by the village may be a year younger, if their birthday hasn't come round."""
        born = date.fromisoformat(self.born)                   # never the 29th of February, so it can be moved to any year
        self.born = born.replace(year=born.year + self.age(today) - age).isoformat()

    def title(self, today):
        age = self.age(today)
        if self.visiting:
            return f"visitor from {self.visiting}"
        if self.guest:
            return "stranger"
        if self.you:
            return "newcomer"
        if self.job:
            return JOBS[self.job][0]
        if age < 4:
            return "baby" if age < 1 else "toddler"
        if age < 18:
            return "schoolgirl" if self.she else "schoolboy"
        return "retired" if age >= 62 else "between jobs"

    def remember(self, minute, sentence):
        self.diary.append([minute, sentence])
        del self.diary[:-30]

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})


def compatibility(a, b):
    """How naturally two people get on. Above zero is good. It never changes."""
    score = 0.0
    for t in a.traits:
        for u in b.traits:
            if (t, u) in words.GOOD_PAIRS or (u, t) in words.GOOD_PAIRS:
                score += 1.3
            if (t, u) in words.BAD_PAIRS or (u, t) in words.BAD_PAIRS:
                score -= 1.7
    if a.hobby == b.hobby:
        score += 1.0
    # A pinch of pure chemistry, the same every time for the same two people.
    low, high = sorted([int(a.id[1:]), int(b.id[1:])])
    return score + ((low * 7919 + high * 104729) % 100) / 100 * 3 - 1.3


class PeopleMaker:
    """Invents villagers, taking care not to use the same first name twice."""

    def __init__(self, rng, used_names=(), next_id=1):
        self.rng = rng
        self.used = set(used_names)
        self.next_id = next_id

    def first_name(self, she, young):
        pool = ((words.YOUNG_FEMALE if she else words.YOUNG_MALE) if young
                else (words.FEMALE if she else words.MALE))
        free = [n for n in pool if n not in self.used] or \
               [n for n in (words.FEMALE + words.YOUNG_FEMALE if she else words.MALE + words.YOUNG_MALE)
                if n not in self.used] or pool
        name = self.rng.choice(free)
        self.used.add(name)
        return name

    def person(self, today, age, last, home, she=None):
        rng = self.rng
        she = rng.random() < 0.5 if she is None else she
        born = date(today.year - age, rng.randint(1, 12), rng.randint(1, 28))
        if born > today:
            born = born.replace(year=born.year - 1)
        traits = rng.sample(list(words.TRAITS), 2)
        while set(traits) in ({"early", "nightowl"}, {"chatty", "shy"}):
            traits = rng.sample(list(words.TRAITS), 2)
        height = rng.choices(words.HEIGHTS, [30, 45, 25])[0] if age >= 16 else "short"
        person = Person(
            id=f"p{self.next_id}", first=self.first_name(she, age < 20), last=last, she=she,
            born=born.isoformat(), home=home, traits=traits, hobby=rng.choice(list(words.HOBBIES)),
            coat=rng.choice(list(words.COATS)), height=height, hat=rng.choice(words.HATS),
            fancies=rng.choices(["he", "she", "either"], [80, 10, 10] if she else [10, 80, 10])[0])
        self.next_id += 1
        self.set_hours(person, age)
        return person

    def set_hours(self, person, age):
        rng = self.rng
        person.wake = rng.uniform(6.3, 8)
        person.bed = rng.uniform(21.8, 23.4)
        if "early" in person.traits:
            person.wake, person.bed = rng.uniform(5, 5.8), rng.uniform(20.8, 21.6)
        if "nightowl" in person.traits:
            person.wake, person.bed = rng.uniform(8, 9), 23.95
        if age < 16:
            person.wake, person.bed = 7, 19.5 + max(0, age - 6) * 0.15
        if person.job:
            start = JOBS[person.job][3]
            person.wake = min(person.wake, start - 1)
            if start < 6:
                person.bed = 21

    def household(self, today, home, last, sort=None):
        """Make everybody who lives in one cottage."""
        rng = self.rng
        sort = sort or rng.choices(["family", "couple", "single", "elders", "elder"],
                                   [34, 12, 28, 13, 13])[0]
        people = []
        if sort == "single":
            people = [self.person(today, rng.randint(23, 60), last, home)]
        elif sort == "elder":
            people = [self.person(today, rng.randint(64, 86), last, home)]
        else:
            age = {"family": rng.randint(29, 46), "couple": rng.randint(24, 60),
                   "elders": rng.randint(63, 80)}[sort]
            she = rng.random() < 0.5
            a = self.person(today, age, last, home, she)
            b = self.person(today, max(22, age + rng.randint(-5, 5)), last, home,
                            not she if sort == "family" or rng.random() < 0.88 else she)
            a.partner, b.partner = b.id, a.id
            for one, other in ((a, b), (b, a)):
                if one.fancies != "either":
                    one.fancies = other.they
            people = [a, b]
            if sort == "family":
                for _ in range(rng.choice([1, 1, 2, 2, 3])):
                    child = self.person(today, rng.randint(1, min(17, age - 21)), last, home)
                    child.parents = [a.id, b.id]
                    people.append(child)
        for one in people:
            for other in people:
                if one is not other:
                    one.relations[other.id] = rng.randint(55, 95)
        adults = [p for p in people if p.age(today) >= 18]
        if rng.random() < 0.4:
            rng.choice(adults).dog = rng.choice(words.DOGS)
        return people
