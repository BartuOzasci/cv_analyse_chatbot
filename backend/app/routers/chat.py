"""
backend/app/routers/chat.py

Sohbet arayüzü ile AI servisi arasındaki köprüdür. Gelen sorulara göre
ChromaDB'den (RAG) bağlam bulur ve Ollama (AI) 'ya gönderir.
Aynı zamanda sohbet geçmişini veritabanında tutar.
"""

from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database import get_db, Sohbetler, Mesajlar
from backend.app.services.rag_service import search_candidates
from backend.app.services.ai_service import chat_with_bot

router = APIRouter()

class ChatRequest(BaseModel):
    sohbet_id: Optional[int] = None
    mesaj: str

@router.post("/chat/")
async def chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    """
    Kullanıcının yazdığı mesaja göre uygun CV'leri bulur ve asistanın yanıtını döner.
    """
    if not req.sohbet_id:
        yeni_sohbet = Sohbetler(baslik=req.mesaj[:30] + "...")
        db.add(yeni_sohbet)
        db.commit()
        db.refresh(yeni_sohbet)
        req.sohbet_id = yeni_sohbet.id
        
    # Kullanıcı mesajını kaydet
    user_msg = Mesajlar(sohbet_id=req.sohbet_id, rol="user", icerik=req.mesaj)
    db.add(user_msg)
    db.commit()
    
    # 1. RAG ile Vektör Arama
    # Yüksek bir üst limit ile adayları çekip gerçek filtrelemeyi rag_service tarafında yapıyoruz.
    rag_result = search_candidates(query=req.mesaj, top_k=100)
    context = rag_result["context"]
    candidates = rag_result["candidates"]
    
    # 2. AI Asistana Sorma
    bot_response = chat_with_bot(query=req.mesaj, retrieved_context=context)
    
    # AI yanıtını kaydet
    assistant_msg = Mesajlar(sohbet_id=req.sohbet_id, rol="assistant", icerik=bot_response)
    db.add(assistant_msg)
    db.commit()
    
    return {
        "sohbet_id": req.sohbet_id,
        "cevap": bot_response,
        "adaylar": candidates
    }

@router.get("/chats/")
def get_chats(db: Session = Depends(get_db)):
    """
    Tüm geçmiş sohbetleri listeler.
    """
    return db.query(Sohbetler).order_by(Sohbetler.tarih.desc()).all()

@router.get("/chats/{sohbet_id}")
def get_chat_history(sohbet_id: int, db: Session = Depends(get_db)):
    """
    Belirli bir sohbetin geçmiş mesajlarını döndürür.
    """
    return db.query(Mesajlar).filter(Mesajlar.sohbet_id == sohbet_id).order_by(Mesajlar.tarih.asc()).all()
