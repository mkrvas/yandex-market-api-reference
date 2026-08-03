#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Перегенерация таблиц методов в references/*.md из снимка data/methods.json.

Скрипт переписывает ТОЛЬКО текст между маркерами:

    <!-- AUTO:BEGIN section=orders -->
    ... сгенерированная таблица ...
    <!-- AUTO:END -->

Всё, что вне маркеров — рукописные объяснения, нюансы, маппинг под AutoReport —
для генератора физически недостижимо: он не разбирает файл, а вырезает зоны по регулярке.

Использование:
    python3 scripts/generate_tables.py            # перегенерировать
    python3 scripts/generate_tables.py --check    # только проверить (код 1 при расхождении)
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAPPING = ROOT / "scripts" / "mapping.yaml"
SNAPSHOT = ROOT / "data" / "methods.json"

MODEL_NAME = {"fby": "FBY", "fbs": "FBS", "dbs": "DBS", "express": "Экспресс", "laas": "LaaS"}
MODEL_ORDER = ["fby", "fbs", "express", "dbs", "laas"]
DOC_BASE = "https://yandex.ru/dev/market/partner-api/doc/ru"

ZONE_RE = re.compile(
    r"(?P<begin><!-- AUTO:BEGIN section=(?P<section>[a-z0-9\-]+) -->\n)"
    r"(?P<body>.*?)"
    r"(?P<end><!-- AUTO:END -->)",
    re.S)


def models_cell(method):
    names = [MODEL_NAME[m] for m in MODEL_ORDER if m in method["models"]]
    if len(names) == len(MODEL_ORDER):
        return "все"
    return ", ".join(names) if names else "—"


def scopes_line(methods):
    scopes = []
    for method in methods:
        for scope in method["scopes"]:
            if scope not in scopes:
                scopes.append(scope)
    return ", ".join("`%s`" % s for s in scopes) if scopes else "—"


def render(section, methods, titles):
    """Тело автозоны: заголовок, доступы, таблица методов, шаблон ссылки на доку."""
    if not methods:
        raise SystemExit("раздел %s есть в mapping.yaml, но в снимке нет его методов" % section)
    lines = ["## %s" % titles.get(section, section), ""]
    lines.append("**Доступы Api-Key:** %s" % scopes_line(methods))
    lines.append("")
    lines.append("| Метод | Путь | operationId | Что делает | Модели | Лимит |")
    lines.append("|---|---|---|---|---|---|")
    for method in sorted(methods, key=lambda m: (m["deprecated"], m["path"], m["method"])):
        summary = method["summary"] + (" ⚠️ **deprecated**" if method["deprecated"] else "")
        lines.append("| `%s` | `%s` | `%s` | %s | %s | %s |" % (
            method["method"], method["path"], method["operationId"],
            summary, models_cell(method), method["limit"] or "—"))
    lines.append("")
    lines.append("Страница метода в доке: `%s/reference/%s/<operationId>`" % (DOC_BASE, section))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="ничего не писать, вернуть 1 если справочник отстал от снимка")
    args = parser.parse_args()

    cfg = yaml.safe_load(MAPPING.read_text(encoding="utf-8"))
    titles = cfg["section_title"]
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))

    by_section = {}
    for method in snapshot["methods"]:
        by_section.setdefault(method["section"], []).append(method)

    mapped = [s for f in cfg["files"] for s in f["sections"]]
    duplicates = {s for s in mapped if mapped.count(s) > 1}
    if duplicates:
        raise SystemExit("разделы продублированы в mapping.yaml: %s" % ", ".join(sorted(duplicates)))

    unknown = sorted(set(by_section) - set(mapped))
    if unknown:
        raise SystemExit(
            "в спеке появились разделы, которых нет в mapping.yaml: %s\n"
            "Разложи их по reference-файлам руками и добавь заголовки в section_title."
            % ", ".join(unknown))

    missing_titles = sorted(s for s in mapped if s not in titles)
    if missing_titles:
        raise SystemExit("нет заголовков в section_title: %s" % ", ".join(missing_titles))

    changed, checked = [], 0
    for entry in cfg["files"]:
        path = ROOT / entry["path"]
        text = path.read_text(encoding="utf-8")
        zones = {m.group("section") for m in ZONE_RE.finditer(text)}
        expected = set(entry["sections"])
        if zones != expected:
            raise SystemExit(
                "%s: зоны AUTO не совпадают с mapping.yaml\n  в файле: %s\n  ожидалось: %s"
                % (entry["path"], sorted(zones), sorted(expected)))

        def replace(match):
            section = match.group("section")
            return match.group("begin") + render(section, by_section.get(section, []), titles) + match.group("end")

        new_text = ZONE_RE.sub(replace, text)
        checked += len(expected)
        if new_text != text:
            changed.append(entry["path"])
            if not args.check:
                path.write_text(new_text, encoding="utf-8")

    if args.check:
        if changed:
            print("Справочник отстал от снимка, перегенерируй: %s" % ", ".join(changed))
            return 1
        print("OK: %d автозон совпадают со снимком (%d методов)"
              % (checked, len(snapshot["methods"])))
        return 0

    print("Обновлено файлов: %d из %d (автозон: %d, методов: %d)"
          % (len(changed), len(cfg["files"]), checked, len(snapshot["methods"])))
    for path in changed:
        print("  %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
