import { useState, useEffect, useRef } from "react";
import { useLocation, useParams } from "react-router-dom";
import { Send, Sparkles } from "lucide-react";
import ChatBubble from "../components/ChatBubble";
import { sendMessage, getChatHistory } from "../services/api";

export default function ChatbotPage() {
  const { chatId } = useParams();
  const location = useLocation();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [currentChatId, setCurrentChatId] = useState(chatId || null);
  const messagesEndRef = useRef(null);

  // İlk mesaj veya geçmiş mesajları yükleme
  useEffect(() => {
    if (chatId) {
      loadHistory(chatId);
    } else if (location.state?.initialMessage && messages.length === 0) {
      setMessages([
        {
          rol: "assistant",
          icerik: location.state.initialMessage,
        },
      ]);
    } else if (messages.length === 0) {
      setMessages([
        {
          rol: "assistant",
          icerik:
            "Merhaba! CV'ler analiz edildi. Nasıl bir aday arıyorsunuz? (Örn: 'React bilen ve 3 yıl üzeri deneyimli yazılımcılar')",
        },
      ]);
    }
  }, [chatId, location.state]);

  // Otomatik kaydırma
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const loadHistory = async (id) => {
    try {
      const history = await getChatHistory(id);
      setMessages(history);
      setCurrentChatId(id);
    } catch (error) {
      console.error("Geçmiş yüklenemedi:", error);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput("");

    // UI'ı hemen güncelle
    const newUserMsg = { rol: "user", icerik: userMessage };
    setMessages((prev) => [...prev, newUserMsg]);
    setIsLoading(true);

    try {
      const response = await sendMessage(currentChatId, userMessage);

      // Eğer yeni bir sohbetse ID'yi güncelle
      if (!currentChatId && response.sohbet_id) {
        setCurrentChatId(response.sohbet_id);
      }

      setMessages((prev) => [
        ...prev,
        {
          rol: "assistant",
          icerik: response.cevap,
          adaylar: response.adaylar,
        },
      ]);
    } catch (error) {
      console.error("Mesaj gönderme hatası:", error);
      setMessages((prev) => [
        ...prev,
        {
          rol: "assistant",
          icerik: "Üzgünüm, bir bağlantı hatası oluştu. Lütfen tekrar deneyin.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full relative">
      {/* Messages Area */}
      <div className="border-b border-slate-200 px-4 md:px-8 py-4 bg-white/70">
        <div className="max-w-4xl mx-auto flex items-center justify-between gap-3">
          <div>
            <h2 className="text-base md:text-lg font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-teal-700" />
              Akıllı Eşleşme Sohbeti
            </h2>
            <p className="text-xs md:text-sm text-slate-600">
              Aradığınız profile göre sadece ilgili adaylar listelenir.
            </p>
          </div>
          <div className="text-xs text-slate-500 bg-slate-100 rounded-full px-3 py-1">
            Mesaj: {messages.length}
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 md:p-8">
        <div className="max-w-4xl mx-auto flex flex-col justify-end min-h-full">
          {messages.map((msg, index) => (
            <ChatBubble key={index} message={msg} />
          ))}

          {isLoading && (
            <div className="flex justify-start mb-6">
              <div className="bg-gray-100 rounded-2xl rounded-bl-none px-5 py-4 text-gray-500 text-sm flex gap-2 items-center">
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></span>
                <span
                  className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                  style={{ animationDelay: "0.2s" }}
                ></span>
                <span
                  className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                  style={{ animationDelay: "0.4s" }}
                ></span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="border-t border-slate-200 bg-white/80 p-4">
        <form
          onSubmit={handleSend}
          className="max-w-4xl mx-auto relative flex items-center"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Aramak istediğiniz profili yazın..."
            className="w-full bg-white border border-slate-300 rounded-full pl-6 pr-14 py-4 shadow-sm focus:outline-none focus:ring-2 focus:ring-teal-600 focus:border-transparent transition-all"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="absolute right-2 p-2 brand-btn rounded-full disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
        <p className="text-center text-xs text-slate-500 mt-3">
          Yapay zeka modelleri bazen hatalı veya eksik bilgi üretebilir.
          Orijinal CV'leri kontrol etmeyi unutmayın.
        </p>
      </div>
    </div>
  );
}
