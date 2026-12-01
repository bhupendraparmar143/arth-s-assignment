import TaskCard from "./TaskCard";

const COLUMNS = [
  { key: "Todo", label: "Todo", accent: "border-t-slate-400" },
  { key: "In Progress", label: "In Progress", accent: "border-t-amber-500" },
  { key: "Completed", label: "Completed", accent: "border-t-emerald-500" },
];

export default function TaskKanbanBoard({ tasks, onStatusChange }) {
  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
      {COLUMNS.map((column) => {
        const colTasks = tasks.filter((t) => t.status === column.key);
        return (
          <div
            key={column.key}
            className={`flex flex-col rounded-xl border border-slate-200 border-t-4 bg-slate-100/70 p-4 ${column.accent}`}
          >
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-800">
                {column.label}
              </h3>
              <span className="rounded-full bg-white px-2.5 py-0.5 text-xs font-semibold text-slate-600 shadow-sm">
                {colTasks.length}
              </span>
            </div>

            {colTasks.length === 0 ? (
              <div className="rounded-lg border border-dashed border-slate-300 bg-white/50 p-6 text-center text-xs text-slate-500">
                No {column.label.toLowerCase()} tasks
              </div>
            ) : (
              <div className="space-y-3">
                {colTasks.map((task) => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    onStatusChange={onStatusChange}
                  />
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
