"""Одна партия за общим устройством. Только завершённые раунды попадают в журнал."""
from dataclasses import dataclass, field, replace
import json
import secrets

from engine import (DEFAULT, EXAMPLE, EXAMPLE_MOVES, EXAMPLE_SEED, Group, Move,
                    simulate, validate_move)
from program import FORK, TOTAL


def new_seed():
    return 100000 + secrets.randbelow(900000)


def roster(data):
    groups = []
    for i in range(3):
        name = " ".join(data[f"name{i}"].split())
        if not name or not name.isprintable():
            raise ValueError("Укажите читаемое название каждой группы.")
        g = Group(name, int(data[f"place{i}"]), int(data[f"field{i}"]), int(data[f"goal{i}"]))
        groups.append(g)
    if len({g.name.casefold() for g in groups}) != 3:
        raise ValueError("Названия трёх групп должны различаться.")
    code = data["seed"].strip()
    if not code.isascii() or not code.isdecimal() or not 1 <= len(code) <= 8:
        raise ValueError("Введите код из 1–8 цифр.")
    return tuple(groups), int(code)


@dataclass
class Game:
    phase: str = "home"
    groups: tuple = DEFAULT
    seed: int = field(default_factory=new_seed)
    played: tuple = ()
    pending: tuple = ()
    initial: tuple = DEFAULT
    demo: bool = False

    @classmethod
    def example(cls):
        return cls("final", EXAMPLE, EXAMPLE_SEED, EXAMPLE_MOVES, initial=EXAMPLE)

    def history(self):
        return simulate(self.groups, self.seed, self.played)

    def save(self):
        """На общем устройстве в файл могут попадать только открытые всем ходы."""
        state = {
            "version": 2, "seed": self.seed, "demo": self.demo,
            "initial": [[g.name, g.place, g.field, g.goal] for g in self.initial],
            "goals": [g.goal for g in self.groups], "moves": self.played,
            "choose_path": self.phase == "fork",
        }
        return json.dumps(state, ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def load(cls, raw):
        """Проверить структуру и пересчитать очки по решениям из файла."""
        try:
            data = json.loads(raw)
            def num(n):
                return type(n) is int
            if (data["version"] != 2 or not num(data["seed"]) or not 0 <= data["seed"] < 10**8
                    or type(data["demo"]) is not bool or type(data["choose_path"]) is not bool
                    or len(data["initial"]) != 3 or len(data["goals"]) != 3
                    or not isinstance(data["moves"], list) or len(data["moves"]) > TOTAL):
                raise ValueError
            initial = []
            for name, place, subject, goal in data["initial"]:
                if (not isinstance(name,str) or not all(map(num,(place,subject,goal)))
                        or not name.isprintable() or name != " ".join(name.split())):
                    raise ValueError
                initial.append(Group(name, place, subject, goal))
            if len({g.name.casefold() for g in initial}) != 3 or not all(map(num,data["goals"])):
                raise ValueError
            groups = tuple(replace(g,goal=k) for g,k in zip(initial,data["goals"]))
            played = tuple(tuple(Move(a,to) for a,to in row) for row in data["moves"])
            if any(not num(m.action) or not num(m.to) for row in played for m in row):
                raise ValueError
            if (len(played) < FORK and (tuple(initial) != groups or data["demo"])
                    or data["choose_path"] and len(played) != FORK):
                raise ValueError
            phase = "final" if len(played) == TOTAL else "fork" if data["choose_path"] else "brief"
            game = cls(phase,groups,data["seed"],played,initial=tuple(initial),demo=data["demo"])
            game.history()
            return game
        except (ValueError, KeyError, TypeError, RecursionError, IndexError):
            raise ValueError("Этот файл не подходит. Выберите сохранение СВЯЗАНО 2.0 в формате JSON.") from None

    def advance(self, data):
        command = data["cmd"]
        if command == "home":
            self.phase, self.groups, self.seed = "home", DEFAULT, new_seed()
            self.initial, self.demo, self.played, self.pending = DEFAULT, False, (), ()
        elif self.phase == "home" and command == "setup":
            self.phase = "setup"
        elif self.phase == "home" and command == "resume":
            loaded = self.load(data["saved"])
            self.groups, self.initial, self.seed = loaded.groups, loaded.initial, loaded.seed
            self.phase, self.played, self.demo = loaded.phase, loaded.played, loaded.demo
            self.pending = ()
        elif self.phase == "home" and command == "demo":
            self.groups = self.initial = EXAMPLE
            self.seed, self.played = EXAMPLE_SEED, EXAMPLE_MOVES[:FORK]
            self.demo, self.phase = True, "fork"
        elif self.phase == "setup" and command == "start":
            self.groups, self.seed = roster(data)
            self.initial = self.groups
            self.phase = "brief"
        elif self.phase == "brief" and not self.played and command == "adjust":
            self.phase = "setup"
        elif self.phase == "fork" and command == "paths":
            self.groups = tuple(replace(g, goal=int(data[f"path{i}"])) for i,g in enumerate(self.groups))
            self.phase = "brief"
        elif self.phase == "brief" and len(self.played) == FORK and command == "refork":
            self.phase = "fork"
        elif self.phase in ("brief","pass") and command == "turn":
            self.phase = "turn"
        elif self.phase == "turn" and command == "move":
            move = Move(int(data["action"]), int(data["to"]))
            validate_move(move, len(self.pending))
            self.pending += (move,)
            self.phase = "pass" if len(self.pending) < 3 else "reveal"
        elif self.phase == "reveal" and command == "reveal":
            self.played += (self.pending,)
            self.pending = ()
            self.phase = {FORK: "fork", TOTAL: "final"}.get(len(self.played), "brief")
        elif self.phase == "final" and command in ("again","edit","from_fork"):
            self.pending = ()
            if command == "from_fork":
                self.played, self.phase = self.played[:FORK], "fork"
            else:
                self.groups, self.played, self.demo = self.initial, (), False
                self.phase = "brief" if command == "again" else "setup"
        else:
            raise ValueError("Раунд изменился. Продолжайте с текущего экрана.")

