#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Снимок Partner API Яндекс Маркета: OpenAPI-спека + страницы документации → data/methods.json.

Два официальных источника:
  1. github.com/yandex-market/yandex-market-partner-api — пути, методы, operationId,
     заголовки, модели работы (теги fby/fbs/dbs/express/laas), пометки deprecated;
  2. yandex.ru/dev/market/partner-api/doc/ru/... .md — лимиты и доступы Api-Key,
     которых в спецификации нет.

Политика all-or-nothing: файлы в data/ переписываются только после того, как успешно
скачаны и спека, и все страницы методов. Частичный снимок не сохраняется никогда —
иначе генератор молча вычистит из справочника методы, которые просто не докачались.

Использование:
    python3 scripts/fetch_spec.py                 # полный снимок
    python3 scripts/fetch_spec.py --no-docs       # только спека (лимиты/доступы прежние)
    python3 scripts/fetch_spec.py --jobs 4        # мягче к документации
"""
import argparse
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAPPING = ROOT / "scripts" / "mapping.yaml"
UA = "ym-api-reference-bot (+https://github.com/mkrvas/yandex-market-api-reference)"
MODEL_TAGS = ("fby", "fbs", "dbs", "express", "laas")

LIMIT_RE = re.compile(r"\*\*⚙️ Лимит:\*\* *(.+?)</div>")
SCOPE_RE = re.compile(r"^\s*\* ([a-z0-9\-]+(?::read-only)?) —", re.M)


def log(msg):
    print(msg, flush=True)


def get(url, tries=4, timeout=90):
    """GET с ретраями. Возвращает bytes; None — если ресурс отдал 404."""
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            last = exc
        except Exception as exc:  # сеть, таймаут, обрыв
            last = exc
        time.sleep(2 ** attempt)
    raise RuntimeError("не скачалось после %d попыток: %s (%s)" % (tries, url, last))


def load_mapping():
    return yaml.safe_load(MAPPING.read_text(encoding="utf-8"))


def fetch_spec(source):
    """Скачивает zip репозитория со спекой и разбирает его в памяти.

    В памяти — намеренно: путь `openapi/paths/v2_campaigns_campaignId_first-mile_...yaml`
    вылезает за лимит 260 символов на Windows и распаковка на диск падает.
    """
    url = source["spec_zip"].format(branch=source["spec_branch"])
    log("Спека: %s" % url)
    blob = get(url)
    zf = zipfile.ZipFile(io.BytesIO(blob))

    root_name = next(n for n in zf.namelist() if n.endswith("openapi/openapi.yaml"))
    prefix = root_name[: -len("openapi.yaml")]
    root = yaml.safe_load(zf.read(root_name).decode("utf-8"))

    servers = [s.get("url") for s in root.get("servers", [])]
    methods = []
    for path, item in root["paths"].items():
        if "$ref" in item:
            ref = os.path.normpath(os.path.join(prefix, item["$ref"])).replace("\\", "/")
            item = yaml.safe_load(zf.read(ref).decode("utf-8"))
        for http_method, op in item.items():
            if http_method not in ("get", "post", "put", "patch", "delete"):
                continue
            tags = op.get("tags", [])
            sections = [t for t in tags if t not in MODEL_TAGS]
            if len(sections) != 1:
                raise RuntimeError(
                    "у %s ожидался ровно один функциональный тег, получено %s"
                    % (op.get("operationId"), sections))
            methods.append({
                "operationId": op.get("operationId"),
                "section": sections[0],
                "method": http_method.upper(),
                "path": path,
                "summary": (op.get("summary") or "").strip(),
                "deprecated": bool(op.get("deprecated", False)),
                "models": [m for m in MODEL_TAGS if m in tags],
                "limit": None,
                "scopes": [],
                "doc_url": None,
            })
    methods.sort(key=lambda m: (m["section"], m["path"], m["method"]))
    log("  методов в спеке: %d, разделов: %d"
        % (len(methods), len({m["section"] for m in methods})))
    return methods, servers


def spec_commit(source):
    url = source["spec_commits_api"].format(repo=source["spec_repo"],
                                            branch=source["spec_branch"])
    try:
        data = json.loads(get(url, tries=2, timeout=30).decode("utf-8"))
        return {"sha": data.get("sha"), "date": data.get("commit", {}).get("committer", {}).get("date")}
    except Exception as exc:  # без sha снимок остаётся валидным
        log("  ! sha коммита спеки не получен: %s" % exc)
        return {"sha": None, "date": None}


def parse_doc_page(text):
    """Достаёт из markdown-страницы метода лимит и список доступов Api-Key."""
    limit = None
    match = LIMIT_RE.search(text)
    if match:
        limit = re.sub(r"\s+", " ", match.group(1)).strip()
    scopes = []
    for scope in SCOPE_RE.findall(text):
        if scope.startswith("all-methods") or scope in scopes:
            continue
        scopes.append(scope)
    return limit, scopes


def fetch_doc(method, source):
    """Скачивает страницу метода: сначала /reference/, при 404 — /api/."""
    for key, url_key in (("reference", "doc_page"), ("api", "doc_page_fallback")):
        url = source[url_key].format(section=method["section"],
                                     operation_id=method["operationId"])
        blob = get(url)
        if blob is None:
            continue
        limit, scopes = parse_doc_page(blob.decode("utf-8"))
        return limit, scopes, url[:-3], key
    raise RuntimeError("страница метода не найдена ни в /reference/, ни в /api/: %s/%s"
                       % (method["section"], method["operationId"]))


def fetch_docs(methods, source, jobs):
    log("Документация: %d страниц методов" % len(methods))
    fallbacks = []

    def one(method):
        limit, scopes, doc_url, where = fetch_doc(method, source)
        return method, limit, scopes, doc_url, where

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for method, limit, scopes, doc_url, where in pool.map(one, methods):
            method["limit"] = limit
            method["scopes"] = scopes
            method["doc_url"] = doc_url
            if where != "reference":
                fallbacks.append(method["operationId"])
    with_limit = sum(1 for m in methods if m["limit"])
    log("  лимит найден у %d методов, доступы у %d"
        % (with_limit, sum(1 for m in methods if m["scopes"])))
    if fallbacks:
        log("  страницы только в /api/: %s" % ", ".join(sorted(fallbacks)))
    return methods


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data", help="каталог снимка (по умолчанию data)")
    parser.add_argument("--jobs", type=int, default=8, help="параллельных скачиваний доки")
    parser.add_argument("--no-docs", action="store_true",
                        help="не ходить в документацию: лимиты и доступы берутся из прошлого снимка")
    args = parser.parse_args()

    cfg = load_mapping()
    source = cfg["source"]
    out_dir = ROOT / args.out
    methods_path = out_dir / "methods.json"

    methods, servers = fetch_spec(source)

    if args.no_docs:
        if not methods_path.exists():
            log("ОШИБКА: --no-docs без готового снимка — лимиты брать неоткуда")
            return 1
        previous = {m["operationId"]: m for m in json.loads(methods_path.read_text(encoding="utf-8"))["methods"]}
        for method in methods:
            old = previous.get(method["operationId"])
            if old:
                method["limit"] = old.get("limit")
                method["scopes"] = old.get("scopes", [])
                method["doc_url"] = old.get("doc_url")
        log("  лимиты и доступы взяты из прошлого снимка")
    else:
        fetch_docs(methods, source, args.jobs)

    commit = spec_commit(source)
    snapshot = {
        "source": {
            "spec_repo": source["spec_repo"],
            "spec_branch": source["spec_branch"],
            "spec_commit": commit["sha"],
            "spec_commit_date": commit["date"],
            "servers": servers,
        },
        "methods": methods,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    methods_path.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=1, sort_keys=False) + "\n",
        encoding="utf-8")
    log("Записан снимок: %s (%d методов)" % (methods_path.relative_to(ROOT), len(methods)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
