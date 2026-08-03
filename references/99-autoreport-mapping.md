# AutoReport → Яндекс Маркет: маппинг метрик

Черновик соответствий для расширения AutoReport на Маркет. Слева — поля
`wb_state.metrics_daily` (см. `models_wb_pipeline.py`), справа — откуда взять то же самое
у Маркета. Это карта, а не готовый ETL: точные имена колонок в отчётах меняются без
предупреждения, сверять на странице метода перед реализацией.

## Идентификаторы и структура

| WB | Яндекс Маркет |
|---|---|
| кабинет продавца (один токен) | **кабинет** `businessId` (Api-Key привязан к нему) |
| — | **магазин** `campaignId` — внутри кабинета их несколько, у каждого своя модель работы |
| `nm_id` (артикул WB) | `marketSku` (карточка Маркета) и `offerId` — ваш SKU в каталоге |
| `barcode` / `tech_size` | штрихкоды генерируются методом `offer-mappings/barcodes/generate` |
| склад WB | склад кабинета (`v3 .../warehouses`) или фулфилмент-склад Маркета (`GET /v2/warehouses`) |

В терминах мультимагазинов AutoReport: **полка данных = `campaignId`**, все финансовые
и заказные методы магазинные. Каталог, цены, остатки v3, отзывы и чаты — общие на `businessId`,
их нельзя разложить по полкам без фильтра по магазину.

## Метрики

| Поле `metrics_daily` | Источник в Маркете | Комментарий |
|---|---|---|
| `orders_qty`, `orders_sum` | `POST /v1/businesses/{businessId}/orders` (фильтры по дате) или отчёт `united-orders` | у Маркета цены включают НДС |
| `orders_cancelled_qty` | те же методы, `status = CANCELLED` | причина — в `substatus` |
| `sales_qty` | заказы в статусе `DELIVERED` | «выкуп» = доставлен и не возвращён |
| `sales_sum` / `retail_amount` (с СПП) | `prices[].type = BUYER` в `POST /v2/campaigns/{campaignId}/stats/orders` | цена, которую заплатил покупатель, со всеми скидками |
| `sales_seller_sum` / `revenue_seller` (без СПП) | `payments[]` (`PAYMENT` − `REFUND`) в `stats/orders`, сверка — отчёт `united-netting` | у Маркета аналог «СПП» — субсидии, см. ниже |
| `spp_amount` | `subsidies[]`: `YANDEX_CASHBACK` (Плюс), `SUBSIDY` (акции/промокоды/купоны), `DELIVERY` (DBS) + `prices[].type` `CASHBACK` / `MARKETPLACE` | `operationType`: `ACCRUAL` — начислено, `DEDUCTION` — списано при возврате |
| `for_pay` | сумма переводов `payments[]` с типом `PAYMENT` источника `BUYER` | привязка к платёжке — `paymentOrder.id/date` |
| `commission` | `commissions[]`: `FEE` + `LOYALTY_PARTICIPATION_FEE` | «чистая» комиссия за размещение |
| `acquiring` | `commissions[]`: `AGENCY` + `PAYMENT_TRANSFER` | приём и перевод платежа покупателя |
| `logistics` | `commissions[]`: `DELIVERY_TO_CUSTOMER`, `EXPRESS_DELIVERY_TO_CUSTOMER`, `CROSSREGIONAL_DELIVERY`, `SORTING`, `INTAKE_SORTING`, `RETURN_PROCESSING` | набор зависит от модели: FBY/FBS/DBS дают разные типы |
| `storage_cost` | отчёт `united-marketplace-services` (услуги хранения), для возвратов — комиссия `RETURNED_ORDERS_STORAGE` | per-nm разбивки хранения в `stats/orders` нет |
| `ads_spend` | отчёты `boost-consolidated` (буст продаж), `shows-boost` (буст показов), `shelf-statistics` (полки), `banners-statistics` (баннеры и пуши), `marketing-detalization` (счёт маркетинга); per-order — комиссия `AUCTION_PROMOTION` | единого «рекламного API» с кампаниями, как в WB, нет |
| `penalty` | прямого аналога нет; удержания и штрафы искать в `united-marketplace-services` и закрывающих документах | плюс `ratings/quality/details` — заказы, испортившие индекс качества |
| `returns_qty`, `returns_sum` | `GET /v2/campaigns/{campaignId}/returns` + отчёт `united-returns` | `ReturnType`: `UNREDEEMED` (невыкуп) vs `RETURN` |
| `buyout_pct` | считается на своей стороне: доставленные / (заказанные − отменённые) | у Маркета готовой метрики нет |
| `profit`, `margin_pct`, `roi_pct`, `drr_pct` | считаются у нас, как и для WB | себестоимость — своя, `cost_price_storage` |
| остатки | `POST /v3/businesses/{businessId}/offers/stocks` (склады продавца) / `POST /v2/campaigns/{campaignId}/offers/stocks` (FBY, LaaS, группы складов) + отчёт `stocks-on-warehouses` | оборачиваемость FBY — в v2-методе и отчёте `goods-turnover` |
| воронка (показы, клики, CTR) | отчёты `shows-sales` («Аналитика продаж»), `key-indicators` | по-товарного «real-time» аналога нет |

## Опорные методы для пайплайна

| Задача | Метод |
|---|---|
| стартовая инвентаризация токена | `POST /v2/auth/token`, `GET /v2/campaigns` |
| инкрементальная выгрузка заказов | `POST /v1/businesses/{businessId}/orders` с `updatedAtFrom`/`updatedAtTo` + `pageToken` |
| финансовая раскладка per-order | `POST /v2/campaigns/{campaignId}/stats/orders` (≤ 200 заказов, 10 000 запросов в час) |
| деньги на счёт | `POST /v2/reports/united-netting/generate` |
| удержания за услуги | `POST /v2/reports/united-marketplace-services/generate` |
| реализация для бухгалтерии | `POST /v2/reports/goods-realization/generate` |
| каталог для витрины Пульса | `POST /v2/businesses/{businessId}/offer-mappings` |
| события вместо опроса | API-уведомления ([05-notifications.md](05-notifications.md)) |

## Чем Маркет ломает наивный перенос архитектуры WB

1. **Нет недельного финотчёта с `rr_dt`.** Финансовый факт собирается из платежей
   (`united-netting`, с датами платёжных поручений) и услуг (`united-marketplace-services`).
   Аналог «копейка-в-копейку с финотчётом» строится по `paymentOrder`, а не по неделе.
2. **Задержка данных.** `stats/orders` отдаёт данные позже, чем список заказов, — по свежим
   заказам финансовой части может ещё не быть. Реконсиляция обязательна, как и в WB.
3. **Параллелизм 4 запроса** на `campaignId`/`businessId` — воркеры Celery надо ограничивать
   на уровне магазина, а не глобально ([01-limits.md](01-limits.md)).
4. **Отчёты асинхронные и тарифицируемые**: без подписки — 90 дней истории и 1 отчёт за раз.
   Бэкфилл за год без «Медиума» упрётся в это, а не в лимит запросов.
5. **Модели работы фильтруют методы.** Один кабинет может держать FBY-магазин и DBS-магазин,
   и половина методов у них разная. Ветвление по модели — на уровне пайплайна, не в вызове.
6. **НДС включён в цены и комиссии** — не пересчитывать по аналогии с WB.
7. **Нет `nm_id`-эквивалента как единого ключа**: связка идёт по вашему `offerId` (SKU),
   `marketSku` — это карточка, на ней может висеть несколько продавцов.

## Чего в Partner API нет

- Рекламного кабинета с кампаниями/ставками по ключам — только буст (ставки в промилле),
  акции и отчёты по продвижению.
- Метрик показов/кликов в реальном времени — только отчёты.
- Публичных данных конкурентов, кроме отчёта `competitors-position`.
- Песочницы как отдельного хоста — тестируются тестовые заказы в боевом кабинете.
