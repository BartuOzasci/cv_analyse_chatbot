import BotIcon from "./BotIcon";
import CvCard from "./CvCard";
import { User } from "lucide-react";

export default function ChatBubble({ message }) {
  const isUser = message.rol === "user";

  return (
    <div
      className={`flex w-full mb-6 ${isUser ? "justify-end" : "justify-start"}`}
    >
      <div
        className={`flex max-w-[80%] ${isUser ? "flex-row-reverse" : "flex-row"} items-end gap-3`}
      >
        {/* Avatar */}
        <div
          className={`shrink-0 w-10 h-10 rounded-full flex items-center justify-center shadow-sm ${isUser ? "bg-blue-600 text-white" : "bg-green-600 text-white"}`}
        >
          {isUser ? <User className="w-6 h-6" /> : <BotIcon />}
        </div>

        {/* Mesaj İçeriği */}
        <div className="flex flex-col">
          <div
            className={`p-4 rounded-2xl ${isUser ? "bg-slate-900 text-white rounded-br-none" : "bg-white border border-slate-200 rounded-bl-none text-slate-800 shadow-sm"}`}
          >
            <p className="whitespace-pre-wrap leading-relaxed text-sm md:text-base">
              {message.icerik}
            </p>
          </div>

          {/* Eğer asistan mesajıysa ve adaylar varsa render et */}
          {!isUser && message.adaylar && message.adaylar.length > 0 && (
            <div className="mt-3">
              <p className="text-xs text-slate-500 font-semibold mb-2">
                Eşleşen Adaylar ({message.adaylar.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {message.adaylar.map((candidate, idx) => (
                  <CvCard key={idx} candidate={candidate} />
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
