import { Outlet } from "react-router-dom";
import Sidebar from "../components/Sidebar";

export default function MainLayout() {
  return (
    <div className="flex min-h-screen overflow-hidden">
      <Sidebar />
      <main className="flex-1 flex flex-col overflow-hidden p-3 md:p-5 gap-3 md:gap-5">
        <header className="glass-panel soft-shadow rounded-2xl px-5 py-4 flex flex-col md:flex-row md:items-center md:justify-between gap-2">
          <h1 className="text-lg md:text-2xl font-extrabold tracking-tight text-slate-900">
            CV Analiz & Filtreleme Asistanı
          </h1>
          <p className="text-xs md:text-sm text-slate-600">
            Yerel AI, RAG ve akıllı eşleşme ile aday seçimi
          </p>
        </header>
        <div className="flex-1 overflow-auto glass-panel rounded-2xl soft-shadow">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
