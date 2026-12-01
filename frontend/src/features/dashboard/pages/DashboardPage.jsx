import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import Button from "../../../components/common/Button";
import EmptyState from "../../../components/common/EmptyState";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import { formatDate } from "../../../utils/date";
import { useAuth } from "../../auth/hooks/useAuth";
import StatCard from "../components/StatCard";
import { dashboardService } from "../services/dashboardService";

const STATUS_TONES = {
  Todo: "slate",
  "In Progress": "amber",
  Completed: "emerald",
};

const PRIORITY_TONES = {
  Low: "slate",
  Medium: "indigo",
  High: "red",
};

export default function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadStats = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await dashboardService.getStats();
      setStats(data);
    } catch (err) {
      setError(err.message || "Failed to load dashboard statistics");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  if (loading) return <Spinner label="Loading dashboard..." />;

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.name}
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Overview of projects and tasks you have access to.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/projects">
            <Button variant="secondary">View Projects</Button>
          </Link>
          <Link to="/tasks">
            <Button>Task Board</Button>
          </Link>
        </div>
      </div>

      {error && (
        <ErrorAlert
          message={error}
          onDismiss={() => setError("")}
        />
      )}

      {stats && (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
            <StatCard
              label="Total Projects"
              value={stats.total_projects}
              helper="Projects you belong to"
              tone="indigo"
            />
            <StatCard
              label="Active Projects"
              value={stats.active_projects}
              helper="With pending tasks"
              tone="sky"
            />
            <StatCard
              label="Total Tasks"
              value={stats.total_tasks}
              helper={`${stats.todo_tasks} Todo · ${stats.in_progress_tasks} Active`}
              tone="slate"
            />
            <StatCard
              label="Pending Tasks"
              value={stats.pending_tasks}
              helper="Todo + In Progress"
              tone="amber"
            />
            <StatCard
              label="Completed Tasks"
              value={stats.completed_tasks}
              helper="Marked Completed"
              tone="emerald"
            />
            <StatCard
              label="Assigned to Me"
              value={stats.assigned_to_me_tasks}
              helper={`${stats.priority_breakdown?.high ?? 0} High priority`}
              tone="indigo"
            />
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="mb-4 flex items-center justify-between">
                <h2 className="text-lg font-semibold text-slate-900">
                  Recent Projects
                </h2>
                <Link
                  to="/projects"
                  className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
                >
                  All projects →
                </Link>
              </div>

              {stats.recent_projects.length === 0 ? (
                <EmptyState
                  title="No projects yet"
                  description="Create your first project or ask a project owner to add you."
                  action={
                    <Link to="/projects">
                      <Button size="sm">Go to Projects</Button>
                    </Link>
                  }
                />
              ) : (
                <ul className="divide-y divide-slate-100">
                  {stats.recent_projects.map((project) => (
                    <li key={project.id} className="py-3 first:pt-0 last:pb-0">
                      <Link
                        to={`/projects/${project.id}`}
                        className="flex items-start justify-between gap-3 rounded-lg p-2 transition hover:bg-slate-50"
                      >
                        <div className="min-w-0">
                          <p className="truncate font-medium text-slate-900">
                            {project.name}
                          </p>
                          <p className="mt-0.5 truncate text-xs text-slate-500">
                            {project.description || "No description"}
                          </p>
                        </div>
                        <div className="flex shrink-0 items-center gap-2">
                          <Badge tone="slate">{project.task_count} tasks</Badge>
                          {project.is_owner && <Badge tone="indigo">Owner</Badge>}
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="mb-4 flex items-center justify-between">
                <h2 className="text-lg font-semibold text-slate-900">
                  Recent Tasks
                </h2>
                <Link
                  to="/tasks"
                  className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
                >
                  All tasks →
                </Link>
              </div>

              {stats.recent_tasks.length === 0 ? (
                <EmptyState
                  title="No tasks yet"
                  description="Tasks created inside your projects will appear here."
                />
              ) : (
                <ul className="divide-y divide-slate-100">
                  {stats.recent_tasks.map((task) => (
                    <li key={task.id} className="py-3 first:pt-0 last:pb-0">
                      <Link
                        to={`/tasks/${task.id}`}
                        className="flex items-start justify-between gap-3 rounded-lg p-2 transition hover:bg-slate-50"
                      >
                        <div className="min-w-0">
                          <p className="truncate font-medium text-slate-900">
                            {task.title}
                          </p>
                          <p className="mt-0.5 text-xs text-slate-500">
                            {task.project_name} · Due {formatDate(task.due_date)}
                          </p>
                        </div>
                        <div className="flex shrink-0 items-center gap-1.5">
                          <Badge tone={PRIORITY_TONES[task.priority]}>
                            {task.priority}
                          </Badge>
                          <Badge tone={STATUS_TONES[task.status]}>
                            {task.status}
                          </Badge>
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </>
      )}
    </div>
  );
}
