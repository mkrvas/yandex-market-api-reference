# -*- coding: utf-8 -*-
"""Справочник не должен расходиться со снимком и сам с собой.

Ловит ровно те поломки, которые незаметны глазом: путь, которого нет в API,
метод, потерянный при ручной правке разделов, битая ссылка между файлами.
"""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = sorted((ROOT / "references").glob("*.md"))
SNAPSHOT = json.loads((ROOT / "data" / "methods.json").read_text(encoding="utf-8"))
METHODS = SNAPSHOT["methods"]
SPEC_PATHS = {m["path"] for m in METHODS}
SPEC_OPS = {m["operationId"] for m in METHODS}

ALL_MD = [ROOT / "SKILL.md", *REFERENCES]
PATH_RE = re.compile(r"/v[123]/[A-Za-z0-9{}/_\-\.]+")
TABLE_OP_RE = re.compile(r"^\| `(?:GET|POST|PUT|DELETE|PATCH)` \| `[^`]+` \| `([^`]+)` \|", re.M)
LOCAL_LINK_RE = re.compile(r"\]\((?!https?:)([^)#]+)")


def test_snapshot_not_empty():
    assert len(METHODS) > 100, "снимок подозрительно мал — сначала fetch_spec.py"


@pytest.mark.parametrize("path", ALL_MD, ids=lambda p: p.name)
def test_api_paths_exist_in_snapshot(path):
    """Каждый /vN/… путь в тексте должен существовать в Partner API."""
    unknown = set()
    for raw in PATH_RE.findall(path.read_text(encoding="utf-8")):
        candidate = raw.rstrip(".,;:)`")
        if candidate in SPEC_PATHS or "<" in candidate or candidate.endswith("/"):
            continue
        if "doc/ru" in candidate:          # кусок ссылки на документацию
            continue
        unknown.add(candidate)
    assert not unknown, "путей нет в снимке: %s" % sorted(unknown)


@pytest.mark.parametrize("path", REFERENCES, ids=lambda p: p.name)
def test_table_operation_ids_exist(path):
    unknown = set(TABLE_OP_RE.findall(path.read_text(encoding="utf-8"))) - SPEC_OPS
    assert not unknown, "operationId нет в снимке: %s" % sorted(unknown)


def test_every_method_is_documented():
    texts = "\n".join(p.read_text(encoding="utf-8") for p in REFERENCES)
    missing = sorted(op for op in SPEC_OPS if "`%s`" % op not in texts)
    assert not missing, "методы потерялись из справочника: %s" % missing


@pytest.mark.parametrize("path", ALL_MD, ids=lambda p: p.name)
def test_local_links_resolve(path):
    broken = [link for link in LOCAL_LINK_RE.findall(path.read_text(encoding="utf-8"))
              if not (path.parent / link).exists()]
    assert not broken, "битые ссылки: %s" % broken


def test_skill_frontmatter():
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert match, "нет YAML-фронтматтера"
    assert len(match.group(1)) <= 1024, "фронтматтер длиннее 1024 символов"
    meta = yaml.safe_load(match.group(1))
    assert meta["name"] == "ym-api" == ROOT.name
    assert re.fullmatch(r"[a-z0-9-]+", meta["name"])
    assert meta["description"].strip()


def test_mapping_covers_all_sections():
    cfg = yaml.safe_load((ROOT / "scripts" / "mapping.yaml").read_text(encoding="utf-8"))
    mapped = {s for f in cfg["files"] for s in f["sections"]}
    assert {m["section"] for m in METHODS} <= mapped
