# -*- coding: utf-8 -*-
"""Генератор обязан переписывать только автозоны и ничего больше."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import generate_tables  # noqa: E402

HANDWRITTEN_TOP = "# Заказы\n\nРукописное вступление, которое генератор не имеет права трогать.\n\n"
HANDWRITTEN_BOTTOM = "\n## Нюансы\n\nРукописный хвост с примером `/v2/campaigns/{campaignId}/orders`.\n"

SNAPSHOT = {
    "source": {"spec_repo": "yandex-market/yandex-market-partner-api", "spec_branch": "main",
               "spec_commit": "abc123", "spec_commit_date": "2026-08-01T00:00:00Z", "servers": []},
    "methods": [
        {"operationId": "getOrders", "section": "orders", "method": "POST",
         "path": "/v1/businesses/{businessId}/orders", "summary": "Информация о заказах",
         "deprecated": False, "models": ["fby", "fbs", "dbs", "express", "laas"],
         "limit": "10 000 запросов в час", "scopes": ["inventory-and-order-processing"],
         "doc_url": "https://example.test/getOrders"},
        {"operationId": "getOrderOld", "section": "orders", "method": "GET",
         "path": "/v2/campaigns/{campaignId}/orders", "summary": "Старый список",
         "deprecated": True, "models": ["dbs"], "limit": None, "scopes": [],
         "doc_url": "https://example.test/getOrderOld"},
    ],
}

MAPPING = {
    "section_title": {"orders": "Заказы (orders)"},
    "files": [{"path": "references/13-orders.md", "sections": ["orders"]}],
}


@pytest.fixture()
def repo(tmp_path, monkeypatch):
    (tmp_path / "references").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "scripts").mkdir()
    (tmp_path / "references" / "13-orders.md").write_text(
        HANDWRITTEN_TOP + "<!-- AUTO:BEGIN section=orders -->\nстарая таблица\n<!-- AUTO:END -->\n"
        + HANDWRITTEN_BOTTOM, encoding="utf-8")
    (tmp_path / "data" / "methods.json").write_text(
        json.dumps(SNAPSHOT, ensure_ascii=False), encoding="utf-8")
    import yaml
    (tmp_path / "scripts" / "mapping.yaml").write_text(
        yaml.safe_dump(MAPPING, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(generate_tables, "ROOT", tmp_path)
    monkeypatch.setattr(generate_tables, "MAPPING", tmp_path / "scripts" / "mapping.yaml")
    monkeypatch.setattr(generate_tables, "SNAPSHOT", tmp_path / "data" / "methods.json")
    return tmp_path


def run(argv=()):
    sys.argv = ["generate_tables.py", *argv]
    return generate_tables.main()


def test_handwritten_text_untouched(repo):
    assert run() == 0
    text = (repo / "references" / "13-orders.md").read_text(encoding="utf-8")
    assert text.startswith(HANDWRITTEN_TOP)
    assert text.endswith(HANDWRITTEN_BOTTOM)
    assert "старая таблица" not in text


def test_table_content(repo):
    run()
    text = (repo / "references" / "13-orders.md").read_text(encoding="utf-8")
    assert "| `POST` | `/v1/businesses/{businessId}/orders` | `getOrders` |" in text
    assert "10 000 запросов в час" in text
    assert "все" in text                     # метод во всех пяти моделях
    assert "⚠️ **deprecated**" in text        # устаревший помечен
    assert "**Доступы Api-Key:** `inventory-and-order-processing`" in text
    # устаревшие уезжают в конец таблицы
    assert text.index("getOrders") < text.index("getOrderOld")


def test_idempotent(repo):
    run()
    first = (repo / "references" / "13-orders.md").read_text(encoding="utf-8")
    run()
    assert (repo / "references" / "13-orders.md").read_text(encoding="utf-8") == first
    assert run(["--check"]) == 0


def test_check_detects_drift(repo):
    run()
    snapshot = json.loads((repo / "data" / "methods.json").read_text(encoding="utf-8"))
    snapshot["methods"][0]["limit"] = "5 000 запросов в час"
    (repo / "data" / "methods.json").write_text(json.dumps(snapshot, ensure_ascii=False),
                                                encoding="utf-8")
    assert run(["--check"]) == 1


def test_new_section_in_spec_is_fatal(repo):
    snapshot = json.loads((repo / "data" / "methods.json").read_text(encoding="utf-8"))
    snapshot["methods"].append(dict(snapshot["methods"][0], operationId="newThing",
                                    section="brand-new-family"))
    (repo / "data" / "methods.json").write_text(json.dumps(snapshot, ensure_ascii=False),
                                                encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        run()
    assert "brand-new-family" in str(exc.value)


def test_missing_zone_is_fatal(repo):
    (repo / "references" / "13-orders.md").write_text("совсем без маркеров", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        run()
    assert "AUTO" in str(exc.value)
