"""Воспроизводимая модель партии. Все изменения счёта проходят через simulate."""
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import NamedTuple

from content import (ACTIONS, FIELDS, PLACES, GOALS, DEFAULT_NAMES, EXCHANGE,
                     EVENTS, LESSON, MARKET, POLICIES, PREP, SCHOOL, STAGES)

SIZE = 12
TARGET = 9
PRIMARY_CAP = 7
SECONDARY_CAP = SIZE - PRIMARY_CAP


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
                zip(DEFAULT_NAMES, (0, 3, 4), (0, 5, 2)))


class Move(NamedTuple):
    action: int
    to: int


class Entry(NamedTuple):
    reason: str
    stat: int
    amount: int


class Row(NamedTuple):
    move: Move
    entries: tuple
    before: tuple
    after: tuple


class Stage(NamedTuple):
    rows: tuple
    club_before: bool
    club_open: bool


class Outcome(NamedTuple):
    on_goal: int
    related: int
    searching: int


def choose(seq, seed, label):
    """Независимые ключи не дают новым решениям сдвинуть колоду при пересчёте."""
    value = sha256(f"svyazano-v1/{int(seed)}/{label}".encode()).digest()
    return seq[int.from_bytes(value, "big") % len(seq)]


def support(group, seat, turn, seed):
    if turn == 0:
        return choose(SCHOOL, seed, f"school/{seat}")
    if turn == 1:
        return PREP[group.place]
    if turn == 2:
        return POLICIES[group.place]
    return choose(MARKET, seed, f"market/{group.field}")


def surprise(turn, seed):
    return choose(EVENTS[turn], seed, f"event/{turn}")


def outcome(group, stats):
    goal = GOALS[group.goal]
    third = 3 - goal.primary - goal.secondary
    reached = min(stats[goal.primary], PRIMARY_CAP) + min(stats[goal.secondary], SECONDARY_CAP)
    related = min(stats[third], SIZE - reached)
    return Outcome(reached, related, SIZE - reached - related)


def validate_move(move, seat):
    if move.action not in range(len(ACTIONS)) or move.to not in range(3) or move.to == seat:
        raise ValueError("Выберите одно действие и одну из двух других групп.")


def simulate(groups, seed, moves, exclude=frozenset()):
    """Каждый элемент moves содержит три одновременных хода в порядке мест.

    При разборе можно убрать один механизм, оставив состав, события и решения.
    Для связанных эффектов Клуб и Нити выключаются вместе.
    """
    if len(groups) != 3 or len(moves) > len(STAGES):
        raise ValueError("В партии участвуют три группы, игра длится четыре раунда.")
    scores = [(0, 0, 0)] * 3
    history = []
    club = False
    for r, batch in enumerate(moves):
        if len(batch) != 3:
            raise ValueError("Перед расчётом нужны все три хода.")
        for i, move in enumerate(batch):
            validate_move(move, i)
        event = surprise(r, seed)
        rows = []
        for i, (group, move) in enumerate(zip(groups, batch)):
            help_card = support(group, i, r, seed)
            a = move.action
            entries = [Entry(ACTIONS[a], a, 2)]
            layer = ("school", "prep", "public", "market")[r]
            if layer not in exclude and help_card.action == a:
                entries.append(Entry(help_card.title, a, help_card.amount))
            if club and a == EXCHANGE:
                entries.append(Entry("Клуб обмена", LESSON, 1))
            if "network" not in exclude:
                for j, other in enumerate(batch):
                    if other.to == i:
                        entries.append(Entry(f"Нить от «{groups[j].name}»", other.action, 1))
            if "event" not in exclude and event.action == a:
                entries.append(Entry("Событие раунда", a, event.change))
            updated = list(scores[i])
            for entry in entries:
                updated[entry.stat] += entry.amount
            rows.append(Row(move, tuple(entries), scores[i], tuple(updated)))
        scores = [row.after for row in rows]
        old_club = club
        if "network" not in exclude and sum(m.action == EXCHANGE for m in batch) >= 2:
            club = True
        history.append(Stage(tuple(rows), old_club, club))
    return history


def current(history, seat):
    return history[-1].rows[seat].after if history else (0, 0, 0)


def compare(groups, seed, moves):
    """Пять исключений и четыре локации с одними и теми же действиями."""
    def totals(roster, exclude=()):
        match = simulate(roster, seed, moves, exclude)
        return tuple(outcome(g, current(match, i)).on_goal for i, g in enumerate(roster))
    base = totals(groups)
    changes = {}
    for key in ("school", "prep", "public", "market", "network", "event"):
        without = totals(groups, {key})
        changes[key] = tuple(real - alt for real, alt in zip(base, without))
    # У других групп при переносе места меняется только местная поддержка.
    # Поскольку Нить зависит лишь от действия, перенос всех трёх разом
    # эквивалентен трём отдельным переносам при фиксированных ходах.
    places = [totals([replace(g, place=p) for g in groups]) for p in range(len(PLACES))]
    return changes, places


# Отдельный пример для первого знакомства. Его открытие не меняет живую партию.
EXAMPLE = (
    Group("Орбита", 0, 0, 0),
    Group("Маяк", 2, 2, 5),
    Group("Волна", 3, 1, 4),
)
EXAMPLE_SEED = 2026
EXAMPLE_MOVES = (
    (Move(1, 1), Move(2, 2), Move(2, 0)),
    (Move(2, 1), Move(0, 0), Move(0, 1)),
    (Move(1, 2), Move(0, 2), Move(2, 1)),
    (Move(0, 2), Move(2, 0), Move(2, 1)),
)

