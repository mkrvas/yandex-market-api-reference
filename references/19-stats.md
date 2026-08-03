# Статистика по заказам и товарам

## POST /v2/campaigns/{campaignId}/stats/orders — главный источник финансов по заказу

Возвращает заказы с товарами, ценами, скидками, **комиссиями**, **денежными переводами**
и **баллами**. Это самый детальный per-order разрез в Partner API — аналог финотчёта,
но в JSON и с задержкой (данные появляются позже, чем в `POST /v1/businesses/{businessId}/orders`).

- не более **200 заказов** в одном запросе, пагинация `pageToken`, `limit` ≤ 200;
- фильтры: `dateFrom`/`dateTo` (дата оформления) **или** `updateFrom`/`updateTo` (дата изменения) —
  вместе использовать нельзя; плюс `orders`, `statuses`, `hasCis`;
- лимит — 10 000 запросов в час.

### Комиссии (`commissions[].type`)

| Тип | Что это |
|---|---|
| `FEE` | размещение товара на Маркете (основная комиссия) |
| `AGENCY` | приём платежа покупателя (эквайринг) |
| `PAYMENT_TRANSFER` | перевод платежа покупателя |
| `LOYALTY_PARTICIPATION_FEE` | участие в программе лояльности и отзывы за баллы |
| `AUCTION_PROMOTION` | буст продаж с оплатой за продажи |
| `DELIVERY_TO_CUSTOMER` | доставка покупателю (FBY, FBS; для DBS/Экспресс — если возврат идёт логистикой Маркета) |
| `EXPRESS_DELIVERY_TO_CUSTOMER` | экспресс-доставка покупателю |
| `CROSSREGIONAL_DELIVERY` | доставка средней мили |
| `SORTING` | обработка заказа (FBS) |
| `INTAKE_SORTING` | организация забора заказов со склада продавца (FBS) |
| `RETURN_PROCESSING` | обработка заказов на складе (FBS) |
| `RETURNED_ORDERS_STORAGE` | хранение невыкупов и возвратов (FBS) |
| `FULFILLMENT_WITHDRAW` | вывоз со склада |
| `ILLIQUID_GOODS_SALE` | вознаграждение за продажу невывезенных товаров |
| `ITEM_BOOKING` | бронирование товара (Market Yandex Go) |
| `FULFILLMENT` | складская обработка — **не возвращается с 01.01.2024** |
| `INSTALLMENT` | рассрочка — **не возвращается с 24.02.2022** |

### Цены и скидки (`prices[].type`)

`BUYER` — цена с учётом скидок и купонов, `CASHBACK` — баллы Плюса, `MARKETPLACE` — купоны.
Значения включают НДС, точность — 2 знака.

### Переводы (`payments[]`)

`type`: `PAYMENT` — оплата, `REFUND` — возврат.
`source`: `BUYER` — деньгами, `MARKET_CESSION` — уступка задолженности покупателя
(устаревшие: `CASHBACK`, `MARKETPLACE`, `SPLIT`). Есть привязка к платёжному поручению
(`paymentOrder.id`, `paymentOrder.date`) — по нему сходится с отчётом по платежам.

### Баллы (`subsidies[]`)

`type`: `YANDEX_CASHBACK` — скидка по Яндекс Плюсу, `SUBSIDY` — скидка Маркета
(акции, промокоды, купоны), `DELIVERY` — скидка за доставку (DBS).
`operationType`: `ACCRUAL` — начисление, `DEDUCTION` — списание при невыкупе или возврате.

## POST /v2/campaigns/{campaignId}/stats/skus — отчёт по товарам

Подробности по размещённым товарам: остатки на складе, условия хранения и прочие
товарные атрибуты. Товарная витрина — здесь, деньги — в `stats/orders`.

<!-- AUTO:BEGIN section=orders-stats -->
## Детальная статистика по заказам (orders-stats)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/campaigns/{campaignId}/stats/orders` | `getOrdersStats` | Детальная информация по заказам | FBY, FBS, Экспресс, DBS | 10 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/orders-stats/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=goods-stats -->
## Отчёт по товарам (goods-stats)

**Доступы Api-Key:** `offers-and-cards-management`, `offers-and-cards-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/campaigns/{campaignId}/stats/skus` | `getGoodsStats` | Отчет по товарам | FBY, FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/goods-stats/<operationId>`
<!-- AUTO:END -->

