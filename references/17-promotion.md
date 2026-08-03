# Продвижение: буст продаж и акции

## Буст продаж (ставки)

Оплата за продажи: вы назначаете ставку в промилле от цены, Маркет поднимает товар в выдаче.

- `PUT /v2/businesses/{businessId}/bids` — включить буст и назначить ставки на товары.
  При первом вызове Маркет создаёт единую кампанию буста для кабинета.
- `PUT /v2/campaigns/{campaignId}/bids` — то же для отдельного магазина.
- `POST /v2/businesses/{businessId}/bids/info` — какие ставки стоят. Возвращает **только** те,
  что установлены через API; ставки из интерфейса кабинета сюда не попадают.
- `POST /v2/businesses/{businessId}/bids/recommendations` — рекомендованные ставки под
  желаемую долю показов.

Факт расходов на буст — не здесь, а в отчётах `boost-consolidated` (буст продаж) и
`shows-boost` (буст показов); в разбивке по заказу — комиссия `AUCTION_PROMOTION`
в `POST /v2/campaigns/{campaignId}/stats/orders`.

## Акции

`promos` — акции **Маркета** (собственные акции продавца через API не возвращаются).

- `POST /v2/businesses/{businessId}/promos` — список акций, в которых участвуете или можете участвовать.
- `.../promos/offers` — товары акции с их ценами и порогами (`maxPromoPrice`).
- `.../promos/offers/update` / `.../promos/offers/delete` — добавить/убрать товары.
  Изменения применяются **в течение 4–6 часов**, факт применения — по параметру `processing`
  в ответе `.../promos/offers`.

<!-- AUTO:BEGIN section=bids -->
## Ставки и буст продаж (bids)

**Доступы Api-Key:** `pricing`, `promotion`, `pricing:read-only`, `promotion:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `PUT` | `/v2/businesses/{businessId}/bids` | `putBidsForBusiness` | Включение буста продаж и установка ставок | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/bids/info` | `getBidsInfoForBusiness` | Информация об установленных ставках | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/bids/recommendations` | `getBidsRecommendations` | Рекомендованные ставки для заданных товаров | FBY, FBS, Экспресс, DBS | — |
| `PUT` | `/v2/campaigns/{campaignId}/bids` | `putBidsForCampaign` | Включение буста продаж и установка ставок для магазина | FBY, FBS, Экспресс, DBS | 1 000 запросов в минуту |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/bids/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=promos -->
## Акции (promos)

**Доступы Api-Key:** `pricing`, `pricing:read-only`, `promotion`, `promotion:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/promos` | `getPromos` | Получение списка акций | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/promos/offers` | `getPromoOffers` | Получение списка товаров, которые участвуют или могут участвовать в акции | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/promos/offers/delete` | `deletePromoOffers` | Удаление товаров из акции | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/promos/offers/update` | `updatePromoOffers` | Добавление товаров в акцию или изменение их цен | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/promos/<operationId>`
<!-- AUTO:END -->

## Сноска по ссылкам

Страница метода `putBidsForCampaign` в разделе `reference/` **отсутствует** (404) — она лежит
по адресу `https://yandex.ru/dev/market/partner-api/doc/ru/api/bids/putBidsForCampaign`.
У остальных 164 методов шаблон `.../reference/<section>/<operationId>` работает
(проверено 3 августа 2026).

