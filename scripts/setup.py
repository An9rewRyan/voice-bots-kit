#!/usr/bin/env python3
"""Подставляет ваши данные в правила и создаёт файлы с данными. Повторный запуск ничего не затирает.

  python3 scripts/setup.py --name Аня --city Казань --tz Europe/Moscow --topics "ИИ, Python"
  python3 scripts/setup.py --check      только проверить
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ["COMMON.md", "main.md", "manager.md", "fitness.md", "radar.md", "inbox.md"]
DATA = {"tasks.json": "examples/tasks.json", "workouts.json": "examples/workouts.json"}
TEXTS = {"done_log.md": "# Сделано\n", "ideas.md": "# Идеи\n"}


def fill(values: dict) -> None:
    for path in sorted((ROOT / "rules").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            if value:
                text = text.replace("{{" + key + "}}", value)
        path.write_text(text, encoding="utf-8")
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    for name, example in DATA.items():
        if not (data / name).exists():
            shutil.copy(ROOT / example, data / name)
    for name, start in TEXTS.items():
        if not (data / name).exists():
            (data / name).write_text(start, encoding="utf-8")


def check() -> list:
    problems = []
    for name in RULES:
        path = ROOT / "rules" / name
        if not path.is_file():
            problems.append(f"нет файла rules/{name}")
            continue
        for left in sorted(set(re.findall(r"\{\{.+?\}\}", path.read_text(encoding="utf-8")))):
            problems.append(f"rules/{name}: не заполнено {left}")
    for name in DATA:
        path = ROOT / "data" / name
        if not path.is_file():
            problems.append(f"нет файла data/{name}")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"data/{name}: повреждён JSON ({error})")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", help="как к вам обращаться")
    parser.add_argument("--city", help="город по умолчанию")
    parser.add_argument("--tz", help="часовой пояс, например Europe/Moscow")
    parser.add_argument("--topics", help="темы для новостей через запятую")
    parser.add_argument("--check", action="store_true", help="только проверить")
    args = parser.parse_args()
    if not args.check:
        fill({"ИМЯ": args.name, "ГОРОД": args.city, "ПОЯС": args.tz, "ТЕМЫ": args.topics})
    problems = check()
    print(f"Папка: {ROOT}")
    for problem in problems:
        print("Проблема:", problem)
    print("Не готово" if problems else "Всё на месте")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
