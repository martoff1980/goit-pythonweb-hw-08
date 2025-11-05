<!-- @format -->

# Послідовність дій:

# 1. Створення бази даних і таблиць

- contacts_db_alembic — назва контейнера

- 1234 — пароль для користувача

- contacts_db -ім'я користувача

## Варіант з Alembic:

- Ініціалізація Alembic:

alembic init alembic

- Створити міграцію:

alembic revision --autogenerate -m "Initial migration"

- Застосувати міграцію:

alembic upgrade head

- для файлу alembic\env.py:

from models import Base

target_metadata = Base.metadata

- для файлу alembic.ini:

[alembic]

script_location = alembic

sqlalchemy.url = postgresql+psycopg2://contacts_db_alembic:1234@localhost/contacts_db

# 2. Запуск проекту через Docker

docker-compose up --build

# 3. О проекте

- працює на FastAPI
- рендерить HTML через Jinja2
- використовує Pydantic 2+ для валідації
- має UI із формою для додавання/видалення контактів
- показує список усіх контактів та іменників за 7 наступних днів із бази

# 4. Надання Swagger документації для REST API

http://localhost:8000/docs
