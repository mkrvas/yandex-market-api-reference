#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дифф снимка data/methods.json (git HEAD vs рабочая копия) → markdown для тела PR.

Отвечает на вопрос «что у Яндекса поменялось за ночь»: появились и пропали методы,
переехали лимиты и доступы, сменились поддерживаемые модели, что объявили устаревшим.

Использование:
    python3 scripts/check_drift.py > pr_body.md
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "data" / "methods.json"
REPO_PATH = "data/methods.json"

MODEL_NAME = {"fby": "FBY", "fbs": "FBS", "dbs": "DBS", "express": "Экспресс", "laas": "LaaS"}


def head_snapshot():
    result = subprocess.run(["git", "show", "HEAD:%s" % REPO_PATH],
                            capture_output=True, cwd=ROOT)
    if result.returncode != 0:
        return None
    return json.loads(result.stdout.decode("utf-8"))


def index(snapshot):
    return {m["operationId"]: m for m in snapshot["methods"]}


def models(method):
    return ", ".join(MODEL_NAME[m] for m in ("fby", "fbs", "express", "dbs", "laas")
                     if m in method["models"]) or "—"


def line(method):
    return "`%s %s` (`%s`) — %s" % (method["method"], method["path"],
                                    method["operationId"], method["summary"])


def main():
    if not SNAPSHOT.exists():
        print("Снимок отсутствует — сначала запусти `python3 scripts/fetch_spec.py`.")
        return 1

    current = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    previous = head_snapshot()
    out = []

    if previous is None:
        out.append("Первый снимок Partner API: **%d методов** в %d разделах."
                   % (len(current["methods"]), len({m["section"] for m in current["methods"]})))
        print("\n".join(out))
        return 0

    old, new = index(previous), index(current)
    added = [new[k] for k in sorted(set(new) - set(old))]
    removed = [old[k] for k in sorted(set(old) - set(new))]

    changes = {"limit": [], "scopes": [], "models": [], "deprecated": [], "path": [], "summary": []}
    for key in sorted(set(old) & set(new)):
        before, after = old[key], new[key]
        if before.get("limit") != after.get("limit"):
            changes["limit"].append((after, before.get("limit") or "—", after.get("limit") or "—"))
        if before.get("scopes") != after.get("scopes"):
            changes["scopes"].append((after, ", ".join(before.get("scopes") or []) or "—",
                                      ", ".join(after.get("scopes") or []) or "—"))
        if before.get("models") != after.get("models"):
            changes["models"].append((after, models(before), models(after)))
        if before.get("deprecated") != after.get("deprecated"):
            changes["deprecated"].append((after, str(before["deprecated"]), str(after["deprecated"])))
        if (before["path"], before["method"]) != (after["path"], after["method"]):
            changes["path"].append((after, "%s %s" % (before["method"], before["path"]),
                                    "%s %s" % (after["method"], after["path"])))
        if before.get("summary") != after.get("summary"):
            changes["summary"].append((after, before.get("summary"), after.get("summary")))

    total = len(added) + len(removed) + sum(len(v) for v in changes.values())
    old_commit = (previous.get("source") or {}).get("spec_commit")
    new_commit = (current.get("source") or {}).get("spec_commit")

    out.append("## Что изменилось в Partner API")
    out.append("")
    out.append("Методов в снимке: **%d** (было %d). Изменений: **%d**."
               % (len(current["methods"]), len(previous["methods"]), total))
    if new_commit and new_commit != old_commit:
        out.append("")
        out.append("Коммит спецификации: `%s` → `%s`" % ((old_commit or "—")[:12], new_commit[:12]))

    if added:
        out.append("")
        out.append("### Новые методы (%d)" % len(added))
        for method in added:
            out.append("- %s — раздел `%s`, модели: %s" % (line(method), method["section"], models(method)))

    if removed:
        out.append("")
        out.append("### Исчезли из спецификации (%d)" % len(removed))
        out.append("")
        out.append("⚠️ Проверь рукописные разделы: на эти методы могут ссылаться пояснения вне автозон.")
        for method in removed:
            out.append("- %s — был в разделе `%s`" % (line(method), method["section"]))

    titles = {
        "deprecated": "Сменился признак deprecated",
        "path": "Сменился путь или HTTP-метод",
        "limit": "Изменились лимиты",
        "scopes": "Изменились доступы Api-Key",
        "models": "Изменились поддерживаемые модели",
        "summary": "Изменились заголовки",
    }
    for key in ("deprecated", "path", "limit", "scopes", "models", "summary"):
        rows = changes[key]
        if not rows:
            continue
        out.append("")
        out.append("### %s (%d)" % (titles[key], len(rows)))
        for method, before, after in rows:
            out.append("- `%s`: %s → **%s**" % (method["operationId"], before, after))

    if total == 0:
        out.append("")
        out.append("Состав методов не изменился — правки только в самом снимке (порядок, метаданные).")

    out.append("")
    out.append("---")
    out.append("")
    out.append("Источники: спека `%s@%s`, страницы документации Яндекса. "
               "Автозоны в `references/*.md` перегенерированы, рукописный текст не тронут."
               % (current["source"]["spec_repo"], current["source"]["spec_branch"]))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
