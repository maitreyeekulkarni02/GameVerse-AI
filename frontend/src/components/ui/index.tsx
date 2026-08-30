import type { ReactNode } from "react";

// ---------------------------------------------------------------------
// Card
// ---------------------------------------------------------------------
export function Card({
  children,
  className = "",
  glow = false,
  onClick,
}: {
  children: ReactNode;
  className?: string;
  glow?: boolean;
  onClick?: () => void;
}) {
  return (
    <div
      onClick={onClick}
      className={`gv-panel ${glow ? "gv-panel-glow" : ""} p-5 ${
        onClick ? "cursor-pointer transition-transform hover:-translate-y-0.5" : ""
      } ${className}`}
    >
      {children}
    </div>
  );
}

// ---------------------------------------------------------------------
// Badge
// ---------------------------------------------------------------------
type BadgeTone = "violet" | "cyan" | "gold" | "green" | "red" | "neutral";

const badgeToneClasses: Record<BadgeTone, string> = {
  violet: "bg-[var(--color-neon-violet)]/15 text-[var(--color-neon-violet-bright)] border border-[var(--color-neon-violet)]/30",
  cyan: "bg-[var(--color-neon-cyan)]/15 text-[var(--color-neon-cyan-bright)] border border-[var(--color-neon-cyan)]/30",
  gold: "bg-[var(--color-neon-gold)]/15 text-[var(--color-neon-gold)] border border-[var(--color-neon-gold)]/30",
  green: "bg-[var(--color-neon-green)]/15 text-[var(--color-neon-green)] border border-[var(--color-neon-green)]/30",
  red: "bg-[var(--color-neon-red)]/15 text-[var(--color-neon-red)] border border-[var(--color-neon-red)]/30",
  neutral: "bg-white/5 text-[var(--color-text-secondary)] border border-white/10",
};

export function Badge({
  children,
  tone = "neutral",
  icon,
}: {
  children: ReactNode;
  tone?: BadgeTone;
  icon?: ReactNode;
}) {
  return (
    <span className={`gv-badge ${badgeToneClasses[tone]}`}>
      {icon}
      {children}
    </span>
  );
}

// ---------------------------------------------------------------------
// Spinner / Loading
// ---------------------------------------------------------------------
export function Spinner({ size = 24 }: { size?: number }) {
  return (
    <div
      className="border-4 border-[var(--color-neon-violet)]/20 border-t-[var(--color-neon-violet)] rounded-full animate-spin"
      style={{ width: size, height: size }}
    />
  );
}

export function LoadingScreen({ message = "Loading..." }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-4 py-24">
      <Spinner size={40} />
      <p className="text-[var(--color-text-secondary)] text-sm">{message}</p>
    </div>
  );
}

// ---------------------------------------------------------------------
// Progress bar
// ---------------------------------------------------------------------
export function ProgressBar({
  value,
  max = 100,
  label,
  colorClass = "",
}: {
  value: number;
  max?: number;
  label?: string;
  colorClass?: string;
}) {
  const pct = Math.max(0, Math.min(100, (value / max) * 100));
  return (
    <div className="w-full">
      {label && (
        <div className="flex justify-between text-xs text-[var(--color-text-secondary)] mb-1">
          <span>{label}</span>
          <span>{Math.round(pct)}%</span>
        </div>
      )}
      <div className="gv-progress-track h-2.5 w-full">
        <div
          className={`gv-progress-fill h-full ${colorClass}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------
// Empty state
// ---------------------------------------------------------------------
export function EmptyState({
  title,
  description,
  action,
  icon,
}: {
  title: string;
  description?: string;
  action?: ReactNode;
  icon?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-16 px-6 gv-panel">
      {icon && <div className="mb-4 text-4xl opacity-60">{icon}</div>}
      <h3 className="text-lg font-semibold text-[var(--color-text-primary)] mb-1.5">
        {title}
      </h3>
      {description && (
        <p className="text-sm text-[var(--color-text-secondary)] max-w-sm mb-4">
          {description}
        </p>
      )}
      {action}
    </div>
  );
}

// ---------------------------------------------------------------------
// Error state
// ---------------------------------------------------------------------
export function ErrorState({
  message,
  onRetry,
}: {
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-16 px-6 gv-panel border-[var(--color-neon-red)]/20">
      <div className="mb-3 text-3xl">⚠️</div>
      <h3 className="text-base font-semibold text-[var(--color-neon-red)] mb-1.5">
        Something went wrong
      </h3>
      <p className="text-sm text-[var(--color-text-secondary)] max-w-sm mb-4">
        {message}
      </p>
      {onRetry && (
        <button onClick={onRetry} className="gv-btn-secondary px-4 py-2 rounded-lg text-sm">
          Try again
        </button>
      )}
    </div>
  );
}
