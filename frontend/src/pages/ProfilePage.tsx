import { useState, type FormEvent } from "react";
import { updateMyUser } from "../api/users";
import { extractErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { Button } from "../components/ui/Button";
import { Badge, Card } from "../components/ui";

const roleLabel: Record<string, string> = {
  STUDENT: "Student",
  TEACHER: "Teacher",
  TRAINER: "Trainer",
  CORPORATE_EMPLOYEE: "Corporate Employee",
  ADMIN: "Admin",
};

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const { showToast } = useToast();

  const [name, setName] = useState(user?.name ?? "");
  const [avatar, setAvatar] = useState(user?.avatar ?? "");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!user) return null;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    if (!name.trim()) {
      setError("Name cannot be empty.");
      return;
    }
    setIsSubmitting(true);
    try {
      await updateMyUser({ name: name.trim(), avatar: avatar.trim() || undefined });
      await refreshUser();
      showToast("Profile updated!", "success");
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="max-w-lg mx-auto flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-bold">Profile</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Manage your GameVerse AI account.
        </p>
      </div>

      <Card>
        <div className="flex items-center gap-4 mb-2">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-[var(--color-neon-violet)] to-[var(--color-neon-cyan)] flex items-center justify-center font-display font-bold text-2xl">
            {user.name.charAt(0).toUpperCase()}
          </div>
          <div>
            <div className="font-semibold">{user.name}</div>
            <div className="text-xs text-[var(--color-text-muted)]">{user.email}</div>
            <Badge tone="violet">{roleLabel[user.role] ?? user.role}</Badge>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-3 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Level</div>
          <div className="text-xl font-display font-bold">{user.player_level}</div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Total XP</div>
          <div className="text-xl font-display font-bold text-[var(--color-neon-gold)]">
            {user.total_xp}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Mastery</div>
          <div className="text-xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {user.mastery_score.toFixed(0)}%
          </div>
        </Card>
      </div>

      <form onSubmit={handleSubmit} className="gv-panel p-5 flex flex-col gap-4">
        <h3 className="font-semibold text-sm">Edit Profile</h3>
        {error && (
          <div className="px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}
        <div>
          <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
            Display Name
          </label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
            Avatar filename
          </label>
          <input
            value={avatar}
            onChange={(e) => setAvatar(e.target.value)}
            placeholder="default_avatar.png"
            className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
          />
        </div>
        <Button type="submit" isLoading={isSubmitting}>
          Save Changes
        </Button>
      </form>
    </div>
  );
}
