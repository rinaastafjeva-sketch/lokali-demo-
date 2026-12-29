# Локали — бэкенд

Бэкенд платформы «Локали» на FastAPI + SQLAlchemy (PostgreSQL или SQLite) + JWT.

## Быстрый старт (без Docker, через SQLite)
1. `cd backend`
2. `python -m venv venv`
3. Активируйте окружение:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. `pip install -r requirements.txt`
5. Скопируйте `.env.example` в `.env` (по умолчанию уже включён SQLite)
6. `uvicorn app.main:app --reload --port 8000`

Проверка: http://localhost:8000/docs

## Демо-аккаунты
- Админ: `admin@lokali.ru` / `password123`
- Пользователь: `user@lokali.ru` / `password123`