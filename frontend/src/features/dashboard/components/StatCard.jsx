export default function StatCard({ label, value, helper, tone = "indigo" }) {
  const accents = {
    indigo: "border-t-indigo-500",
    emerald: "border-t-emerald-500",
    amber: "border-t-amber-500",
    slate: "border-t-slate-500",
    sky: "border-t-sky-500",
  };

  return (
    <div
      className={`rounded-xl border border-slate-200 border-t-4 bg-white p-5 shadow-sm ${
        accents[tone] || accents.indigo
      }`}
    >
      <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
        {label}
      </p>
      <p className="mt-2 text-3xl font-bold text-slate-900">{value}</p>
      {helper && <p className="mt-1 text-xs text-slate-500">{helper}</p>}
    </div>
  );
}
