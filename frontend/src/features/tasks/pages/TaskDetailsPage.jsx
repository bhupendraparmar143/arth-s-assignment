import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import Badge from "../../../components/common/Badge";
import Button from "../../../components/common/Button";
import ConfirmDialog from "../../../components/common/ConfirmDialog";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import FormInput from "../../../components/forms/FormInput";
import FormSelect from "../../../components/forms/FormSelect";
import FormTextarea from "../../../components/forms/FormTextarea";
import { useToast } from "../../../context/ToastContext";
import { formatDateTime, toDateInputValue } from "../../../utils/date";
import { memberService } from "../../members/services/memberService";
import { taskService } from "../services/taskService";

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

export default function TaskDetailsPage() {
  const { taskId } = useParams();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [task, setTask] = useState(null);
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [assigneeId, setAssigneeId] = useState("");
  const [priority, setPriority] = useState("Medium");
  const [status, setStatus] = useState("Todo");
  const [dueDate, setDueDate] = useState("");

  const [fieldError, setFieldError] = useState("");
  const [saving, setSaving] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const syncForm = (data) => {
    setTitle(data.title || "");
    setDescription(data.description || "");
    setAssigneeId(data.assignee_id || "");
    setPriority(data.priority || "Medium");
    setStatus(data.status || "Todo");
    setDueDate(toDateInputValue(data.due_date));
  };

  const loadTask = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await taskService.getTask(taskId);
      setTask(data);
      syncForm(data);
      const memberList = await memberService.listMembers(data.project_id);
      setMembers(memberList);
    } catch (err) {
      setError(err.message || "Failed to load task details");
    } finally {
      setLoading(false);
    }
  }, [taskId]);

  useEffect(() => {
    loadTask();
  }, [loadTask]);

  const handleSave = async (e) => {
    e.preventDefault();
    setError("");
    setFieldError("");

    if (!title.trim()) {
      setFieldError("Task title cannot be empty");
      return;
    }

    setSaving(true);
    try {
      const updated = await taskService.updateTask(taskId, {
        title: title.trim(),
        description: description.trim(),
        assignee_id: assigneeId || null,
        priority,
        status,
        due_date: dueDate ? new Date(`${dueDate}T23:59:59Z`).toISOString() : null,
      });
      setTask(updated);
      syncForm(updated);
      showToast("Task updated successfully", "success");
    } catch (err) {
      setError(err.message || "Unable to update task");
    } finally {
      setSaving(false);
    }
  };

  const handleQuickStatusChange = async (nextStatus) => {
    setError("");
    setSaving(true);
    try {
      const updated = await taskService.patchTask(taskId, { status: nextStatus });
      setTask(updated);
      syncForm(updated);
      showToast(`Status updated to ${nextStatus}`, "success");
    } catch (err) {
      setError(err.message || "Unable to update status");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    setDeleting(true);
    setError("");
    try {
      await taskService.deleteTask(taskId);
      showToast("Task deleted", "info");
      navigate(`/projects/${task.project_id}`, { replace: true });
    } catch (err) {
      setError(err.message || "Unable to delete task");
      setDeleteOpen(false);
    } finally {
      setDeleting(false);
    }
  };

  if (loading) return <Spinner label="Loading task details..." />;

  if (error && !task) {
    return (
      <div className="space-y-4">
        <ErrorAlert message={error} />
        <Link to="/tasks" className="text-sm font-medium text-indigo-600 hover:text-indigo-500">
          ← Back to Tasks
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3 text-sm">
          <Link to="/tasks" className="font-medium text-indigo-600 hover:text-indigo-500">
            ← All Tasks
          </Link>
          <span className="text-slate-300">/</span>
          <Link
            to={`/projects/${task.project_id}`}
            className="font-medium text-slate-600 hover:text-indigo-600"
          >
            {task.project_name}
          </Link>
        </div>

        {task.can_delete && (
          <Button size="sm" variant="danger" onClick={() => setDeleteOpen(true)}>
            Delete Task
          </Button>
        )}
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-5">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">{task.title}</h1>
            <p className="mt-1 text-xs text-slate-500">
              Created by <strong className="text-slate-700">{task.creator?.name}</strong> on{" "}
              {formatDateTime(task.created_at)} · Updated {formatDateTime(task.updated_at)}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <Badge tone={PRIORITY_TONES[task.priority]}>{task.priority}</Badge>
            <Badge tone={STATUS_TONES[task.status]}>{task.status}</Badge>
          </div>
        </div>

        <div className="mt-5 space-y-4">
          <ErrorAlert message={error} onDismiss={() => setError("")} />

          {!task.can_edit && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-800">
              Read-only view: Under Policy 5, only the task creator or current assignee can update this task.
            </div>
          )}

          <div className="flex flex-wrap items-center gap-2 rounded-lg bg-slate-50 p-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Quick Status:
            </span>
            {["Todo", "In Progress", "Completed"].map((opt) => (
              <Button
                key={opt}
                size="sm"
                variant={task.status === opt ? "primary" : "secondary"}
                disabled={!task.can_edit || saving || task.status === opt}
                onClick={() => handleQuickStatusChange(opt)}
              >
                {opt}
              </Button>
            ))}
          </div>

          <form onSubmit={handleSave} className="space-y-4 pt-2">
            <FormInput
              id="detail-title"
              label="Title"
              value={title}
              disabled={!task.can_edit}
              onChange={(e) => setTitle(e.target.value)}
              error={fieldError}
            />

            <FormTextarea
              id="detail-description"
              label="Description"
              rows={4}
              value={description}
              disabled={!task.can_edit}
              onChange={(e) => setDescription(e.target.value)}
            />

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <FormSelect
                id="detail-assignee"
                label="Assignee"
                value={assigneeId}
                disabled={!task.can_edit}
                onChange={(e) => setAssigneeId(e.target.value)}
              >
                <option value="">Unassigned</option>
                {members.map((m) => (
                  <option key={m.user_id} value={m.user_id}>
                    {m.user.name}
                  </option>
                ))}
              </FormSelect>

              <FormSelect
                id="detail-priority"
                label="Priority"
                value={priority}
                disabled={!task.can_edit}
                onChange={(e) => setPriority(e.target.value)}
              >
                <option value="Low">Low</option>
                <option value="Medium">Medium</option>
                <option value="High">High</option>
              </FormSelect>

              <FormSelect
                id="detail-status"
                label="Status"
                value={status}
                disabled={!task.can_edit}
                onChange={(e) => setStatus(e.target.value)}
              >
                <option value="Todo">Todo</option>
                <option value="In Progress">In Progress</option>
                <option value="Completed">Completed</option>
              </FormSelect>

              <FormInput
                id="detail-due-date"
                label="Due Date"
                type="date"
                value={dueDate}
                disabled={!task.can_edit}
                onChange={(e) => setDueDate(e.target.value)}
              />
            </div>

            {task.can_edit && (
              <div className="flex items-center justify-between border-t border-slate-100 pt-4">
                <p className="text-xs text-slate-500">
                  Note: Marking a task as <strong>Completed</strong> requires an assignee, title, and description.
                </p>
                <Button type="submit" loading={saving}>
                  Save Changes
                </Button>
              </div>
            )}
          </form>
        </div>
      </div>

      <ConfirmDialog
        isOpen={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onConfirm={handleDelete}
        loading={deleting}
        title="Delete Task"
        confirmLabel="Delete Task"
        message={`Are you sure you want to permanently delete "${task.title}"? Only Todo tasks can be deleted by the project owner.`}
      />
    </div>
  );
}
