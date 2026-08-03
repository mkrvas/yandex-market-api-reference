# -*- coding: utf-8 -*-
"""Парсеры снимка: страница метода и разбор OpenAPI-спеки из zip."""
import io
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fetch_spec  # noqa: E402

DOC_PAGE = """
# Информация о нескольких точках продаж

  **Метод доступен для модели [DBS](https://yandex.ru/dev/market/partner-api/doc/ru/overview/dbs.md).**

  {% cut "**Если вы используете API-Key-токен, для вызова метода необходим один из доступов**" %}

  * settings-management — [Настройка магазинов](https://example.test/settings-management.md)
  * all-methods — Полное управление кабинетом
  * all-methods:read-only — Просмотр всех данных

  {% endcut %}

  Возвращает список точек продаж магазина.

  |<div style="text-align: left;">**⚙️ Лимит:** 100 000 точек продаж в час</div>|
  |-|
"""

DOC_PAGE_NO_LIMIT = """
# Метод без лимита

  * finance-and-accounting — [Просмотр финансовой информации](https://example.test/finance.md)
  * all-methods — Полное управление кабинетом
"""


def test_parse_doc_page():
    limit, scopes = fetch_spec.parse_doc_page(DOC_PAGE)
    assert limit == "100 000 точек продаж в час"
    assert scopes == ["settings-management"]          # all-methods отбрасывается


def test_parse_doc_page_without_limit():
    limit, scopes = fetch_spec.parse_doc_page(DOC_PAGE_NO_LIMIT)
    assert limit is None
    assert scopes == ["finance-and-accounting"]


def make_zip(paths_yaml, root_yaml):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("repo-main/openapi/openapi.yaml", yaml.safe_dump(root_yaml, allow_unicode=True))
        for name, body in paths_yaml.items():
            zf.writestr("repo-main/openapi/paths/%s" % name, yaml.safe_dump(body, allow_unicode=True))
    return buf.getvalue()


ROOT_SPEC = {
    "servers": [{"url": "https://api.partner.market.yandex.ru"}],
    "paths": {
        "/v2/campaigns/{campaignId}/orders": {"$ref": "paths/orders.yaml"},
        "/v2/auth/token": {
            "post": {"operationId": "getAuthTokenInfo", "summary": "Токен",
                     "tags": ["dbs", "fbs", "auth"]},
        },
    },
}
ORDERS_PATH = {
    "get": {"operationId": "getOrders", "summary": "Заказы", "tags": ["dbs", "orders"],
            "deprecated": True},
}


def test_fetch_spec_reads_refs(monkeypatch):
    blob = make_zip({"orders.yaml": ORDERS_PATH}, ROOT_SPEC)
    monkeypatch.setattr(fetch_spec, "get", lambda *a, **k: blob)
    methods, servers = fetch_spec.fetch_spec({"spec_zip": "http://x/{branch}", "spec_branch": "main"})

    assert servers == ["https://api.partner.market.yandex.ru"]
    by_id = {m["operationId"]: m for m in methods}
    assert by_id["getOrders"]["section"] == "orders"        # модельные теги отброшены
    assert by_id["getOrders"]["models"] == ["dbs"]
    assert by_id["getOrders"]["deprecated"] is True
    assert by_id["getOrders"]["method"] == "GET"
    assert by_id["getAuthTokenInfo"]["section"] == "auth"
    assert by_id["getAuthTokenInfo"]["models"] == ["fbs", "dbs"]


def test_two_functional_tags_is_fatal(monkeypatch):
    broken = {"get": {"operationId": "weird", "summary": "?", "tags": ["orders", "reports"]}}
    blob = make_zip({"orders.yaml": broken},
                    {"servers": [], "paths": {"/v2/x": {"$ref": "paths/orders.yaml"}}})
    monkeypatch.setattr(fetch_spec, "get", lambda *a, **k: blob)
    with pytest.raises(RuntimeError, match="функциональный тег"):
        fetch_spec.fetch_spec({"spec_zip": "http://x/{branch}", "spec_branch": "main"})
