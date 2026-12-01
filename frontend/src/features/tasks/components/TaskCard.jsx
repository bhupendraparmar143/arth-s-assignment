import { useState } from "react";
import { Link } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import { formatDate } from "../../../utils/date";

const PRIORITY_TONES = {
  Low: "slate",
  Medium: "indigo",
  High: "red",
};

const STATUS_OPTIONS = ["Todo", "In Progress", "Completed"];

export default function TaskCard({ task, onStatusChange }) {
  const [updating, setUpdating] = useState(false);

  const handleStatusSelect = async (e) => {
    const nextStatus = e.target.value;
    if (nextStatus === task.status || !onStatusChange) return;
    setUpdating(true);
    try {
      await onStatusChange(task, nextStatus);
    } finally {
      setUpdating(false);
    }
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-indigo-200 hover:shadow">
      <div className="flex items-start justify-between gap-2">
        <Link
          to={`/tasks/${task.id}`}
          className="text-sm font-semibold text-slate-900 hover:text-indigo-600"
        >
          {task.title}
        </Link>
        <Badge tone={PRIORITY_TONES[task.priority]}>{task.priority}</Badge>
      </div>

      {task.description && (
        <p className="mt-1.5 line-clamp-2 text-xs text-slate-600">
          {task.description}
        </p>
      )}

      <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
        <Link
          to={`/projects/${task.project_id}`}
          className="font-medium text-indigo-600 hover:underline"
        >
          {task.project_name}
        </Link>
        <span>·</span>
        <span>{task.assignee ? task.assignee.name : "Unassigned"}</span>
        {task.due_date && (
          <>
            <span>·</span>
            <span>Due {formatDate(task.due_date)}</span>
          </>
        )}
      </div>

      <div className="mt-3 flex items-center justify-between gap-2 border-t border-slate-100 pt-3">
        <select
          aria-label={`Change status for ${task.title}`}
          value={task.status}
          disabled={!task.can_edit || updating}
          onChange={handleStatusSelect}
          className="rounded-md border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-700 focus:border-indigo-500 focus:outline-none disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-400"
        >
          {STATUS_OPTIONS.map((opt) => (
            <option key={opt} value={opt}>
              {opt}
            </option>
          ))}
        </select>

        <Link
          to={`/tasks/${task.id}`}
          className="text-xs font-medium text-slate-500 hover:text-indigo-600"
        >
          Details →
        </Link>
      </div>
    </div>
  );
}
