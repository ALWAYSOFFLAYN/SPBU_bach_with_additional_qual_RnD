"""Переходы между экранами одной партии на общем устройстве."""
from dataclasses import dataclass, field
import secrets

from engine import (DEFAULT, EXAMPLE, EXAMPLE_MOVES, EXAMPLE_SEED, Group, Move,
                    simulate, validate_move)


def new_seed():
    return 100000 + secrets.randbelow(900000)


def roster(data):
    groups = []
    for i in range(3):
        name = " ".join(data[f"name{i}"].split())
        if not name or any(ord(c) < 32 or 0x202a <= ord(c) <= 0x202e for c in name):
            raise ValueError("Укажите читаемое название каждой группы.")
        g = Group(name, int(data[f"place{i}"]), int(data[f"field{i}"]), int(data[f"goal{i}"]))
        groups.append(g)
    if len({g.name.casefold() for g in groups}) != 3:
        raise ValueError("Названия трёх групп должны различаться.")
    code = data["seed"].strip()
    if not code.isascii() or not code.isdecimal() or not (1 <= len(code) <= 8):
        raise ValueError("Введите код из 1–8 цифр.")
    return tuple(groups), int(code)


@dataclass
class Game:
    phase: str = "home"
    groups: tuple = DEFAULT
    seed: int = field(default_factory=new_seed)
    played: tuple = ()
    pending: tuple = ()

    @classmethod
    def example(cls):
        return cls("final", EXAMPLE, EXAMPLE_SEED, EXAMPLE_MOVES)

    def history(self):
        return simulate(self.groups, self.seed, self.played)

    def advance(self, data):
        command = data["cmd"]
        if command == "home":
            self.phase, self.groups, self.seed = "home", DEFAULT, new_seed()
            self.played, self.pending = (), ()
        elif self.phase == "home" and command == "setup":
            self.phase = "setup"
        elif self.phase == "setup" and command == "start":
            self.groups, self.seed = roster(data)
            self.phase = "brief"
        elif self.phase == "brief" and not self.played and command == "adjust":
            self.phase = "setup"
        elif self.phase in ("brief", "pass") and command == "turn":
            self.phase = "turn"
        elif self.phase == "turn" and command == "move":
            move = Move(int(data["action"]), int(data["to"]))
            validate_move(move, len(self.pending))
            self.pending += (move,)
            self.phase = "pass" if len(self.pending) < 3 else "reveal"
        elif self.phase == "reveal" and command == "reveal":
            self.played += (self.pending,)
            self.pending = ()
            self.phase = "report"
        elif self.phase == "report" and command == "next":
            self.phase = "final" if len(self.played) == 4 else "brief"
        elif self.phase == "final" and command in ("again", "edit"):
            self.played, self.pending = (), ()
            self.phase = "brief" if command == "again" else "setup"
        else:
            raise ValueError("Раунд уже изменился. Продолжайте с текущего экрана.")

