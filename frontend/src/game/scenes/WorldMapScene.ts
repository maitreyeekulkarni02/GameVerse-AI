import Phaser from "phaser";
import type { ChapterOut } from "../../types/api";
import {
  gameEvents,
  GameEvent,
  type LoadWorldPayload,
  type ChapterUnlockedPayload,
  type WorldTransformPayload,
} from "../core/eventBus";

const PALETTE = {
  bg: 0x05050a,
  locked: 0x2a2a47,
  unlocked: 0xa855f7,
  completed: 0x34d399,
  boss: 0xfb7185,
  line: 0x24243d,
  text: "#f1f0ff",
  muted: "#6b6b8f",
};

export class WorldMapScene extends Phaser.Scene {
  private chapters: ChapterOut[] = [];
  private worldName = "";
  private topic = "";
  private nodeContainers: Phaser.GameObjects.Container[] = [];
  private worldFlashOverlay?: Phaser.GameObjects.Rectangle;

  constructor() {
    super("WorldMapScene");
  }

  init(data: Partial<LoadWorldPayload>) {
    this.cameras.main.setZoom(1);
    this.cameras.main.setAlpha(1);
    if (data?.chapters) {
      this.chapters = data.chapters;
      this.worldName = data.worldName ?? "";
      this.topic = data.topic ?? "";
    }
  }

  create() {
    this.cameras.main.setBackgroundColor(PALETTE.bg);

    this.drawBackground();
    this.drawHeader();
    this.layoutNodes();

    gameEvents.on(
      GameEvent.LoadWorld,
      this.handleLoadWorld,
      this
    );

    gameEvents.on(
      GameEvent.ChapterUnlocked,
      this.handleChapterUnlocked,
      this
    );

    gameEvents.on(
      GameEvent.WorldTransform,
      this.handleWorldTransform,
      this
    );

    this.events.once(
      Phaser.Scenes.Events.SHUTDOWN,
      () => {
        gameEvents.off(
          GameEvent.LoadWorld,
          this.handleLoadWorld,
          this
        );

        gameEvents.off(
          GameEvent.ChapterUnlocked,
          this.handleChapterUnlocked,
          this
        );

        gameEvents.off(
          GameEvent.WorldTransform,
          this.handleWorldTransform,
          this
        );
      }
    );
  }

  private handleLoadWorld = (
    payload: LoadWorldPayload
  ) => {
    this.chapters = payload.chapters;
    this.worldName = payload.worldName;
    this.topic = payload.topic;

    this.children.removeAll();

    this.nodeContainers = [];

    this.drawBackground();
    this.drawHeader();
    this.layoutNodes();
  };

  private handleChapterUnlocked = (
    _payload: ChapterUnlockedPayload
  ) => {
    this.cameras.main.flash(
      300,
      168,
      85,
      247,
      false
    );
  };

  private handleWorldTransform = (
    _payload: WorldTransformPayload
  ) => {
    if (!this.worldFlashOverlay) {
      this.worldFlashOverlay =
        this.add.rectangle(
          this.scale.width / 2,
          this.scale.height / 2,
          this.scale.width,
          this.scale.height,
          PALETTE.completed,
          0
        );
    }

    this.tweens.add({
      targets: this.worldFlashOverlay,
      alpha: {
        from: 0.25,
        to: 0,
      },
      duration: 900,
      ease: "Cubic.easeOut",
    });
  };

  private drawBackground() {
    const g = this.add.graphics();

    g.fillStyle(PALETTE.bg, 1);
    g.fillRect(
      0,
      0,
      this.scale.width,
      this.scale.height
    );

    for (let i = 0; i < 60; i++) {
      const x = Phaser.Math.Between(
        0,
        this.scale.width
      );

      const y = Phaser.Math.Between(
        0,
        this.scale.height
      );

      g.fillStyle(
        0x34345a,
        Phaser.Math.FloatBetween(0.2, 0.6)
      );

      g.fillCircle(
        x,
        y,
        Phaser.Math.Between(1, 2)
      );
    }
  }

  private drawHeader() {
    this.add
      .text(
        this.scale.width / 2,
        28,
        this.worldName || "Adventure",
        {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "22px",
          color: PALETTE.text,
          fontStyle: "bold",
        }
      )
      .setOrigin(0.5);

    this.add
      .text(
        this.scale.width / 2,
        52,
        this.topic,
        {
          fontFamily: "Inter, sans-serif",
          fontSize: "13px",
          color: PALETTE.muted,
        }
      )
      .setOrigin(0.5);
  }

  private layoutNodes() {
    const count = this.chapters.length;

    if (count === 0) return;

    const marginX = 90;
    const usableWidth =
      this.scale.width - marginX * 2;

    const topY = 130;
    const bottomY =
      this.scale.height - 90;

    const stepY =
      count > 1
        ? (bottomY - topY) / (count - 1)
        : 0;

    const points: {
      x: number;
      y: number;
    }[] = [];

    for (let i = 0; i < count; i++) {
      const x =
        marginX +
        (i % 2 === 0
          ? usableWidth * 0.25
          : usableWidth * 0.75) +
        Phaser.Math.Between(-20, 20);

      const y =
        topY + stepY * i;

      points.push({ x, y });
    }

    const lineGfx =
      this.add.graphics();

    lineGfx.lineStyle(
      3,
      PALETTE.line,
      1
    );

    for (
      let i = 0;
      i < points.length - 1;
      i++
    ) {
      lineGfx.beginPath();

      lineGfx.moveTo(
        points[i].x,
        points[i].y
      );

      lineGfx.lineTo(
        points[i + 1].x,
        points[i + 1].y
      );

      lineGfx.strokePath();
    }

    this.chapters.forEach(
      (chapter, i) => {
        const { x, y } = points[i];

        const container =
          this.createNode(
            chapter,
            x,
            y
          );

        this.nodeContainers.push(
          container
        );
      }
    );
  }

  private createNode(
    chapter: ChapterOut,
    x: number,
    y: number
  ): Phaser.GameObjects.Container {
    const isBoss =
      chapter.gameplay_type ===
      "BOSS_CHALLENGE";

    const radius =
      isBoss ? 34 : 28;

    const color =
      chapter.is_completed
        ? PALETTE.completed
        : !chapter.is_unlocked
        ? PALETTE.locked
        : isBoss
        ? PALETTE.boss
        : PALETTE.unlocked;

    const container =
      this.add.container(x, y);

    const glow =
      this.add.circle(
        0,
        0,
        radius + 10,
        color,
        0.15
      );

    const circle =
      this.add.circle(
        0,
        0,
        radius,
        color,
        chapter.is_unlocked
          ? 0.9
          : 0.35
      );

    circle.setStrokeStyle(
      2,
      color,
      1
    );

    const label =
      this.add
        .text(
          0,
          0,
          chapter.is_completed
            ? "✓"
            : !chapter.is_unlocked
            ? "🔒"
            : `${chapter.chapter_number}`,
          {
            fontFamily:
              "Space Grotesk, sans-serif",
            fontSize: "18px",
            color: "#0a0a14",
            fontStyle: "bold",
          }
        )
        .setOrigin(0.5);

    const title =
      this.add
        .text(
          0,
          radius + 16,
          chapter.title,
          {
            fontFamily:
              "Inter, sans-serif",
            fontSize: "11px",
            color:
              chapter.is_unlocked
                ? PALETTE.text
                : PALETTE.muted,
            align: "center",
            wordWrap: {
              width: 110,
            },
          }
        )
        .setOrigin(0.5, 0);

    container.add([
      glow,
      circle,
      label,
      title,
    ]);

    if (
      chapter.is_unlocked &&
      !chapter.is_completed
    ) {
      circle.setInteractive({
        useHandCursor: true,
      });

      this.tweens.add({
        targets: glow,
        scale: {
          from: 1,
          to: 1.25,
        },
        alpha: {
          from: 0.2,
          to: 0.05,
        },
        duration: 1200,
        yoyo: true,
        repeat: -1,
      });

      circle.on(
        "pointerover",
        () => {
          container.setScale(1.08);
        }
      );

      circle.on(
        "pointerout",
        () => {
          container.setScale(1);
        }
      );

      circle.on(
        "pointerdown",
        () => {
          this.cameras.main.flash(150, 168, 85, 247);

          gameEvents.emit(
            GameEvent.ChapterNodeSelected,
            { chapter }
          );

          this.tweens.add({
            targets: this.cameras.main,
            zoom: 1.15,
            alpha: 0,
            duration: 450,
            ease: "Power2.easeInOut",
            onComplete: () => {
              this.scene.start(
                "ChapterPlayScene",
                { chapter }
              );
            }
          });
        }
      );
    }

    return container;
  }
}
