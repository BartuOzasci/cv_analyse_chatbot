import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud, FileType2, FileText, X } from "lucide-react";
import { uploadCVs } from "../services/api";
import LoadingSpinner from "../components/LoadingSpinner";

export default function UploadPage() {
  const [files, setFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadData, setUploadData] = useState(null);
  const fileInputRef = useRef(null);
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    const validFiles = selectedFiles.filter(
      (f) =>
        f.name.toLowerCase().endsWith(".pdf") ||
        f.name.toLowerCase().endsWith(".docx"),
    );
    setFiles((prev) => [...prev, ...validFiles]);
  };

  const removeFile = (indexToRemove) => {
    setFiles(files.filter((_, index) => index !== indexToRemove));
  };

  const handleUpload = async () => {
    if (files.length === 0) return;

    setIsUploading(true);
    try {
      const data = await uploadCVs(files);
      setUploadData(data);
    } catch (error) {
      console.error("Yükleme hatası:", error);
      alert("Dosyalar yüklenirken bir hata oluştu.");
    } finally {
      setIsUploading(false);
    }
  };

  const startAnalysis = () => {
    if (uploadData && uploadData.initial_message) {
      navigate("/chat", {
        state: { initialMessage: uploadData.initial_message },
      });
    } else {
      navigate("/chat");
    }
  };

  if (isUploading) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-transparent h-full">
        <LoadingSpinner message="CV'ler analiz ediliyor. Lütfen bekleyin..." />
        <p className="mt-4 text-sm text-slate-600 max-w-md text-center">
          Bu işlem cihazınızın donanımına ve dosya sayısına bağlı olarak birkaç
          dakika sürebilir (Metinler Çıkarılıyor, Yapay Zeka Özellikleri
          Ayrıştırıyor ve GPU'da Vektörleştiriliyor).
        </p>
      </div>
    );
  }

  if (uploadData) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8">
        <div className="glass-panel soft-shadow p-8 rounded-2xl text-center max-w-lg w-full border border-emerald-100">
          <div className="w-16 h-16 bg-emerald-100 text-emerald-700 rounded-full flex items-center justify-center mx-auto mb-6">
            <svg
              className="w-8 h-8"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M5 13l4 4L19 7"
              ></path>
            </svg>
          </div>
          <h2 className="text-2xl font-bold mb-2">İşlem Tamamlandı!</h2>
          <p className="text-slate-600 mb-8">
            {uploadData.processed} adet dosya başarıyla işlendi ve yapay zeka
            hafızasına eklendi.
          </p>
          <button
            onClick={startAnalysis}
            className="w-full brand-btn font-bold py-3 px-6 rounded-lg"
          >
            Analiz Et (Chat'e Geç)
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-4xl mx-auto h-full flex flex-col">
      <div className="mb-8">
        <h2 className="text-3xl font-extrabold tracking-tight text-slate-900 mb-2">
          CV'leri Yükle
        </h2>
        <p className="text-slate-600">
          Analiz edilecek PDF veya DOCX formatındaki özgeçmişleri seçin.
        </p>
      </div>

      <div
        onClick={() => fileInputRef.current?.click()}
        className="border-2 border-dashed border-teal-300 rounded-2xl p-12 text-center bg-white/70 hover:bg-white cursor-pointer transition-colors flex flex-col items-center mb-8 soft-shadow"
      >
        <UploadCloud className="w-16 h-16 text-teal-600 mb-4" />
        <h3 className="text-xl font-semibold mb-2">
          Dosyaları Buraya Sürükleyin veya Tıklayın
        </h3>
        <p className="text-slate-500 mb-6">
          Sadece PDF ve DOCX formatları desteklenmektedir.
        </p>
        <button className="bg-white border border-slate-300 text-slate-700 px-6 py-2 rounded-lg font-medium shadow-sm hover:bg-slate-50">
          Dosya Seç
        </button>
        <input
          type="file"
          multiple
          accept=".pdf,.docx"
          className="hidden"
          ref={fileInputRef}
          onChange={handleFileChange}
        />
      </div>

      {files.length > 0 && (
        <div className="glass-panel border rounded-xl p-6 soft-shadow mb-8 flex-1 overflow-auto">
          <div className="flex justify-between items-center mb-4">
            <h4 className="font-semibold text-slate-800">
              Seçili Dosyalar ({files.length})
            </h4>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {files.map((file, index) => (
              <div
                key={index}
                className="flex items-center justify-between bg-slate-50 border border-slate-200 p-3 rounded-lg"
              >
                <div className="flex items-center gap-3 overflow-hidden">
                  {file.name.endsWith(".pdf") ? (
                    <FileText className="text-red-500 shrink-0" />
                  ) : (
                    <FileType2 className="text-blue-500 shrink-0" />
                  )}
                  <span className="text-sm truncate font-medium text-slate-700">
                    {file.name}
                  </span>
                </div>
                <button
                  onClick={() => removeFile(index)}
                  className="text-slate-400 hover:text-red-500 p-1"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {files.length > 0 && (
        <div className="flex justify-end mt-auto">
          <button
            onClick={handleUpload}
            className="brand-btn font-bold py-3 px-8 rounded-lg flex items-center gap-2"
          >
            Yükle ve Ön İşlemeyi Başlat
          </button>
        </div>
      )}
    </div>
  );
}
