# Остатки, склады, заявки на поставку

## Какой метод остатков брать

Развилка зависит от того, есть ли в кабинете **группы складов**:

| Ситуация | Чтение | Передача |
|---|---|---|
| в кабинете **нет** групп складов (обычный FBS/DBS/Экспресс) | `POST /v3/businesses/{businessId}/offers/stocks` | `POST /v3/businesses/{businessId}/offers/stocks/update` |
| в кабинете **есть** группы складов, а также FBY и LaaS | `POST /v2/campaigns/{campaignId}/offers/stocks` | `PUT /v2/campaigns/{campaignId}/offers/stocks` |

Версия v2 для FBY дополнительно отдаёт **оборачиваемость**. Обновление остатков применяется
не мгновенно — занимает до нескольких минут.

## Склады

- `POST /v3/businesses/{businessId}/warehouses` — склады кабинета, для каждого список моделей
  работы (FBS, DBS, Экспресс) и доступность API по каждой модели.
- `POST /v2/businesses/{businessId}/warehouses` — версия для кабинетов с группами складов
  (`GET`-вариант того же пути устарел).
- `GET /v2/warehouses` — справочник фулфилмент-складов Маркета (FBY).
- Отключение/включение склада или модели работы склада скрывает и возвращает товары
  **через 15 минут**.

## Заявки (FBY, LaaS)

`supply-requests` — поставки, вывоз и утилизация: сами заявки, товары в них и документы.
Доступ `supplies-management:read-only`. Штрихкоды для поставки —
`POST /v1/reports/documents/barcodes/generate` (см. [16-reports.md](16-reports.md)).

<!-- AUTO:BEGIN section=stocks -->
## Остатки (stocks)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/campaigns/{campaignId}/offers/stocks` | `getStocks` | Информация об остатках и оборачиваемости | все | 100 000 товаров в минуту |
| `PUT` | `/v2/campaigns/{campaignId}/offers/stocks` | `updateStocks` | Передача информации об остатках | FBS, Экспресс, DBS | 100 000 товаров в минуту |
| `POST` | `/v3/businesses/{businessId}/offers/stocks` | `getStocksOnPartnerWarehouses` | Информация об остатках | FBS, Экспресс, DBS | 500 запросов в минуту |
| `POST` | `/v3/businesses/{businessId}/offers/stocks/update` | `updateStocksOnPartnerWarehouses` | Передача информации об остатках | FBS, Экспресс, DBS | 50 запросов в минуту |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/stocks/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=warehouses -->
## Склады (warehouses)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/warehouses` | `getPagedWarehouses` | Список складов | FBS, Экспресс, DBS | 100 запросов в час |
| `GET` | `/v2/warehouses` | `getFulfillmentWarehouses` | Идентификаторы фулфилмент-складов Маркета | FBY, LaaS | 100 запросов в час |
| `POST` | `/v3/businesses/{businessId}/warehouse/models/status` | `updateWarehouseModelStatus` | Включение/выключение модели работы склада | FBS, Экспресс, DBS | 100 запросов в час |
| `POST` | `/v3/businesses/{businessId}/warehouses` | `getPartnerWarehouses` | Список складов | FBS, Экспресс, DBS | 100 запросов в час |
| `GET` | `/v2/businesses/{businessId}/warehouses` | `getWarehouses` | Список складов и групп складов ⚠️ **deprecated** | FBS, Экспресс, DBS | 100 запросов в минуту |
| `POST` | `/v2/campaigns/{campaignId}/warehouse/status` | `updateWarehouseStatus` | Изменение статуса склада ⚠️ **deprecated** | FBS, Экспресс, DBS | 100 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/warehouses/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=supply-requests -->
## Заявки на поставку, вывоз, утилизацию (supply-requests)

**Доступы Api-Key:** `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/campaigns/{campaignId}/supply-requests` | `getSupplyRequests` | Получение информации о заявках на поставку, вывоз и утилизацию | FBY, LaaS | 1 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/supply-requests/documents` | `getSupplyRequestDocuments` | Получение документов по заявке на поставку, вывоз или утилизацию | FBY, LaaS | 1 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/supply-requests/items` | `getSupplyRequestItems` | Получение товаров в заявке на поставку, вывоз или утилизацию | FBY, LaaS | 1 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/supply-requests/<operationId>`
<!-- AUTO:END -->

