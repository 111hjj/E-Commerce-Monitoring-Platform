from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..core.settings import settings

# Create database URL
SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

# Create SQLAlchemy engine
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Import Base from combined models
from .combined import Base

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    yield db
    db.close()
