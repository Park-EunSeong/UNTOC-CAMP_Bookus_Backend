from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

from dotenv import load_dotenv
import os 

load_dotenv()

# .env 파일의 DB 설정 가져오기  
DB_HOST = os.environ.get("DB_HOST")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DB_NAME = os.environ.get("DB_NAME", "bookus")  # bookus DB 생성
DB_PORT = os.environ.get("DB_PORT", 3306)

# DB 연결
SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://root:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# DB 연결 엔진 
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 세션 설정
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# DB 테이블과 매핑될 BASE 클래스
Base = declarative_base()

# DB 세션 생성 및 종료
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()