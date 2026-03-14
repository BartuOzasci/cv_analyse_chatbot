import { NavLink } from "react-router-dom";
import { Upload, MessageSquare, History, Sparkles } from "lucide-react";
import { useState, useEffect } from "react";
import { getChats } from "../services/api";

export default function Sidebar() {
  const [chats, setChats] = useState([]);

  useEffect(() => {
    fetchChats();
  }, []);

  const fetchChats = async () => {
    try {
      const data = await getChats();
      setChats(data);
    } catch (error) {
      console.error("Sohbet geçmişi yüklenemedi:", error);
    }
  };

  return (
    <aside className="hidden md:flex w-72 p-4">
      <div className="glass-panel soft-shadow rounded-2xl w-full flex flex-col overflow-hidden">
        <div className="p-5 border-b border-slate-200 bg-linear-to-r from-teal-700 to-cyan-700 text-white">
          <h2 className="text-lg font-extrabold flex items-center gap-2">
            <Sparkles className="w-5 h-5" />
            AI İşe Alım Paneli
          </h2>
          <p className="text-xs text-cyan-50 mt-1">
            Akıllı CV eşleştirme merkezi
          </p>
        </div>

        <div className="px-4 pt-4">
          <div className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-900">
            <div className="font-semibold">Toplam Sohbet</div>
            <div className="text-2xl font-extrabold mt-1">{chats.length}</div>
          </div>
        </div>

        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all ${isActive ? "bg-slate-900 text-white shadow-sm" : "text-slate-700 hover:bg-slate-100"}`
            }
          >
            <Upload className="w-5 h-5" />
            CV Yükle
          </NavLink>

          <NavLink
            to="/chat"
            end
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all ${isActive ? "bg-slate-900 text-white shadow-sm" : "text-slate-700 hover:bg-slate-100"}`
            }
          >
            <MessageSquare className="w-5 h-5" />
            Yeni Analiz Sohbeti
          </NavLink>

          <div className="pt-4 mt-4 border-t border-slate-200">
            <p className="text-xs text-slate-500 uppercase tracking-wider mb-2 flex items-center gap-1">
              <History className="w-3.5 h-3.5" />
              Geçmiş Sohbetler
            </p>
            {chats.map((chat) => (
              <NavLink
                key={chat.id}
                to={`/chat/${chat.id}`}
                className={({ isActive }) =>
                  `block px-3 py-2 text-sm rounded-lg truncate transition-all ${isActive ? "bg-slate-200 text-slate-900" : "hover:bg-slate-100 text-slate-600"}`
                }
              >
                {chat.baslik}
              </NavLink>
            ))}
          </div>
        </nav>
      </div>
    </aside>
  );
}
