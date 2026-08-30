import { useEffect, useRef } from "react";
import Phaser from "phaser";
import { BootScene } from "../scenes/BootScene";
import { WorldMapScene } from "../scenes/WorldMapScene";
import { ChapterPlayScene } from "../scenes/ChapterPlayScene";
import { VictoryScene } from "../scenes/VictoryScene";
import { gameEvents, GameEvent, type LoadWorldPayload } from "./eventBus";

interface PhaserCanvasProps {
  world: LoadWorldPayload;
}

export function PhaserCanvas({ world }: PhaserCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const gameRef = useRef<Phaser.Game | null>(null);

  useEffect(() => {
    if (!containerRef.current || gameRef.current) return;

    const game = new Phaser.Game({
      type: Phaser.AUTO,
      parent: containerRef.current,
      width: 720,
      height: 480,
      backgroundColor: "#05050a",
      scale: {
        mode: Phaser.Scale.FIT,
        autoCenter: Phaser.Scale.CENTER_BOTH,
      },
      scene: [BootScene, WorldMapScene, ChapterPlayScene, VictoryScene],
    });

    gameRef.current = game;

    const timer = setTimeout(() => {
      gameEvents.emit(GameEvent.LoadWorld, world);
    }, 100);

    const onGameCompleted = (payload: any) => {
      gameRef.current?.scene.start("VictoryScene", payload);
    };

    gameEvents.on(GameEvent.GameCompleted, onGameCompleted);

    return () => {
      clearTimeout(timer);
      gameEvents.off(GameEvent.GameCompleted, onGameCompleted);

      if (gameRef.current) {
        gameRef.current.destroy(true);
        gameRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (!gameRef.current) return;

    gameEvents.emit(GameEvent.LoadWorld, world);
  }, [world]);

  return (
    <div
      ref={containerRef}
      className="w-full aspect-[3/2] rounded-xl overflow-hidden border border-[var(--color-border-subtle)] bg-[var(--color-void-950)]"
    />
  );
}
