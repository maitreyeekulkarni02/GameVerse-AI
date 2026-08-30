export function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="gv-panel p-10 text-center">
      <div className="text-3xl mb-3">🚧</div>
      <h2 className="font-display text-xl font-semibold mb-2">{title}</h2>
      <p className="text-sm text-[var(--color-text-secondary)]">
        This section is under construction.
      </p>
    </div>
  );
}
