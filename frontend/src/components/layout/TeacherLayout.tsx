import { NavLink, Outlet } from "react-router-dom";

const tabs = [
  { to: "/teacher", label: "Dashboard", end: true },
  { to: "/teacher/review", label: "Review Games", end: false },
  { to: "/teacher/analytics", label: "Class Analytics", end: false },
  { to: "/teacher/doubts", label: "Doubts", end: false },
];

export function TeacherLayout() {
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
                  ? "border-[var(--color-neon-cyan)] text-[var(--color-text-primary)]"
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
