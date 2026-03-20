/**
 * 跃迁场景
 */
class WarpScene extends Phaser.Scene {
    constructor() {
        super({ key: 'WarpScene' });
    }

    create(data) {
        const galaxy = data.galaxy || { name: '未知星系', color: 0xffffff };

        // 创建跃迁效果
        this.createWarpEffect();

        // 文字
        this.add.text(GameConfig.width / 2, GameConfig.height / 2 - 50, '跃迁中...', {
            fontSize: '48px',
            fill: '#ffffff'
        }).setOrigin(0.5);

        this.add.text(GameConfig.width / 2, GameConfig.height / 2 + 30, `目标: ${galaxy.name}`, {
            fontSize: '32px',
            fill: '#ffff00'
        }).setOrigin(0.5);

        // 3秒后返回游戏
        this.time.delayedCall(3000, () => {
            this.scene.resume('GameScene');
            this.scene.stop();
        });
    }

    createWarpEffect() {
        // 创建线条模拟跃迁效果
        const graphics = this.add.graphics();
        
        this.time.addEvent({
            delay: 50,
            callback: () => {
                graphics.clear();
                graphics.lineStyle(2, 0xffffff, 0.5);
                
                for (let i = 0; i < 20; i++) {
                    const x = Phaser.Math.Between(0, GameConfig.width);
                    const y = Phaser.Math.Between(0, GameConfig.height);
                    const length = Phaser.Math.Between(50, 200);
                    const angle = Phaser.Math.FloatBetween(0, Math.PI * 2);
                    
                    graphics.moveTo(x, y);
                    graphics.lineTo(
                        x + Math.cos(angle) * length,
                        y + Math.sin(angle) * length
                    );
                }
                graphics.strokePath();
            },
            loop: true
        });
    }
}
