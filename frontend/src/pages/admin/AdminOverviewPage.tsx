import { useEffect, useState } from "react";
import { getClassAnalytics } from "../../api/dashboard";
import { getCorporateAnalytics } from "../../api/corporate";
import { getLeaderboard } from "../../api/leaderboard";
import { extractErrorMessage } from "../../api/client";
import type { ClassAnalytics, LeaderboardEntry } from "../../types/api";
import { LoadingScreen, ErrorState, Card, Badge } from "../../components/ui";

interface CorporateAnalyticsShape {
  total_scenarios: number;
  total_employees_participated: number;
  average_skill_score: number;
  completion_rate: number;
  per_scenario: {
    scenario_id: string;
    title: string;
    domain: string;
    employees_attempted: number;
    average_skill_score: number;
    verification_status: string;
  }[];
}

export function AdminOverviewPage() {
  const [classData, setClassData] = useState<ClassAnalytics | null>(null);
  const [corporateData, setCorporateData] = useState<CorporateAnalyticsShape | null>(null);
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const [cls, corp, lb] = await Promise.all([
        getClassAnalytics(),
        getCorporateAnalytics() as Promise<CorporateAnalyticsShape>,
        getLeaderboard(),
      ]);
      setClassData(cls);
      setCorporateData(corp);
      setLeaderboard(lb);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading system overview..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="font-display text-2xl font-bold">Admin Overview</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          A system-wide snapshot across academic and corporate learning.
        </p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Total Users (Leaderboard)</div>
          <div className="text-2xl font-display font-bold">{leaderboard.length}</div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Students</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {classData?.total_students ?? 0}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Corporate Scenarios</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            {corporateData?.total_scenarios ?? 0}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Employees Trained</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {corporateData?.total_employees_participated ?? 0}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section>
          <h2 className="font-display text-lg font-semibold mb-3">Academic Snapshot</h2>
          <Card>
            <div className="flex flex-col gap-2 text-sm">
              <div className="flex justify-between">
                <span className="text-[var(--color-text-secondary)]">Avg. Mastery</span>
                <span>{classData?.average_mastery.toFixed(1)}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-secondary)]">Quiz Accuracy</span>
                <span>{classData?.quiz_accuracy.toFixed(1)}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-secondary)]">Completion Rate</span>
                <span>{classData?.completion_rate.toFixed(1)}%</span>
              </div>
            </div>
          </Card>
        </section>

        <section>
          <h2 className="font-display text-lg font-semibold mb-3">Corporate Snapshot</h2>
          <Card>
            <div className="flex flex-col gap-2 text-sm">
              <div className="flex justify-between">
                <span className="text-[var(--color-text-secondary)]">Avg. Skill Score</span>
                <span>{corporateData?.average_skill_score.toFixed(1)}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-secondary)]">Completion Rate</span>
                <span>{corporateData?.completion_rate.toFixed(1)}%</span>
              </div>
            </div>
          </Card>
        </section>
      </div>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Top Learners</h2>
        <Card>
          <div className="flex flex-col gap-2">
            {leaderboard.slice(0, 8).map((e) => (
              <div key={e.user_id} className="flex items-center justify-between text-sm border-b border-[var(--color-border-subtle)] last:border-0 py-1.5">
                <span>#{e.rank} {e.name}</span>
                <Badge tone="gold">{e.xp} XP</Badge>
              </div>
            ))}
          </div>
        </Card>
      </section>

      <div className="gv-panel p-5 border-l-4 border-l-[var(--color-neon-gold)]">
        <h3 className="font-semibold text-sm mb-1.5">ℹ️ Scope note</h3>
        <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
          This overview aggregates the real analytics, leaderboard, and corporate
          endpoints the backend exposes today. Full user-management (creating,
          editing, or deactivating accounts) and system/content configuration are
          <strong> not yet backed by a dedicated admin API</strong> — the backend
          currently authorizes ADMIN as a superset role across existing endpoints,
          but does not expose separate admin-only CRUD routes. Adding those would
          be the smallest required backend addition to support a fuller admin
          console.
        </p>
      </div>
    </div>
  );
}
