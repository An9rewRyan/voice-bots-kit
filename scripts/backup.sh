#!/usr/bin/env bash
# Копия правил и данных в ваш ПРИВАТНЫЙ репозиторий.
#   BACKUP_REPO=git@github.com:you/my-bots.git scripts/backup.sh
#   scripts/backup.sh --collect-only    собрать файлы в папку и ничего не отправлять
# Битый JSON и файлы с текстом, похожим на ключ, не копируются. Прошлая копия при этом остаётся.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${BACKUP_WORK:-$ROOT/data/.backup}"
STAGE="$WORK/staging"
CLONE="$WORK/repo"
SECRETS='(sk|xai|ghp|gho|xox[abp]|ntn|glpat)[-_][A-Za-z0-9_-]{16,}|github_pat_[A-Za-z0-9_]{20,}|AIza[A-Za-z0-9_-]{30,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}|[0-9]{8,10}:[A-Za-z0-9_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY'

problems=()
rm -rf "$STAGE"; mkdir -p "$STAGE"
while IFS= read -r src; do
  rel="${src#"$ROOT"/}"
  if [ ! -s "$src" ]; then problems+=("файл пуст: $rel"); continue; fi
  case "$src" in *.json)
    if ! python3 -I -c 'import json,sys; json.load(open(sys.argv[1], encoding="utf-8"))' "$src" 2>/dev/null; then
      problems+=("повреждён JSON: $rel"); continue
    fi;;
  esac
  if grep -qE -e "$SECRETS" "$src"; then problems+=("похоже на ключ, файл пропущен: $rel"); continue; fi
  mkdir -p "$STAGE/$(dirname "$rel")"; cp "$src" "$STAGE/$rel"
done < <(find "$ROOT/rules" "$ROOT/routines" "$ROOT/data" -type f \( -name '*.md' -o -name '*.json' \) -not -path "$WORK/*" | sort)

count=$(find "$STAGE" -type f | wc -l | tr -d ' ')
report() {
  if [ ${#problems[@]} -gt 0 ]; then printf 'Проблема: %s\n' "${problems[@]}"; exit 1; fi
}

if [ "${1:-}" = "--collect-only" ]; then
  echo "Собрано файлов: $count, отправки не было"; report; exit 0
fi

: "${BACKUP_REPO:?Укажите приватный репозиторий в BACKUP_REPO}"
export GIT_TERMINAL_PROMPT=0
if [ ! -d "$CLONE/.git" ]; then
  git clone -q "$BACKUP_REPO" "$CLONE" 2>/dev/null || { echo "Проблема: не удалось скачать репозиторий"; exit 1; }
fi
cd "$CLONE"
git checkout -q -B main
if git ls-remote --exit-code --heads origin main >/dev/null 2>&1; then
  git fetch -q origin main && git reset -q --hard origin/main
fi
cp -R "$STAGE/." "$CLONE/"
git add -A
if git diff --cached --quiet; then echo "Копия: изменений нет"; report; exit 0; fi
changed=$(git diff --cached --name-only | wc -l | tr -d ' ')
git -c user.name="bots backup" -c user.email="bots-backup@localhost" commit -q -m "Копия за $(date +%F)"
git push -q origin main || { echo "Проблема: репозиторий не принял копию"; exit 1; }
echo "Копия: обновлено файлов $changed"
report
