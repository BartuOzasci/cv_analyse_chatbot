import { Briefcase, Award, FileText, Target } from "lucide-react";
import { getDownloadUrl } from "../services/api";

export default function CvCard({ candidate }) {
  if (!candidate) return null;

  return (
    <div className="bg-white/95 border border-slate-200 rounded-2xl soft-shadow p-5 hover:shadow-lg transition-all max-w-sm w-full mx-2 my-2 mt-4 inline-block">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="font-bold text-lg text-slate-900 border-b border-slate-200 pb-1 inline-block">
            {candidate.isim}
          </h3>
          <p className="text-teal-700 text-sm font-semibold mt-2 flex items-center gap-1">
            <Briefcase className="w-4 h-4" />
            {candidate.meslek}
          </p>
        </div>
        <span className="bg-slate-100 text-slate-700 text-xs font-bold px-2 py-1 rounded-full flex items-center gap-1">
          <Award className="w-3 h-3" />
          {candidate.deneyim} Yıl
        </span>
      </div>

      {typeof candidate.skor === "number" && (
        <div className="mb-4 rounded-lg bg-teal-50 border border-teal-100 px-3 py-2 text-xs text-teal-900 font-semibold flex items-center gap-2">
          <Target className="w-4 h-4" />
          Eşleşme Skoru: %
          {Math.max(0, Math.min(100, Math.round(candidate.skor * 100)))}
        </div>
      )}

      <div className="mb-4">
        <p className="text-xs text-slate-500 uppercase font-semibold mb-2">
          Yetenekler
        </p>
        <div className="flex flex-wrap gap-1">
          {candidate.yetenekler &&
            candidate.yetenekler.map((skill, index) => (
              <span
                key={index}
                className="bg-slate-50 text-slate-700 text-xs px-2 py-1 rounded-md border border-slate-200"
              >
                {skill}
              </span>
            ))}
        </div>
      </div>

      <div className="mt-4 pt-4 border-t flex justify-end">
        <a
          href={getDownloadUrl(candidate.dosya_adi)}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 text-sm text-white brand-btn px-4 py-2 rounded-lg"
        >
          <FileText className="w-4 h-4" />
          CV'yi İndir
        </a>
      </div>
    </div>
  );
}
