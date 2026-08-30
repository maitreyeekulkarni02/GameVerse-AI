import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Suspense, lazy } from "react";
import { AuthProvider } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import { AppShell } from "./components/layout/AppShell";
import { ProtectedRoute } from "./routes/ProtectedRoute";
import { StudentLayout } from "./components/layout/StudentLayout";
import { TeacherLayout } from "./components/layout/TeacherLayout";
import { TrainerLayout } from "./components/layout/TrainerLayout";
import { CorporateLayout } from "./components/layout/CorporateLayout";
import { LoadingScreen } from "./components/ui";

import { LandingPage } from "./pages/public/LandingPage";
import { AboutPage } from "./pages/public/AboutPage";
import { LoginPage } from "./pages/public/LoginPage";
import { RegisterPage } from "./pages/public/RegisterPage";

import { StudentDashboardPage } from "./pages/student/StudentDashboardPage";
import { AdventureListPage } from "./pages/student/AdventureListPage";
import { GenerateAdventurePage } from "./pages/student/GenerateAdventurePage";
import { LeaderboardPage } from "./pages/student/LeaderboardPage";
import { AchievementsPage } from "./pages/student/AchievementsPage";
import { DoubtsPage } from "./pages/student/DoubtsPage";

import { TeacherDashboardPage } from "./pages/teacher/TeacherDashboardPage";
import { TeacherReviewListPage } from "./pages/teacher/TeacherReviewListPage";
import { TeacherReviewDetailPage } from "./pages/teacher/TeacherReviewDetailPage";
import { TeacherAnalyticsPage } from "./pages/teacher/TeacherAnalyticsPage";
import { TeacherDoubtsPage } from "./pages/teacher/TeacherDoubtsPage";

import { TrainerDashboardPage } from "./pages/trainer/TrainerDashboardPage";
import { TrainerScenarioListPage } from "./pages/trainer/TrainerScenarioListPage";
import { TrainerScenarioDetailPage } from "./pages/trainer/TrainerScenarioDetailPage";
import { CreateScenarioPage } from "./pages/trainer/CreateScenarioPage";

import { CorporateDashboardPage } from "./pages/corporate/CorporateDashboardPage";
import { CorporateScenarioListPage } from "./pages/corporate/CorporateScenarioListPage";
import { CorporateScenarioPlayPage } from "./pages/corporate/CorporateScenarioPlayPage";

import { AdminOverviewPage } from "./pages/admin/AdminOverviewPage";
import { ProfilePage } from "./pages/ProfilePage";
import { TeacherStudentDetailPage } from "./pages/teacher/TeacherStudentDetailPage";

// Lazy-loaded: pulls in Phaser (~1MB) — only fetched when a student
// actually enters an adventure, keeping the initial bundle lean.
const AdventurePage = lazy(() =>
  import("./pages/student/AdventurePage").then((m) => ({ default: m.AdventurePage }))
);

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <ToastProvider>
          <AppShell>
            <Routes>
              {/* Public */}
              <Route path="/" element={<LandingPage />} />
              <Route path="/about" element={<AboutPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              {/* Student — tabbed area */}
              <Route
                element={
                  <ProtectedRoute allowedRoles={["STUDENT"]}>
                    <StudentLayout />
                  </ProtectedRoute>
                }
              >
                <Route path="/student" element={<StudentDashboardPage />} />
                <Route path="/student/adventures" element={<AdventureListPage />} />
                <Route path="/student/leaderboard" element={<LeaderboardPage />} />
                <Route path="/student/achievements" element={<AchievementsPage />} />
                <Route path="/student/doubts" element={<DoubtsPage />} />
              </Route>

              {/* Student — immersive full-page gameplay (no tab chrome) */}
              <Route
                path="/student/adventures/new"
                element={
                  <ProtectedRoute allowedRoles={["STUDENT"]}>
                    <GenerateAdventurePage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/student/adventures/:gameId"
                element={
                  <ProtectedRoute allowedRoles={["STUDENT"]}>
                    <Suspense fallback={<LoadingScreen message="Loading game engine..." />}>
                      <AdventurePage />
                    </Suspense>
                  </ProtectedRoute>
                }
              />

              {/* Teacher */}
              <Route
                element={
                  <ProtectedRoute allowedRoles={["TEACHER", "ADMIN"]}>
                    <TeacherLayout />
                  </ProtectedRoute>
                }
              >
                <Route path="/teacher" element={<TeacherDashboardPage />} />
                <Route path="/teacher/review" element={<TeacherReviewListPage />} />
                <Route path="/teacher/analytics" element={<TeacherAnalyticsPage />} />
                <Route path="/teacher/doubts" element={<TeacherDoubtsPage />} />
              </Route>
              <Route
                path="/teacher/review/:gameId"
                element={
                  <ProtectedRoute allowedRoles={["TEACHER", "ADMIN"]}>
                    <TeacherReviewDetailPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/teacher/students/:studentId"
                element={
                  <ProtectedRoute allowedRoles={["TEACHER", "ADMIN"]}>
                    <TeacherStudentDetailPage />
                  </ProtectedRoute>
                }
              />

              {/* Trainer */}
              <Route
                element={
                  <ProtectedRoute allowedRoles={["TRAINER", "ADMIN"]}>
                    <TrainerLayout />
                  </ProtectedRoute>
                }
              >
                <Route path="/trainer" element={<TrainerDashboardPage />} />
                <Route path="/trainer/scenarios" element={<TrainerScenarioListPage />} />
                <Route path="/trainer/scenarios/new" element={<CreateScenarioPage />} />
              </Route>
              <Route
                path="/trainer/scenarios/:scenarioId"
                element={
                  <ProtectedRoute allowedRoles={["TRAINER", "ADMIN"]}>
                    <TrainerScenarioDetailPage />
                  </ProtectedRoute>
                }
              />

              {/* Corporate */}
              <Route
                element={
                  <ProtectedRoute allowedRoles={["CORPORATE_EMPLOYEE", "TRAINER", "ADMIN"]}>
                    <CorporateLayout />
                  </ProtectedRoute>
                }
              >
                <Route path="/corporate" element={<CorporateDashboardPage />} />
                <Route path="/corporate/scenarios" element={<CorporateScenarioListPage />} />
              </Route>
              <Route
                path="/corporate/scenarios/:scenarioId"
                element={
                  <ProtectedRoute allowedRoles={["CORPORATE_EMPLOYEE", "TRAINER", "ADMIN"]}>
                    <CorporateScenarioPlayPage />
                  </ProtectedRoute>
                }
              />

              {/* Profile — any authenticated role */}
              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <ProfilePage />
                  </ProtectedRoute>
                }
              />

              {/* Admin */}
              <Route
                path="/admin"
                element={
                  <ProtectedRoute allowedRoles={["ADMIN"]}>
                    <AdminOverviewPage />
                  </ProtectedRoute>
                }
              />

              {/* Fallback */}
              <Route path="*" element={<LandingPage />} />
            </Routes>
          </AppShell>
        </ToastProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
