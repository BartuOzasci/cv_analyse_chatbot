from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routers import upload, chat, download
from backend.database import engine, Base
import os

# Veritabanı tablolarını oluştur
Base.metadata.create_all(bind=engine)

# Gerekli klasörleri oluştur (eğer yoksa)
os.makedirs("backend/uploads", exist_ok=True)
os.makedirs("backend/json_outputs", exist_ok=True)
os.makedirs("backend/vectordb", exist_ok=True)

app = FastAPI(
    title="CV Analiz ve Filtreleme Asistanı API",
    description="Yapay Zeka Destekli CV Analiz ve Filtreleme Sistemi",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing) ayarları
origins = [
    "*", # Tüm portlara ve domainlere izin veriyoruz
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Geliştirme aşamasında her yerden gelen isteklere izin veriyoruz
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router'ları ekle
app.include_router(upload.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(download.router, prefix="/api")

@app.get("/")
def read_root():
    """
    Kök dizin için basit bir sağlık kontrolü (health check).
    """
    return {"message": "CV Analiz API'sine Hoş Geldiniz!"}
