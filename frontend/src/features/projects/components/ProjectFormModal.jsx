import { useEffect, useState } from "react";
import Button from "../../../components/common/Button";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Modal from "../../../components/common/Modal";
import FormInput from "../../../components/forms/FormInput";
import FormTextarea from "../../../components/forms/FormTextarea";

export default function ProjectFormModal({
  isOpen,
  onClose,
  onSubmit,
  initialProject = null,
}) {
  const isEditing = Boolean(initialProject);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [fieldError, setFieldError] = useState("");
  const [apiError, setApiError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setName(initialProject?.name || "");
      setDescription(initialProject?.description || "");
      setFieldError("");
      setApiError("");
    }
  }, [isOpen, initialProject]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFieldError("");
    setApiError("");

    if (name.trim().length < 2) {
      setFieldError("Project name must be at least 2 characters");
      return;
    }

    setSaving(true);
    try {
      await onSubmit({
        name: name.trim(),
        description: description.trim(),
      });
      onClose();
    } catch (err) {
      setApiError(err.message || "Failed to save project");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={isEditing ? "Edit Project" : "Create New Project"}
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        <ErrorAlert message={apiError} onDismiss={() => setApiError("")} />

        <FormInput
          id="project-name"
          label="Project Name"
          placeholder="e.g., Customer Portal v2"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={fieldError}
        />

        <FormTextarea
          id="project-description"
          label="Description"
          placeholder="Describe project goals and scope..."
          rows={4}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />

        <div className="flex justify-end gap-3 pt-2">
          <Button variant="secondary" onClick={onClose} disabled={saving}>
            Cancel
          </Button>
          <Button type="submit" loading={saving}>
            {isEditing ? "Save Changes" : "Create Project"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
