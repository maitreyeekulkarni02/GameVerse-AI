import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../../components/ui/Button";
import { roleHomePath } from "../../routes/ProtectedRoute";
import type { UserRole } from "../../types/api";

const roleOptions: { value: UserRole; label: string; desc: string }[] = [
  { value: "STUDENT", label: "Student", desc: "Play adventures & learn" },
  { value: "TEACHER", label: "Teacher", desc: "Verify academic content" },
  { value: "TRAINER", label: "Trainer", desc: "Verify corporate scenarios" },
  { value: "CORPORATE_EMPLOYEE", label: "Corporate", desc: "Train with simulations" },
];

export function RegisterPage() {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>("STUDENT");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);

    if (password.length < 6) {
      setError("Password must be at least 6 characters long.");
      return;
    }

    setIsSubmitting(true);
    try {
      const user = await register(name, email, password, role);
      showToast(`Welcome to GameVerse AI, ${user.name}!`, "success");
      navigate(roleHomePath(user.role), { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="max-w-md mx-auto py-8">
      <div className="gv-panel gv-panel-glow p-8">
        <h1 className="font-display text-2xl font-bold mb-1 text-center">
          Create your account
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)] text-center mb-6">
          Start your first GameVerse adventure
        </p>

        {error && (
          <div className="mb-4 px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
              Full name
            </label>
            <input
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="Ava Student"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
              Email
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
              Password
            </label>
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="At least 6 characters"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-2">
              I am a...
            </label>
            <div className="grid grid-cols-2 gap-2">
              {roleOptions.map((opt) => (
                <button
                  type="button"
                  key={opt.value}
                  onClick={() => setRole(opt.value)}
                  className={`text-left px-3 py-2.5 rounded-lg border transition-colors ${
                    role === opt.value
                      ? "border-[var(--color-neon-violet)] bg-[var(--color-neon-violet)]/10"
                      : "border-[var(--color-border-subtle)] hover:border-[var(--color-border-strong)]"
                  }`}
                >
                  <div className="text-sm font-medium">{opt.label}</div>
                  <div className="text-[11px] text-[var(--color-text-muted)]">
                    {opt.desc}
                  </div>
                </button>
              ))}
            </div>
          </div>
          <Button type="submit" isLoading={isSubmitting} className="w-full mt-2">
            Create Account
          </Button>
        </form>

        <p className="text-center text-sm text-[var(--color-text-secondary)] mt-5">
          Already have an account?{" "}
          <Link to="/login" className="text-[var(--color-neon-violet-bright)] font-medium">
            Log in
          </Link>
        </p>
      </div>
    </div>
  );
}
