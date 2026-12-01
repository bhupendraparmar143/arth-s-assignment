import { Link } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import { formatDate } from "../../../utils/date";

export default function ProjectCard({ project }) {
  return (
    <Link
      to={`/projects/${project.id}`}
      className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
    >
      <div>
        <div className="flex items-start justify-between gap-2">
          <h3 className="text-lg font-semibold text-slate-900">{project.name}</h3>
          {project.is_owner ? (
            <Badge tone="indigo">Owner</Badge>
          ) : (
            <Badge tone="slate">Member</Badge>
          )}
        </div>
        <p className="mt-2 line-clamp-2 text-sm text-slate-600">
          {project.description || "No description provided."}
        </p>
      </div>

      <div className="mt-5 border-t border-slate-100 pt-4 text-xs text-slate-500">
        <div className="flex items-center justify-between">
          <span>Owner: {project.owner?.name}</span>
          <span>Created {formatDate(project.created_at)}</span>
        </div>
        <div className="mt-2 flex items-center gap-3 font-medium text-slate-700">
          <span>{project.member_count} members</span>
          <span>·</span>
          <span>{project.task_count} tasks</span>
        </div>
      </div>
    </Link>
  );
}
