# REST API объявлений на aiohttp

Асинхронный API для объявлений на `aiohttp` с хранением данных в SQLite. База `ads.sqlite3` создаётся автоматически рядом с `app.py`.

## Установка и запуск

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

Сервер будет доступен по адресу `http://127.0.0.1:8080`.

## Методы API

| Метод | URL | Описание |
| --- | --- | --- |
| `GET` | `/ads` | Получить список объявлений |
| `POST` | `/ads` | Создать объявление |
| `GET` | `/ads/<id>` | Получить объявление по ID |
| `PUT` | `/ads/<id>` | Полностью заменить заголовок, описание и владельца |
| `PATCH` | `/ads/<id>` | Изменить переданные поля |
| `DELETE` | `/ads/<id>` | Удалить объявление (ответ `204`) |

Для создания отправьте JSON с полями `title`, `description` и `owner`. Дату создания (`created_at`) сервер задаёт автоматически.

Пример создания объявления:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8080/ads `
  -ContentType 'application/json' `
  -Body '{"title":"Велосипед","description":"В хорошем состоянии","owner":"Анна"}'
```

Пример ответа:

```json
{
  "id": 1,
  "title": "Велосипед",
  "description": "В хорошем состоянии",
  "created_at": "2026-09-26T12:00:00+00:00",
  "owner": "Анна"
}
```
