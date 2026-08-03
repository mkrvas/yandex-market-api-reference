# Товары: каталог, карточки, характеристики, категории

Каталог живёт на уровне **кабинета** (`businessId`), размещение товара — на уровне
**магазина** (`campaignId`). Один товар в каталоге = один `offerId` (ваш SKU), у него может
быть привязка к карточке Маркета (`marketSku`).

Ключевые вещи:

- `POST /v2/businesses/{businessId}/offer-mappings/update` — единая точка добавления и изменения
  товаров: категория, категорийные характеристики, основные характеристики, цены кабинета,
  привязка к карточке. Возвращает `results[].errors` / `results[].warnings` — **при наличии
  ошибок не применяется ничего** по всей пачке.
- `POST /v2/businesses/{businessId}/offer-mappings` — чтение каталога: по списку SKU, по фильтру
  или всё подряд (пагинация `pageToken`).
- Архив (`archive` / `unarchive`) скрывает товар с витрины во всех магазинах кабинета;
  перед архивацией товар нужно распродать или вывезти.
- Удаление из каталога (`offer-mappings/delete`) ≠ удаление из магазина
  (`campaigns/{campaignId}/offers/delete`). Товар не удалить из магазина, пока он лежит
  на складе Маркета.
- Категорийные характеристики берутся из `POST /v2/category/{categoryId}/parameters` —
  только для **листовой** категории; дерево категорий — `POST /v2/categories/tree`.
- `POST /v2/businesses/{businessId}/offer-cards` показывает состояние карточки: статус,
  процент заполненности, замечания — удобно для «качества контента».
- Скрытие товара (`hidden-offers`) — временное снятие с витрины в конкретном магазине,
  не путать с архивом кабинета.

SKU чувствителен к формату: `557722` и `0557722` — разные товары. Пробелы по краям
Маркет обрезает.

<!-- AUTO:BEGIN section=business-offer-mappings -->
## Товары в каталоге кабинета (offer-mappings)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/offer-mappings/barcodes/generate` | `generateOfferBarcodes` | Генерация штрихкодов | все | — |
| `POST` | `/v2/businesses/{businessId}/offer-mappings` | `getOfferMappings` | Информация о товарах в каталоге | все | — |
| `POST` | `/v2/businesses/{businessId}/offer-mappings/archive` | `addOffersToArchive` | Добавление товаров в архив | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/offer-mappings/delete` | `deleteOffers` | Удаление товаров из каталога | все | — |
| `POST` | `/v2/businesses/{businessId}/offer-mappings/unarchive` | `deleteOffersFromArchive` | Удаление товаров из архива | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/offer-mappings/update` | `updateOfferMappings` | Добавление товаров в каталог и изменение информации о них | все | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/business-offer-mappings/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=content -->
## Карточки и категорийные характеристики (content)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/offer-cards` | `getOfferCardsContentStatus` | Получение информации о заполненности карточек магазина | все | — |
| `POST` | `/v2/businesses/{businessId}/offer-cards/update` | `updateOfferContent` | Редактирование категорийных характеристик товара | все | — |
| `POST` | `/v2/category/{categoryId}/parameters` | `getCategoryContentParameters` | Списки характеристик товаров по категориям | все | 100 запросов в минуту |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/content/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=offers -->
## Товары в конкретном магазине (offers)

**Доступы Api-Key:** `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/offers/recommendations` | `getOfferRecommendations` | Рекомендации Маркета, касающиеся цен | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/campaigns/{campaignId}/offers` | `getCampaignOffers` | Информация о товарах, которые размещены в заданном магазине | все | — |
| `POST` | `/v2/campaigns/{campaignId}/offers/delete` | `deleteCampaignOffers` | Удаление товаров из ассортимента магазина | все | — |
| `POST` | `/v2/campaigns/{campaignId}/offers/update` | `updateCampaignOffers` | Изменение условий продажи товаров в магазине | все | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/offers/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=hidden-offers -->
## Скрытие товаров (hidden-offers)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/campaigns/{campaignId}/hidden-offers` | `getHiddenOffers` | Информация о скрытых вами товарах | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/campaigns/{campaignId}/hidden-offers` | `addHiddenOffers` | Скрытие товаров и настройки скрытия | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/campaigns/{campaignId}/hidden-offers/delete` | `deleteHiddenOffers` | Возобновление показа товаров | FBY, FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/hidden-offers/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=categories -->
## Категории Маркета (categories)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`, `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/categories/tree` | `getCategoriesTree` | Дерево категорий | все | — |
| `POST` | `/v2/categories/max-sale-quantum` | `getCategoriesMaxSaleQuantum` | Лимит на установку кванта продажи и минимального количества товаров в заказе ⚠️ **deprecated** | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/categories/<operationId>`
<!-- AUTO:END -->

