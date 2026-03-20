/**
 * 暂停场景
 */
class PauseScene extends Phaser.Scene {
    constructor() {
        super({ key: 'PauseScene' });
    }

    create() {
        // 半透明背景
        const overlay = this.add.rectangle(
            GameConfig.width / 2, GameConfig.height / 2,
            GameConfig.width, GameConfig.height,
            0x000000, 0.5
        );

        // 暂停文字
        this.add.text(GameConfig.width / 2, GameConfig.height / 2 - 50, '暂停', {
            fontSize: '64px',
            fill: '#ffffff'
        }).setOrigin(0.5);

        // 提示
        this.add.text(GameConfig.width / 2, GameConfig.height / 2 + 30, '按 ESC 继续游戏', {
            fontSize: '24px',
            fill: '#888888'
        }).setOrigin(0.5);

        // 输入监听
        this.input.keyboard.on('keydown-ESC', () => {
            this.scene.resume('GameScene');
            this.scene.stop();
        });
    }
}
