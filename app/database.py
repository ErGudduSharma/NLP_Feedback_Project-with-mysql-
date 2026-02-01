from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------
# MySQL Configuration
# Credentials are loaded from .env file
# ---------------------------------------------------------
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "feedback_analysis")

SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Note: You must create the database 'feedback_analysis' in MySQL before running the app.
# SQL command: CREATE DATABASE feedback_analysis;

try:
    # Ensure Database Exists
    import pymysql
    conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, port=int(DB_PORT))
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.close()

    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, 
        pool_pre_ping=True, 
        pool_recycle=3600
    )
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

except Exception as e:
    print(f"Error initializing database: {e}")
    raise e

Base = declarative_base()

# To be called by main.py
def init_db():
    from app.models import FeedbackEntry, RawFeedback # Import models to ensure they are registered with Base
    Base.metadata.create_all(bind=engine)
