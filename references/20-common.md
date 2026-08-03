# Справочники и служебные методы

С чего начинается любая интеграция:

1. `POST /v2/auth/token` — что за токен: кабинет, доступы, срок. Первый вызов при отладке доступов.
2. `GET /v2/campaigns` — все магазины токена: `campaignId`, `businessId`, модель работы
   и `apiAvailability`. Отсюда берутся оба идентификатора.
3. `GET /v2/campaigns/{campaignId}` и `.../settings` — детали магазина и его настройки,
   `POST /v2/businesses/{businessId}/settings` — настройки кабинета.

Прочее:

- `regions` — геобаза Маркета: поиск региона по имени, карточка региона, дочерние регионы,
  список кодов стран. Нужны при работе с доставкой и географией продаж.
- `outlets` / `outlet-licenses` — точки продаж DBS и лицензии к ним (например, алкоголь).
- `logistic-points` — пункты выдачи Маркета (ПВЗ). Документация рекомендует обновлять
  справочник **раз в сутки**.
- `delivery-services` — справочник служб доставки.
- `operations` — статусы запущенных асинхронных операций по их идентификаторам
  (не путать с отчётами: у отчётов свой `reportId` и свой метод).

<!-- AUTO:BEGIN section=auth -->
## Токен (auth)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/auth/token` | `getAuthTokenInfo` | Получение информации о токене авторизации | все | 100 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/auth/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=businesses -->
## Кабинет (businesses)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/settings` | `getBusinessSettings` | Настройки кабинета | все | 100 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/businesses/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=campaigns -->
## Магазины (campaigns)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/campaigns` | `getCampaigns` | Список магазинов пользователя | все | 1 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}` | `getCampaign` | Информация о магазине | все | 5 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/settings` | `getCampaignSettings` | Настройки магазина | все | 1 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/campaigns/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=regions -->
## Регионы (regions)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/regions` | `searchRegionsByName` | Поиск регионов по их имени | все | 50 000 регионов в час |
| `POST` | `/v2/regions/countries` | `getRegionsCodes` | Список допустимых кодов стран | все | 100 запросов в час |
| `GET` | `/v2/regions/{regionId}` | `searchRegionsById` | Информация о регионе | все | 10 000 запросов в час |
| `GET` | `/v2/regions/{regionId}/children` | `searchRegionChildren` | Информация о дочерних регионах | все | 1 000 дочерних регионов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/regions/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=outlets -->
## Точки продаж (outlets)

**Доступы Api-Key:** `settings-management`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/campaigns/{campaignId}/outlets` | `getOutlets` | Информация о нескольких точках продаж | DBS | 100 000 точек продаж в час |
| `POST` | `/v2/campaigns/{campaignId}/outlets` | `createOutlet` | Создание точки продаж | DBS | — |
| `DELETE` | `/v2/campaigns/{campaignId}/outlets/{outletId}` | `deleteOutlet` | Удаление точки продаж | DBS | — |
| `GET` | `/v2/campaigns/{campaignId}/outlets/{outletId}` | `getOutlet` | Информация об одной точке продаж | DBS | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/outlets/{outletId}` | `updateOutlet` | Изменение информации о точке продаж | DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/outlets/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=outlet-licenses -->
## Лицензии точек продаж (outlet-licenses)

**Доступы Api-Key:** `settings-management`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `DELETE` | `/v2/campaigns/{campaignId}/outlets/licenses` | `deleteOutletLicenses` | Удаление лицензий для точек продаж | DBS | 100 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/outlets/licenses` | `getOutletLicenses` | Информация о лицензиях для точек продаж | DBS | 100 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/outlets/licenses` | `updateOutletLicenses` | Создание и изменение лицензий для точек продаж | DBS | 100 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/outlet-licenses/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=logistic-points -->
## Пункты выдачи Маркета (logistic-points)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/logistics-points` | `getLogisticPoints` | Получение точек ПВЗ Маркета | LaaS | 10 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/logistic-points/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=operations -->
## Статусы асинхронных операций (operations)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/operations` | `getOperations` | Получение статусов операций | LaaS | 1 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/operations/<operationId>`
<!-- AUTO:END -->

