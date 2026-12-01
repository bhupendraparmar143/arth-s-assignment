import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "../features/auth/components/ProtectedRoute";
import PublicOnlyRoute from "../features/auth/components/PublicOnlyRoute";
import LoginPage from "../features/auth/pages/LoginPage";
import ProfilePage from "../features/auth/pages/ProfilePage";
import RegisterPage from "../features/auth/pages/RegisterPage";
import { useAuth } from "../features/auth/hooks/useAuth";
import DashboardPage from "../features/dashboard/pages/DashboardPage";
import ProjectMembersPage from "../features/members/pages/ProjectMembersPage";
import ProjectDetailsPage from "../features/projects/pages/ProjectDetailsPage";
import ProjectsPage from "../features/projects/pages/ProjectsPage";
import AppLayout from "../layouts/AppLayout";
import AuthLayout from "../layouts/AuthLayout";

function TasksPlaceholder() {
  const { user } = useAuth();
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <h1 className="text-2xl font-bold text-slate-900">Tasks</h1>
      <p className="mt-1 text-sm text-slate-600">
        Signed in as {user?.name}. Kanban board, search, filtering, pagination, and task detail pages will be wired in Phase 12.
      </p>
    </div>
  );
}

export default function AppRouter() {
  return (
    <Routes>
      <Route element={<PublicOnlyRoute />}>
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/projects" element={<ProjectsPage />} />
          <Route path="/projects/:projectId" element={<ProjectDetailsPage />} />
          <Route
            path="/projects/:projectId/members"
            element={<ProjectMembersPage />}
          />
          <Route path="/tasks" element={<TasksPlaceholder />} />
          <Route path="/tasks/:taskId" element={<TasksPlaceholder />} />
          <Route path="/profile" element={<ProfilePage />} />
        </Route>
      </Route>

      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
