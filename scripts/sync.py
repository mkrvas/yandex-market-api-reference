#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Локальная сверка скилла с GitHub: что приехало, что наболело локально.

Скилл в ~/.claude/skills/ym-api — это рабочая копия репозитория
github.com/mkrvas/yandex-market-api-reference. Ночной workflow обновляет справочник
на GitHub, здесь он не меняется сам по себе.

    python3 scripts/sync.py           # показать, насколько отстали, ничего не менять
    python3 scripts/sync.py --pull    # подтянуть (только fast-forward)

Локальные правки скрипт не трогает: при грязном дереве --pull откажется работать
и покажет, что именно изменено.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True,
                            encoding="utf-8", cwd=ROOT)
    if check and result.returncode != 0:
        raise SystemExit("git %s: %s" % (" ".join(args), (result.stderr or "").strip()))
    return (result.stdout or "").strip()


def snapshot_age():
    path = ROOT / "data" / "methods.json"
    if not path.exists():
        return None, None
    data = json.loads(path.read_text(encoding="utf-8"))
    stamp = (data.get("source") or {}).get("spec_commit_date")
    count = len(data.get("methods", []))
    if not stamp:
        return None, count
    when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - when).days, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pull", action="store_true", help="подтянуть изменения (fast-forward)")
    args = parser.parse_args()

    if not (ROOT / ".git").exists():
        raise SystemExit("это не git-репозиторий: %s" % ROOT)

    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    git("fetch", "--quiet", "origin", branch)

    behind, ahead = git("rev-list", "--left-right", "--count",
                        "origin/%s...HEAD" % branch).split()
    dirty = git("status", "--porcelain")
    days, count = snapshot_age()

    print("Ветка: %s" % branch)
    print("Отстаём от origin: %s коммит(ов), опережаем: %s" % (behind, ahead))
    if count:
        print("Снимок: %d методов%s" % (count, "" if days is None else ", спека от коммита %d дн. назад" % days))
    if dirty:
        print("\nЛокальные изменения:")
        for line in dirty.splitlines():
            print("  %s" % line)

    if int(behind):
        print("\nЧто приехало:")
        print(git("log", "--oneline", "--no-decorate", "HEAD..origin/%s" % branch))

    if not args.pull:
        if int(behind):
            print("\nПодтянуть: python3 scripts/sync.py --pull")
        return 0

    if not int(behind):
        print("\nУже актуально.")
        return 0
    if dirty:
        print("\nЕсть незакоммиченные правки — pull отменён. "
              "Закоммить или откати их, потом повтори.")
        return 1

    print()
    print(git("pull", "--ff-only", "origin", branch))
    days, count = snapshot_age()
    print("Готово. Снимок: %d методов." % (count or 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
