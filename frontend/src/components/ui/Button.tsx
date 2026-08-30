import type { ButtonHTMLAttributes, ReactNode } from "react";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  isLoading?: boolean;
  icon?: ReactNode;
  children: ReactNode;
}

export function Button({
  variant = "primary",
  size = "md",
  isLoading = false,
  icon,
  children,
  className = "",
  disabled,
  ...rest
}: ButtonProps) {
  const sizeClasses =
    size === "sm"
      ? "px-3 py-1.5 text-sm rounded-lg"
      : size === "lg"
      ? "px-6 py-3.5 text-base rounded-xl"
      : "px-5 py-2.5 text-sm rounded-xl";

  const variantClasses =
    variant === "primary"
      ? "gv-btn-primary"
      : variant === "secondary"
      ? "gv-btn-secondary"
      : variant === "danger"
      ? "bg-rose-500/10 border border-rose-500/40 text-rose-300 hover:bg-rose-500/20 font-semibold transition-colors"
      : "bg-transparent text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] hover:bg-white/5 font-medium transition-colors";

  return (
    <button
      className={`inline-flex items-center justify-center gap-2 ${sizeClasses} ${variantClasses} ${className}`}
      disabled={disabled || isLoading}
      {...rest}
    >
      {isLoading ? (
        <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
      ) : (
        icon
      )}
      {children}
    </button>
  );
}
