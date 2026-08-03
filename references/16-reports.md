# Отчёты и документы

Все методы работают асинхронно: `POST .../generate` → `reportId` → `GET /v2/reports/info/{reportId}`
до `status = DONE`. Механика, статусы, форматы и лимиты — в [04-reports-async.md](04-reports-async.md).

## Что для чего брать

| Задача | Отчёт |
|---|---|
| сколько денег пришло на счёт и за что | `united-netting` — отчёт по платежам ⭐ |
| сколько удержал Маркет по услугам | `united-marketplace-services` — стоимость услуг ⭐ |
| заказы за период одним файлом | `united-orders` |
| невыкупы и возвраты за период | `united-returns` |
| бухгалтерская реализация | `goods-realization` |
| закрывающие документы (акты, счета-фактуры, отчёт агента) | `closure-documents`, сверка — `closure-documents/detalization` |
| расходы на маркетинг по счёту | `marketing-detalization` (уровень кабинета, `v1`) |
| воронка и ключевые метрики | `key-indicators`, `shows-sales` («Аналитика продаж») |
| буст продаж / буст показов / полки / баннеры | `boost-consolidated`, `shows-boost`, `shelf-statistics`, `banners-statistics` |
| остатки на складах | `stocks-on-warehouses` (FBY, LaaS, а также FBS/DBS/Экспресс с группами складов), `v3 .../reports/stocks` (склады продавца) |
| движение и оборачиваемость товара на складе Маркета | `goods-movement`, `goods-turnover` (только FBY) |
| цены по каталогу | `goods-prices` |
| позиция относительно конкурентов | `competitors-position` (в CSV `POSITION = -1` — в этот день данных нет) |
| география продаж | `sales-geography` |
| отзывы выгрузкой | `goods-feedback` |
| печатные документы | `documents/labels` (ярлыки), `documents/shipment-list` (лист сборки), `documents/barcodes` (штрихкоды, ≤ 1 500 шт.) |

⭐ — основа финансовой аналитики.

<!-- AUTO:BEGIN section=reports -->
## Отчёты и документы (reports)

**Доступы Api-Key:** `finance-and-accounting`, `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `promotion`, `promotion:read-only`, `communication`, `offers-and-cards-management`, `offers-and-cards-management:read-only`, `pricing`, `pricing:read-only`, `settings-management`, `supplies-management:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/reports/marketing-detalization/generate` | `generateMarketingDetalizationReport` | Отчет по счету маркетинга | все | — |
| `POST` | `/v1/reports/documents/barcodes/generate` | `generateBarcodesReport` | Получение файла со штрихкодами | FBY, LaaS | — |
| `POST` | `/v2/reports/banners-statistics/generate` | `generateBannersStatisticsReport` | Отчет по охватному продвижению | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/boost-consolidated/generate` | `generateBoostConsolidatedReport` | Отчет по бусту продаж | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/closure-documents/detalization/generate` | `generateClosureDocumentsDetalizationReport` | Отчет по схождению с закрывающими документами | все | — |
| `POST` | `/v2/reports/closure-documents/generate` | `generateClosureDocumentsReport` | Закрывающие документы | все | 1 000 запросов в час |
| `POST` | `/v2/reports/competitors-position/generate` | `generateCompetitorsPositionReport` | Отчет «Конкурентная позиция» | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/documents/labels/generate` | `generateMassOrderLabelsReport` | Готовые ярлыки‑наклейки на все коробки в нескольких заказах | FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/reports/documents/shipment-list/generate` | `generateShipmentListDocumentReport` | Получение листа сборки | FBS | 200 запросов в час |
| `POST` | `/v2/reports/goods-feedback/generate` | `generateGoodsFeedbackReport` | Отчет по отзывам о товарах | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/goods-movement/generate` | `generateGoodsMovementReport` | Отчет по движению товаров | FBY, LaaS | — |
| `POST` | `/v2/reports/goods-prices/generate` | `generateGoodsPricesReport` | Отчет «Цены» | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/goods-realization/generate` | `generateGoodsRealizationReport` | Отчет по реализации | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/goods-turnover/generate` | `generateGoodsTurnoverReport` | Отчет по оборачиваемости | FBY | — |
| `GET` | `/v2/reports/info/{reportId}` | `getReportInfo` | Получение заданного отчета или документа | все | 100 запросов в минуту |
| `POST` | `/v2/reports/jewelry-fiscal/generate` | `generateJewelryFiscalReport` | Отчет по заказам с ювелирными изделиями | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/key-indicators/generate` | `generateKeyIndicatorsReport` | Отчет по ключевым показателям | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/sales-geography/generate` | `generateSalesGeographyReport` | Отчет по географии продаж | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/shelf-statistics/generate` | `generateShelfsStatisticsReport` | Отчет по полкам | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/shows-boost/generate` | `generateShowsBoostReport` | Отчет по бусту показов | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/shows-sales/generate` | `generateShowsSalesReport` | Отчет «Аналитика продаж» | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/stocks-on-warehouses/generate` | `generateStocksOnWarehousesReport` | Отчет по остаткам на складах | все | — |
| `POST` | `/v2/reports/united-marketplace-services/generate` | `generateUnitedMarketplaceServicesReport` | Отчет по стоимости услуг | все | — |
| `POST` | `/v2/reports/united-netting/generate` | `generateUnitedNettingReport` | Отчет по платежам | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/united-orders/generate` | `generateUnitedOrdersReport` | Отчет по заказам | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/reports/united-returns/generate` | `generateUnitedReturnsReport` | Отчет по невыкупам и возвратам | все | — |
| `POST` | `/v3/businesses/{businessId}/reports/stocks/generate` | `generateStocksReport` | Отчет по остаткам на складах партнера | FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/reports/<operationId>`
<!-- AUTO:END -->

## Нюансы

- **Тип отчёта определяется набором полей.** Пример: `united-netting` даёт отчёт о платежах
  за период (`dateFrom` + `dateTo`), о платёжном поручении (`bankOrderId` + `bankOrderDateTime`)
  или о баллах Маркета (`monthOfYear`). Несколько типов одним запросом заказать нельзя.
  То же у `united-marketplace-services` — по дате начисления или по конкретному документу.
- **Уровень идентификатора разный.** Одни отчёты просят `businessId` (каталог, цены, платежи),
  другие `campaignId` (оборачиваемость, статистика магазина), третьи принимают оба
  плюс список `campaignIds` для фильтра.
- **Период ограничен тарифом**: без подписки/на «Лайт» — обычно последние 90 дней и один
  отчёт за раз, на «Медиум» — шире и до 10 параллельных генераций. У `united-orders`
  дополнительно максимум 1 год за запрос.
- **Структура меняется без предупреждения.** Читать по названиям колонок; в `CSV`/`JSON`
  имена латиницей (`BUSINESS_ID` / `businessId`), в XLSX — русские заголовки.
- `subStatus = NO_DATA` — нормальная ситуация «за период пусто», а не ошибка.
  `TOO_LARGE` — резать период.

