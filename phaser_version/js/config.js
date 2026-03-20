/**
 * 太空探索游戏 - Phaser.js版本配置
 */

const GameConfig = {
    // 屏幕设置
    width: 1280,
    height: 720,
    
    // 星系设置
    galaxies: [
        { name: "阿尔法星系", color: 0x3264C8, enemyCount: 10, bossHealth: 500 },
        { name: "贝塔星系", color: 0xC86432, enemyCount: 15, bossHealth: 800 },
        { name: "伽马星系", color: 0x64C832, enemyCount: 20, bossHealth: 1200 }
    ],
    
    // 敌人配置
    enemies: {
        scout: {
            health: 30,
            speed: 150,
            damage: 10,
            scoreValue: 50,
            detectionRange: 200,
            attackRange: 150
        },
        fighter: {
            health: 60,
            speed: 120,
            damage: 20,
            scoreValue: 100,
            detectionRange: 250,
            attackRange: 200
        },
        boss: {
            health: 500,
            speed: 80,
            damage: 50,
            scoreValue: 1000,
            detectionRange: 400,
            attackRange: 300
        }
    },
    
    // 玩家基础属性
    player: {
        maxHealth: 100,
        maxShield: 100,
        maxFuel: 100,
        speed: 200,
        rotationSpeed: 5,
        weaponDamage: 10,
        shieldStrength: 1.0
    },
    
    // 升级成本
    upgradeCosts: {
        speed: 100,
        weapon: 150,
        shield: 120
    },
    
    // 胜利条件
    victoryResourceTarget: 1000
};
