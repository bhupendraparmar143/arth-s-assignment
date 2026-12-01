import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "../../../components/common/Button";
import ErrorAlert from "../../../components/common/ErrorAlert";
import FormInput from "../../../components/forms/FormInput";
import { useToast } from "../../../context/ToastContext";
import { isValidEmail, validatePasswordStrength } from "../../../utils/validation";
import { useAuth } from "../hooks/useAuth";

export default function RegisterPage() {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [apiError, setApiError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const validate = () => {
    const errors = {};
    if (name.trim().length < 2) {
      errors.name = "Name must be at least 2 characters";
    }
    if (!email.trim()) {
      errors.email = "Email is required";
    } else if (!isValidEmail(email)) {
      errors.email = "Enter a valid email address";
    }
    const pwError = validatePasswordStrength(password);
    if (pwError) {
      errors.password = pwError;
    }
    if (confirmPassword !== password) {
      errors.confirmPassword = "Passwords do not match";
    }
    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError("");
    if (!validate()) return;

    setSubmitting(true);
    try {
      await register({
        name: name.trim(),
        email: email.trim(),
        password,
      });
      showToast("Registration successful. Please sign in.", "success");
      navigate("/login", { replace: true });
    } catch (err) {
      setApiError(err.message || "Registration failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900">Create your account</h1>
      <p className="mt-1 text-sm text-slate-500">
        Start managing projects and collaborating with your team.
      </p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
        <ErrorAlert message={apiError} onDismiss={() => setApiError("")} />

        <FormInput
          id="reg-name"
          label="Full name"
          placeholder="Alice Johnson"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={fieldErrors.name}
        />

        <FormInput
          id="reg-email"
          label="Email address"
          type="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          error={fieldErrors.email}
        />

        <FormInput
          id="reg-password"
          label="Password"
          type="password"
          autoComplete="new-password"
          placeholder="Min 8 chars, upper, lower, digit"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={fieldErrors.password}
        />

        <FormInput
          id="reg-confirm-password"
          label="Confirm password"
          type="password"
          autoComplete="new-password"
          placeholder="Re-enter password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          error={fieldErrors.confirmPassword}
        />

        <Button type="submit" className="w-full" loading={submitting}>
          Register
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Already have an account?{" "}
        <Link to="/login" className="font-semibold text-indigo-600 hover:text-indigo-500">
          Sign in
        </Link>
      </p>
    </div>
  );
}
