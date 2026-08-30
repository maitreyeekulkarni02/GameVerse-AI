// =====================================================================
// GameVerse AI — API type definitions
// These types mirror the FastAPI backend's Pydantic schemas EXACTLY.
// Source of truth: backend/FRONTEND_INTEGRATION.md
// =====================================================================

export type UserRole =
  | "STUDENT"
  | "TEACHER"
  | "TRAINER"
  | "CORPORATE_EMPLOYEE"
  | "ADMIN";

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  avatar: string;
  total_xp: number;
  player_level: number;
  mastery_score: number;
  confidence_score: number;
  created_at: string;
  updated_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

// ---------------------------------------------------------------------
// Games
// ---------------------------------------------------------------------

export type GameStatus =
  | "DRAFT"
  | "GENERATED"
  | "IN_PROGRESS"
  | "COMPLETED"
  | "VERIFIED";

export type VerificationStatus = "PENDING" | "VERIFIED" | "REJECTED";

export type GameplayType =
  | "EXPLORATION"
  | "COLLECTION"
  | "MEMORY"
  | "PUZZLE"
  | "DIALOGUE"
  | "SCENARIO"
  | "BOSS_CHALLENGE"
  | "HOTSPOT";

export interface InteractiveHotspot {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  correct: boolean;
  feedback?: string;
}

export interface InteractiveSceneConfig {
  id: string;
  title: string;
  instruction: string;
  background: string;
  hotspots: InteractiveHotspot[];
  xpReward: number;
  successMessage: string;
  correctAnswer?: string;
  missMessage?: string;
  narration?: string;
  character?: string;
  characterMood?: string;
  environment?: string;
  objective?: string;
}

export interface QuestionOut {
  id: string;
  chapter_id: string | null;
  question_text: string;
  options: string[];
  hint: string;
  difficulty: string;
  concept: string;
  xp_reward: number;
}

export interface ChapterOut {
  id: string;
  game_id: string;
  chapter_number: number;
  title: string;
  story_text: string;
  concept: string;
  learning_objective: string;
  mission: string;
  gameplay_type: GameplayType;
  gameplay_config: Record<string, unknown>;
  world_event: string;
  xp_reward: number;
  difficulty: string;
  is_unlocked: boolean;
  is_completed: boolean;
  questions: QuestionOut[];
}

export interface FinalChallengeQuestion {
  id: string;
  question_text: string;
  options: string[];
  concept: string;
  difficulty?: string;
}

export interface FinalChallenge {
  game_id?: string;
  questions: FinalChallengeQuestion[];
  passing_score: number;
  bonus_xp: number;
}

export interface VideoScene {
  scene_number: number;
  duration: number;
  visual_description: string;
  narration: string;
  caption: string;
  concept: string;
  transition: string;
}

export type VideoStatus = "PROCESSING" | "GENERATED" | "READY" | "FAILED";

export interface VideoOut {
  id: string;
  game_id: string;
  title: string;
  duration_seconds: number;
  script: string;
  scenes: VideoScene[];
  narration: string;
  captions: string[];
  status: VideoStatus;
  provider: string;
  video_url: string;
  thumbnail_url: string;
  created_at: string;
}

export interface GameGenerateResponse {
  game_id: string;
  title: string;
  topic: string;
  description: string;
  story_preview: string;
  learning_objectives: string[];
  video: VideoOut;
  chapters: ChapterOut[];
  final_challenge: FinalChallenge;
  verification_status: VerificationStatus;
  compatibility_score: number;
}

export interface GameListItem {
  id: string;
  title: string;
  topic: string;
  status: GameStatus;
  verification_status: VerificationStatus;
  compatibility_score: number;
  creator_id: string;
  created_at: string;
}

export interface GameOut {
  id: string;
  title: string;
  topic: string;
  prompt: string;
  description: string;
  domain: string;
  world_name: string;
  story_preview: string;
  opening_scene: string;
  ending_scene: string;
  learning_objectives: string[];
  difficulty: string;
  status: GameStatus;
  verification_status: VerificationStatus;
  compatibility_score: number;
  final_challenge: FinalChallenge;
  creator_id: string;
  supervisor_id: string | null;
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------
// Answers / Progress / XP
// ---------------------------------------------------------------------

export interface AnswerResponse {
  correct: boolean;
  explanation: string;
  hint: string | null;
  xp_earned: number;
  mastery_change: number;
  confidence_change: number;
  chapter_completed: boolean;
  next_chapter_unlocked: boolean;
  world_event: string | null;
  next_story: string | null;
  new_player_level: number;
  leveled_up: boolean;
  leaderboard_position: number;
  retry_allowed: boolean;
  easier_retry_available: boolean;
}

export interface LevelInfo {
  level: number;
  current_xp: number;
  xp_for_next_level: number;
  progress_percentage: number;
}

export interface ProgressOut {
  id: string;
  user_id: string;
  game_id: string;
  topic: string;
  current_chapter_number: number;
  completed_chapters: string[];
  unlocked_chapters: string[];
  correct_answers: number;
  incorrect_answers: number;
  attempt_count: number;
  weak_concepts: string[];
  mastered_concepts: string[];
  xp_earned: number;
  mastery: number;
  confidence: number;
  world_events: string[];
  is_completed: boolean;
  time_spent_seconds: number;
  last_played: string;
}

// ---------------------------------------------------------------------
// Leaderboard / Achievements
// ---------------------------------------------------------------------

export type Movement = "up" | "down" | "same" | "new";

export interface LeaderboardEntry {
  rank: number;
  user_id: string;
  name: string;
  avatar: string;
  level: number;
  xp: number;
  mastery: number;
  achievements_count: number;
  movement: Movement;
}

export interface MyLeaderboardPosition {
  rank: number;
  total_players: number;
  movement: Movement;
  xp: number;
  level: number;
  xp_to_next_rank: number | null;
}

export interface Achievement {
  code: string;
  name: string;
  description: string;
  icon: string;
  xp_bonus: number;
  earned: boolean;
  earned_at: string | null;
}

// ---------------------------------------------------------------------
// Verification
// ---------------------------------------------------------------------

export interface VerificationOut {
  id: string;
  game_id: string;
  verifier_id: string | null;
  verifier_name: string;
  decision: string;
  feedback: string;
  compatibility_score: number;
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------
// Doubts / Mentor
// ---------------------------------------------------------------------

export type DoubtStatus = "OPEN" | "ANSWERED";

export interface DoubtOut {
  id: string;
  student_id: string;
  game_id: string | null;
  chapter_id: string | null;
  question_id: string | null;
  message: string;
  status: DoubtStatus;
  answer: string;
  answered_by: string | null;
  answered_at: string | null;
  created_at: string;
}

export interface MentorExplainResponse {
  explanation: string;
  related_concept: string | null;
  source: string;
}

// ---------------------------------------------------------------------
// Corporate
// ---------------------------------------------------------------------

export type CorporateDomain =
  | "BANKING"
  | "CYBERSECURITY"
  | "COMPLIANCE"
  | "HR"
  | "SALES"
  | "CUSTOMER_SERVICE";

export interface CorporateQuestion {
  id: string;
  question_text: string;
  options: string[];
  correct_answer: string;
  explanation: string;
  concept: string;
}

export interface CorporateDecisionPoint {
  title: string;
  description: string;
}

export interface CorporateScenarioOut {
  id: string;
  title: string;
  domain: CorporateDomain;
  description: string;
  learning_objectives: string[];
  scenario: string;
  decision_points: CorporateDecisionPoint[];
  questions: CorporateQuestion[];
  skill_assessment: { passing_score: number; max_score: number };
  trainer_id: string | null;
  verification_status: string;
  created_at: string;
}

export interface CorporateAnswerResponse {
  correct: boolean;
  explanation: string;
  skill_score: number;
  correct_count: number;
  total_questions: number;
  is_completed: boolean;
}

// ---------------------------------------------------------------------
// Dashboards / Analytics
// ---------------------------------------------------------------------

export interface StudentDashboard {
  profile: User;
  level: LevelInfo;
  recent_games: {
    game_id: string;
    title: string;
    topic: string;
    mastery: number;
    confidence: number;
    is_completed: boolean;
    last_played: string;
  }[];
  active_games: {
    game_id: string;
    topic: string;
    current_chapter_number: number;
  }[];
  mastery: number;
  confidence: number;
  achievements: { code: string; earned_at: string }[];
  leaderboard_rank: MyLeaderboardPosition;
}

export interface TeacherDashboard {
  verified_games: GameListItem[];
  pending_games: GameListItem[];
  student_statistics: {
    total_students: number;
    average_mastery: number;
    average_confidence: number;
  };
  open_doubts_count: number;
  open_doubts: {
    id: string;
    student_id: string;
    message: string;
    created_at: string;
  }[];
  weak_concepts: { concept: string; students_struggling: number }[];
}

export interface CorporateDashboardEmployee {
  assigned_scenarios: {
    scenario_id: string;
    title: string;
    domain: CorporateDomain;
    verification_status: string;
  }[];
  skill_scores: {
    scenario_id: string;
    skill_score: number;
    is_completed: boolean;
  }[];
  completion: { completed: number; total_attempted: number };
}

export interface CorporateDashboardTrainer {
  assigned_scenarios: {
    scenario_id: string;
    title: string;
    domain: CorporateDomain;
    verification_status: string;
  }[];
  team_statistics: {
    total_employees_participated: number;
    average_skill_score: number;
    completed_count: number;
  };
  trainer_verification: {
    scenario_id: string;
    title: string;
    verification_status: string;
  }[];
}

export interface ClassAnalytics {
  total_students: number;
  average_score: number;
  average_mastery: number;
  average_confidence: number;
  completion_rate: number;
  quiz_accuracy: number;
  weak_concepts: { concept: string; students_struggling: number }[];
  students_needing_help: {
    student_id: string;
    name: string;
    mastery_score: number;
    confidence_score: number;
  }[];
  engagement: { student_id: string; name: string; games_played: number }[];
}

export interface ApiErrorShape {
  detail: string;
}
