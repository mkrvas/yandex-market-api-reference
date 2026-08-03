# Цены, карантин и тарифы

Две модели цен: **единые цены кабинета** (`businesses/{businessId}/offer-prices`) и
**магазинные цены** (`campaigns/{campaignId}/offer-prices`) — вторые актуальны, только если
в кабинете включены уникальные цены по магазинам.

- Установка цен — `.../offer-prices/updates` (кабинет или магазин).
- Чтение — POST-версии методов (`.../offer-prices`), с пагинацией `pageToken`.
  `GET /v2/campaigns/{campaignId}/offer-prices` устарел.
- `POST /v2/businesses/{businessId}/offers/recommendations` — рекомендации Маркета по цене:
  порог привлекательной цены и оценка текущей цены.
- **Карантин по цене** (`price-quarantine`): если новая цена сильно отличается от прежней,
  Маркет прячет товар и ждёт подтверждения. Смотреть — `POST .../price-quarantine`,
  подтвердить — `POST .../price-quarantine/confirm`. Карантин бывает и на уровне кабинета,
  и на уровне магазина — проверять оба.
- `POST /v2/tariffs/calculate` — калькулятор стоимости услуг Маркета: считает комиссии и
  логистику для заданной цены/габаритов **до** продажи. Полезен для юнит-экономики,
  но это калькуляция, а не факт — фактические удержания берутся из отчётов и
  `POST /v2/campaigns/{campaignId}/stats/orders` (см. [19-stats.md](19-stats.md)).

<!-- AUTO:BEGIN section=prices -->
## Цены (prices)

**Доступы Api-Key:** `pricing`, `pricing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/offer-prices` | `getDefaultPrices` | Просмотр цен на указанные товары во всех магазинах | все | — |
| `POST` | `/v2/businesses/{businessId}/offer-prices/updates` | `updateBusinessPrices` | Установка цен на товары для всех магазинов | все | 10 000 товаров в минуту |
| `POST` | `/v2/campaigns/{campaignId}/offer-prices` | `getPricesByOfferIds` | Просмотр цен на указанные товары в конкретном магазине | все | — |
| `POST` | `/v2/campaigns/{campaignId}/offer-prices/updates` | `updatePrices` | Установка цен на товары в конкретном магазине | все | 10 000 товаров в минуту |
| `GET` | `/v2/campaigns/{campaignId}/offer-prices` | `getPrices` | Список цен ⚠️ **deprecated** | FBY, FBS, Экспресс, DBS | 150 000 товаров в минуту |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/prices/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=price-quarantine -->
## Карантин по цене (price-quarantine)

**Доступы Api-Key:** `pricing`, `pricing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/price-quarantine` | `getBusinessQuarantineOffers` | Список товаров, находящихся в карантине по цене в кабинете | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/price-quarantine/confirm` | `confirmBusinessPrices` | Удаление товара из карантина по цене в кабинете | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/campaigns/{campaignId}/price-quarantine` | `getCampaignQuarantineOffers` | Список товаров, находящихся в карантине по цене в магазине | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/campaigns/{campaignId}/price-quarantine/confirm` | `confirmCampaignPrices` | Удаление товара из карантина по цене в магазине | FBY, FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/price-quarantine/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=tariffs -->
## Тарифы (tariffs)

**Доступы Api-Key:** `pricing`, `pricing:read-only`, `finance-and-accounting`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/tariffs/calculate` | `calculateTariffs` | Калькулятор стоимости услуг | FBY, FBS, Экспресс, DBS | 100 запросов в минуту |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/tariffs/<operationId>`
<!-- AUTO:END -->

