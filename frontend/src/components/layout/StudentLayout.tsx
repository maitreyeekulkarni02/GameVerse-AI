import { NavLink, Outlet } from "react-router-dom";

const tabs = [
  { to: "/student", label: "Dashboard", end: true },
  { to: "/student/adventures", label: "Adventures", end: false },
  { to: "/student/leaderboard", label: "Leaderboard", end: false },
  { to: "/student/achievements", label: "Achievements", end: false },
  { to: "/student/doubts", label: "Doubts & Mentor", end: false },
];

export function StudentLayout() {
  return (
    <div className="flex flex-col gap-6">
      <nav className="flex gap-1 overflow-x-auto border-b border-[var(--color-border-subtle)] pb-px">
        {tabs.map((tab) => (
          <NavLink
            key={tab.to}
            to={tab.to}
            end={tab.end}
            className={({ isActive }) =>
              `px-4 py-2.5 text-sm font-medium whitespace-nowrap border-b-2 transition-colors ${
                isActive
                  ? "border-[var(--color-neon-violet)] text-[var(--color-text-primary)]"
                  : "border-transparent text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)]"
              }`
            }
          >
            {tab.label}
          </NavLink>
        ))}
      </nav>
      <Outlet />
    </div>
  );
}
