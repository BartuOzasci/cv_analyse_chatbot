
# CV Analiz Chatbot v1.0

Yapay zeka destekli, modern ve profesyonel bir CV analiz & aday eşleştirme platformu.

---

## 🚀 Özellikler

- **Akıllı Aday Eşleştirme:**
   - Hibrit RAG (Retrieval-Augmented Generation) ile semantik (vektör) + anahtar kelime + isim eşleşmesi.
   - Sadece gerçekten uygun adaylar listelenir ve indirilebilir.
- **Modern Kullanıcı Arayüzü:**
   - React + TailwindCSS ile responsive, hızlı ve sezgisel tasarım.
   - Cam efekti, tema renkleri, kart tabanlı görünüm.
- **Güçlü Backend:**
   - FastAPI, ChromaDB, SentenceTransformer, SQLite, Ollama (lokal LLM).
   - Hızlı dosya yükleme, PDF/DOCX desteği, otomatik metin çıkarımı.
- **Sohbet ve Geçmiş:**
   - Her arama bir sohbet olarak kaydedilir, geçmişe dönebilirsiniz.
- **Kolay Kurulum & Geliştirici Dostu:**
   - Temiz kod, modüler yapı, kolayca özelleştirilebilir.

---

## 📂 Dosya Yapısı

```
CV_Analiz_Chatbot/
├── backend/
│   ├── app/
│   │   ├── routers/         # API endpointleri (chat, upload, download)
│   │   ├── services/        # RAG, AI, extraction servisleri
│   │   └── utils/           # Yardımcı fonksiyonlar
│   ├── vectordb/            # ChromaDB vektör veritabanı
│   ├── json_outputs/        # CV'lerden çıkarılan JSON'lar
│   ├── requirements.txt     # Backend bağımlılıkları
│   ├── main.py              # FastAPI ana uygulama
│   └── database.py          # SQLAlchemy modelleri
├── frontend/
│   ├── src/
│   │   ├── components/      # React bileşenleri
│   │   ├── pages/           # Sayfa bileşenleri
│   │   ├── services/        # API istemcisi
│   │   └── index.css        # Tema ve stiller
│   ├── package.json         # Frontend bağımlılıkları
│   └── ...
├── .gitignore
├── README.md
└── ...
```

---

## ⚙️ Kurulum

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # (veya source venv/bin/activate)
pip install -r requirements.txt
# .env dosyanızı oluşturun (gerekirse)
uvicorn app.main:app --reload
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## 🧑‍💻 Kullanım Senaryosu

1. **CV Yükle:** PDF veya DOCX dosyalarını yükleyin.
2. **Analiz:** Sistem, metin çıkarımı ve otomatik JSON yapılandırması yapar.
3. **Sohbet:** Doğal dilde aday arayın (örn: "React bilen, 3 yıl deneyimli yazılımcı").
4. **Sonuçlar:** Sadece gerçekten eşleşen adaylar kart olarak listelenir, CV'leri indirilebilir.
5. **Geçmiş:** Tüm aramalarınız sohbet olarak saklanır.

---

## 🏗️ Mimari & Teknolojiler

- **Backend:** FastAPI, ChromaDB, SentenceTransformer, SQLite, Ollama
- **Frontend:** React, TailwindCSS, Vite, Axios, Lucide-React
- **Vektör Modeli:** all-MiniLM-L6-v2 (Türkçe destekli, hızlı)
- **AI:** Ollama ile lokal LLM (Llama3.2)

---

## 🔌 API Örnekleri

### CV Yükleme

```http
POST /api/upload/
FormData: files[] (PDF/DOCX)
```

### Sohbet (Aday Arama)

```http
POST /api/chat/
{
   "mesaj": "React bilen, 3 yıl deneyimli yazılımcı"
}
```

### CV İndirme

```http
GET /api/download/{dosya_adi}
```

---

## 📝 Katkı & Lisans

- Katkılarınızı PR ile gönderebilirsiniz.
- MIT Lisansı ile sunulmuştur.

---

## ⚠️ Notlar

- `db/`, `venv/`, `__pycache__/`, `*.sqlite3`, `*.pyc`, `node_modules/` ve kişisel veriler `.gitignore` ile hariç tutulur.
- Sadece kod ve gerekli dökümanlar gönderilmelidir.
- Demo ve test dosyaları repoya eklenmemelidir.
