import Phaser from "phaser";

/**
 * BootScene exists as the architectural entry point for future asset
 * preloading (sprite sheets, sound effects, etc). Currently GameVerse's
 * visuals are procedurally drawn with Phaser Graphics/Text — no external
 * binary assets are required, keeping the bundle small (see Section 20:
 * Performance) — but this scene is where a real production art pipeline
 * would hook in without touching gameplay scenes.
 */
export class BootScene extends Phaser.Scene {
  constructor() {
    super("BootScene");
  }

  create() {
    this.cameras.main.setBackgroundColor("#05050a");
    this.scene.start("WorldMapScene");
  }
}
