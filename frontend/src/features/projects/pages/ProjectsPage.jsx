import { useCallback, useEffect, useState } from "react";
import Button from "../../../components/common/Button";
import EmptyState from "../../../components/common/EmptyState";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import { useToast } from "../../../context/ToastContext";
import ProjectCard from "../components/ProjectCard";
import ProjectFormModal from "../components/ProjectFormModal";
import { projectService } from "../services/projectService";

export default function ProjectsPage() {
  const { showToast } = useToast();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [createOpen, setCreateOpen] = useState(false);

  const loadProjects = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await projectService.listProjects();
      setProjects(data);
    } catch (err) {
      setError(err.message || "Failed to load projects");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadProjects();
  }, [loadProjects]);

  const handleCreateProject = async (payload) => {
    await projectService.createProject(payload);
    showToast("Project created successfully", "success");
    await loadProjects();
  };

  if (loading) return <Spinner label="Loading projects..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Projects</h1>
          <p className="mt-1 text-sm text-slate-500">
            Projects you own or belong to as a team member.
          </p>
        </div>
        <Button onClick={() => setCreateOpen(true)}>+ Create Project</Button>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {projects.length === 0 ? (
        <EmptyState
          title="No accessible projects"
          description="Create a new project to start organizing tasks and inviting collaborators."
          action={
            <Button onClick={() => setCreateOpen(true)}>Create Project</Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
          {projects.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      )}

      <ProjectFormModal
        isOpen={createOpen}
        onClose={() => setCreateOpen(false)}
        onSubmit={handleCreateProject}
      />
    </div>
  );
}
