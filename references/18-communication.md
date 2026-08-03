# Отзывы, вопросы, чаты, индекс качества

Всё, кроме индекса качества магазина, работает на уровне **кабинета** (`businessId`)
и требует доступа `communication` (отзывы и чаты) — исключение отмечено в таблицах.

## Отзывы

- `POST /v2/businesses/{businessId}/goods-feedback` — отзывы с фильтрами и пагинацией.
- Комментарии: чтение `.../comments`, добавление/изменение `.../comments/update`,
  удаление `.../comments/delete`.
- `.../goods-feedback/skip-reaction` — пометить отзывы как «реакция не нужна», чтобы они
  не висели в очереди необработанных.
- `POST /v1/businesses/{businessId}/goods-feedback-advertiser` — отдельный метод для
  рекламодателей.
- Массовая выгрузка — отчёт `goods-feedback` ([16-reports.md](16-reports.md)).

## Вопросы о товарах

`goods-questions`: список вопросов, ответы на конкретный вопрос и единый метод
`.../goods-questions/update` для создания, изменения и удаления ответа или комментария.

## Чаты с покупателями

- `POST /v2/businesses/{businessId}/chats` — список чатов, `GET .../chat` — один чат.
- `POST .../chats/history` — история сообщений, `GET .../chats/message` — одно сообщение.
- `POST .../chats/new` — создать чат с покупателем, `.../chats/message` — отправить сообщение,
  `.../chats/file/send` — отправить файл.
- События (новый чат, новое сообщение, начало и завершение спора) приходят
  API-уведомлениями ([05-notifications.md](05-notifications.md)).

## Индекс качества

- `POST /v2/businesses/{businessId}/ratings/quality` — индекс качества по магазинам кабинета.
- `POST /v2/campaigns/{campaignId}/ratings/quality/details` — какие заказы его испортили.

<!-- AUTO:BEGIN section=goods-feedback -->
## Отзывы о товарах (goods-feedback)

**Доступы Api-Key:** `communication`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/goods-feedback-advertiser` | `getGoodsFeedbacksUrbanads` | Получение отзывов о товарах для рекламодателей | FBY, FBS, Экспресс, DBS | 10 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/goods-feedback` | `getGoodsFeedbacks` | Получение отзывов о товарах продавца | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/goods-feedback/comments` | `getGoodsFeedbackComments` | Получение комментариев к отзыву | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v2/businesses/{businessId}/goods-feedback/comments/delete` | `deleteGoodsFeedbackComment` | Удаление комментария к отзыву | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/goods-feedback/comments/update` | `updateGoodsFeedbackComment` | Добавление нового или изменение созданного комментария | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/goods-feedback/skip-reaction` | `skipGoodsFeedbacksReaction` | Пропуск реакции на отзывы | FBY, FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/goods-feedback/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=goods-questions -->
## Вопросы о товарах (goods-questions)

**Доступы Api-Key:** `communication`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v1/businesses/{businessId}/goods-questions` | `getGoodsQuestions` | Получение вопросов о товарах продавца | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v1/businesses/{businessId}/goods-questions/answers` | `getGoodsQuestionAnswers` | Получение ответов на вопрос | FBY, FBS, Экспресс, DBS | — |
| `POST` | `/v1/businesses/{businessId}/goods-questions/update` | `updateGoodsQuestionTextEntity` | Создание, изменение и удаление ответа или комментария | FBY, FBS, Экспресс, DBS | — |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/goods-questions/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=chats -->
## Чаты с покупателями (chats)

**Доступы Api-Key:** `communication`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `GET` | `/v2/businesses/{businessId}/chat` | `getChat` | Получение чата по идентификатору | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/chats` | `getChats` | Получение доступных чатов | FBY, FBS, Экспресс, DBS | 5 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/chats/file/send` | `sendFileToChat` | Отправка файла в чат | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/chats/history` | `getChatHistory` | Получение истории сообщений в чате | FBY, FBS, Экспресс, DBS | 10 000 запросов в час |
| `GET` | `/v2/businesses/{businessId}/chats/message` | `getChatMessage` | Получение сообщения в чате | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/chats/message` | `sendMessageToChat` | Отправка сообщения в чат | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |
| `POST` | `/v2/businesses/{businessId}/chats/new` | `createChat` | Создание нового чата с покупателем | FBY, FBS, Экспресс, DBS | 1 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/chats/<operationId>`
<!-- AUTO:END -->


<!-- AUTO:BEGIN section=ratings -->
## Индекс качества (ratings)

**Доступы Api-Key:** `inventory-and-order-processing`, `inventory-and-order-processing:read-only`, `settings-management`

| Метод | Путь | operationId | Что делает | Модели | Лимит |
|---|---|---|---|---|---|
| `POST` | `/v2/businesses/{businessId}/ratings/quality` | `getQualityRatings` | Индекс качества магазинов | FBY, FBS, Экспресс, DBS | 500 запросов в час |
| `POST` | `/v2/campaigns/{campaignId}/ratings/quality/details` | `getQualityRatingDetails` | Заказы, которые повлияли на индекс качества | FBS, Экспресс, DBS | 5 000 запросов в час |

Страница метода в доке: `https://yandex.ru/dev/market/partner-api/doc/ru/reference/ratings/<operationId>`
<!-- AUTO:END -->

