"""
backend/app/routers/upload.py

Kullanıcı arayüzünden yüklenecek olan CV dosyalarını asenkron olarak alır,
metni çıkarır, JSON'a dönüştürür ve RAG (ChromaDB) için indexler.
"""

from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database import get_db, Adaylar
from backend.app.services.extraction_service import extract_text
from backend.app.services.ai_service import parse_cv_text_to_json
from backend.app.services.rag_service import index_cv
import os
import json
import uuid

router = APIRouter()

UPLOAD_DIR = "backend/uploads"
JSON_DIR = "backend/json_outputs"

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(JSON_DIR, exist_ok=True)

@router.post("/upload/")
async def upload_cvs(files: list[UploadFile] = File(...), db: Session = Depends(get_db)):
    """
    Kullanıcının seçtiği çoklu dosyaları yükler ve ön işleme yapar.
    """
    processed_count = 0
    errors = []
    
    for file in files:
        if not (file.filename.endswith(".pdf") or file.filename.endswith(".docx")):
            errors.append(f"{file.filename} desteklenmeyen format.")
            continue
            
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        
        try:
            # 1. Dosyayı kaydet
            content = await file.read()
            with open(file_path, 'wb') as out_file:
                out_file.write(content)
                
            # 2. Metin çıkarma
            extracted_text = extract_text(file.filename, content)
            if not extracted_text:
                errors.append(f"{file.filename} metin çıkarılamadı.")
                continue
                
            # 3. AI ile JSON yapıya dönüştür
            parsed_json = parse_cv_text_to_json(cv_text=extracted_text, file_name=file.filename)
            
            # JSON'u klasöre kaydet
            json_filename = file.filename.rsplit('.', 1)[0] + ".json"
            json_path = os.path.join(JSON_DIR, json_filename)
            with open(json_path, 'w', encoding='utf-8') as jf:
                json.dump(parsed_json, jf, ensure_ascii=False, indent=4)
                
            # 4. RAG - Vektör DB'ye Gönder
            index_cv(file_name=file.filename, cv_text=extracted_text, json_metadata=parsed_json)
            
            # 5. SQLite DB Kayıt
            existing_aday = db.query(Adaylar).filter(Adaylar.dosya_adi == file.filename).first()
            
            # Tip kontrolü ve düzeltmeler
            deneyim_val = parsed_json.get("deneyim_yili")
            try:
                deneyim_int = int(deneyim_val)
            except:
                deneyim_int = 0
                
            isim_val = parsed_json.get("isim_soyad", "Bilinmiyor")
            meslek_val = parsed_json.get("meslek", "Belirtilmemiş")

            if not existing_aday:
                yeni_aday = Adaylar(
                    dosya_adi=file.filename,
                    isim=isim_val,
                    meslek=meslek_val,
                    deneyim=deneyim_int
                )
                db.add(yeni_aday)
            else:
                existing_aday.isim = isim_val
                existing_aday.meslek = meslek_val
                existing_aday.deneyim = deneyim_int
            
            db.commit()
            processed_count += 1
            
        except Exception as e:
            errors.append(f"{file.filename} işlenirken hata oluştu: {str(e)}")
            
    # Dinamik "ilk mesaj" oluştur
    toplam_cv = db.query(Adaylar).count()
    meslekler_query = db.query(Adaylar.meslek, func.count(Adaylar.meslek)).group_by(Adaylar.meslek).order_by(func.count(Adaylar.meslek).desc()).limit(2).all()
    
    meslek_isimleri = [m[0] for m in meslekler_query if m[0]]
    if len(meslek_isimleri) == 0:
        meslek_ozeti = "genel"
    elif len(meslek_isimleri) == 1:
        meslek_ozeti = meslek_isimleri[0]
    else:
        meslek_ozeti = f"{meslek_isimleri[0]} ve {meslek_isimleri[1]}"
    
    return {
        "status": "success" if processed_count > 0 else "failed",
        "processed": processed_count,
        "errors": errors,
        "initial_message": f"Toplam {toplam_cv} CV yüklendi. Ağırlıklı olarak {meslek_ozeti} adayları var. Nasıl bir profil arıyorsunuz?"
    }
