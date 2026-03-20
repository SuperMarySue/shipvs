/**
 * 游戏结束场景
 */
class GameOverScene extends Phaser.Scene {
    constructor() {
        super({ key: 'GameOverScene' });
    }

    create(data) {
        const gameState = data.gameState || { totalResources: 0 };

        // 半透明背景
        const overlay = this.add.rectangle(
            GameConfig.width / 2, GameConfig.height / 2,
            GameConfig.width, GameConfig.height,
            0x000000, 0.8
        );

        // 游戏结束文字
        this.add.text(GameConfig.width / 2, 200, '游戏结束', {
            fontSize: '64px',
            fill: '#ff0000'
        }).setOrigin(0.5);

        // 分数
        this.add.text(GameConfig.width / 2, 300, `收集资源: ${gameState.totalResources}`, {
            fontSize: '32px',
            fill: '#ffffff'
        }).setOrigin(0.5);

        // 提示
        this.add.text(GameConfig.width / 2, 400, '按 ENTER 重新开始', {
            fontSize: '24px',
            fill: '#ffff00'
        }).setOrigin(0.5);

        this.add.text(GameConfig.width / 2, 450, '按 ESC 退出', {
            fontSize: '20px',
            fill: '#888888'
        }).setOrigin(0.5);

        // 输入监听
        this.input.keyboard.on('keydown-ENTER', () => {
            this.scene.start('GameScene');
        });

        this.input.keyboard.on('keydown-ESC', () => {
            this.scene.start('MenuScene');
        });
    }
}
