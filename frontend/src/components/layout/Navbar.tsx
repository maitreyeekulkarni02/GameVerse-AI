import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { Badge } from "../ui";
import { roleHomePath } from "../../routes/ProtectedRoute";

const roleLabel: Record<string, string> = {
  STUDENT: "Student",
  TEACHER: "Teacher",
  TRAINER: "Trainer",
  CORPORATE_EMPLOYEE: "Corporate",
  ADMIN: "Admin",
};

export function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="sticky top-0 z-50 border-b border-[var(--color-border-subtle)] bg-[var(--color-void-950)]/80 backdrop-blur-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <Link
          to={isAuthenticated && user ? roleHomePath(user.role) : "/"}
          className="flex items-center gap-2 font-display font-bold text-lg tracking-tight"
        >
          <span className="text-2xl">🎮</span>
          <span className="gv-text-gradient">GameVerse AI</span>
        </Link>

        <div className="flex items-center gap-4">
          {isAuthenticated && user ? (
            <>
              <div className="hidden sm:flex items-center gap-2">
                <Badge tone="violet">{roleLabel[user.role] ?? user.role}</Badge>
                <Badge tone="gold">Lv.{user.player_level}</Badge>
                <Badge tone="cyan">{user.total_xp} XP</Badge>
              </div>
              <span className="hidden md:inline text-sm text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] cursor-pointer transition-colors" onClick={() => navigate("/profile")}>
                {user.name}
              </span>
              <button
                onClick={handleLogout}
                className="gv-btn-secondary px-3.5 py-1.5 rounded-lg text-sm"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="text-sm font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] transition-colors"
              >
                Log in
              </Link>
              <Link to="/register" className="gv-btn-primary px-4 py-2 rounded-lg text-sm">
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
