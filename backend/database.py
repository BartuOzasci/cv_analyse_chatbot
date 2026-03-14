from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./backend/cv_asistan.sqlite"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Adaylar(Base):
    __tablename__ = "Adaylar"
    
    id = Column(Integer, primary_key=True, index=True)
    dosya_adi = Column(String, index=True)
    isim = Column(String)
    meslek = Column(String)
    deneyim = Column(Integer)
    yuklenme_tarihi = Column(DateTime, default=datetime.utcnow)

class Sohbetler(Base):
    __tablename__ = "Sohbetler"
    
    id = Column(Integer, primary_key=True, index=True)
    baslik = Column(String)
    tarih = Column(DateTime, default=datetime.utcnow)

class Mesajlar(Base):
    __tablename__ = "Mesajlar"
    
    id = Column(Integer, primary_key=True, index=True)
    sohbet_id = Column(Integer, index=True)
    rol = Column(String) # user veya assistant
    icerik = Column(Text)
    tarih = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
