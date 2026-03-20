/**
 * 菜单场景
 */
class MenuScene extends Phaser.Scene {
    constructor() {
        super({ key: 'MenuScene' });
    }

    create() {
        // 背景
        this.createBackground();

        // 标题
        const title = this.add.text(GameConfig.width / 2, 150, '太空探索', {
            fontSize: '64px',
            fontStyle: 'bold',
            fill: '#ffffff'
        }).setOrigin(0.5);

        // 副标题
        const subtitle = this.add.text(GameConfig.width / 2, 220, 'Space Exploration', {
            fontSize: '32px',
            fill: '#888888'
        }).setOrigin(0.5);

        // 操作说明
        const controls = [
            'WASD / 方向键 - 移动飞船',
            '空格 - 发射激光',
            'Shift - 加速（消耗燃料）',
            'Ctrl - 制动',
            'E - 收集资源',
            'ESC - 暂停/退出'
        ];

        let y = 320;
        controls.forEach(control => {
            this.add.text(GameConfig.width / 2, y, control, {
                fontSize: '20px',
                fill: '#ffffff'
            }).setOrigin(0.5);
            y += 30;
        });

        // 开始按钮
        const startButton = this.add.text(GameConfig.width / 2, 520, '按 ENTER 开始游戏', {
            fontSize: '28px',
            fill: '#ffff00'
        }).setOrigin(0.5);

        // 闪烁效果
        this.tweens.add({
            targets: startButton,
            alpha: 0.3,
            duration: 800,
            ease: 'Power2',
            yoyo: true,
            loop: -1
        });

        // 输入监听
        this.input.keyboard.on('keydown-ENTER', () => {
            this.scene.start('GameScene');
        });
    }

    createBackground() {
        // 创建星空背景
        for (let i = 0; i < 200; i++) {
            const x = Phaser.Math.Between(0, GameConfig.width);
            const y = Phaser.Math.Between(0, GameConfig.height);
            const star = this.add.image(x, y, 'star');
            star.setAlpha(Phaser.Math.FloatBetween(0.3, 1));
            star.setScale(Phaser.Math.FloatBetween(0.5, 1.5));
        }
    }
}
