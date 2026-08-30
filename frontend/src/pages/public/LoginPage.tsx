import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../../components/ui/Button";
import { roleHomePath } from "../../routes/ProtectedRoute";

export function LoginPage() {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const location = useLocation() as { state?: { from?: { pathname: string } } };

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      const user = await login(email, password);
      showToast(`Welcome back, ${user.name}!`, "success");
      const redirectTo = location.state?.from?.pathname ?? roleHomePath(user.role);
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  function fillDemo(role: string) {
    setEmail(`${role}@gameverse.demo`);
    setPassword("GameVerse@2026");
  }

  return (
    <div className="max-w-md mx-auto py-8">
      <div className="gv-panel gv-panel-glow p-8">
        <h1 className="font-display text-2xl font-bold mb-1 text-center">
          Welcome back
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)] text-center mb-6">
          Log in to continue your adventure
        </p>

        {error && (
          <div className="mb-4 px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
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
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="••••••••"
            />
          </div>
          <Button type="submit" isLoading={isSubmitting} className="w-full mt-2">
            Log In
          </Button>
        </form>

        <p className="text-center text-sm text-[var(--color-text-secondary)] mt-5">
          Don't have an account?{" "}
          <Link to="/register" className="text-[var(--color-neon-violet-bright)] font-medium">
            Sign up
          </Link>
        </p>
      </div>

      <div className="gv-panel p-4 mt-4">
        <p className="text-xs text-[var(--color-text-muted)] mb-2 text-center">
          Quick demo login
        </p>
        <div className="flex flex-wrap gap-2 justify-center">
          {["student", "teacher", "trainer", "employee", "admin"].map((r) => (
            <button
              key={r}
              type="button"
              onClick={() => fillDemo(r)}
              className="text-xs px-3 py-1.5 rounded-full bg-white/5 border border-white/10 hover:border-[var(--color-neon-violet)] transition-colors capitalize"
            >
              {r}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
