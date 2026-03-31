# Booking API

API для бронирования ресурсов (переговорных комнат, оборудования).  
Пользователи могут регистрироваться, создавать ресурсы, бронировать их с проверкой пересечения времени.

## Технологии

- **Python 3.11**
- **FastAPI** — веб-фреймворк
- **SQLAlchemy** — ORM
- **PostgreSQL** — база данных
- **JWT (python-jose)** — аутентификация
- **Pydantic** — валидация данных
- **Docker / docker-compose** — контейнеризация
- **pytest** — тестирование

## Деплой проекта на Render(по ссылке)
https://booking-api-qsvi.onrender.com/docs

## Функциональность

- Регистрация и аутентификация (JWT)
- Управление ресурсами (CRUD)
- Создание бронирований с проверкой пересечения времени
- Просмотр своих бронирований

## Переменные окружения

Для работы приложения необходимо создать файл `.env` в корне проекта и задать в нём следующие переменные:

### Пример
```
DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/test
SECRET_KEY=your-secret-key
ALGORITHM=HS256
```

## Запуск

### Локально (без Docker)

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/Genkoko666/booking-api.git
   cd booking-api
   
2. Создайте виртуальное окружение и активируйте его:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Linux/Mac
   .venv\Scripts\activate      # Windows

3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   Создайте файл .env в корне проекта со следующими переменными (см. таблицу ниже).

4. Запустите приложение:
   ```bash
   uvicorn app.main:app --reload
   Откройте http://localhost:8000/docs для Swagger UI.

### Через Docker
Убедитесь, что Docker и Docker Compose установлены.

1. В корне проекта выполните:
   ```bash
   docker compose up --build
   API будет доступно на http://localhost:8000.


## Примеры запросов
### Регистрация
   ```bash
   POST /auth/register
   Content-Type: application/json
   
   {
     "email": "user@example.com",
     "username": "user",
     "password": "secret"
   }
```

### Логин
```
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=secret
```

### Создание бронирования (требуется токен)
```
POST /reservations/
Authorization: Bearer <your-token>
Content-Type: application/json

{
  "resource_id": 1,
  "start_date": "2026-03-10T10:00:00",
  "end_date": "2026-03-10T12:00:00"
}
```

### Тестирование
```
pytest test/(имя файла)
```
Автор Tosx

