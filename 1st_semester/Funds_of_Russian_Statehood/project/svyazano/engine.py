"""Воспроизводимая партия для трёх групп и пересчёт при тех же ходах."""
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import NamedTuple
from content import (ACTIONS, FIELDS, PLACES, GOALS, DEFAULT_NAMES, EXCHANGE,
                     LESSON, MARKET, POLICIES, PREP, SCHOOL, Event)
from program import (SCIENCE, FORK, TOTAL, COURSES, MISSIONS, JUNIOR, CAMPUS, LAB,
                     PUBLIC_ROUNDS, EVENT_TEXTS, EXTRA_EVENTS)

SIZE, TARGET = 12, 9
RATE = 6
PRIMARY_CAP, SECONDARY_CAP = 5, 4
REQUIRED_GAIN = 2


@dataclass(frozen=True)
class Group:
    name: str
    place: int
    field: int
    goal: int

    def __post_init__(self):
        if not (1 <= len(self.name.strip()) <= 18):
            raise ValueError("Для названия нужно от 1 до 18 знаков.")
        for value, options in ((self.place, PLACES), (self.field, FIELDS), (self.goal, GOALS)):
            if not 0 <= value < len(options):
                raise ValueError("Проверьте параметры группы.")


DEFAULT = tuple(Group(name, 0, field, goal) for name, field, goal in
                zip(DEFAULT_NAMES, (0, 3, 4), (0, SCIENCE, 2)))


class Move(NamedTuple):
    action: int
    to: int


class Entry(NamedTuple):
    reason: str
    stat: int
    amount: int


class Score(NamedTuple):
    stats: tuple = (0, 0, 0)
    milestones: tuple = ()


class Row(NamedTuple):
    move: Move
    entries: tuple
    before: Score
    after: Score


class Stage(NamedTuple):
    rows: tuple
    club_before: bool
    club_open: bool


class Outcome(NamedTuple):
    on_goal: int
    related: int
    searching: int


def choose(seq, seed, label):
    raw = sha256(f"svyazano-v2/{int(seed)}/{label}".encode()).digest()
    return seq[int.from_bytes(raw, "big") % len(seq)]


def mission(g, r):
    return MISSIONS[g.goal][r-FORK] if r >= FORK else None


def tasks(g, r):
    return COURSES[g.field][r] if r < FORK else mission(g, r).tasks


def support(g, seat, r, seed):
    if r < 2:
        return "school", choose(JUNIOR if r == 0 else SCHOOL, seed, f"school/{r}/{seat}")
    if r == 2:
        return "prep", PREP[g.place]
    if r in PUBLIC_ROUNDS:
        return "public", POLICIES[g.place]
    if r < FORK:
        return "campus", choose(CAMPUS, seed, f"campus/{r}/{g.field}")
    return "path", choose(LAB if g.goal == SCIENCE else MARKET, seed, f"path/{r}/{g.field}")


def surprise(r, seed):
    action, sign_bit = divmod(choose(range(6), seed, f"event/{r}"), 2)
    texts = EVENT_TEXTS if r < 2 or (r % 2 == 0 and r < FORK) else EXTRA_EVENTS
    return Event(action, 1 if not sign_bit else -1, texts[action][sign_bit])


def credits(g, score):
    goal = GOALS[g.goal]
    return (min(score.stats[goal.primary] // RATE, PRIMARY_CAP),
            min(score.stats[goal.secondary] // RATE, SECONDARY_CAP),
            sum(score.milestones))


def outcome(g, score):
    goal = GOALS[g.goal]
    third = 3 - goal.primary - goal.secondary
    reached = sum(credits(g, score))
    related = min(score.stats[third] // RATE, SIZE - reached)
    return Outcome(reached, related, SIZE - reached - related)


def validate_move(move, seat):
    if move.action not in range(3) or move.to not in range(3) or move.to == seat:
        raise ValueError("Выберите одно действие и одну из двух других групп.")


def simulate(groups, seed, moves, exclude=frozenset()):
    """Сначала фиксируются все ходы. Баллы за этап зависят от прироста в текущем раунде."""
    if len(groups) != 3 or len(moves) > TOTAL:
        raise ValueError("Проверьте число групп и раундов.")
    scores = [Score() for _ in groups]
    history, club = [], False
    for r, batch in enumerate(moves):
        if len(batch) != 3:
            raise ValueError("Перед расчётом нужны все три хода.")
        for i, move in enumerate(batch):
            validate_move(move, i)
        event = surprise(r, seed)
        rows = []
        for i, (g, move) in enumerate(zip(groups, batch)):
            layer, offered = support(g, i, r, seed)
            a = move.action
            entries = [Entry(ACTIONS[a], a, 2)]
            if layer not in exclude and offered.action == a:
                entries.append(Entry(offered.title, a, offered.amount))
            if club and a == EXCHANGE:
                entries.append(Entry("Клуб обмена", LESSON, 1))
            if "network" not in exclude:
                for j, other in enumerate(batch):
                    if other.to == i:
                        entries.append(Entry(f"Нить от группы «{groups[j].name}»", other.action, 1))
            if "event" not in exclude and event.action == a:
                entries.append(Entry("Общее событие", a, event.change))
            prior = scores[i]
            updated = list(prior.stats)
            for entry in entries:
                updated[entry.stat] += entry.amount
            stamps = prior.milestones
            if r >= FORK:
                k = mission(g, r).focus
                stamps += (updated[k] - prior.stats[k] >= REQUIRED_GAIN,)
            rows.append(Row(move, tuple(entries), prior, Score(tuple(updated), stamps)))
        scores = [row.after for row in rows]
        old_club = club
        if "network" not in exclude and sum(m.action == EXCHANGE for m in batch) >= 2:
            club = True
        history.append(Stage(tuple(rows), old_club, club))
    return history


def current(history, seat):
    return history[-1].rows[seat].after if history else Score()


FACTORS = (("Окружение в школе", "school"), ("Выбор программы", "prep"),
           ("Среда вуза", "campus"), ("Господдержка", "public"),
           ("Работодатели и лаборатории", "path"), ("Нити и Клуб", "network"),
           ("События", "event"))


def compare(groups, seed, moves):
    """Каждый вариант сохраняет игровые решения, включая выбор пути после магистратуры."""
    def totals(roster, exclude=()):
        match = simulate(roster, seed, moves, exclude)
        return tuple(outcome(g, current(match, i)).on_goal for i, g in enumerate(roster))
    base = totals(groups)
    changes = []
    for label, key in FACTORS:
        without = totals(groups, {key})
        changes.append((label, tuple(real - alt for real, alt in zip(base, without))))
    places = [totals([replace(g, place=p) for g in groups]) for p in range(len(PLACES))]
    return changes, places


EXAMPLE = (Group("Орбита", 0, 0, 0), Group("Маяк", 2, 2, SCIENCE), Group("Волна", 1, 4, 2))
EXAMPLE_SEED = 2026
# Исходные группы и ходы для короткого показа на защите. Каждая строка задаёт
# по одному выбору для всех трёх игроков. В 15–17-м раундах возможна живая игра.
SAMPLE_ACTIONS = (
    (1, 0, 2), (0, 2, 2), (2, 1, 1), (1, 0, 2), (0, 2, 1),
    (1, 0, 0), (1, 0, 2), (0, 2, 1), (2, 0, 2), (1, 0, 1),
    (0, 1, 2), (1, 2, 1), (1, 0, 0), (0, 0, 2),
    (2, 2, 2), (1, 1, 1), (0, 0, 0),
)
EXAMPLE_MOVES = tuple(tuple(Move(a, (i + 1 + r % 2) % 3) for i, a in enumerate(batch))
                      for r, batch in enumerate(SAMPLE_ACTIONS))

