# Заказы

## Как получать заказы

| Задача | Метод |
|---|---|
| все заказы кабинета, с фильтрами и `pageToken` | `POST /v1/businesses/{businessId}/orders` ⭐ |
| один заказ / список по магазину | `GET /v2/campaigns/{campaignId}/orders` и `.../orders/{orderId}` — **устарели**, переезжать на метод кабинета |
| детальная финансовая раскладка по заказам | `POST /v2/campaigns/{campaignId}/stats/orders` (см. [19-stats.md](19-stats.md)) |
| события в реальном времени | API-уведомления ([05-notifications.md](05-notifications.md)) |

Инкрементальная выгрузка — по фильтрам времени обновления (`updatedAtFrom` / `updatedAtTo`),
а не по курсору. Тестовые заказы приходят только при `fake=true`.

## Статусы

`status`: `PLACING`, `RESERVED`, `UNPAID`, `PROCESSING`, `DELIVERY`, `PICKUP`, `DELIVERED`,
`CANCELLED`, `PENDING`, `PARTIALLY_RETURNED`, `RETURNED`, `UNKNOWN`.

Рабочие подстатусы `PROCESSING`: `STARTED` → `PACKAGING` → `READY_TO_SHIP` → `SHIPPED`.
Типовые причины отмены: `SHOP_FAILED`, `USER_CHANGED_MIND`, `USER_REFUSED_DELIVERY`,
`USER_UNREACHABLE`, `PROCESSING_EXPIRED`.

⚠️ Полный список подстатусов — больше сотни значений и он растёт. Обрабатывать известные,
для незнакомых иметь значение по умолчанию и не падать.

Смена статуса: `PUT /v2/campaigns/{campaignId}/orders/{orderId}/status` (один заказ) или
`POST /v2/campaigns/{campaignId}/orders/status-update` (пачкой).

## Сборка заказа (FBS / DBS / Экспресс)

1. `PUT .../orders/{orderId}/boxes` — распределение товаров по коробкам, там же коды маркировки.
2. `PUT .../orders/{orderId}/identifiers` — коды маркировки единиц товара (DBS),
   проверка — `POST .../orders/{orderId}/identifiers/status`.
3. Статус `PROCESSING` + `READY_TO_SHIP`, затем `SHIPPED`.
4. Ярлыки — `order-labels` (см. ниже) или пачкой через
   `POST /v2/reports/documents/labels/generate`.

Экспресс: подтверждение выдачи кодом — `PUT .../orders/{orderId}/verifyEac`.
DBS: трек-номер — `POST .../orders/{orderId}/delivery/track`, перенос даты —
`PUT .../orders/{orderId}/delivery/date`, продление хранения — `.../delivery/storage-limit`.
LaaS: заказ с внешней площадки создаётся через `POST /v1/campaigns/{campaignId}/orders/create`,
предварительно выбрав вариант доставки в `POST /v1/campaigns/{campaignId}/delivery-options`.

Внешний идентификатор заказа (`POST .../orders/{orderId}/external-id`) печатается на ярлыке
и в листе сборки — удобно связывать с собственной учётной системой.

<!-- AUTO:BEGIN section=orders -->
## Заказы (orders)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `finance-and-accounting`, `communication`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/campaigns/{campaignId}/orders/create` | `createOrder` | Создание заказа | LaaS | 10 000 запросов в час |
| `POST` | `/v1/campaigns/{campaignId}/orders/update` | `updateOrder` | Изменение заказа | LaaS | 10 000 запросов в час |
| `POST` | `/v1/campaigns/{campaignId}/orders/update-options` | `getOrderUpdateOptions` | Получение временных интервалов для изменения заказа | LaaS | 10 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/status-update` | `updateOrderStatuses` | Изменение статусов нескольких заказов | FBS, Экспресс, DBS, LaaS | 10 000 заказов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/boxes` | `setOrderBoxLayout` | Подготовка заказа | FBS, Экспресс, DBS | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/cancellation/accept` | `acceptOrderCancellation` | Отмена заказа покупателем | DBS | 500 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/deliverDigitalGoods` | `provideOrderDigitalCodes` | Передача ключей цифровых товаров | DBS | 10 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/external-id` | `updateExternalOrderId` | Передача внешнего идентификатора заказа | FBS, Экспресс, DBS | 1 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/identifiers` | `provideOrderItemIdentifiers` | Передача кодов маркировки единиц товара | DBS | 10 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/identifiers/status` | `getOrderIdentifiersStatus` | Статусы проверки кодов маркировки | FBS, Экспресс, LaaS | 1 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/items` | `updateOrderItems` | Удаление товаров из заказа или уменьшение их числа | DBS | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/status` | `updateOrderStatus` | Изменение статуса одного заказа | FBS, Экспресс, DBS, LaaS | 10 000 запросов в час |
| `POST` | `/v1/businesses/{businessId}/orders` | `getBusinessOrders` | Информация о заказах в кабинете ⚠️ **deprecated** | все | 10 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders` | `getOrders` | Информация о заказах в магазине ⚠️ **deprecated** | все | 10 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}` | `getOrder` | Информация об одном заказе в магазине ⚠️ **deprecated** | все | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/shipments/{shipmentId}/boxes` | `setOrderShipmentBoxes` | Передача количества грузовых мест в заказе ⚠️ **deprecated** | DBS | 10 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/orders/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=order-delivery -->
## Доставка заказа (order-delivery)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/buyer` | `getOrderBuyerInfo` | Информация о покупателе — физическом лице | DBS | 3 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/date` | `setOrderDeliveryDate` | Изменение даты доставки заказа | DBS | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/storage-limit` | `updateOrderStorageLimit` | Продление срока хранения заказа | DBS | 10 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/track` | `setOrderDeliveryTrackCode` | Передача трек‑номера посылки | DBS | 10 000 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/orders/{orderId}/verifyEac` | `verifyOrderEac` | Передача кода подтверждения | Экспресс | 10 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/order-delivery/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=order-labels -->
## Ярлыки-наклейки (order-labels)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/labels` | `generateOrderLabels` | Готовые ярлыки‑наклейки на все коробки в одном заказе | FBS, Экспресс, DBS | 10 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/labels/data` | `getOrderLabelsData` | Данные для самостоятельного изготовления ярлыков | FBS, Экспресс, DBS | 10 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/delivery/shipments/{shipmentId}/boxes/{boxId}/label` | `generateOrderLabel` | Готовый ярлык‑наклейка для коробки в заказе | FBS, Экспресс, DBS | 10 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/order-labels/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=order-business-information -->
## Покупатели (order-business-information)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/business-buyer` | `getOrderBusinessBuyerInfo` | Информация о покупателе — юридическом лице | FBY, FBS, Экспресс, DBS | 3 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/documents` | `getOrderBusinessDocumentsInfo` | Информация о документах | FBY, FBS, Экспресс, DBS | 3 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/order-business-information/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=delivery-options -->
## Варианты доставки (delivery-options, LaaS)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/campaigns/{campaignId}/delivery-options` | `getDeliveryOptions` | Получение доступных вариантов доставки заказов | LaaS | 1 000 запросов в минуту |
| `POST` | `/v1/campaigns/{campaignId}/return-delivery-options` | `getReturnDeliveryOptions` | Получение подходящих для возврата пунктов выдачи | LaaS | 5 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/delivery-options/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=delivery-services -->
## Службы доставки (delivery-services)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `pricing`, `pricing:read-only`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `promotion`, `promotion:read-only`, `finance-and-accounting`, `communication`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/delivery/services` | `getDeliveryServices` | Справочник служб доставки | FBS, Экспресс, DBS | 5 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/delivery-services/<operationId>`
<!-- AUTO:END -->

