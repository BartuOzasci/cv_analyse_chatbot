# CV Analiz Chatbot v1.0

Bu proje, özgeçmiş (CV) analizini ve aday eşleştirmesini modern bir arayüz ve güçlü bir arka uç ile sunar.

## Özellikler
- **RAG tabanlı arama:** Hibrit semantik ve anahtar kelime eşleşmesi ile en uygun adayları bulur.
- **Modern UI:** React + TailwindCSS ile profesyonel, responsive arayüz.
- **Hızlı ve Güvenli Backend:** FastAPI, ChromaDB, SentenceTransformer, SQLite, Ollama desteği.
- **Kolay CV Yükleme ve İndirme:** Sadece gerçekten eşleşen adaylar gösterilir ve indirilebilir.

## Kurulum
1. **Backend için:**
   - Python 3.10+ ve `venv` ile sanal ortam oluşturun.
   - `requirements.txt` ile bağımlılıkları yükleyin.
   - `backend/app` dizininde `.env` dosyasını oluşturun (örnek `.env.example` varsa).
   - `db/`, `venv/`, `__pycache__/` gibi klasörleri göndermeyin.
2. **Frontend için:**
   - `frontend` dizininde `npm install` ile bağımlılıkları kurun.
   - `npm run dev` ile başlatın.

## Çalıştırma
- Backend: `uvicorn backend.app.main:app --reload`
- Frontend: `cd frontend && npm run dev`

## Katkı ve Lisans
- Katkılar için PR açabilirsiniz.
- MIT Lisansı ile sunulmuştur.

---
**Not:**
- `db/`, `venv/`, `__pycache__/`, `*.sqlite3`, `*.pyc`, `node_modules/` ve kişisel veriler `.gitignore` ile hariç tutulmuştur.
- Sadece kod ve gerekli dökümanlar gönderilmelidir.
