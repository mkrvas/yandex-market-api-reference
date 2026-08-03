# Отгрузки и первая миля (FBS)

Раздел про то, как заказы уезжают со склада продавца: отгрузка (`shipmentId`) — это пачка
заказов, которую забирает машина Маркета или которую вы везёте в сортировочный центр /
пункт приёма.

Типовой цикл:

1. `PUT /v2/campaigns/{campaignId}/first-mile/shipments` — список отгрузок с фильтрами
   (да, `PUT` для чтения — так в API).
2. `GET .../first-mile/shipments/{shipmentId}` — состав конкретной отгрузки.
3. Лист сборки — `POST /v2/reports/documents/shipment-list/generate` ([16-reports.md](16-reports.md)).
4. `POST .../first-mile/shipments/{shipmentId}/confirm` — подтверждение отгрузки.
5. Документы: акт приёма-передачи (`/act`), фактический акт (`/inbound-act`),
   акт расхождений (`/discrepancy-act`), транспортная накладная (`/transportation-waybill`).
6. Доверительная приёмка: количество упаковок — `PUT .../pallets`, ярлыки — `GET .../pallet/labels`.
7. Не успели собрать — `POST .../shipments/{shipmentId}/orders/transfer` переносит заказы
   в следующую отгрузку.

`GET /v2/campaigns/{campaignId}/shipments/reception-transfer-act` — подтвердить ближайшую
отгрузку и сразу получить акт приёма-передачи (упрощённый сценарий для одной отгрузки).

Для DBS и Экспресса раздела нет: там нет первой мили Маркета.

<!-- AUTO:BEGIN section=shipments -->
## Отгрузки, первая миля (shipments, FBS)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `PUT` | `/v2/campaigns/{campaignId}/first-mile/shipments` | `searchShipments` | Получение информации о нескольких отгрузках | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}` | `getShipment` | Получение информации об одной отгрузке | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/act` | `downloadShipmentAct` | Получение акта приема-передачи | FBS | 200 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/confirm` | `confirmShipment` | Подтверждение отгрузки | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/discrepancy-act` | `downloadShipmentDiscrepancyAct` | Получение акта расхождений | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/inbound-act` | `downloadShipmentInboundAct` | Получение фактического акта приема-передачи | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/orders/info` | `getShipmentOrdersInfo` | Получение информации о возможности печати ярлыков | FBS | 200 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/orders/transfer` | `transferOrdersFromShipment` | Перенос заказов в следующую отгрузку | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/pallet/labels` | `downloadShipmentPalletLabels` | Ярлыки для доверительной приемки | FBS | 200 запросов в час |
| `PUT` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/pallets` | `setShipmentPalletsCount` | Передача количества упаковок для доверительной приемки | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/first-mile/shipments/{shipmentId}/transportation-waybill` | `downloadShipmentTransportationWaybill` | Получение транспортной накладной | FBS | 200 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/shipments/reception-transfer-act` | `downloadShipmentReceptionTransferAct` | Подтверждение ближайшей отгрузки и получение акта приема-передачи для нее | FBS | 200 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/shipments/<operationId>`
<!-- AUTO:END -->

