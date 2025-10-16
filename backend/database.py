import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# ВАЖНОЕ ИЗМЕНЕНИЕ:
# Если URL начинается с "postgresql://", заменяем его на "postgresql+psycopg2://",
# чтобы явно указать SQLAlchemy использовать установленный драйвер.
# Это решает проблемы с подключением в некоторых окружениях, как Railway.
if SQLALCHEMY_DATABASE_URL and SQLALCHEMY_DATABASE_URL.startswith("postgresql://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)


# --- ИЗМЕНЕНИЕ ЗДЕСЬ ---
# Добавляем аргумент pool_pre_ping=True в create_engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True
)
# --- КОНЕЦ ИЗМЕНЕНИЯ ---

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()