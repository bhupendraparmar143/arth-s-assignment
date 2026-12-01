export default function Spinner({ label = "Loading...", size = "md" }) {
  const sizes = {
    sm: "h-4 w-4",
    md: "h-7 w-7",
    lg: "h-10 w-10",
  };
  return (
    <div className="flex flex-col items-center justify-center gap-2 py-8 text-slate-500">
      <div
        className={`${sizes[size]} animate-spin rounded-full border-2 border-indigo-600 border-t-transparent`}
      />
      {label && <span className="text-sm">{label}</span>}
    </div>
  );
}
