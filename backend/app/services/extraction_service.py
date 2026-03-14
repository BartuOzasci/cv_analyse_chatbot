"""
backend/app/services/extraction_service.py

Bu modül, yüklenen CV dosyalarından (PDF, DOCX) ham metin çıkarmak için kullanılır.
Metin çıkarma işlemleri asenkron çalışmaya uygun şekilde düzenlenmiştir.
"""

import fitz  # PyMuPDF
from docx import Document
import io

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Verilen PDF dosyasının byte içeriğinden metin çıkarır.
    
    Args:
        file_bytes (bytes): PDF dosyasının bayt formatındaki verisi.
        
    Returns:
        str: Çıkarılan ham metin.
    """
    text = ""
    try:
        # PyMuPDF ile PDF belgesini bellekten açıyoruz
        doc = fitz.open("pdf", file_bytes)
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
    except Exception as e:
        print(f"PDF okuma hatası: {e}")
    return text.strip()

def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Verilen Word (DOCX) dosyasının byte içeriğinden metin çıkarır.
    
    Args:
        file_bytes (bytes): DOCX dosyasının bayt formatındaki verisi.
        
    Returns:
        str: Çıkarılan ham metin.
    """
    text = ""
    try:
        # python-docx ile bellekteki veriden doküman okuma
        doc = Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"DOCX okuma hatası: {e}")
    return text.strip()

def extract_text(file_filename: str, file_bytes: bytes) -> str:
    """
    Dosya uzantısına göre uygun metin çıkarma fonksiyonunu çağırır.
    
    Args:
        file_filename (str): Dosyanın adı ve uzantısı.
        file_bytes (bytes): Dosyanın raw verisi.
        
    Returns:
        str: Çıkarılan ham metin.
    """
    if file_filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif file_filename.lower().endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        return ""
