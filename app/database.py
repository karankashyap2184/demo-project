from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import psycopg2
from psycopg2.extras import  RealDictCursor
import time
from app.config import settings

SQLALCHEMY_DATABASE_URL = f"postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"

engine = create_engine(SQLALCHEMY_DATABASE_URL)

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()    
        
# connect to postgres on startup (limit retries so import doesn't hang)
# @app.on_event("startup")
# def startup():
#     global conn, cursor
#     attempts = 0
#     while attempts < 5:
#         try:
#             conn = psycopg2.connect(
#                 host="localhost",
#                 database="fastapi",
#                 user="postgres",
#                 password="karanm8n",
#                 cursor_factory=RealDictCursor,
#             )
#             cursor = conn.cursor()
#             # ensure the posts table has the 'rating' column (safe -- IF NOT EXISTS)
#             try:
#                 cursor.execute("ALTER TABLE posts ADD COLUMN IF NOT EXISTS rating integer;")
#                 conn.commit()
#             except Exception:
#                 # ignore; table may not exist yet or other transient issue
#                 conn.rollback()
#             print("Database is connect successful")
#             return
#         except Exception as error:
#             attempts += 1
#             print(f"connecting to database failed (attempt {attempts}):", error)
#             time.sleep(2)
#     raise RuntimeError("Could not connect to database after 5 attempts")