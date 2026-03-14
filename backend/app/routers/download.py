"""
backend/app/routers/download.py

Kullanıcının seçtiği bir adayın orijinal CV (PDF veya DOCX) dosyasını indirebilmesini sağlar.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os

router = APIRouter()

UPLOAD_DIR = "backend/uploads"

@router.get("/download/{dosya_adi}")
async def download_cv(dosya_adi: str):
    """
    Belirtilen dosya adına sahip orijinal CV dosyasını döndürür.
    """
    file_path = os.path.join(UPLOAD_DIR, dosya_adi)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Dosya bulunamadı.")
        
    return FileResponse(
        path=file_path, 
        filename=dosya_adi,
        media_type='application/octet-stream'
    )
