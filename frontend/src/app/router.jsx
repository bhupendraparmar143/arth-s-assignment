import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "../features/auth/components/ProtectedRoute";
import PublicOnlyRoute from "../features/auth/components/PublicOnlyRoute";
import LoginPage from "../features/auth/pages/LoginPage";
import ProfilePage from "../features/auth/pages/ProfilePage";
import RegisterPage from "../features/auth/pages/RegisterPage";
import { useAuth } from "../features/auth/hooks/useAuth";
import AppLayout from "../layouts/AppLayout";
import AuthLayout from "../layouts/AuthLayout";

function AuthenticatedWelcomeShell({ title, subtitle }) {
  const { user } = useAuth();
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
      <p className="mt-1 text-sm text-slate-600">
        Signed in as <span className="font-semibold">{user?.name}</span> ({user?.email}).{" "}
        {subtitle}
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
          <Route
            path="/dashboard"
            element={
              <AuthenticatedWelcomeShell
                title="Dashboard"
                subtitle="Full dashboard analytics will be connected in Phase 11."
              />
            }
          />
          <Route
            path="/projects"
            element={
              <AuthenticatedWelcomeShell
                title="Projects"
                subtitle="Project & member management UI will be connected in Phase 11."
              />
            }
          />
          <Route
            path="/tasks"
            element={
              <AuthenticatedWelcomeShell
                title="My Tasks"
                subtitle="Kanban board & task discovery UI will be connected in Phase 12."
              />
            }
          />
          <Route path="/profile" element={<ProfilePage />} />
        </Route>
      </Route>

      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
