# Пагинация

## pageToken — актуальный способ

Курсорная пагинация. Порядок работы:

1. Первый запрос: `pageToken` **не передаётся**, при желании передаётся `limit`.
2. В ответе приходит объект `paging`. Если в нём есть `nextPageToken` — есть следующая страница.
3. Повторить запрос, передав `pageToken = nextPageToken`.
4. Повторять, пока `nextPageToken` возвращается. Нет параметра — страница последняя, больше
   запросов делать не нужно.

`nextPageToken` — **строка-курсор, а не номер страницы**. Не парсить, не инкрементировать.

```
POST /v2/campaigns/{campaignId}/stats/orders?limit=200
  → {"result": {"orders": [...], "paging": {"nextPageToken": "eyJ..."}}}
POST /v2/campaigns/{campaignId}/stats/orders?limit=200&pageToken=eyJ...
  → {"result": {"orders": [...], "paging": {}}}   // конец
```

Примеры методов с `pageToken`:

- `POST /v1/businesses/{businessId}/orders` — заказы кабинета
- `POST /v2/businesses/{businessId}/offer-cards` — заполненность карточек
- `POST /v2/campaigns/{campaignId}/offer-prices` — цены в магазине
- `GET /v2/campaigns/{campaignId}/returns` — невыкупы и возвраты
- `POST /v2/campaigns/{campaignId}/stats/orders` — детальная статистика по заказам

## limit

- У каждого метода свои `minimum` / `maximum` / `default` — смотри страницу метода
  (в спеке параметры называются `PageLimit20`, `PageLimit50`, `PageLimit100`, `PageLimit200`,
  `PageLimit500` и их `*Truncate`-варианты).
- Часть методов (`*Truncate`) **молча уменьшает** переданный `limit` до максимума,
  остальные вернут `400`. Не полагаться на то, что придёт ровно `limit` записей —
  ориентироваться на `nextPageToken`.
- Крупная страница выгоднее: ресурсный лимит у многих методов считается в запросах,
  а не в объекте (см. [01-limits.md](01-limits.md)).

## page — устаревший способ

Некоторые методы всё ещё принимают `page` (+ `pageSize`). Тип пагинации устаревший,
использовать нельзя. Если метод поддерживает оба — только `pageToken`.

## Практика

- Не запускать обход страниц в 4+ потока по одному `campaignId` — упрётесь в глобальный лимит.
- Сохранять курсор между запусками нельзя: `nextPageToken` живёт в рамках одного обхода,
  для инкрементальной выгрузки использовать фильтры по времени обновления
  (`updateFrom`/`updateTo`, `updatedAtFrom`/`updatedAtTo`), а не курсор.
- Для больших исторических периодов вместо постраничного обхода брать асинхронный отчёт
  ([04-reports-async.md](04-reports-async.md)).

Источник: https://yandex.ru/dev/market/partner-api/doc/ru/concepts/pagination
