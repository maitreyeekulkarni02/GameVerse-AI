import { NavLink, Outlet } from "react-router-dom";

const tabs = [
  { to: "/trainer", label: "Dashboard", end: true },
  { to: "/trainer/scenarios", label: "Scenarios", end: false },
  { to: "/trainer/scenarios/new", label: "Create Scenario", end: false },
];

export function TrainerLayout() {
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
                  ? "border-[var(--color-neon-gold)] text-[var(--color-text-primary)]"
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
