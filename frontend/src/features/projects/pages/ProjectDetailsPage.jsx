import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import Button from "../../../components/common/Button";
import ConfirmDialog from "../../../components/common/ConfirmDialog";
import EmptyState from "../../../components/common/EmptyState";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import { useToast } from "../../../context/ToastContext";
import { formatDate, formatDateTime } from "../../../utils/date";
import MemberManagementSection from "../../members/components/MemberManagementSection";
import TaskFormModal from "../../tasks/components/TaskFormModal";
import { taskService } from "../../tasks/services/taskService";
import ProjectFormModal from "../components/ProjectFormModal";
import { projectService } from "../services/projectService";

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

export default function ProjectDetailsPage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [activity, setActivity] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [editOpen, setEditOpen] = useState(false);
  const [createTaskOpen, setCreateTaskOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [projData, taskData, activityData] = await Promise.all([
        projectService.getProject(projectId),
        taskService.listProjectTasks(projectId),
        projectService.getProjectActivity(projectId),
      ]);
      setProject(projData);
      setTasks(taskData);
      setActivity(activityData);
    } catch (err) {
      setError(err.message || "Failed to load project details");
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleUpdateProject = async (payload) => {
    const updated = await projectService.updateProject(projectId, payload);
    setProject(updated);
    showToast("Project updated", "success");
  };

  const handleDeleteProject = async () => {
    setDeleting(true);
    try {
      await projectService.deleteProject(projectId);
      showToast("Project deleted", "info");
      navigate("/projects", { replace: true });
    } catch (err) {
      setError(err.message || "Unable to delete project");
      setDeleteOpen(false);
    } finally {
      setDeleting(false);
    }
  };

  if (loading) return <Spinner label="Loading project details..." />;

  if (error && !project) {
    return (
      <div className="space-y-4">
        <ErrorAlert message={error} />
        <Link to="/projects" className="text-sm font-medium text-indigo-600 hover:text-indigo-500">
          ← Back to Projects
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <Link to="/projects" className="text-sm font-medium text-indigo-600 hover:text-indigo-500">
          ← Back to Projects
        </Link>

        <div className="mt-3 flex flex-col justify-between gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm sm:flex-row sm:items-start">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2.5">
              <h1 className="text-2xl font-bold text-slate-900">{project.name}</h1>
              {project.is_owner ? (
                <Badge tone="indigo">Project Owner</Badge>
              ) : (
                <Badge tone="slate">Project Member</Badge>
              )}
            </div>
            <p className="text-sm text-slate-600">
              {project.description || "No description provided."}
            </p>
            <div className="flex flex-wrap items-center gap-4 pt-1 text-xs text-slate-500">
              <span>
                Owner: <strong className="text-slate-700">{project.owner?.name}</strong>
              </span>
              <span>Members: {project.member_count}</span>
              <span>Tasks: {project.task_count}</span>
              <span>Created {formatDate(project.created_at)}</span>
            </div>
          </div>

          <div className="flex shrink-0 flex-wrap items-center gap-2">
            <Button size="sm" onClick={() => setCreateTaskOpen(true)}>
              + Create Task
            </Button>
            {project.is_owner && (
              <>
                <Button size="sm" variant="secondary" onClick={() => setEditOpen(true)}>
                  Edit
                </Button>
                <Button size="sm" variant="danger" onClick={() => setDeleteOpen(true)}>
                  Delete
                </Button>
              </>
            )}
          </div>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError("")} />

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">Project Tasks</h2>
            <p className="text-xs text-slate-500">
              Click any task to view details, update status, or manage assignment.
            </p>
          </div>
          <Link
            to={`/tasks?project_id=${project.id}`}
            className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
          >
            Open in Task Board →
          </Link>
        </div>

        {tasks.length === 0 ? (
          <EmptyState
            title="No tasks in this project"
            description="Create the first task to start tracking progress."
            action={
              <Button size="sm" onClick={() => setCreateTaskOpen(true)}>
                Create Task
              </Button>
            }
          />
        ) : (
          <div className="divide-y divide-slate-100">
            {tasks.map((task) => (
              <Link
                key={task.id}
                to={`/tasks/${task.id}`}
                className="flex flex-col justify-between gap-2 py-3 transition hover:bg-slate-50 sm:flex-row sm:items-center sm:px-2"
              >
                <div className="min-w-0">
                  <p className="truncate font-medium text-slate-900">{task.title}</p>
                  <p className="text-xs text-slate-500">
                    Assignee: {task.assignee?.name || "Unassigned"} · Due{" "}
                    {formatDate(task.due_date)}
                  </p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <Badge tone={PRIORITY_TONES[task.priority]}>{task.priority}</Badge>
                  <Badge tone={STATUS_TONES[task.status]}>{task.status}</Badge>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">Project Members</h2>
            <p className="text-xs text-slate-500">
              {project.is_owner
                ? "Add registered users or remove non-owner members."
                : "Collaborators with access to this project."}
            </p>
          </div>
          <Link
            to={`/projects/${project.id}/members`}
            className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
          >
            Full member view →
          </Link>
        </div>

        <MemberManagementSection
          projectId={project.id}
          isOwner={project.is_owner}
          onMembersChanged={loadData}
        />
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">Activity Timeline</h2>
        <p className="mb-4 text-xs text-slate-500">
          Recent audit events recorded for this project.
        </p>

        {activity.length === 0 ? (
          <p className="text-sm text-slate-500">No activity recorded yet.</p>
        ) : (
          <ol className="space-y-3 border-l-2 border-slate-200 pl-4">
            {activity.map((event) => (
              <li key={event.id} className="relative text-sm">
                <span className="absolute -left-[21px] top-1.5 h-2.5 w-2.5 rounded-full bg-indigo-500" />
                <p className="font-medium text-slate-900">{event.summary}</p>
                <p className="text-xs text-slate-500">
                  {event.actor?.name || "System"} · {event.event_type} ·{" "}
                  {formatDateTime(event.created_at)}
                </p>
              </li>
            ))}
          </ol>
        )}
      </section>

      <ProjectFormModal
        isOpen={editOpen}
        onClose={() => setEditOpen(false)}
        onSubmit={handleUpdateProject}
        initialProject={project}
      />

      <TaskFormModal
        isOpen={createTaskOpen}
        onClose={() => setCreateTaskOpen(false)}
        defaultProjectId={project.id}
        onCreated={async () => {
          showToast("Task created successfully", "success");
          await loadData();
        }}
      />

      <ConfirmDialog
        isOpen={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onConfirm={handleDeleteProject}
        loading={deleting}
        title="Delete Project"
        confirmLabel="Delete Project"
        message={`Are you sure you want to delete "${project.name}"? All tasks and memberships in this project will be permanently deleted.`}
      />
    </div>
  );
}
