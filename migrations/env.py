import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

# --- ИСПРАВЛЕНИЕ ПУТЕЙ ПОД СТРУКТУРУ INSTANCE/MIGRATIONS ---
# 1. Путь к текущей папке (instance/migrations)
current_dir = os.path.abspath(os.path.dirname(__file__))
# 2. Поднимаемся на уровень выше -> попадаем в instance
parent_dir = os.path.dirname(current_dir)
# 3. Поднимаемся ещё на уровень выше -> попадаем в корень проекта (где app.py)
project_root = os.path.dirname(parent_dir)

# Добавляем корень проекта в пути поиска Python
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# ----------------------------------------------------------

# Теперь этот импорт сработает корректно
from app import db

target_metadata = db.metadata

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
