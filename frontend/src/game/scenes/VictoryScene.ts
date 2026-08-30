import Phaser from "phaser";

export class VictoryScene extends Phaser.Scene {
  private endingSceneText = "Adventure complete!";
  private finalLevel = 1;
  private leveledUp = false;

  constructor() {
    super("VictoryScene");
  }

  init(data: any) {
    if (data) {
      this.endingSceneText = data.endingScene ?? "Adventure complete!";
      this.finalLevel = data.finalLevel ?? 1;
      this.leveledUp = data.leveledUp ?? false;
    }
  }

  create() {
    this.cameras.main.setBackgroundColor("#05050a");
    this.drawConfetti();

    this.add
      .text(this.scale.width / 2, this.scale.height / 2 - 60, "🏆 TOPIC MASTERED", {
        fontFamily: "Space Grotesk, sans-serif",
        fontSize: "28px",
        fontStyle: "bold",
        color: "#fbbf24",
      })
      .setOrigin(0.5);

    this.add
      .text(this.scale.width / 2, this.scale.height / 2 - 10, this.endingSceneText, {
        fontFamily: "Inter, sans-serif",
        fontSize: "13px",
        color: "#a3a3c2",
        align: "center",
        wordWrap: { width: this.scale.width - 100 },
      })
      .setOrigin(0.5);

    if (this.leveledUp) {
      this.add
        .text(this.scale.width / 2, this.scale.height / 2 + 60, `LEVEL UP → ${this.finalLevel}`, {
          fontFamily: "Space Grotesk, sans-serif",
          fontSize: "18px",
          color: "#c084fc",
          fontStyle: "bold",
        })
        .setOrigin(0.5);
    }
  }

  private drawConfetti() {
    const colors = [0xa855f7, 0x22d3ee, 0xfbbf24, 0x34d399, 0xf472b6];
    for (let i = 0; i < 60; i++) {
      const x = Phaser.Math.Between(0, this.scale.width);
      const startY = Phaser.Math.Between(-200, 0);
      const color = Phaser.Utils.Array.GetRandom(colors);
      const piece = this.add.rectangle(x, startY, 6, 12, color, 1);
      this.tweens.add({
        targets: piece,
        y: this.scale.height + 20,
        rotation: Phaser.Math.FloatBetween(2, 6),
        duration: Phaser.Math.Between(2200, 4200),
        delay: Phaser.Math.Between(0, 800),
        repeat: -1,
      });
    }
  }
}
