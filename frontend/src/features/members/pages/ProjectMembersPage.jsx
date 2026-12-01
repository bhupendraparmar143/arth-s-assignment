import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ErrorAlert from "../../../components/common/ErrorAlert";
import Spinner from "../../../components/common/Spinner";
import { projectService } from "../../projects/services/projectService";
import MemberManagementSection from "../components/MemberManagementSection";

export default function ProjectMembersPage() {
  const { projectId } = useParams();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadProject = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await projectService.getProject(projectId);
      setProject(data);
    } catch (err) {
      setError(err.message || "Unable to load project");
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadProject();
  }, [loadProject]);

  if (loading) return <Spinner label="Loading project members..." />;

  if (error) {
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
    <div className="space-y-6">
      <div>
        <Link
          to={`/projects/${projectId}`}
          className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
        >
          ← Back to {project?.name}
        </Link>
        <h1 className="mt-2 text-2xl font-bold text-slate-900">
          Manage Members — {project?.name}
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Project members can view this project and create tasks. Only the project owner can add or remove members.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <MemberManagementSection
          projectId={projectId}
          isOwner={Boolean(project?.is_owner)}
          onMembersChanged={loadProject}
        />
      </div>
    </div>
  );
}
