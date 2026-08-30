import Phaser from "phaser";
import type { ChapterOut, GameplayType, InteractiveSceneConfig, InteractiveHotspot } from "../../types/api";
import { gameEvents, GameEvent } from "../core/eventBus";

const PALETTE = {
  bg: 0x0a0a14,
  panel: 0x171728,
  violet: 0xa855f7,
  cyan: 0x22d3ee,
  gold: 0xfbbf24,
  green: 0x34d399,
  red: 0xfb7185,
  text: "#f1f0ff",
  muted: "#a3a3c2",
  redText: "#fb7185",
  goldText: "#fbbf24",
};

export class ChapterPlayScene extends Phaser.Scene {
  private chapter!: ChapterOut;
  private progressText!: Phaser.GameObjects.Text;
  private hotspotObjects: Phaser.GameObjects.Rectangle[] = [];
  private incorrectAttempts: Map<string, number> = new Map();
  private feedbackBanner?: Phaser.GameObjects.Container;
  private hotspotsActive = false;

  constructor() {
    super("ChapterPlayScene");
  }

  init(data: { chapter: ChapterOut }) {
    this.chapter = data.chapter;
    this.hotspotObjects = [];
    this.incorrectAttempts = new Map();
    this.feedbackBanner = undefined;
  }

  create() {
    this.hotspotsActive = false;
    this.cameras.main.setBackgroundColor(PALETTE.bg);
    // Cinematic fade-in
    this.cameras.main.fadeIn(600, 5, 5, 20);
    this.drawHeader();
    this.launchMinigame(this.chapter.gameplay_type);
    this.bindFeedbackListeners();
  }

  private bindFeedbackListeners() {
    gameEvents.on(GameEvent.CheckpointCorrect, this.handleCorrect, this);
    gameEvents.on(GameEvent.CheckpointIncorrect, this.handleIncorrect, this);
    gameEvents.on(GameEvent.XpUpdate, this.handleXpUpdate, this);
    gameEvents.on(GameEvent.WorldTransform, this.handleWorldTransformFx, this);
    gameEvents.on(GameEvent.ChapterUnlocked, this.handleUnlocked, this);
    gameEvents.on(GameEvent.GameCompleted, this.handleGameCompleted, this);

    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      gameEvents.off(GameEvent.CheckpointCorrect, this.handleCorrect, this);
      gameEvents.off(GameEvent.CheckpointIncorrect, this.handleIncorrect, this);
      gameEvents.off(GameEvent.XpUpdate, this.handleXpUpdate, this);
      gameEvents.off(GameEvent.WorldTransform, this.handleWorldTransformFx, this);
      gameEvents.off(GameEvent.ChapterUnlocked, this.handleUnlocked, this);
      gameEvents.off(GameEvent.GameCompleted, this.handleGameCompleted, this);
      this.hotspotObjects = [];
      if (this.feedbackBanner) {
        this.feedbackBanner.destroy();
        this.feedbackBanner = undefined;
      }
    });
  }

  private handleCorrect = (payload: { chapterCompleted: boolean }) => {
    this.cameras.main.flash(250, 52, 211, 153, false);

    if (payload?.chapterCompleted) {
      this.time.delayedCall(1000, () => {
        this.scene.start("WorldMapScene");
      });
    }
  };

  private handleIncorrect = () => {
    this.cameras.main.shake(200, 0.004);
  };

  private handleXpUpdate = (payload: {
    xpEarned: number;
    leveledUp: boolean;
  }) => {
    if (payload.xpEarned <= 0) return;

    const floatText = this.add
      .text(
        this.scale.width / 2,
        this.scale.height / 2,
        `+${payload.xpEarned} XP`,
        {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "22px",
          color: "#fbbf24",
          fontStyle: "bold",
        }
      )
      .setOrigin(0.5)
      .setAlpha(0);

    this.tweens.add({
      targets: floatText,
      y: floatText.y - 50,
      alpha: { from: 1, to: 0 },
      duration: 1200,
      onComplete: () => floatText.destroy(),
    });

    if (payload.leveledUp) {
      const levelText = this.add
        .text(
          this.scale.width / 2,
          this.scale.height / 2 - 60,
          "LEVEL UP!",
          {
            fontFamily: "Space Grotesk, sans-serif",
            fontSize: "26px",
            color: "#c084fc",
            fontStyle: "bold",
          }
        )
        .setOrigin(0.5)
        .setAlpha(0);

      this.tweens.add({
        targets: levelText,
        alpha: { from: 1, to: 0 },
        scale: { from: 0.8, to: 1.3 },
        duration: 1600,
        onComplete: () => levelText.destroy(),
      });
    }
  };

  private handleWorldTransformFx = (payload: { code: string }) => {
    if (!payload?.code) return;

    const label = this.add
      .text(
        this.scale.width / 2,
        90,
        `WORLD EVENT: ${payload.code.replace(/_/g, " ")}`,
        {
          fontFamily: "Inter, sans-serif",
          fontSize: "13px",
          color: "#22d3ee",
          fontStyle: "bold",
        }
      )
      .setOrigin(0.5)
      .setAlpha(0);

    this.tweens.add({
      targets: label,
      alpha: { from: 1, to: 0 },
      y: label.y - 20,
      duration: 2000,
      onComplete: () => label.destroy(),
    });
  };

  private handleUnlocked = () => {
    this.cameras.main.flash(300, 168, 85, 247, false);
  };

  private handleGameCompleted = (payload: any) => {
    this.time.delayedCall(1000, () => {
      this.scene.start("VictoryScene", payload);
    });
  };

  private drawHeader() {
    this.add
      .text(this.scale.width / 2, 24, this.chapter.title, {
        fontFamily: "Space Grotesk, sans-serif",
        fontSize: "20px",
        fontStyle: "bold",
        color: PALETTE.text,
      })
      .setOrigin(0.5, 0);

    this.add
      .text(this.scale.width / 2, 52, this.chapter.mission, {
        fontFamily: "Inter, sans-serif",
        fontSize: "12px",
        color: PALETTE.muted,
        align: "center",
        wordWrap: { width: this.scale.width - 80 },
      })
      .setOrigin(0.5, 0);

    const backBtn = this.add
      .text(16, 16, "← World Map", {
        fontFamily: "Inter, sans-serif",
        fontSize: "12px",
        color: PALETTE.muted,
      })
      .setInteractive({ useHandCursor: true });

    backBtn.on("pointerdown", () => {
      gameEvents.emit(GameEvent.ReturnToWorldMap);
      this.scene.start("WorldMapScene");
    });

    this.progressText = this.add
      .text(this.scale.width / 2, this.scale.height - 20, "", {
        fontFamily: "Inter, sans-serif",
        fontSize: "12px",
        color: PALETTE.muted,
      })
      .setOrigin(0.5, 1);
  }

  private launchMinigame(type: GameplayType) {
    switch (type) {
      case "EXPLORATION":
        return this.runExploration();
      case "COLLECTION":
        return this.runCollection();
      case "MEMORY":
        return this.runMemory();
      case "PUZZLE":
        return this.runPuzzle();
      case "DIALOGUE":
        return this.runDialogue();
      case "SCENARIO":
        return this.runScenario();
      case "BOSS_CHALLENGE":
        return this.runBossChallenge();
      case "HOTSPOT":
        return this.runHotspot();
      default:
        return this.completeMinigame();
    }
  }

  private completeMinigame() {
    const cx = this.scale.width / 2;
    const cy = this.scale.height / 2 + 40;

    const banner = this.add.container(cx, cy);

    const bg = this.add
      .rectangle(0, 0, 280, 70, PALETTE.panel, 0.95)
      .setStrokeStyle(2, PALETTE.green);

    const text = this.add
      .text(0, -10, "Objective Complete!", {
        fontFamily: "Space Grotesk, sans-serif",
        fontSize: "16px",
        color: "#34d399",
        fontStyle: "bold",
      })
      .setOrigin(0.5);

    const sub = this.add
      .text(0, 14, "Answer the checkpoint to continue", {
        fontFamily: "Inter, sans-serif",
        fontSize: "11px",
        color: PALETTE.muted,
      })
      .setOrigin(0.5);

    banner.add([bg, text, sub]);
    banner.setAlpha(0);

    this.tweens.add({
      targets: banner,
      alpha: 1,
      duration: 400,
    });

    this.time.delayedCall(600, () => {
      gameEvents.emit(GameEvent.MinigameComplete, {
        chapterId: this.chapter.id,
      });
    });
  }

  private runExploration() {
    let found = 0;
    const total = 3;

    this.progressText.setText(`Explore: 0/${total} found`);

    for (let i = 0; i < total; i++) {
      const x = Phaser.Math.Between(120, this.scale.width - 120);
      const y = Phaser.Math.Between(120, this.scale.height - 100);

      const glow = this.add
        .circle(x, y, 16, PALETTE.cyan, 0.8)
        .setInteractive({ useHandCursor: true });

      this.tweens.add({
        targets: glow,
        scale: { from: 0.85, to: 1.15 },
        duration: 900,
        yoyo: true,
        repeat: -1,
      });

      glow.on("pointerdown", () => {
        if (!glow.active) return;

        found++;
        this.progressText.setText(`Explore: ${found}/${total} found`);

        this.tweens.add({
          targets: glow,
          scale: 0,
          alpha: 0,
          duration: 200,
          onComplete: () => glow.destroy(),
        });

        if (found === total) {
          this.completeMinigame();
        }
      });
    }
  }

  private runCollection() {
    let collected = 0;
    const total = 5;

    this.progressText.setText(`Collected: 0/${total}`);

    for (let i = 0; i < total; i++) {
      const x = Phaser.Math.Between(100, this.scale.width - 100);
      const y = Phaser.Math.Between(110, this.scale.height - 100);

      const item = this.add
        .star(x, y, 5, 8, 16, PALETTE.gold, 1)
        .setInteractive({ useHandCursor: true });

      item.on("pointerdown", () => {
        if (!item.active) return;

        collected++;
        this.progressText.setText(`Collected: ${collected}/${total}`);

        this.tweens.add({
          targets: item,
          y: item.y - 30,
          alpha: 0,
          duration: 300,
          onComplete: () => item.destroy(),
        });

        if (collected === total) {
          this.completeMinigame();
        }
      });
    }
  }

  private runMemory() {
    const symbols = ["◆", "★", "●"];
    const deck = Phaser.Utils.Array.Shuffle([
      ...symbols,
      ...symbols,
    ]);

    let matched = 0;

    let flipped: {
      container: Phaser.GameObjects.Container;
      symbol: string;
      back: Phaser.GameObjects.Rectangle;
      front: Phaser.GameObjects.Text;
    }[] = [];

    let locked = false;

    this.progressText.setText(
      `Pairs matched: 0/${symbols.length}`
    );

    const cols = 3;
    const cardW = 70;
    const cardH = 90;
    const gap = 16;

    const startX =
      this.scale.width / 2 -
      ((cols - 1) * (cardW + gap)) / 2;

    const startY = this.scale.height / 2 - 20;

    deck.forEach((symbol, i) => {
      const col = i % cols;
      const row = Math.floor(i / cols);

      const x = startX + col * (cardW + gap);
      const y = startY + row * (cardH + gap);

      const container = this.add.container(x, y);

      const back = this.add
        .rectangle(0, 0, cardW, cardH, 0x2a2a47, 1)
        .setStrokeStyle(2, PALETTE.violet)
        .setInteractive({ useHandCursor: true });

      const front = this.add
        .text(0, 0, symbol, {
          fontSize: "28px",
          color: PALETTE.text,
        })
        .setOrigin(0.5);

      front.setVisible(false);

      container.add([back, front]);

      back.on("pointerdown", () => {
        if (locked || front.visible) return;

        front.setVisible(true);

        flipped.push({
          container,
          symbol,
          back,
          front,
        });

        if (flipped.length === 2) {
          locked = true;

          const [a, b] = flipped;

          if (a.symbol === b.symbol) {
            matched++;

            this.progressText.setText(
              `Pairs matched: ${matched}/${symbols.length}`
            );

            this.tweens.add({
              targets: [a.container, b.container],
              alpha: 0,
              duration: 300,
              delay: 250,
              onComplete: () => {
                a.container.destroy();
                b.container.destroy();
              },
            });

            flipped = [];
            locked = false;

            if (matched === symbols.length) {
              this.time.delayedCall(400, () =>
                this.completeMinigame()
              );
            }
          } else {
            this.time.delayedCall(650, () => {
              a.front.setVisible(false);
              b.front.setVisible(false);
              flipped = [];
              locked = false;
            });
          }
        }
      });
    });
  }

  private runPuzzle() {
    const count = 4;
    const order = Phaser.Utils.Array.Shuffle([1, 2, 3, 4]);

    let next = 1;

    this.progressText.setText(
      `Click tiles in order: 1 → ${count}`
    );

    const tileSize = 64;
    const gap = 20;

    const startX =
      this.scale.width / 2 -
      ((count - 1) * (tileSize + gap)) / 2;

    const y = this.scale.height / 2 + 10;

    order.forEach((num, i) => {
      const x = startX + i * (tileSize + gap);

      const tile = this.add
        .rectangle(x, y, tileSize, tileSize, PALETTE.panel, 1)
        .setStrokeStyle(2, PALETTE.cyan)
        .setInteractive({ useHandCursor: true });

      const label = this.add
        .text(x, y, `${num}`, {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "24px",
          color: PALETTE.text,
        })
        .setOrigin(0.5);

      tile.on("pointerdown", () => {
        if (num !== next) {
          this.cameras.main.shake(150, 0.004);
          return;
        }

        next++;
        tile.setStrokeStyle(2, PALETTE.green);
        label.setColor("#34d399");
        tile.disableInteractive();

        if (next > count) {
          this.time.delayedCall(300, () =>
            this.completeMinigame()
          );
        }
      });
    });
  }

  private runDialogue() {
    const lines = [
      this.chapter.story_text,
      `Focus on: ${this.chapter.concept}.`,
      "Ready to prove your understanding?",
    ];

    let index = 0;

    const box = this.add
      .rectangle(
        this.scale.width / 2,
        this.scale.height / 2 + 20,
        this.scale.width - 100,
        140,
        PALETTE.panel,
        0.95
      )
      .setStrokeStyle(2, PALETTE.violet);

    const text = this.add
      .text(box.x, box.y - 20, lines[0], {
        fontFamily: "Inter, sans-serif",
        fontSize: "13px",
        color: PALETTE.text,
        align: "center",
        wordWrap: {
          width: box.width - 40,
        },
      })
      .setOrigin(0.5);

    const hint = this.add
      .text(box.x, box.y + 50, "Click to continue →", {
        fontFamily: "Inter, sans-serif",
        fontSize: "11px",
        color: PALETTE.muted,
      })
      .setOrigin(0.5);

    box.setInteractive({ useHandCursor: true });

    box.on("pointerdown", () => {
      index++;

      if (index >= lines.length) {
        this.completeMinigame();
        return;
      }

      text.setText(lines[index]);

      if (index === lines.length - 1) {
        hint.setText("Click to begin checkpoint →");
      }
    });
  }

  private runScenario() {
    const config: any = this.chapter.gameplay_config || {};
    const situationText = config.situation || config.instruction || `Scenario Challenge: ${this.chapter.title}`;
    const rawOptions: string[] = config.options || [
      "A) Investigate carefully",
      "B) Trust your instincts",
      "C) Ignore and proceed",
    ];
    const correctAnswerRaw = String(config.correctAnswer || "A").trim().toUpperCase();
    const explanation = config.explanation || "Great decision! You chose the optimal approach for this scenario.";

    // Title / Situation Text
    this.add
      .text(
        this.scale.width / 2,
        140,
        situationText,
        {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "15px",
          color: PALETTE.text,
          align: "center",
          wordWrap: { width: 580 },
        }
      )
      .setOrigin(0.5);

    rawOptions.forEach((opt, i) => {
      const optionLetter = String.fromCharCode(65 + i); // 'A', 'B', 'C', ...
      const isCorrect = correctAnswerRaw.includes(optionLetter) || i === 0; // Fallback to option A if unmatched
      const y = 230 + i * 55;

      const btn = this.add
        .rectangle(
          this.scale.width / 2,
          y,
          520,
          44,
          PALETTE.panel,
          1
        )
        .setStrokeStyle(1.5, PALETTE.violet)
        .setInteractive({ useHandCursor: true });

      const label = this.add
        .text(this.scale.width / 2, y, opt, {
          fontFamily: "Inter, sans-serif",
          fontSize: "13px",
          color: PALETTE.text,
          align: "center",
          wordWrap: { width: 500 },
        })
        .setOrigin(0.5);

      btn.on("pointerover", () => btn.setStrokeStyle(2, PALETTE.cyan));
      btn.on("pointerout", () => {
        if (btn.input?.enabled) btn.setStrokeStyle(1.5, PALETTE.violet);
      });

      btn.on("pointerdown", () => {
        if (isCorrect) {
          btn.disableInteractive();
          btn.setFillStyle(0x064e3b, 1);
          btn.setStrokeStyle(2, PALETTE.green);
          label.setColor("#34d399");

          this.showHotspotFeedback(true, explanation);

          this.time.delayedCall(1200, () =>
            this.completeMinigame()
          );
        } else {
          btn.disableInteractive();
          btn.setFillStyle(0x7f1d1d, 0.7);
          btn.setStrokeStyle(1.5, PALETTE.red);
          label.setColor("#fb7185");

          this.showHotspotFeedback(false, "That's not the best response for this scenario. Try another option.");
        }
      });
    });
  }

  private runBossChallenge() {
    let hp = 100;

    const barWidth = 260;
    const barX =
      this.scale.width / 2 - barWidth / 2;

    const barY =
      this.scale.height / 2 - 40;

    this.add
      .text(
        this.scale.width / 2,
        barY - 30,
        "⚔ FINAL GUARDIAN ⚔",
        {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "18px",
          color: PALETTE.redText,
          fontStyle: "bold",
        }
      )
      .setOrigin(0.5);

    const boss = this.add.circle(
      this.scale.width / 2,
      barY + 60,
      44,
      PALETTE.red,
      0.85
    );

    this.add.rectangle(
      barX + barWidth / 2,
      barY,
      barWidth,
      16,
      0x2a2a47,
      1
    );

    const fill = this.add
      .rectangle(
        barX,
        barY,
        barWidth,
        16,
        PALETTE.red,
        1
      )
      .setOrigin(0, 0.5);

    const attackBtn = this.add
      .rectangle(
        this.scale.width / 2,
        barY + 140,
        160,
        46,
        PALETTE.panel,
        1
      )
      .setStrokeStyle(2, PALETTE.gold)
      .setInteractive({ useHandCursor: true });

    this.add
      .text(
        this.scale.width / 2,
        barY + 140,
        "⚡ Attack",
        {
          fontFamily: "Inter, sans-serif",
          fontSize: "14px",
          color: PALETTE.goldText,
          fontStyle: "bold",
        }
      )
      .setOrigin(0.5);

    attackBtn.on("pointerdown", () => {
      hp = Math.max(
        0,
        hp - Phaser.Math.Between(18, 28)
      );

      fill.width = (hp / 100) * barWidth;

      this.cameras.main.shake(120, 0.003);

      this.tweens.add({
        targets: boss,
        scale: {
          from: 1.1,
          to: 1,
        },
        duration: 150,
      });

      if (hp <= 0) {
        attackBtn.disableInteractive();

        this.time.delayedCall(400, () =>
          this.completeMinigame()
        );
      }
    });
  }

  private runHotspot() {
    const config = this.chapter.gameplay_config as any as InteractiveSceneConfig;
    if (!config || !config.hotspots) {
      this.completeMinigame();
      return;
    }

    // Show narration phase first, then activate hotspots
    this.showNarrationPhase(config, () => {
      this.buildHotspotScene(config);
    });
  }

  // ---------------------------------------------------------------
  // NARRATION PHASE — Comic-style story introduction
  // ---------------------------------------------------------------
  private showNarrationPhase(config: InteractiveSceneConfig, onReady: () => void) {
    const cx = this.scale.width / 2;
    const cy = this.scale.height / 2;
    const storyText = this.chapter.story_text || config.instruction || "";
    const instruction = config.instruction || "Find the correct element.";

    // Dim overlay to focus attention
    const overlay = this.add.rectangle(cx, cy, this.scale.width, this.scale.height, 0x05050f, 0.85)
      .setDepth(10);

    const narrationContainer = this.add.container(cx, cy).setDepth(11);

    // Panel bg
    const panelBg = this.add.rectangle(0, 0, 560, 240, 0x171728, 1)
      .setStrokeStyle(2, PALETTE.violet);

    // Chapter label
    const chapterLabel = this.add.text(0, -100, `— Chapter ${this.chapter.chapter_number}: ${this.chapter.title} —`, {
      fontFamily: "Space Grotesk, sans-serif",
      fontSize: "11px",
      color: PALETTE.muted,
      fontStyle: "italic",
    }).setOrigin(0.5).setAlpha(0);

    // Story narration
    const storyDisplay = this.add.text(0, -40, storyText, {
      fontFamily: "Inter, sans-serif",
      fontSize: "13px",
      color: PALETTE.text,
      align: "center",
      wordWrap: { width: 500 },
      lineSpacing: 5,
    }).setOrigin(0.5).setAlpha(0);

    // Divider
    const divider = this.add.rectangle(0, 35, 0, 1, 0x2a2a47);

    // Instruction
    const instructionDisplay = this.add.text(0, 58, `🎯 ${instruction}`, {
      fontFamily: "Space Grotesk, sans-serif",
      fontSize: "13px",
      color: "#22d3ee",
      fontStyle: "bold",
      align: "center",
      wordWrap: { width: 500 },
    }).setOrigin(0.5).setAlpha(0);

    // Tap to begin
    const tapHint = this.add.text(0, 100, "[ Tap anywhere to begin ]", {
      fontFamily: "Inter, sans-serif",
      fontSize: "11px",
      color: PALETTE.muted,
    }).setOrigin(0.5).setAlpha(0);

    narrationContainer.add([panelBg, chapterLabel, storyDisplay, divider, instructionDisplay, tapHint]);
    narrationContainer.setAlpha(0);

    // Staged entrance choreography:
    // Step 1: Container fades in (panel visible)
    this.tweens.add({
      targets: narrationContainer,
      alpha: 1,
      y: cy - 5,
      duration: 400,
      ease: "Power2",
      onComplete: () => {
        // Step 2: Chapter label fades in
        this.tweens.add({
          targets: chapterLabel,
          alpha: 1,
          duration: 300,
          onComplete: () => {
            // Step 3: Story text fades in with upward slide
            this.tweens.add({
              targets: storyDisplay,
              alpha: 1,
              y: storyDisplay.y - 5,
              duration: 400,
              ease: "Power2",
              onComplete: () => {
                // Step 4: Divider expands
                this.tweens.add({
                  targets: divider,
                  displayWidth: 400,
                  duration: 300,
                  ease: "Power1",
                  onComplete: () => {
                    // Step 5: Instruction fades in
                    this.tweens.add({
                      targets: instructionDisplay,
                      alpha: 1,
                      duration: 300,
                      onComplete: () => {
                        // Step 6: Tap hint fades in + pulsing
                        this.tweens.add({
                          targets: tapHint,
                          alpha: 1,
                          duration: 250,
                        });
                        this.tweens.add({
                          targets: tapHint,
                          alpha: { from: 1, to: 0.3 },
                          duration: 800,
                          yoyo: true,
                          repeat: -1,
                          delay: 300,
                        });
                      },
                    });
                  },
                });
              },
            });
          },
        });
      },
    });

    // Click anywhere to dismiss and start hotspots
    const hitArea = this.add.rectangle(cx, cy, this.scale.width, this.scale.height, 0xffffff, 0)
      .setInteractive({ useHandCursor: true })
      .setDepth(12);

    hitArea.once("pointerdown", () => {
      hitArea.destroy();
      this.tweens.add({
        targets: [narrationContainer, overlay],
        alpha: 0,
        duration: 350,
        onComplete: () => {
          narrationContainer.destroy();
          overlay.destroy();
          onReady();
        },
      });
    });
  }

  // ---------------------------------------------------------------
  // HOTSPOT SCENE — Background + invisible interactive regions
  // ---------------------------------------------------------------
  private buildHotspotScene(config: InteractiveSceneConfig) {
    // Instruction header (fades in)
    const instrLabel = this.add.text(this.scale.width / 2, 85, config.instruction || "Click the correct region", {
      fontFamily: "Space Grotesk, sans-serif",
      fontSize: "14px",
      color: "#22d3ee",
      fontStyle: "bold",
    }).setOrigin(0.5).setAlpha(0);

    this.tweens.add({ targets: instrLabel, alpha: 1, duration: 400 });

    const panelX = this.scale.width / 2;
    const panelY = 265;
    const panelW = 620;
    const panelH = 310;

    let mainPanel: Phaser.GameObjects.Rectangle;
    const bgKey = (config.background || "").toLowerCase();

    if (bgKey.includes("email")) {
      mainPanel = this.drawEmailMockup(panelX, panelY, panelW, panelH);
    } else if (bgKey.includes("code") || bgKey.includes("editor") || bgKey.includes("python")) {
      mainPanel = this.drawCodeEditor(panelX, panelY, panelW, panelH);
    } else if (bgKey.includes("server") || bgKey.includes("rack") || bgKey.includes("network")) {
      mainPanel = this.drawServerRoom(panelX, panelY, panelW, panelH);
    } else {
      // Fallback: comic_panel — generic polished story composition
      mainPanel = this.drawComicPanel(panelX, panelY, panelW, panelH, config);
    }

    const debugEnabled = window.location.search.includes("debug") || (window as any).DEBUG_HOTSPOTS === true;

    // Subtle camera drift for liveliness
    this.tweens.add({
      targets: this.cameras.main,
      scrollX: { from: -4, to: 0 },
      scrollY: { from: -3, to: 0 },
      duration: 700,
      ease: "Sine.easeOut",
    });

    // Background handler for clicking outside any hotspot
    mainPanel.setInteractive();
    mainPanel.on("pointerdown", () => {
      if (!this.hotspotsActive) return;
      this.cameras.main.shake(150, 0.003);
      const missMsg = config.missMessage
        || "Not quite — look more carefully at the elements here.";
      this.showHotspotFeedback(false, missMsg);
    });

    // Hotspot regions — created invisible, activated after stagger delay
    const staggerBase = 600; // wait for background entrance to finish
    config.hotspots.forEach((hotspot: InteractiveHotspot, idx: number) => {
      const hsRect = this.add.rectangle(hotspot.x, hotspot.y, hotspot.width, hotspot.height, 0xffffff, 0)
        .setInteractive({ useHandCursor: true });

      // Debug overlay (only in debug mode)
      if (debugEnabled) {
        const debugColor = hotspot.correct ? 0x34d399 : 0xfb7185;
        hsRect.setStrokeStyle(1.5, debugColor, 0.8);
        hsRect.setFillStyle(debugColor, 0.15);

        this.add.text(hotspot.x - hotspot.width / 2 + 2, hotspot.y - hotspot.height / 2 + 2, `${hotspot.id} (${hotspot.correct ? 'C' : 'I'})`, {
          fontFamily: "monospace",
          fontSize: "8px",
          color: hotspot.correct ? "#34d399" : "#fb7185"
        });
      }

      // Subtle hover hint — extremely faint fill on hover, invisible at rest
      if (!debugEnabled) {
        hsRect.on("pointerover", () => {
          hsRect.setFillStyle(0xffffff, 0.04);
        });
        hsRect.on("pointerout", () => {
          hsRect.setFillStyle(0xffffff, 0);
        });
      }

      // Click handler
      hsRect.on("pointerdown", (_pointer: unknown, _localX: unknown, _localY: unknown, event: any) => {
        if (event) event.stopPropagation();
        if (!this.hotspotsActive) return;

        if (hotspot.correct) {
          this.handleHotspotCorrect(hotspot, config);
        } else {
          this.handleHotspotIncorrect(hotspot, config);
        }
      });

      // Disable until entrance animations complete
      hsRect.disableInteractive();
      this.time.delayedCall(staggerBase + idx * 80, () => {
        if (hsRect.active) {
          hsRect.setInteractive({ useHandCursor: true });
        }
      });

      this.hotspotObjects.push(hsRect);
    });

    // Activate hotspots after the stagger delay
    this.time.delayedCall(staggerBase + config.hotspots.length * 80, () => {
      this.hotspotsActive = true;
    });
  }

  // ---------------------------------------------------------------
  // BACKGROUND RENDERERS with entrance animations
  // ---------------------------------------------------------------

  private drawEmailMockup(px: number, py: number, pw: number, ph: number): Phaser.GameObjects.Rectangle {
    const panel = this.add.rectangle(px, py, pw, ph, 0x171728, 1)
      .setStrokeStyle(2, 0x2a2a47).setAlpha(0);

    // Stagger-fade the panel in
    this.tweens.add({ targets: panel, alpha: 1, duration: 350, ease: "Power1" });

    // Email header bar
    const headerBar = this.add.rectangle(px, py - ph / 2 + 25, pw - 4, 46, 0x0f0f18).setAlpha(0);
    const clientLabel = this.add.text(px - pw / 2 + 15, py - ph / 2 + 15, "✉ SecureMail client v2.8", {
      fontFamily: "monospace", fontSize: "12px", color: "#8888aa"
    }).setAlpha(0);

    // From
    const fromText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 60, "From: secure-bank-alert@net-verifiy-accounts.com", {
      fontFamily: "Inter, sans-serif", fontSize: "13px", color: "#fb7185", fontStyle: "bold"
    }).setAlpha(0);

    // To
    const toText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 80, "To: user@gameverse.ai", {
      fontFamily: "Inter, sans-serif", fontSize: "12px", color: "#a3a3c2"
    }).setAlpha(0);

    // Subject
    const subjectText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 105, "Subject: URGENT: Verify your account immediately!", {
      fontFamily: "Inter, sans-serif", fontSize: "13px", color: "#f1f0ff", fontStyle: "bold"
    }).setAlpha(0);

    // Divider
    const divider = this.add.rectangle(px, py - ph / 2 + 130, pw - 20, 1, 0x2a2a47).setAlpha(0);

    // Body
    const bodyText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 145,
      "Dear Valued Customer,\n\nWe detected suspicious activity on your account. To prevent immediate suspension,\nyou must verify your identity. Please update your details using the secure link below:", {
      fontFamily: "Inter, sans-serif", fontSize: "12px", color: "#f1f0ff", lineSpacing: 4
    }).setAlpha(0);

    // CTA button
    const linkX = px;
    const linkY = 360;
    const linkBtn = this.add.rectangle(linkX, linkY, 240, 36, 0xa855f7).setAlpha(0);
    const linkLabel = this.add.text(linkX, linkY, "CLICK HERE TO VERIFY", {
      fontFamily: "Space Grotesk, sans-serif", fontSize: "13px", fontStyle: "bold", color: "#ffffff"
    }).setOrigin(0.5).setAlpha(0);

    // Footer
    const footer = this.add.text(px - pw / 2 + 20, py - ph / 2 + 275,
      "This is an automated security notification. Do not reply to this message.", {
      fontFamily: "Inter, sans-serif", fontSize: "10px", color: "#6b6b8f"
    }).setAlpha(0);

    // Staggered entrance — each element fades in sequentially
    const elements = [headerBar, clientLabel, fromText, toText, subjectText, divider, bodyText, linkBtn, linkLabel, footer];
    elements.forEach((el, i) => {
      this.tweens.add({
        targets: el,
        alpha: 1,
        y: (el as any).y - 3,
        duration: 250,
        delay: 150 + i * 80,
        ease: "Power2",
      });
    });

    return panel;
  }

  private drawCodeEditor(px: number, py: number, pw: number, ph: number): Phaser.GameObjects.Rectangle {
    const panel = this.add.rectangle(px, py, pw, ph, 0x0f0f18, 1)
      .setStrokeStyle(2, 0x2a2a47).setAlpha(0);

    this.tweens.add({ targets: panel, alpha: 1, duration: 350, ease: "Power1" });

    // Editor header
    const editorHeader = this.add.rectangle(px, py - ph / 2 + 20, pw - 4, 40, 0x171728).setAlpha(0);
    const headerLabel = this.add.text(px - pw / 2 + 20, py - ph / 2 + 12, "⚡ workspace / main.py (Python Editor Mode)", {
      fontFamily: "monospace", fontSize: "12px", color: "#22d3ee"
    }).setAlpha(0);

    this.tweens.add({ targets: editorHeader, alpha: 1, duration: 200, delay: 100 });
    this.tweens.add({ targets: headerLabel, alpha: 1, duration: 200, delay: 200 });

    // Code lines — typewriter stagger
    const codeLines = [
      "1:  def process_numbers(vals):",
      "2:      # Loop through values and sum even inputs",
      "3:      total = 0",
      "4:      for v in vals:",
      "5:          if v % 2 == 0:",
      "6:              total += v",
      "7:          elif v < 0:",
      "8:              break # Critical termination check",
      "9:      return total"
    ];

    codeLines.forEach((line, index) => {
      const lineText = this.add.text(px - pw / 2 + 30, py - ph / 2 + 65 + index * 24, line, {
        fontFamily: "monospace",
        fontSize: "13px",
        color: line.includes("def") ? "#c084fc" : (line.includes("#") ? "#6b6b8f" : "#f1f0ff")
      }).setAlpha(0);

      // Typewriter entrance — each line fades in with a slight leftward slide
      this.tweens.add({
        targets: lineText,
        alpha: 1,
        x: lineText.x,
        duration: 200,
        delay: 300 + index * 100,
        ease: "Power1",
      });
    });

    // Run button
    const runBtn = this.add.rectangle(px + 160, py + 110, 160, 30, 0x1e1e38)
      .setStrokeStyle(1.5, 0xa855f7).setAlpha(0);
    const runLabel = this.add.text(px + 160, py + 110, "▶ RUN SCRIPT", {
      fontFamily: "Space Grotesk, sans-serif", fontSize: "11px", fontStyle: "bold", color: "#a855f7"
    }).setOrigin(0.5).setAlpha(0);

    this.tweens.add({ targets: [runBtn, runLabel], alpha: 1, duration: 250, delay: 300 + codeLines.length * 100 });

    return panel;
  }

  private drawServerRoom(px: number, py: number, pw: number, ph: number): Phaser.GameObjects.Rectangle {
    const panel = this.add.rectangle(px, py, pw, ph, 0x070712, 1)
      .setStrokeStyle(2, 0x24243d).setAlpha(0);

    this.tweens.add({ targets: panel, alpha: 1, duration: 350, ease: "Power1" });

    const titleText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 15, "⚙ Network Cluster Status Node-C9", {
      fontFamily: "Space Grotesk, sans-serif", fontSize: "13px", fontStyle: "bold", color: "#fbbf24"
    }).setAlpha(0);
    this.tweens.add({ targets: titleText, alpha: 1, duration: 250, delay: 200 });

    // Three server racks — scale up from 0
    for (let i = 0; i < 3; i++) {
      const rx = px - 160 + i * 160;
      const ry = py + 20;
      const rw = 120;
      const rh = 220;

      const rack = this.add.rectangle(rx, ry, rw, rh, 0x141426, 1).setStrokeStyle(1.5, 0x2a2a47)
        .setScale(0).setAlpha(0);
      const rackHeader = this.add.rectangle(rx, ry - rh / 2 + 15, rw - 4, 30, 0x1f1f38)
        .setScale(0).setAlpha(0);
      const rackLabel = this.add.text(rx - rw / 2 + 10, ry - rh / 2 + 8, `RACK 0${i + 1}`, {
        fontFamily: "monospace", fontSize: "10px", color: "#a3a3c2"
      }).setAlpha(0);

      // Rack entrance: scale up with bounce
      this.tweens.add({
        targets: [rack, rackHeader],
        scale: 1, alpha: 1,
        duration: 400,
        delay: 300 + i * 150,
        ease: "Back.easeOut",
      });
      this.tweens.add({ targets: rackLabel, alpha: 1, duration: 200, delay: 500 + i * 150 });

      // LEDs — staggered blink entrance
      for (let j = 0; j < 5; j++) {
        const ly = ry - rh / 2 + 55 + j * 32;
        const slot = this.add.rectangle(rx, ly, rw - 20, 16, 0x0c0c17).setStrokeStyle(1, 0x1f1f33).setAlpha(0);
        const ledColor = (i + j) % 3 === 0 ? 0xfb7185 : 0x34d399;
        const led = this.add.circle(rx - rw / 2 + 25, ly, 4, ledColor).setAlpha(0);
        const portLabel = this.add.text(rx - rw / 2 + 40, ly - 5, `P-${100 + j}`, {
          fontFamily: "monospace", fontSize: "9px", color: "#6b6b8f"
        }).setAlpha(0);

        const baseDelay = 500 + i * 150 + j * 60;
        this.tweens.add({ targets: [slot, portLabel], alpha: 1, duration: 150, delay: baseDelay });
        // LED blink-on
        this.tweens.add({
          targets: led,
          alpha: { from: 0, to: 1 },
          duration: 100,
          delay: baseDelay + 80,
          onComplete: () => {
            // Subtle ongoing blink for red LEDs
            if ((i + j) % 3 === 0) {
              this.tweens.add({
                targets: led,
                alpha: { from: 1, to: 0.3 },
                duration: 600,
                yoyo: true,
                repeat: -1,
                delay: Phaser.Math.Between(0, 400),
              });
            }
          },
        });
      }
    }

    return panel;
  }

  private drawComicPanel(px: number, py: number, pw: number, ph: number, config: InteractiveSceneConfig): Phaser.GameObjects.Rectangle {
    const panel = this.add.rectangle(px, py, pw, ph, 0x10101d, 1)
      .setStrokeStyle(2, 0xa855f7).setAlpha(0);

    this.tweens.add({ targets: panel, alpha: 1, duration: 350, ease: "Power1" });

    // Title bar
    const titleBar = this.add.rectangle(px, py - ph / 2 + 20, pw - 4, 40, 0x171728).setAlpha(0);
    const titleText = this.add.text(px - pw / 2 + 20, py - ph / 2 + 12, `✦ ${config.title || this.chapter.title}`, {
      fontFamily: "Space Grotesk, sans-serif", fontSize: "13px", fontStyle: "bold", color: "#fb7185",
    }).setAlpha(0);
    this.tweens.add({ targets: [titleBar, titleText], alpha: 1, duration: 250, delay: 100 });

    // Avatar area (left column) — bounces in from left
    const avX = px - 200;
    const avY = py + 10;

    const avatarParts: Phaser.GameObjects.GameObject[] = [];

    // Avatar glow ring
    avatarParts.push(this.add.circle(avX, avY - 30, 42, 0xa855f7, 0.15).setStrokeStyle(2, 0xa855f7).setAlpha(0));
    // Head
    avatarParts.push(this.add.circle(avX, avY - 30, 26, 0x1a1a2e).setStrokeStyle(2, 0x22d3ee).setAlpha(0));
    // Visor/eye
    avatarParts.push(this.add.rectangle(avX, avY - 30, 28, 8, 0x22d3ee, 0.9).setAlpha(0));
    // Body
    avatarParts.push(this.add.rectangle(avX, avY + 26, 52, 52, 0xa855f7, 0.2).setStrokeStyle(2, 0xa855f7).setAlpha(0));
    // Arms
    avatarParts.push(this.add.rectangle(avX - 34, avY + 20, 12, 36, 0x171728).setStrokeStyle(1, 0xa855f7).setAlpha(0));
    avatarParts.push(this.add.rectangle(avX + 34, avY + 20, 12, 36, 0x171728).setStrokeStyle(1, 0xa855f7).setAlpha(0));
    // Legs
    avatarParts.push(this.add.rectangle(avX - 16, avY + 70, 16, 30, 0x171728).setStrokeStyle(1, 0xa855f7).setAlpha(0));
    avatarParts.push(this.add.rectangle(avX + 16, avY + 70, 16, 30, 0x171728).setStrokeStyle(1, 0xa855f7).setAlpha(0));

    // Avatar bounce-in from left
    avatarParts.forEach((part, i) => {
      const obj = part as Phaser.GameObjects.Shape;
      const targetX = obj.x;
      obj.x = targetX - 40;
      this.tweens.add({
        targets: obj,
        alpha: 1,
        x: targetX,
        duration: 350,
        delay: 250 + i * 40,
        ease: "Back.easeOut",
      });
    });

    // Subtle idle breathing animation on the avatar body (index 3)
    this.tweens.add({
      targets: avatarParts[3],
      scaleY: { from: 1, to: 1.03 },
      duration: 1200,
      yoyo: true,
      repeat: -1,
      ease: "Sine.easeInOut",
      delay: 800,
    });

    // Speech bubble — slides in from right
    const bubbleX = px + 60;
    const bubbleY = py - 20;
    const bubbleW = 360;
    const bubbleH = 160;

    const bubbleBody = this.add.rectangle(bubbleX, bubbleY, bubbleW, bubbleH, 0x1a1a2e, 1)
      .setStrokeStyle(1.5, 0x3a3a5e).setAlpha(0);

    // Bubble pointer triangle
    const triX = bubbleX - bubbleW / 2 - 1;
    const bubbleTri = this.add.triangle(
      triX - 10, bubbleY,
      triX, bubbleY - 8,
      triX, bubbleY + 8,
      0x1a1a2e,
    ).setStrokeStyle(1, 0x3a3a5e).setAlpha(0);

    // Slide bubble in from right
    const bubbleParts = [bubbleBody, bubbleTri];
    bubbleParts.forEach(bp => {
      const bpShape = bp as Phaser.GameObjects.Shape;
      const targetBX = bpShape.x;
      bpShape.x = targetBX + 30;
      this.tweens.add({
        targets: bpShape,
        alpha: 1,
        x: targetBX,
        duration: 400,
        delay: 500,
        ease: "Power2",
      });
    });

    // Story text inside bubble — fades in after bubble arrives
    const storyInBubble = this.chapter.story_text
      ? this.chapter.story_text.slice(0, 220) + (this.chapter.story_text.length > 220 ? "..." : "")
      : config.instruction;

    const storyText = this.add.text(bubbleX - bubbleW / 2 + 14, bubbleY - bubbleH / 2 + 14, storyInBubble, {
      fontFamily: "Inter, sans-serif",
      fontSize: "12px",
      color: "#e8e8f8",
      align: "left",
      wordWrap: { width: bubbleW - 28 },
      lineSpacing: 5,
    }).setAlpha(0);

    this.tweens.add({ targets: storyText, alpha: 1, duration: 350, delay: 750 });

    // Learning objective — fades in last
    const objectiveText = this.add.text(px, py + ph / 2 - 20,
      `💡 ${this.chapter.learning_objective || this.chapter.concept}`, {
        fontFamily: "Inter, sans-serif",
        fontSize: "11px",
        color: PALETTE.muted,
        align: "center",
      }).setOrigin(0.5).setAlpha(0);

    this.tweens.add({ targets: objectiveText, alpha: 1, duration: 300, delay: 950 });

    return panel;
  }

  // ---------------------------------------------------------------
  // HOTSPOT INTERACTION HANDLERS
  // ---------------------------------------------------------------

  private handleHotspotCorrect(hotspot: InteractiveHotspot, config: InteractiveSceneConfig) {
    this.hotspotsActive = false;
    this.disableAllHotspots();

    // Green camera flash
    this.cameras.main.flash(280, 52, 211, 153, false);

    // Highlight glow on correct hotspot
    const glow = this.add.rectangle(hotspot.x, hotspot.y, hotspot.width, hotspot.height, 0x34d399, 0.35)
      .setStrokeStyle(2.5, 0x34d399);
    this.tweens.add({
      targets: glow,
      alpha: 0,
      scaleX: 1.4,
      scaleY: 1.4,
      duration: 700,
      onComplete: () => glow.destroy(),
    });

    // Sparkle burst — lightweight particle-like effect using small rectangles
    const sparkleColors = [0x34d399, 0x22d3ee, 0xfbbf24, 0xa855f7, 0xf1f0ff];
    for (let i = 0; i < 14; i++) {
      const angle = (i / 14) * Math.PI * 2;
      const dist = Phaser.Math.Between(40, 90);
      const size = Phaser.Math.Between(3, 7);
      const color = Phaser.Utils.Array.GetRandom(sparkleColors);
      const sparkle = this.add.rectangle(
        hotspot.x, hotspot.y,
        size, size, color, 1
      ).setRotation(Phaser.Math.FloatBetween(0, Math.PI));

      this.tweens.add({
        targets: sparkle,
        x: hotspot.x + Math.cos(angle) * dist,
        y: hotspot.y + Math.sin(angle) * dist,
        alpha: 0,
        rotation: sparkle.rotation + Phaser.Math.FloatBetween(1, 3),
        scale: { from: 1, to: 0.2 },
        duration: Phaser.Math.Between(400, 700),
        delay: Phaser.Math.Between(0, 100),
        onComplete: () => sparkle.destroy(),
      });
    }

    // "CORRECT!" flash at scene center
    const correctFlash = this.add.text(this.scale.width / 2, this.scale.height / 2 - 30, "✓ CORRECT!", {
      fontFamily: "Space Grotesk, sans-serif",
      fontSize: "24px",
      fontStyle: "bold",
      color: "#34d399",
    }).setOrigin(0.5).setAlpha(0);

    this.tweens.add({
      targets: correctFlash,
      alpha: { from: 1, to: 0 },
      scale: { from: 0.8, to: 1.2 },
      y: correctFlash.y - 20,
      duration: 1200,
      ease: "Power2",
      onComplete: () => correctFlash.destroy(),
    });

    // XP float text at hotspot location
    const xpReward = config.xpReward || this.chapter.xp_reward || 50;
    const xpFloat = this.add.text(hotspot.x, hotspot.y - 10, `+${xpReward} XP`, {
      fontFamily: "Space Grotesk, sans-serif",
      fontSize: "18px",
      fontStyle: "bold",
      color: "#fbbf24",
    }).setOrigin(0.5).setAlpha(0);

    this.tweens.add({
      targets: xpFloat,
      alpha: { from: 1, to: 0 },
      y: xpFloat.y - 50,
      duration: 1400,
      delay: 200,
      ease: "Power1",
      onComplete: () => xpFloat.destroy(),
    });

    // Show feedback banner
    this.showHotspotFeedback(true, hotspot.feedback || config.successMessage || "Excellent! You found it!");

    // Emit completion after celebration
    this.time.delayedCall(1600, () => {
      gameEvents.emit(GameEvent.MinigameComplete, {
        chapterId: this.chapter.id,
        isHotspotSuccess: true,
      });
    });
  }

  private handleHotspotIncorrect(hotspot: InteractiveHotspot, config: InteractiveSceneConfig) {
    // Track attempts for progressive hints
    const attempts = (this.incorrectAttempts.get(hotspot.id) || 0) + 1;
    this.incorrectAttempts.set(hotspot.id, attempts);

    // Camera shake + red vignette flash
    this.cameras.main.shake(200, 0.005);
    this.cameras.main.flash(150, 180, 30, 30, false);

    // Brief red pulse on the incorrect hotspot so user knows "I tried that"
    const errPulse = this.add.rectangle(hotspot.x, hotspot.y, hotspot.width, hotspot.height, 0xfb7185, 0.2)
      .setStrokeStyle(1.5, 0xfb7185);
    this.tweens.add({
      targets: errPulse,
      alpha: 0,
      duration: 500,
      delay: 100,
      onComplete: () => errPulse.destroy(),
    });

    // Progressive hint: first attempt → hotspot feedback, repeat → config miss message
    let message: string;
    if (attempts <= 1) {
      message = hotspot.feedback || "That's not quite right. Look for something unusual.";
    } else {
      message = config.missMessage
        || hotspot.feedback
        || "Not quite — look more carefully at the elements here.";
    }

    this.showHotspotFeedback(false, message);
  }

  // ---------------------------------------------------------------
  // UTILITY METHODS
  // ---------------------------------------------------------------

  private disableAllHotspots() {
    this.hotspotObjects.forEach(hs => {
      if (hs && hs.active) {
        hs.disableInteractive();
      }
    });
  }

  private showHotspotFeedback(correct: boolean, message: string) {
    if (this.feedbackBanner) {
      this.feedbackBanner.destroy();
    }

    const x = this.scale.width / 2;
    const y = this.scale.height - 70;
    const w = 500;
    const h = 52;

    const container = this.add.container(x, y);

    const bg = this.add.rectangle(0, 0, w, h, correct ? 0x064e3b : 0x7f1d1d, 0.95)
      .setStrokeStyle(1.5, correct ? 0x10b981 : 0xef4444);

    const icon = correct ? "✓" : "✗";
    const text = this.add.text(0, 0, `${icon}  ${message}`, {
      fontFamily: "Inter, sans-serif",
      fontSize: "12px",
      color: "#ffffff",
      fontStyle: "bold",
      align: "center",
      wordWrap: { width: w - 30 }
    }).setOrigin(0.5);

    container.add([bg, text]);
    container.setAlpha(0);

    this.tweens.add({
      targets: container,
      alpha: 1,
      y: y - 5,
      duration: 250,
      ease: "Power2"
    });

    this.feedbackBanner = container;

    if (!correct) {
      this.tweens.add({
        targets: container,
        alpha: 0,
        delay: 2500,
        duration: 300,
        onComplete: () => {
          if (this.feedbackBanner === container) {
            container.destroy();
            this.feedbackBanner = undefined;
          }
        }
      });
    }
  }
}
