import { useEffect, useState } from "react";
import Button from "../../../components/common/Button";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Modal from "../../../components/common/Modal";
import FormInput from "../../../components/forms/FormInput";
import FormSelect from "../../../components/forms/FormSelect";
import FormTextarea from "../../../components/forms/FormTextarea";
import { memberService } from "../../members/services/memberService";
import { projectService } from "../../projects/services/projectService";
import { taskService } from "../services/taskService";

export default function TaskFormModal({
  isOpen,
  onClose,
  onCreated,
  defaultProjectId = "",
}) {
  const [projects, setProjects] = useState([]);
  const [members, setMembers] = useState([]);

  const [projectId, setProjectId] = useState(defaultProjectId);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [assigneeId, setAssigneeId] = useState("");
  const [priority, setPriority] = useState("Medium");
  const [dueDate, setDueDate] = useState("");

  const [fieldErrors, setFieldErrors] = useState({});
  const [apiError, setApiError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    setProjectId(defaultProjectId || "");
    setTitle("");
    setDescription("");
    setAssigneeId("");
    setPriority("Medium");
    setDueDate("");
    setFieldErrors({});
    setApiError("");

    projectService
      .listProjects()
      .then((list) => {
        setProjects(list);
        if (!defaultProjectId && list.length > 0) {
          setProjectId(list[0].id);
        }
      })
      .catch((err) => {
        setApiError(err.message || "Unable to load projects");
      });
  }, [isOpen, defaultProjectId]);

  useEffect(() => {
    if (!isOpen || !projectId) {
      setMembers([]);
      return;
    }

    let active = true;
    memberService
      .listMembers(projectId)
      .then((list) => {
        if (active) setMembers(list);
      })
      .catch(() => {
        if (active) setMembers([]);
      });

    return () => {
      active = false;
    };
  }, [isOpen, projectId]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError("");
    const errors = {};
    if (!projectId) errors.projectId = "Please select a project";
    if (!title.trim()) errors.title = "Task title is required";
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setSaving(true);
    try {
      const payload = {
        title: title.trim(),
        description: description.trim(),
        assignee_id: assigneeId || null,
        priority,
        due_date: dueDate ? new Date(`${dueDate}T23:59:59Z`).toISOString() : null,
      };
      const created = await taskService.createTask(projectId, payload);
      onCreated?.(created);
      onClose();
    } catch (err) {
      setApiError(err.message || "Failed to create task");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Create New Task">
      <form onSubmit={handleSubmit} className="space-y-4">
        <ErrorAlert message={apiError} onDismiss={() => setApiError("")} />

        <FormSelect
          id="task-project"
          label="Project"
          value={projectId}
          disabled={Boolean(defaultProjectId)}
          onChange={(e) => {
            setProjectId(e.target.value);
            setAssigneeId("");
          }}
          error={fieldErrors.projectId}
        >
          <option value="">Select a project...</option>
          {projects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </FormSelect>

        <FormInput
          id="task-title"
          label="Title"
          placeholder="e.g., Implement JWT validation"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          error={fieldErrors.title}
        />

        <FormTextarea
          id="task-description"
          label="Description"
          placeholder="Describe acceptance criteria and task details..."
          rows={3}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <FormSelect
            id="task-assignee"
            label="Assignee"
            value={assigneeId}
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
            id="task-priority"
            label="Priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
          >
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </FormSelect>
        </div>

        <FormInput
          id="task-due-date"
          label="Due Date (optional)"
          type="date"
          value={dueDate}
          onChange={(e) => setDueDate(e.target.value)}
        />

        <div className="flex justify-end gap-3 pt-2">
          <Button variant="secondary" onClick={onClose} disabled={saving}>
            Cancel
          </Button>
          <Button type="submit" loading={saving}>
            Create Task
          </Button>
        </div>
      </form>
    </Modal>
  );
}
