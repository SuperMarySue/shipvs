/**
 * 太空探索游戏 - Phaser.js版本主入口
 */

// 游戏配置
const config = {
    type: Phaser.AUTO,
    width: GameConfig.width,
    height: GameConfig.height,
    parent: 'game-container',
    backgroundColor: '#000000',
    physics: {
        default: 'arcade',
        arcade: {
            gravity: { y: 0 },
            debug: false
        }
    },
    scene: [
        BootScene,
        MenuScene,
        GameScene,
        PauseScene,
        GameOverScene,
        VictoryScene,
        WarpScene
    ]
};

// 创建游戏实例
const game = new Phaser.Game(config);

console.log('太空探索游戏 - Phaser.js版本已启动');
console.log('控制方式:');
console.log('  WASD / 方向键 - 移动飞船');
console.log('  空格 - 发射激光');
console.log('  Shift - 加速（消耗燃料）');
console.log('  Ctrl - 制动');
console.log('  E - 收集资源');
console.log('  ESC - 暂停/退出');
console.log('目标: 收集1000单位资源，击败3个星系的BOSS');
