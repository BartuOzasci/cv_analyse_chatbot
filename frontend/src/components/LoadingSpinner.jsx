export default function LoadingSpinner({ message = "İşleniyor..." }) {
  return (
    <div className="flex flex-col items-center justify-center p-8">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-teal-700 mb-4"></div>
      <p className="text-slate-600 font-medium animate-pulse">{message}</p>
    </div>
  );
}
