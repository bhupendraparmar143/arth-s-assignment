import { useState } from "react";
import Button from "../../../components/common/Button";
import ErrorAlert from "../../../components/common/ErrorAlert";
import FormInput from "../../../components/forms/FormInput";
import { useToast } from "../../../context/ToastContext";
import { formatDateTime } from "../../../utils/date";
import { useAuth } from "../hooks/useAuth";

export default function ProfilePage() {
  const { user, updateProfile, logout } = useAuth();
  const { showToast } = useToast();

  const [name, setName] = useState(user?.name || "");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (name.trim().length < 2) {
      setError("Name must be at least 2 characters");
      return;
    }

    setSaving(true);
    try {
      await updateProfile({ name: name.trim() });
      showToast("Profile updated", "success");
    } catch (err) {
      setError(err.message || "Failed to update profile");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Account Profile</h1>
        <p className="mt-1 text-sm text-slate-500">
          Manage your personal workspace account information.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <form onSubmit={handleSubmit} className="space-y-4">
          <ErrorAlert message={error} onDismiss={() => setError("")} />

          <FormInput
            id="profile-name"
            label="Display Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />

          <FormInput
            id="profile-email"
            label="Email Address"
            value={user?.email || ""}
            disabled
            className="opacity-75"
          />

          <div className="grid grid-cols-1 gap-4 pt-2 text-xs text-slate-500 sm:grid-cols-2">
            <div>
              <span className="font-medium text-slate-700">Member Since:</span>{" "}
              {formatDateTime(user?.created_at)}
            </div>
            <div>
              <span className="font-medium text-slate-700">Last Updated:</span>{" "}
              {formatDateTime(user?.updated_at)}
            </div>
          </div>

          <div className="flex items-center justify-between border-t border-slate-200 pt-4">
            <Button variant="danger" type="button" onClick={logout}>
              Logout
            </Button>
            <Button type="submit" loading={saving}>
              Save Changes
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
