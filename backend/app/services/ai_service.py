"""
backend/app/services/ai_service.py

Bu servis, lokal Ollama modeli ile iki işi yapar:
1) CV metnini yapılandırılmış JSON'a dönüştürme
2) Filtrelenmiş aday bağlamıyla sohbet yanıtı üretme
"""

import json
import ollama

MODEL_NAME = "llama3.2"


def parse_cv_text_to_json(cv_text: str, file_name: str) -> dict:
    """
    Ham CV metnini Ollama kullanarak beklenen JSON şemasına dönüştürür.
    """
    schema = {
        "dosya_adi": file_name,
        "isim_soyad": "",
        "meslek": "",
        "deneyim_yili": 0,
        "yetenekler": [],
        "kisa_ozet": "",
    }

    prompt = f"""
Aşağıdaki CV metnini analiz et ve SADECE JSON döndür.
Açıklama yazma.

Kurallar:
- "isim_soyad": aday adı ve soyadı.
- "meslek": ana meslek/rol.
- "deneyim_yili": tam sayı; belirsizse 0.
- "yetenekler": en önemli teknik veya mesleki yetenekler (dizi).
- "kisa_ozet": 1-2 cümle profesyonel özet (Türkçe).

CV Metni:
---
{cv_text[:3000]}
---

JSON ŞEMASI:
{{
  "dosya_adi": "{file_name}",
  "isim_soyad": "isim",
  "meslek": "meslek",
  "deneyim_yili": 0,
  "yetenekler": ["yetenek1", "yetenek2"],
  "kisa_ozet": "özet metni"
}}
"""

    try:
        response = ollama.generate(model=MODEL_NAME, prompt=prompt, format="json")
        parsed_data = json.loads(response["response"])
        if parsed_data.get("dosya_adi") != file_name:
            parsed_data["dosya_adi"] = file_name
        return parsed_data
    except Exception as e:
        print(f"Ollama JSON Çıkarım Hatası - Dosya: {file_name} -> {e}")
        return schema


def chat_with_bot(query: str, retrieved_context: str) -> str:
    """
    Filtrelenmiş aday bağlamını kullanarak kullanıcıya kısa ve net yanıt üretir.
    """
    prompt = f"""
Sen uzman bir İnsan Kaynakları ve Teknik İşe Alım asistanısın.

Elindeki veri yalnızca filtrelenmiş ve eşleşmiş adaylardan oluşur.
Bağlam dışında isim, deneyim, teknoloji veya sayı uydurma.

Bağlam Verisi:
{retrieved_context}

Kullanıcı Sorusu:
{query}

Yanıt Kuralları:
- Türkçe, net, profesyonel ve kısa yaz.
- Sadece bağlamdaki adayları değerlendir.
- Eşleşen aday yoksa: "Bu kriterlere uygun aday bulunamadı." anlamında yanıt ver.
- Eşleşme varsa önce toplam aday sayısını söyle.
- Sonra her aday için tek satırda: isim, meslek, deneyim yılı, 2-3 kritik yetenek.
- Kullanıcı belirli isim sorarsa sadece o kişi(ler)i listele.
"""

    try:
        response = ollama.generate(model=MODEL_NAME, prompt=prompt)
        return response["response"]
    except Exception as e:
        print(f"AI Chat Hatası: {e}")
        return "Sistemsel bir hata oluştu, lütfen tekrar deneyiniz."
