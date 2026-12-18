"""Собрать один автономный файл с читаемым исходным кодом и ресурсами в конце."""
import ast
import base64
from pathlib import Path
import sys

from main import ASSET_TYPES, asset

HERE = Path(__file__).resolve().parent
MODULES = ("content", "program", "engine", "game", "views", "main")


def source(name):
    """В итоговом файле определения уже расположены в порядке зависимостей."""
    code = (HERE / f"{name}.py").read_text(encoding="utf-8")
    lines = code.splitlines(keepends=True)
    for node in ast.parse(code).body:
        if isinstance(node, ast.ImportFrom) and node.module in MODULES:
            for i in range(node.lineno - 1, node.end_lineno):
                lines[i] = ""
    return "".join(lines).strip()


def build(path):
    if path.resolve() in {(HERE / f"{name}.py").resolve() for name in (*MODULES, "build_portable")}:
        raise ValueError("Укажите другой путь для сборки.")
    pieces = ["# -*- coding: utf-8 -*-",
              "# СВЯЗАНО 2.0 · Python 3.9+ · Для запуска откройте этот файл в Python.",
              "# Исходный код расположен до раздела EMBEDDED с графикой и шрифтами."]
    for name in MODULES:
        pieces.extend(["", "# " + name + ".py", source(name)])
    before, last = "\n".join(pieces).rsplit('if __name__ == "__main__":', 1)
    before = before.replace("EMBEDDED = {}", "# Ресурсы объявлены в конце файла.")
    # Ресурсы записаны как данные. Содержимое не распаковывается на диск.
    with path.open("w", encoding="utf-8", newline="\n") as out:
        out.write(before + "EMBEDDED = {\n")
        for name in ASSET_TYPES:
            encoded = base64.b64encode(asset(name)).decode("ascii")
            out.write(f"    {name!r}: (\n")
            for pos in range(0, len(encoded), 120):
                out.write(f"        b'{encoded[pos:pos+120]}'\n")
            out.write("    ),\n")
        out.write('}\n\nif __name__ == "__main__":' + last + "\n")
    print(path)


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "Svyazano2.py")

