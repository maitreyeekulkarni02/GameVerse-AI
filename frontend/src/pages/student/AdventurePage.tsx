import { useCallback, useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  getGame,
  listChapters,
  submitChapterAnswer,
  getFinalChallenge,
} from "../../api/games";
import { getGameVideo } from "../../api/videos";
import { getGameProgress } from "../../api/progress";
import { extractErrorMessage } from "../../api/client";
import type {
  AnswerResponse,
  ChapterOut,
  FinalChallenge,
  GameOut,
  QuestionOut,
  VideoOut,
  ProgressOut,
} from "../../types/api";
import { LoadingScreen, ErrorState, Badge, Card } from "../../components/ui";
import { StoryIntro } from "../../components/student/StoryIntro";
import { CheckpointModal } from "../../components/student/CheckpointModal";
import { FinalChallengeFlow } from "../../components/student/FinalChallengeFlow";
import { LearningInsight } from "../../components/student/LearningInsight";
import { PhaserCanvas } from "../../game/core/PhaserCanvas";
import { gameEvents, GameEvent } from "../../game/core/eventBus";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { Button } from "../../components/ui/Button";

function getRemediationConfig(concept: string, originalChapter: ChapterOut): any {
  const norm = concept.toLowerCase();
  
  if (norm.includes("phishing") || norm.includes("url") || norm.includes("sender") || norm.includes("domain")) {
    return {
      id: "remediation_phishing",
      title: "Practice: Phishing & URLs",
      instruction: "Click the suspicious domain in the URL.",
      background: "email_mockup",
      hotspots: [
        {
          id: "suspicious_domain",
          x: 360,
          y: 200,
          width: 320,
          height: 30,
          correct: true,
          feedback: "Correct! 'net-verify-accounts.com' is a fake domain. Real banks use their official domain name."
        },
        {
          id: "subdomain",
          x: 180,
          y: 200,
          width: 140,
          height: 30,
          correct: false,
          feedback: "Not quite. The subdomain 'secure-bank-login' is fake, but the root domain is the actual destination."
        }
      ],
      xpReward: 50,
      successMessage: "Great job! You identified the suspicious phishing URL domain.",
      correctAnswer: (originalChapter.gameplay_config as any)?.correctAnswer || "B",
      missMessage: "Look closely at the domain name just before the first single slash."
    };
  }
  
  if (norm.includes("loop") || norm.includes("iteration") || norm.includes("for")) {
    return {
      id: "remediation_loops",
      title: "Practice: Python Loops",
      instruction: "Click the loop that repeats exactly 5 times.",
      background: "code_editor",
      hotspots: [
        {
          id: "correct_loop",
          x: 310,
          y: 185,
          width: 320,
          height: 26,
          correct: true,
          feedback: "Correct! 'for i in range(5):' runs exactly 5 times (0, 1, 2, 3, 4)."
        },
        {
          id: "wrong_while",
          x: 310,
          y: 233,
          width: 320,
          height: 26,
          correct: false,
          feedback: "This is 'while True:', which creates an infinite loop unless explicitly broken."
        }
      ],
      xpReward: 50,
      successMessage: "Great job! You identified the correct iteration count loop.",
      correctAnswer: (originalChapter.gameplay_config as any)?.correctAnswer || "A",
      missMessage: "Remember, range(N) goes from 0 to N-1, repeating N times."
    };
  }
  
  if (norm.includes("data") || norm.includes("feature") || norm.includes("label") || norm.includes("classif")) {
    return {
      id: "remediation_ml",
      title: "Practice: ML Data",
      instruction: "Click the Training Data region.",
      background: "server_room",
      hotspots: [
        {
          id: "training_data",
          x: 200,
          y: 265,
          width: 180,
          height: 200,
          correct: true,
          feedback: "Correct! The training dataset is the largest portion used to train the model."
        },
        {
          id: "test_data",
          x: 520,
          y: 265,
          width: 100,
          height: 200,
          correct: false,
          feedback: "This is test data, used for final model evaluation after training is complete."
        }
      ],
      xpReward: 50,
      successMessage: "Great job! You identified the training data partition.",
      correctAnswer: (originalChapter.gameplay_config as any)?.correctAnswer || "B",
      missMessage: "The training set is always the largest partition of your data split."
    };
  }

  // General fallback hotspot
  return {
    id: "remediation_fallback",
    title: `Practice: ${concept}`,
    instruction: "Click the correct concept region.",
    background: "comic_panel",
    hotspots: [
      {
        id: "correct_region",
        x: 360,
        y: 240,
        width: 200,
        height: 100,
        correct: true,
        feedback: `Correct! You understand the foundational concept of ${concept}.`
      },
      {
        id: "incorrect_region",
        x: 100,
        y: 240,
        width: 150,
        height: 100,
        correct: false,
        feedback: "Not quite. Think about the core meaning of the concept."
      }
    ],
    xpReward: 50,
    successMessage: `Excellent! You mastered ${concept}.`,
    correctAnswer: (originalChapter.gameplay_config as any)?.correctAnswer || "B",
    missMessage: "Look closely at the highlighted areas."
  };
}

type Phase = "loading" | "error" | "intro" | "playing" | "final_challenge" | "completed";

export function AdventurePage() {
  const { gameId } = useParams<{ gameId: string }>();
  const navigate = useNavigate();
  const { refreshUser } = useAuth();
  const { showToast } = useToast();

  const [remediationActive, setRemediationActive] = useState(false);
  const [remediationConcept, setRemediationConcept] = useState<string | null>(null);
  const [remediationChapter, setRemediationChapter] = useState<ChapterOut | null>(null);

  const [phase, setPhase] = useState<Phase>("loading");
  const [error, setError] = useState<string | null>(null);
  const [game, setGame] = useState<GameOut | null>(null);
  const [video, setVideo] = useState<VideoOut | null>(null);
  const [chapters, setChapters] = useState<ChapterOut[]>([]);
  const [finalChallenge, setFinalChallenge] = useState<FinalChallenge | null>(null);
  const [progress, setProgress] = useState<ProgressOut | null>(null);

  const [pendingChapter, setPendingChapter] = useState<ChapterOut | null>(null);
  const [pendingQuestion, setPendingQuestion] = useState<QuestionOut | null>(null);
  const [finalResult, setFinalResult] = useState<AnswerResponse | null>(null);

  const fetchProgress = useCallback(async () => {
    if (!gameId) return;
    try {
      const data = await getGameProgress(gameId);
      setProgress(data);
    } catch (err) {
      console.error("Failed to fetch progress", err);
    }
  }, [gameId]);

  const load = useCallback(async () => {
    if (!gameId) return;
    setPhase("loading");
    setError(null);
    try {
      const [gameData, videoData, chapterData, progressData] = await Promise.all([
        getGame(gameId),
        getGameVideo(gameId),
        listChapters(gameId),
        getGameProgress(gameId).catch(() => null),
      ]);
      setGame(gameData);
      setVideo(videoData);
      setChapters(chapterData);
      setProgress(progressData);

      if (gameData.status === "COMPLETED" || gameData.status === "VERIFIED") {
        setPhase("completed");
      } else if (chapterData.some((c) => c.is_completed) || gameData.status === "IN_PROGRESS") {
        setPhase(chapterData.every((c) => c.is_completed) ? "final_challenge" : "playing");
      } else {
        setPhase("intro");
      }
    } catch (err) {
      setError(extractErrorMessage(err));
      setPhase("error");
    }
  }, [gameId]);

  useEffect(() => {
    load();
  }, [load]);

  // Listen for Phaser's MinigameComplete -> open the checkpoint modal
  useEffect(() => {
    async function handleMinigameComplete(payload: { chapterId: string; isHotspotSuccess?: boolean }) {
      const chapter = remediationActive && remediationChapter
        ? remediationChapter
        : chapters.find((c) => c.id === payload.chapterId);
      if (!chapter || !chapter.questions[0]) return;

      if (payload.isHotspotSuccess) {
        const question = chapter.questions[0];
        try {
          const answer = remediationActive
            ? ((remediationChapter?.gameplay_config as any)?.correctAnswer || "B")
            : ((chapter.gameplay_config as any)?.correctAnswer || "B");
          // Auto-submit the correct answer to the backend
          const res = await submitChapterAnswer(gameId!, chapter.id, question.id, answer);

          // Re-fetch ground truth chapters state from backend
          const updatedChapters = await listChapters(gameId!);
          const updatedChapter = updatedChapters.find((c) => c.id === chapter.id);

          setChapters(updatedChapters);
          await refreshUser();
          await fetchProgress();

          // Notify Phaser about correct checkpoint completion and XP updates
          if (updatedChapter?.is_completed || remediationActive) {
            gameEvents.emit(GameEvent.CheckpointCorrect, {
              chapterCompleted: true,
              nextChapterUnlocked: true,
            });
          }

          gameEvents.emit(GameEvent.XpUpdate, {
            xpEarned: res.xp_earned,
            newPlayerLevel: res.new_player_level,
            leveledUp: res.leveled_up,
          });

          if (res.world_event) {
            gameEvents.emit(GameEvent.WorldTransform, { code: res.world_event });
          }

          if (remediationActive) {
            setRemediationActive(false);
            setRemediationChapter(null);
            setRemediationConcept(null);
            showToast("Practice complete! Your mastery has been updated.", "success");
            if (updatedChapters.every((c) => c.is_completed)) {
              const fc = await getFinalChallenge(gameId!);
              setFinalChallenge(fc);
              setTimeout(() => setPhase("final_challenge"), 1200);
            } else {
              setPhase("playing");
            }
          } else if (updatedChapters.every((c) => c.is_completed)) {
            const fc = await getFinalChallenge(gameId!);
            setFinalChallenge(fc);
            setTimeout(() => setPhase("final_challenge"), 1200);
          }
        } catch (err) {
          showToast(extractErrorMessage(err), "error");
        }
      } else {
        setPendingChapter(chapter);
        setPendingQuestion(chapter.questions[0]);
      }
    }
    gameEvents.on(GameEvent.MinigameComplete, handleMinigameComplete);
    return () => {
      gameEvents.off(GameEvent.MinigameComplete, handleMinigameComplete);
    };
  }, [chapters, gameId, refreshUser, showToast, fetchProgress, remediationActive, remediationChapter]);

  async function handleCheckpointSubmit(answer: string) {
    if (!gameId || !pendingChapter || !pendingQuestion) {
      throw new Error("Missing checkpoint context");
    }
    const res = await submitChapterAnswer(gameId, pendingChapter.id, pendingQuestion.id, answer);
    return {
      correct: res.correct,
      explanation: res.explanation,
      hint: res.hint,
      retryAllowed: res.retry_allowed,
    };
  }

  async function handleCheckpointDone(_correct: boolean) {
    if (!gameId) return;
    // Re-fetch full answer response context by re-submitting is unnecessary;
    // instead re-fetch chapters (ground truth) and broadcast events based on
    // the most recent answer already applied server-side.
    const updatedChapters = await listChapters(gameId);
    const updatedChapter = updatedChapters.find((c) => c.id === pendingChapter?.id);

    setChapters(updatedChapters);
    await refreshUser();
    await fetchProgress();

    if (updatedChapter?.is_completed) {
      gameEvents.emit(GameEvent.CheckpointCorrect, {
        chapterCompleted: true,
        nextChapterUnlocked: true,
      });
    }

    setPendingChapter(null);
    setPendingQuestion(null);

    if (updatedChapters.every((c) => c.is_completed)) {
      const fc = await getFinalChallenge(gameId);
      setFinalChallenge(fc);
      setTimeout(() => setPhase("final_challenge"), 1200);
    }
  }

  async function handleEnterFinalChallenge() {
    if (!gameId) return;
    try {
      const fc = await getFinalChallenge(gameId);
      setFinalChallenge(fc);
      setPhase("final_challenge");
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    }
  }

  function handleFinalAnswered(res: AnswerResponse) {
    setFinalResult(res);
    gameEvents.emit(GameEvent.CheckpointCorrect, {
      chapterCompleted: false,
      nextChapterUnlocked: false,
    });
    gameEvents.emit(GameEvent.XpUpdate, {
      xpEarned: res.xp_earned,
      newPlayerLevel: res.new_player_level,
      leveledUp: res.leveled_up,
    });
    if (res.world_event) {
      gameEvents.emit(GameEvent.WorldTransform, { code: res.world_event });
    }
    refreshUser();
    fetchProgress();
  }

  function handleAllFinalComplete() {
    if (finalResult?.world_event === "TOPIC_MASTERED") {
      gameEvents.emit(GameEvent.GameCompleted, {
        endingScene: finalResult.next_story,
        finalLevel: finalResult.new_player_level,
        leveledUp: finalResult.leveled_up,
        leaderboardPosition: finalResult.leaderboard_position,
      });
      showToast("🏆 Adventure complete! Topic mastered.", "success");
    }
    setPhase("completed");
    refreshUser();
    fetchProgress();
  }

  const handlePracticeAgain = useCallback((targetConcept?: string) => {
    if (!progress || !chapters.length) return;
    
    // Pick the target concept or the first weak concept, if any.
    let concept = targetConcept || progress.weak_concepts?.[0];
    
    // If no weak concepts exist, check if there are any completed chapters with concepts
    if (!concept) {
      const completedWithConcept = chapters.find(c => c.is_completed && c.concept);
      concept = completedWithConcept?.concept || chapters[0]?.concept || "general";
    }
    
    // Find a chapter matching this concept, or default to the first chapter
    const matchedChapter = chapters.find(c => c.concept?.toLowerCase() === concept.toLowerCase()) 
      || chapters[0];
      
    if (!matchedChapter) return;
    
    const remediationConfig = getRemediationConfig(concept, matchedChapter);
    
    const practiceChapter: ChapterOut = {
      ...matchedChapter,
      title: remediationConfig.title,
      story_text: `Targeted practice for: ${concept}. Let's strengthen your understanding.`,
      gameplay_type: "HOTSPOT",
      gameplay_config: remediationConfig,
      is_completed: false,
      is_unlocked: true,
    };
    
    setRemediationConcept(concept);
    setRemediationChapter(practiceChapter);
    setRemediationActive(true);
    setPhase("playing"); // force play phase
    showToast(`Remediation started: Let's strengthen your understanding of ${concept}.`, "success");
  }, [progress, chapters, showToast]);

  if (phase === "loading") return <LoadingScreen message="Loading your adventure..." />;
  if (phase === "error") return <ErrorState message={error ?? "Something went wrong"} onRetry={load} />;
  if (!game || !video) return null;

  if (phase === "intro") {
    return <StoryIntro game={game} video={video} onBegin={() => setPhase("playing")} />;
  }

  const allChaptersDone = chapters.every((c) => c.is_completed);

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-xl font-bold">{game.title}</h1>
          <p className="text-xs text-[var(--color-text-secondary)]">{game.topic}</p>
        </div>
        <Badge tone={game.verification_status === "VERIFIED" ? "green" : "neutral"}>
          {game.verification_status === "VERIFIED" ? "✓ Verified" : game.verification_status}
        </Badge>
      </div>

      {(phase === "playing" || phase === "completed") && (
        <>
          {remediationActive && remediationConcept && (
            <div className="p-4 rounded-xl bg-[var(--color-neon-violet)]/10 border border-[var(--color-neon-violet)]/30 text-[var(--color-neon-violet-bright)] flex items-center justify-between animate-pulse">
              <div>
                <h3 className="font-semibold text-sm">🎯 Targeted Remediation Active</h3>
                <p className="text-xs text-[var(--color-text-secondary)]">
                  Let's strengthen your understanding of <span className="text-white font-bold">{remediationConcept}</span>.
                </p>
              </div>
              <button
                onClick={() => {
                  setRemediationActive(false);
                  setRemediationChapter(null);
                  setRemediationConcept(null);
                  load();
                }}
                className="text-xs hover:underline text-[var(--color-text-secondary)] hover:text-white"
              >
                Cancel Practice
              </button>
            </div>
          )}
          {/* AI Mentor & Actian Vector DB Learning Memory Badge */}
          <div className="p-3.5 rounded-xl bg-[var(--color-surface)] border border-[var(--color-border-subtle)] flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-[var(--color-neon-violet)]/20 border border-[var(--color-neon-violet)]/40 flex items-center justify-center text-lg">
                🤖
              </div>
              <div>
                <h3 className="font-semibold text-xs sm:text-sm text-white flex items-center gap-2">
                  AI Mentor Intelligence
                  <span className="text-[10px] px-2 py-0.5 rounded bg-[var(--color-neon-cyan)]/10 text-[var(--color-neon-cyan-bright)] border border-[var(--color-neon-cyan)]/20 font-mono font-bold">
                    ⚡ Actian Vector Memory Active
                  </span>
                </h3>
                <p className="text-[11px] text-[var(--color-text-secondary)]">
                  Adapting your learning journey based on semantic memory retrieval of past performance.
                </p>
              </div>
            </div>
          </div>

          <PhaserCanvas world={{ 
            worldName: remediationActive ? "Practice Node" : game.world_name, 
            topic: remediationActive ? "Remediation" : game.topic, 
            chapters: remediationActive && remediationChapter ? [remediationChapter] : chapters 
          }} />
          {allChaptersDone && !remediationActive && phase !== "completed" && (
            <Card glow>
              <div className="flex items-center justify-between flex-wrap gap-3">
                <div>
                  <h3 className="font-semibold mb-1">All chapters complete!</h3>
                  <p className="text-sm text-[var(--color-text-secondary)]">
                    Ready to face the final challenge?
                  </p>
                </div>
                <Button onClick={handleEnterFinalChallenge}>Enter Final Challenge →</Button>
              </div>
            </Card>
          )}
        </>
      )}

      {phase === "final_challenge" && finalChallenge && gameId && (
        <FinalChallengeFlow
          gameId={gameId}
          challenge={finalChallenge}
          onAnswered={handleFinalAnswered}
          onAllComplete={handleAllFinalComplete}
        />
      )}

      {pendingQuestion && (
        <CheckpointModal
          question={pendingQuestion}
          onSubmit={handleCheckpointSubmit}
          onDone={handleCheckpointDone}
        />
      )}

      {progress && (phase === "playing" || phase === "completed") && (
        <div className="flex flex-col gap-4">
          <LearningInsight progress={progress} onPractice={handlePracticeAgain} />
          {phase === "completed" && (
            <div className="flex gap-3 justify-end mt-2">
              <Button onClick={() => navigate("/student")}>Back to Dashboard</Button>
              <Button variant="secondary" onClick={() => navigate("/student/leaderboard")}>
                View Leaderboard
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
