"""
backend/app/services/rag_service.py

Bu servis, yerel metinlerin çıkarılıp ChromaDB vektör veri tabanına işlenmesini ve anlamsal
arayış (semantic search) motoru inşasını oluşturmak için tasarlanmıştır. Sentence Transformers 
kullanarak lokal bilgisayar (GPU .to('cuda') eğer destekliyorsa) üzerinde yerel Gömme (Embedding) işlemi yapar.
"""

import chromadb
from sentence_transformers import SentenceTransformer
import torch
import re
import unicodedata

# Device kontrolü: Ekran kartı (CUDA) varsa doğrudan oraya alıyoruz.
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"RAG Servisi için kullanılacak Aygıt: {device.upper()}")

# Vektör modelini GPU/CPU üzerine yüklüyoruz. Türkçe dil desteği olan 'paraphrase-multilingual-MiniLM-L12-v2' kullanılabilir 
# veya hızlı sonuçlar için 'all-MiniLM-L6-v2'.
embedding_model = SentenceTransformer("all-MiniLM-L6-v2", device=device)

# ChromaDB bağlantısı (Persistent Client)
chroma_client = chromadb.PersistentClient(path="backend/vectordb")

TR_STOPWORDS = {
    "ve", "ile", "icin", "için", "bir", "bu", "su", "şu", "da", "de", "mi",
    "mu", "mü", "mı", "kim", "hangi", "olan", "olarak", "gibi", "cv", "aday",
    "adaylar", "goster", "göster", "isterim", "istiyorum", "dosya", "dosyalar"
}


def _normalize_text(text: str) -> str:
    if not text:
        return ""
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch)).lower()


def _extract_terms(query: str) -> list[str]:
    normalized = _normalize_text(query)
    terms = re.findall(r"[a-z0-9]+", normalized)
    return [t for t in terms if len(t) >= 3 and t not in TR_STOPWORDS]

def get_or_create_collection():
    """
    ChromaDB üzerinde CV'lerin tutulacağı koleksiyonu alır veya yoksa oluşturur.
    
    Returns:
        Collection object in ChromaDB.
    """
    collection_name = "cv_embeddings"
    # L2 öklit uzaklığı (veya cosine)
    return chroma_client.get_or_create_collection(
        name=collection_name, 
        metadata={"hnsw:space": "cosine"}
    )

def index_cv(file_name: str, cv_text: str, json_metadata: dict):
    """
    Yeni yüklenen CV metnini ve yapısal verisi (JSON) alır, vektöre çevirip veritabanına korur.
    
    Args:
        file_name (str): Dosyanın asıl adı (Aynı zamanda id olacak)
        cv_text (str): Okunmuş ve çıkarılmış metnin tamamı.
        json_metadata (dict): Ollama aracılıyla çıkarılmış yapı.
        
    Returns:
        None
    """
    collection = get_or_create_collection()
    
    # 1. Metni parçalara bölelim veya direkt olarak temel JSON ile entegre bir dökümanı saklayalım.
    # Arama sonuçlarının kolay anlaşılması için, asıl içerik olarak JSON'un serialized halini koyup
    # asıl yetenek ve uzmanlık setini kullanabiliriz, ama tam metin de iyi olur.
    document_content = f"İsim: {json_metadata.get('isim_soyad', 'Bilinmiyor')}\n" \
                       f"Meslek: {json_metadata.get('meslek', 'Bilinmeyen Meslek')}\n" \
                       f"Deneyim (Yıl): {json_metadata.get('deneyim_yili', 0)}\n" \
                       f"Yetenekler: {', '.join(json_metadata.get('yetenekler', []))}\n" \
                       f"Özet: {json_metadata.get('kisa_ozet', '')}\n\n" \
                       f"Tüm Metin Özeti: {cv_text[:1000]}" # Çok uzun olmaması adına
                         
    # 2. Embedding üret(.encode GPU'dan gelecek)
    embedding = embedding_model.encode(document_content).tolist()
    
    # Metadata string formatında olmalıdır (Chroma limitasyonlarına göre)
    safe_metadata = {
        "isim": str(json_metadata.get('isim_soyad', 'Bilinmiyor')),
        "meslek": str(json_metadata.get('meslek', 'Bilinmeyen Meslek')),
        "deneyim": int(json_metadata.get('deneyim_yili', 0)) if isinstance(json_metadata.get('deneyim_yili'), int) else 0,
        "dosya_adi": file_name,
        "yetenekler": ", ".join(json_metadata.get('yetenekler', []))
    }
    
    # 3. DB'ye gönder
    collection.upsert(
        ids=[file_name], # Aday başına unique ID dosya ismi varsayılır.
        embeddings=[embedding],
        metadatas=[safe_metadata],
        documents=[document_content]
    )


def search_candidates(query: str, top_k: int = 100) -> dict:
    """
    Kullanıcının doğal dildeki aramasına göre en alakalı CV'leri vektör veritabanından döndürür.
    
    Args:
        query (str): Analiz sorusu (Örn: "3 yıl React bilen yazılımcılar")
        top_k (int): Başlangıçta aranacak maksimum CV sayısı.

    Returns:
        dict: Döndürülen bağlam metni ve meta verileri içeren eşleşen adayların listesi.
    """
    collection = get_or_create_collection()

    # Kendi arayışımızı vektöre geçirmemiz gerekiyor.
    query_embedding = embedding_model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["metadatas", "documents", "distances"]
    )

    if not results or not results["documents"] or len(results["documents"][0]) == 0:
        return {
            "context": "Veritabanında uygun aday bulunamadı.",
            "candidates": []
        }

    # Eşleşen dosyaları döndürelim ve chat'i bağlamla güçlendirelim
    matched_documents = results["documents"][0]
    matched_metadatas = results["metadatas"][0]
    matched_distances = results["distances"][0]

    query_terms = _extract_terms(query)
    scored_rows = []

    for doc, meta, dist in zip(matched_documents, matched_metadatas, matched_distances):
        isim = meta.get("isim", "Bilinmiyor")
        meslek = meta.get("meslek", "Bilinmiyor")
        dosya_adi = meta.get("dosya_adi", "")
        yetenekler_text = meta.get("yetenekler", "")

        lexical_bag = _normalize_text(" ".join([isim, meslek, dosya_adi, yetenekler_text]))
        semantic_score = max(0.0, 1.0 - float(dist))

        if query_terms:
            overlap_count = sum(1 for term in query_terms if term in lexical_bag)
            overlap_ratio = overlap_count / len(query_terms)
        else:
            overlap_ratio = 0.0

        combined_score = (semantic_score * 0.7) + (overlap_ratio * 0.3)

        scored_rows.append({
            "doc": doc,
            "meta": meta,
            "dist": float(dist),
            "combined_score": combined_score,
            "overlap_ratio": overlap_ratio,
            "name_text": _normalize_text(f"{isim} {dosya_adi}")
        })

    if not scored_rows:
        return {
            "context": "Veritabanında sorguyla eşleşen aday bulunamadı.",
            "candidates": []
        }

    best_score = max(row["combined_score"] for row in scored_rows)
    dynamic_threshold = max(0.38, best_score - 0.10)

    filtered_rows = [
        row
        for row in scored_rows
        if row["combined_score"] >= dynamic_threshold and (row["dist"] < 1.10 or row["overlap_ratio"] >= 0.5)
    ]

    # Kişi adıyla spesifik sorgularda (örn. "x kisinin cv'si"), isimle birebir eşleşmeyi zorlayalım.
    if query_terms:
        strict_name_rows = [
            row
            for row in filtered_rows
            if all(term in row["name_text"] for term in query_terms)
        ]
        if strict_name_rows:
            filtered_rows = strict_name_rows

    filtered_rows.sort(key=lambda x: x["combined_score"], reverse=True)

    # Aynı dosyanın birden fazla kez görünmesini önle.
    unique_rows = []
    seen_files = set()
    for row in filtered_rows:
        dosya_adi = row["meta"].get("dosya_adi", "")
        if dosya_adi in seen_files:
            continue
        seen_files.add(dosya_adi)
        unique_rows.append(row)

    if not unique_rows:
        return {
            "context": "Veritabanında sorguyla yeterince eşleşen aday bulunamadı.",
            "candidates": []
        }

    combined_context = "\n---\n".join(row["doc"] for row in unique_rows)
    candidates = []

    for row in unique_rows:
        meta = row["meta"]
        candidates.append({
            "isim": meta.get("isim", "Bilinmiyor"),
            "meslek": meta.get("meslek", "Bilinmiyor"),
            "deneyim": meta.get("deneyim", 0),
            "yetenekler": [sk.strip() for sk in meta.get("yetenekler", "").split(",") if sk.strip()],
            "dosya_adi": meta.get("dosya_adi", ""),
            "skor": round(row["combined_score"], 3)
        })
        
    return {
        "context": combined_context,
        "candidates": candidates
    }
