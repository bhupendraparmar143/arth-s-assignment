import { useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import apiClient from "../services/api";

function FoundationStatusPage() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get("/api/health")
      .then((res) => {
        if (active) {
          setHealth(res.data);
          setError("");
        }
      })
      .catch((err) => {
        if (active) {
          setError(err.message || "Unable to reach backend API");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-slate-50">
      <div className="w-full max-w-lg rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700">
          Phase 1 — Foundation
        </span>
        <h1 className="mt-4 text-2xl font-bold text-slate-900">
          ARTH Project Management Platform
        </h1>
        <p className="mt-2 text-sm text-slate-600">
          Frontend foundation initialized with React, Vite, Tailwind CSS, React
          Router, and Axios.
        </p>

        <div className="mt-6 rounded-lg border border-slate-200 bg-slate-50 p-4">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Backend Connectivity Check
          </h2>
          {loading && (
            <p className="mt-2 text-sm text-slate-600">
              Checking backend health...
            </p>
          )}
          {!loading && error && (
            <p className="mt-2 text-sm font-medium text-red-600">{error}</p>
          )}
          {!loading && health && (
            <dl className="mt-2 space-y-1 text-sm text-slate-700">
              <div className="flex justify-between">
                <dt>API Status</dt>
                <dd className="font-semibold text-emerald-700">
                  {health.status}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt>Database</dt>
                <dd className="font-semibold text-emerald-700">
                  {health.database}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt>Environment</dt>
                <dd className="font-mono text-xs">{health.environment}</dd>
              </div>
            </dl>
          )}
        </div>
      </div>
    </div>
  );
}

export default function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<FoundationStatusPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
