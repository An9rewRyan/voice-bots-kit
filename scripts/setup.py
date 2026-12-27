#!/usr/bin/env python3
"""Записывает ваши данные в data/owner.md и создаёт файлы с данными. Файлы из git не трогает.

  python3 scripts/setup.py --name Аня --city Казань --tz Europe/Moscow --topics "ИИ, Python"
  python3 scripts/setup.py --city Москва    поменять одно поле, остальное останется
  python3 scripts/setup.py --check          только проверить
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ["COMMON.md", "main.md", "manager.md", "fitness.md", "radar.md", "inbox.md"]
SECTIONS = ["Роль", "Записи", "Голосом", "Переспроси", "Не делай сам", "Расписание"]
REQUIRED = ["name", "city", "tz"]
FIELDS = {"name": "Имя", "city": "Город", "tz": "Часовой пояс", "topics": "Темы новостей"}
DATA = ["tasks.json", "workouts.json"]
TEXTS = {
    "done_log.md": "# Сделано\n",
    "ideas.md": "# Идеи\n",
    "my-rules.md": "# Мои правила\n\nОни главнее правил из набора и при обновлении не пропадают.\n\n## Для всех\n",
}


def read_owner() -> dict:
    path = ROOT / "data" / "owner.md"
    if not path.is_file():
        return {}
    pairs = (line[2:].split(":", 1) for line in path.read_text(encoding="utf-8").splitlines()
             if line.startswith("- ") and ":" in line)
    return {key.strip(): value.strip() for key, value in pairs}


def fill(values: dict) -> None:
    data = ROOT / "data"
    (data / "bots").mkdir(parents=True, exist_ok=True)
    owner = read_owner()
    owner.update({FIELDS[key]: value for key, value in values.items() if value})
    lines = [f"- {title}: {owner.get(title, '')}".rstrip() for title in FIELDS.values()]
    (data / "owner.md").write_text("# Хозяин\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    for name in DATA:
        if not (data / name).exists():
            (data / name).write_text("[]\n", encoding="utf-8")
    for name, start in TEXTS.items():
        if not (data / name).exists():
            (data / name).write_text(start, encoding="utf-8")


def check_bots(owner: dict) -> list:
    """Проверяет ботов, придуманных под хозяина: все разделы заполнены, команда записана."""
    problems = []
    data = ROOT / "data"
    team = (data / "team.md").read_text(encoding="utf-8") if (data / "team.md").is_file() else ""
    listed = set(re.findall(r"(?:rules|data/bots)/[\w-]+\.md", team))
    problems += [f"data/team.md: нет файла {path}" for path in sorted(listed) if not (ROOT / path).is_file()]
    if "rules/radar.md" in listed and not owner.get(FIELDS["topics"]):
        problems.append("data/owner.md: Радару нужны темы новостей")
    for path in sorted((data / "bots").glob("*.md")):
        name = f"data/bots/{path.name}"
        parts = re.split(r"^## (.+)$", path.read_text(encoding="utf-8"), flags=re.M)
        bodies = dict(zip((title.strip() for title in parts[1::2]), parts[2::2]))
        for title in SECTIONS:
            body = bodies.get(title, "").strip()
            if not body:
                problems.append(f"{name}: пуст раздел «{title}»")
            elif re.search(r"^<.+>$", body, flags=re.M):
                problems.append(f"{name}: в разделе «{title}» осталась заготовка")
        if name not in listed:
            problems.append(f"{name}: бота нет в data/team.md")
    return problems


def check() -> list:
    problems = [f"нет файла rules/{name}" for name in RULES if not (ROOT / "rules" / name).is_file()]
    owner = read_owner()
    problems += [f"data/owner.md: не заполнено «{title}»" for title in (FIELDS[key] for key in REQUIRED) if not owner.get(title)]
    problems += check_bots(owner)
    problems += [f"нет файла data/{name}" for name in TEXTS if not (ROOT / "data" / name).is_file()]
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
        fill({key: getattr(args, key) for key in FIELDS})
    problems = check()
    print(f"Папка: {ROOT}")
    for problem in problems:
        print("Проблема:", problem)
    print("Не готово" if problems else "Всё на месте")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
