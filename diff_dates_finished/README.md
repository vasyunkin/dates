# Разница в днях

PHP-приложение для расчёта разницы в днях между двумя датами. Данные хранятся в URL (GET-параметры), нет БД и сессий.

## Запуск

```bash
php -S localhost:8000
```

Откройте http://localhost:8000 в браузере.

## Функционал

- Ввод двух дат (начальная и конечная)
- Расчёт разницы в днях
- Special-значение `today` для текущей даты
- Сохранение расчётов в URL (GET-параметр `saved[]`)
- Удаление сохранённых расчётов
- REST API для внешних клиентов

## Структура

- `index.php` — веб-интерфейс (серверный рендеринг)
- `api.php` — точка входа для REST API
- `routes.php` — обработчики API-маршрутов (`routeCalc`, `routeSave`, `routeList`, `routeDelete`)
- `storage.php` — общие функции (`parseDate`, `calculateDiff`, `getSaved`, `addSaved`, `deleteSaved`, `buildUrl`)
- `config.php` — конфигурация приложения

## Веб-интерфейс

При открытии страницы:
- Начальная дата — текущий день
- Конечная дата — ближайший 1 января следующего года

При сохранении расчёта в URL подставляется `today` вместо фактической даты, если одна из дат совпадает с текущим днём:

```
?saved[]=today,2027-01-01
```

## Работа с API

### Расчет разницы дат

```
GET /api.php?action=calc&date_from=2024-01-01&date_to=2024-12-31
```

Ответ:
```json
{
  "date_from": "2024-01-01",
  "date_to": "2024-12-31",
  "diff": 365
}
```

### Получить список сохраненных расчетов

```
GET /api.php?action=list&saved[]=2024-01-01,2024-12-31&saved[]=2024-06-01,2024-06-30
```

Ответ:
```json
[
  {"date_from": "2024-01-01", "date_to": "2024-12-31", "diff": 365},
  {"date_from": "2024-06-01", "date_to": "2024-06-30", "diff": 29}
]
```

### Сохранить расчет

```
POST /api.php?action=save&saved[]=
Content-Type: application/x-www-form-urlencoded

date_from=2024-01-01&date_to=2024-12-31
```

Ответ:
```json
{
  "date_from": "2024-01-01",
  "date_to": "2024-12-31",
  "diff": 365,
  "saved": [
    {"date_from": "2024-01-01", "date_to": "2024-12-31", "diff": 365}
  ]
}
```

### Удалить расчет

```
POST /api.php?action=delete&saved[]=2024-01-01,2024-12-31
Content-Type: application/x-www-form-urlencoded

index=0
```

Ответ:
```json
{
  "status": "deleted",
  "index": 0,
  "saved": []
}
```

## Тестирование API

### Примеры разных сценариев

| Запрос | Ожидаемый результат |
|--------|---------------------|
| `?action=calc&date_from=2024-01-01&date_to=2024-01-31` | 200, `"diff": 30` |
| `?action=calc&date_from=2024-01-01&date_to=2024-01-01` | 200, `"diff": 0` |
| `?action=calc&date_from=2024-01-31&date_to=2024-01-01` | 200, `"diff": 30` |
| `?action=calc&date_from=2024-1-5&date_to=2024-02-01` | 400, ошибка формата (нет ведущих нулей) |
| `?action=calc&date_from=2024-01-05 15:30&date_to=2024-02-01` | 400, ошибка формата (лишние данные после даты) |
| `?action=calc&date_from=2024-13-40&date_to=2024-02-01` | 400, ошибка формата (невалидная дата) |
| `?action=calc&date_from[]=1&date_to=2024-02-01` | 400, «Некорректные параметры запроса» |
| `?action=calc&date_from=today&date_to=2027-12-31` | 200, расчёт от текущей даты |
| (без параметров) | 400, ошибка про date_from |
