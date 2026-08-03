# Невыкупы и возвраты

`ReturnType`: `UNREDEEMED` — невыкуп (покупатель не забрал), `RETURN` — возврат после получения.
Оба типа приходят одним списком: `GET /v2/campaigns/{campaignId}/returns` (пагинация `pageToken`,
фильтры по датам и статусам).

Статусы возврата средств (`RefundStatusType`): `STARTED_BY_USER`, `WAITING_FOR_DECISION`,
`DECISION_MADE`, `REFUND_IN_PROGRESS`, `REFUNDED`, `REFUNDED_WITH_BONUSES`, `REFUNDED_BY_SHOP`,
`COMPLETE_WITHOUT_REFUND`, `REJECTED`, `CANCELLED`, `FAILED`, плюс премодерационные
`PREMODERATION_*` и `UNKNOWN`.

Решение по возврату (DBS и там, где решение принимает продавец):

1. `POST /v1/businesses/{businessId}/returns/decisions` — какие решения вообще доступны
   по этому возврату.
2. `POST /v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}/decision/submit` —
   передать решение. Старый `.../decision` устарел.
3. Фото товара — `GET .../decision/{itemId}/image/{imageHash}`, заявление покупателя —
   `GET .../returns/{returnId}/application`.

LaaS-возврат создаётся вами: `POST /v1/campaigns/{campaignId}/return-delivery-options`
(подобрать ПВЗ) → `POST /v1/campaigns/{campaignId}/returns/create`, отменить —
`POST /v1/campaigns/{campaignId}/returns/cancel`.

Финансовая сторона невыкупов и возвратов — отчёт
`POST /v2/reports/united-returns/generate` ([16-reports.md](16-reports.md)).

<!-- AUTO:BEGIN section=returns -->
## Невыкупы и возвраты (returns)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/returns/decisions` | `getReturnAvailableDecisions` | Получение возможных решений по возврату | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `POST` | `/v1/campaigns/{campaignId}/returns/cancel` | `cancelReturn` | Отмена возврата | LaaS | 5 000 запросов в час |
| `POST` | `/v1/campaigns/{campaignId}/returns/create` | `createReturn` | Создание возврата | LaaS | 5 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}` | `getReturn` | Информация о невыкупе или возврате | все | 7 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}/application` | `getReturnApplication` | Получение заявления на возврат | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}/decision/submit` | `submitReturnDecision` | Передача решения по возврату | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}/decision/{itemId}/image/{imageHash}` | `getReturnPhoto` | Получение фотографий товаров в возврате | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `GET` | `/v2/campaigns/{campaignId}/returns` | `getReturns` | Список невыкупов и возвратов | все | 5 000 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/orders/{orderId}/returns/{returnId}/decision` | `setReturnDecision` | Принятие или изменение решения по возврату ⚠️ **deprecated** | DBS | 1 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/returns/<operationId>`
<!-- AUTO:END -->

