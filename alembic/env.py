from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context
import os
from typing import Optional
import logging


def _build_sqlalchemy_url_from_env_or_settings() -> str:
    """Build the SQLAlchemy URL using `app.config.settings` if available,
    otherwise fall back to environment variables. This avoids importing
    Pydantic Settings at module import time which can raise validation
    errors when running Alembic outside the app runtime (for example in CI
    or when env vars/.env are not present).

    Expected environment variables (case-insensitive):
      DATABASE_HOSTNAME, DATABASE_PORT, DATABASE_USERNAME,
      DATABASE_PASSWORD, DATABASE_NAME

    Returns a DSN string like: postgresql+psycopg2://user:pass@host:port/db
    """
    # Try to import the app settings lazily
    try:
        from app.config import settings
    except Exception:
        settings = None

    def _get(name: str) -> Optional[str]:
        # Prefer values from settings object when present, otherwise env var
        if settings is not None:
            val = getattr(settings, name.lower(), None)
            if val:
                return str(val)
        # environment variables are usually uppercase; check both
        return os.environ.get(name.upper()) or os.environ.get(name.lower())

    host = _get("database_hostname")
    port = _get("database_port")
    user = _get("database_username")
    password = _get("database_password")
    db = _get("database_name")

    missing = []
    for k, v in (
        ("database_hostname", host),
        ("database_port", port),
        ("database_username", user),
        ("database_password", password),
        ("database_name", db),
    ):
        if v is None:
            missing.append(k)
    if missing:
        raise RuntimeError(
            "Missing database configuration for Alembic. Provide environment variables or ensure app.config.Settings can be created. Missing: "
            + ", ".join(missing)
        )

    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
# Attempt to build the SQLAlchemy URL from settings or environment. If that
# fails, fall back to any URL already present in `alembic.ini`. Only raise
# if neither source provides a usable URL.
existing_url = config.get_main_option('sqlalchemy.url')
try:
    built_url = _build_sqlalchemy_url_from_env_or_settings()
except RuntimeError:
    built_url = None

if built_url:
    config.set_main_option('sqlalchemy.url', built_url)
elif existing_url:
    # keep the existing URL from alembic.ini
    pass
else:
    # As a last resort for local development, fall back to SQLite. This
    # allows running migrations without configuring environment variables.
    logging.warning(
        "No DB configuration found for Alembic (env/settings/alembic.ini). Falling back to local SQLite './dev.db' for migrations."
    )
    config.set_main_option('sqlalchemy.url', 'sqlite:///./dev.db')

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
def _get_target_metadata():
    """Lazily import and return the application's Base.metadata.

    This prevents importing application modules (which may construct
    Pydantic Settings) at alembic env import time.
    """
    try:
        from app.models import Base as _Base
        return _Base.metadata
    except Exception:
        return None


target_metadata = _get_target_metadata()

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    is_sqlite = url.startswith("sqlite:") if url else False
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=is_sqlite,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        # enable batch mode for SQLite to support ALTERs and constraint changes
        url = str(connection.engine.url)
        is_sqlite = url.startswith("sqlite:")
        context.configure(
            connection=connection, target_metadata=target_metadata,
            render_as_batch=is_sqlite,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
