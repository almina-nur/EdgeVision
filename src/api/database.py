"""
EdgeVision - Veritabanı Bağlantısı ve Modelleri
"""
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
import datetime

from src.database_config import database_url

SessionLocal = sessionmaker(autocommit=False, autoflush=False)
Base = declarative_base()

class PredictionLog(Base):
    __tablename__ = "prediction_logs"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    model_name = Column(String)
    inference_ms = Column(Float)
    detection_count = Column(Integer)
    image_width = Column(Integer)
    image_height = Column(Integer)



def initialize_database():
    engine = create_engine(database_url())
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        engine.dispose()
        raise
    SessionLocal.configure(bind=engine)
    return engine
