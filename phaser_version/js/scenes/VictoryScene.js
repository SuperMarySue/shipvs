/**
 * 胜利场景
 */
class VictoryScene extends Phaser.Scene {
    constructor() {
        super({ key: 'VictoryScene' });
    }

    create(data) {
        const gameState = data.gameState || { 
            totalResources: 0, 
            bossesDefeated: 0, 
            gameTime: 0 
        };

        // 创建背景
        this.createBackground();

        // 胜利文字
        this.add.text(GameConfig.width / 2, 150, '胜利！', {
            fontSize: '72px',
            fill: '#00ff00',
            fontStyle: 'bold'
        }).setOrigin(0.5);

        // 统计数据
        const stats = [
            `总资源收集: ${gameState.totalResources}`,
            `击败BOSS: ${gameState.bossesDefeated}`,
            `游戏时间: ${Math.floor(gameState.gameTime)}秒`
        ];

        let y = 280;
        stats.forEach(stat => {
            this.add.text(GameConfig.width / 2, y, stat, {
                fontSize: '28px',
                fill: '#ffffff'
            }).setOrigin(0.5);
            y += 50;
        });

        // 提示
        this.add.text(GameConfig.width / 2, 500, '按 ENTER 返回主菜单', {
            fontSize: '24px',
            fill: '#ffff00'
        }).setOrigin(0.5);

        // 输入监听
        this.input.keyboard.on('keydown-ENTER', () => {
            this.scene.start('MenuScene');
        });
    }

    createBackground() {
        // 创建星空背景
        for (let i = 0; i < 200; i++) {
            const x = Phaser.Math.Between(0, GameConfig.width);
            const y = Phaser.Math.Between(0, GameConfig.height);
            const star = this.add.circle(x, y, Phaser.Math.Between(1, 3), 0xffffff);
            star.setAlpha(Phaser.Math.FloatBetween(0.3, 1));
        }
    }
}
