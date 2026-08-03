---
name: ym-api
description: >
  Справочник по Яндекс Маркет Partner API (api.partner.market.yandex.ru) для продавцов —
  авторизация Api-Key и доступы, лимиты запросов, пагинация pageToken, ошибки, асинхронные
  отчёты, API-уведомления и все 165 методов по разделам: товары, цены, остатки, заказы,
  отгрузки FBS, возвраты, отчёты, буст и акции, отзывы и чаты, статистика, справочники.
  Используй когда нужно узнать путь/параметры/лимит метода Яндекс Маркета, разобраться
  с моделями FBY/FBS/DBS/Экспресс/LaaS или спроектировать интеграцию с Маркетом
  (в том числе расширение AutoReport на Яндекс Маркет).
---

# Яндекс Маркет Partner API — справочник

Глобальный скилл-энциклопедия по API Яндекс Маркета для продавцов.
Собран из **официальной OpenAPI-спецификации** (github.com/yandex-market/yandex-market-partner-api)
и документации `yandex.ru/dev/market/partner-api/doc/ru/`. Актуальность — 3 августа 2026.

## Когда использовать

- Нужен путь, параметры, доступ (scope) или лимит конкретного метода Маркета
- Проектируешь интеграцию с Маркетом (новый маркетплейс в AutoReport)
- Разбираешься, чем отличаются модели FBY / FBS / Экспресс / DBS / LaaS в контексте API
- Ловишь `420 Enhance Your Calm`, `423 Locked`, `apiAvailability != AVAILABLE`
- Нужны финансовые данные: платежи, стоимость услуг, реализация, комиссии по заказам
- Работаешь с проектом AutoReport — сначала [99-autoreport-mapping.md](references/99-autoreport-mapping.md)

## Навигация

### Общее

| Файл | Содержание |
|---|---|
| [00-overview.md](references/00-overview.md) | Хост, версии, Api-Key, доступы, businessId vs campaignId, модели работы, форматы |
| [01-limits.md](references/01-limits.md) | Глобальные / ресурсные / функциональные лимиты, заголовки `X-RateLimit-*`, 420 |
| [02-errors.md](references/02-errors.md) | Коды ошибок, формат `errors[]`, что ретраить, `apiAvailability` |
| [03-pagination.md](references/03-pagination.md) | `pageToken` / `limit`, устаревший `page` |
| [04-reports-async.md](references/04-reports-async.md) | Асинхронные отчёты: generate → `reportId` → `GET /v2/reports/info/{reportId}` |
| [05-notifications.md](references/05-notifications.md) | API-уведомления (push): типы событий, ответы, ретраи, IP Маркета |

### Разделы API

| Файл | Раздел |
|---|---|
| [10-products.md](references/10-products.md) | Товары в каталоге, карточки, характеристики, скрытие, категории |
| [11-prices.md](references/11-prices.md) | Цены кабинета и магазина, карантин по цене, калькулятор тарифов |
| [12-stocks-warehouses.md](references/12-stocks-warehouses.md) | Остатки, склады и группы складов, заявки на поставку (FBY/LaaS) |
| [13-orders.md](references/13-orders.md) | Заказы, статусы, коробки, маркировка, ярлыки, покупатели |
| [14-shipments.md](references/14-shipments.md) | Отгрузки и первая миля (FBS): акты, паллеты, перенос заказов |
| [15-returns.md](references/15-returns.md) | Невыкупы и возвраты, решения по возврату |
| [16-reports.md](references/16-reports.md) | ⭐ 27 отчётов и документов, включая все финансовые |
| [17-promotion.md](references/17-promotion.md) | Буст продаж (ставки) и акции |
| [18-communication.md](references/18-communication.md) | Отзывы, вопросы, чаты с покупателями, индекс качества |
| [19-stats.md](references/19-stats.md) | ⭐ Детальная статистика по заказам (комиссии, выплаты) и по товарам |
| [20-common.md](references/20-common.md) | Токен, кабинет, магазины, регионы, точки продаж, ПВЗ, операции |

### Проект AutoReport

| Файл | Содержание |
|---|---|
| [99-autoreport-mapping.md](references/99-autoreport-mapping.md) | Маппинг «метрика AutoReport → метод Яндекс Маркета» |

## Быстрый справочник

**Базовый URL:** `https://api.partner.market.yandex.ru`

**Авторизация:**
```http
Api-Key: ACMA:xxxxxxxx:xxxxxxxx
Content-Type: application/json
```

**Где взять ключ:** кабинет продавца → иконка аккаунта → Настройки → **API и модули** → Токены авторизации → «Создать новый токен». До 30 токенов на кабинет, срок действия — бессрочно.

**Версия в пути обязательна:** `/v1/`, `/v2/`, `/v3/` — версионируется каждый метод отдельно, `V2` заглавной буквой даст `404`.

**Идентификаторы:**
- `businessId` — кабинет (каталог, цены, остатки v3, отзывы, чаты)
- `campaignId` — магазин (заказы, отгрузки, точки продаж, статистика)
- Оба получаются через `GET /v2/campaigns`

**Лимиты:** не более **4 одновременных** запросов на campaignId/businessId; ресурсные лимиты — на странице каждого метода и в таблицах этого скилла; тело запроса ≤ **512 КБ**. Превышение → `420 Enhance Your Calm`.

**Таймаут запроса — 10 секунд, Keep-Alive не поддерживается.**

**Пагинация:** `limit` + `pageToken`, следующая страница — `paging.nextPageToken`. Параметр `page` устарел.

**Формат:** JSON, UTF-8. Отчёты — `FILE` (XLSX), `CSV` или `JSON` (ZIP).

## Критичные правила

**Не выдумывать.** Если метода нет в reference-файле — сказать: «не найдено в справочнике, проверь https://yandex.ru/dev/market/partner-api/doc/ru/». Все 165 методов сгенерированы из официальной спеки, отсебятины в таблицах нет.

**Модели работы важнее, чем кажется.** Один и тот же метод доступен не всем: `PUT /v2/campaigns/{campaignId}/orders/{orderId}/boxes` — только FBS/DBS/Экспресс, `POST /v2/reports/goods-turnover/generate` — только FBY. Колонка «Модели» есть в каждой таблице. Вызов «не своим» магазином → `400` с `Campaign type is not allowed`.

**Api-Key привязан к кабинету, OAuth — к сотруднику.** OAuth устарел, для новых интеграций только Api-Key с минимально нужными доступами.

**Ошибки бизнес-логики приходят и с HTTP 200** — в ответах пакетных методов (`results.errors`, `results.warnings`). При наличии ошибок изменения по ВСЕМ переданным товарам не применяются.

**Отчёты — только асинхронно:** `POST .../generate` → `reportId` → опрос `GET /v2/reports/info/{reportId}` до `status = DONE`. Структура готовых отчётов меняется без предупреждения — не завязываться жёстко на порядок колонок.

**Для любой интеграции читать:** `01-limits.md` + `02-errors.md`. Для отчётов — `04-reports-async.md`.

## Обновление справочника

Скилл — рабочая копия репозитория `github.com/mkrvas/yandex-market-api-reference`.
Таблицы методов генерируются из официальной OpenAPI-спеки и страниц документации,
ночной GitHub Action открывает PR, когда у Яндекса что-то поменялось.

| Команда | Что делает |
|---|---|
| `python3 scripts/sync.py` | показать, насколько локальная копия отстала от GitHub |
| `python3 scripts/sync.py --pull` | подтянуть обновления (fast-forward, при грязном дереве откажется) |
| `python3 scripts/fetch_spec.py` | снять свежий снимок вручную → `data/methods.json` |
| `python3 scripts/generate_tables.py` | перегенерировать автозоны в `references/*.md` |
| `python3 -m pytest tests -q` | тесты конвейера |

**Проверка свежести — обязательна при работе со скиллом.** Дата коммита спеки лежит
в `data/methods.json` → `source.spec_commit_date`. Если ей больше **30 дней** —
сказать пользователю: «справочник Маркета не синкался N дней, запусти
`python3 scripts/sync.py --pull`» — и только потом отвечать по таблицам.

Редактировать `references/*.md` внутри блоков `<!-- AUTO:BEGIN section=… -->` … `<!-- AUTO:END -->`
бесполезно: следующая генерация затрёт. Рукописные пояснения — только вне маркеров.

## Ссылки

- Документация: https://yandex.ru/dev/market/partner-api/doc/ru/
- Обзор методов: https://yandex.ru/dev/market/partner-api/doc/ru/overview/
- OpenAPI-спека: https://github.com/yandex-market/yandex-market-partner-api
- История обновлений: https://yandex.ru/dev/market/partner-api/doc/ru/changelog/all
- Индекс доки в markdown (для агентов): https://yandex.ru/dev/market/partner-api/doc/ru/llms.txt
- Кабинет продавца: https://partner.market.yandex.ru
- Справка Маркета для продавцов (бизнес-правила, тарифы): https://yandex.ru/support/marketplace/
