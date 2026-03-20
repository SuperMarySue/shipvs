/**
 * Boot场景 - 游戏启动加载
 */
class BootScene extends Phaser.Scene {
    constructor() {
        super({ key: 'BootScene' });
    }

    preload() {
        // 创建程序生成的纹理资源
        this.createPlayerTexture();
        this.createEnemyTextures();
        this.createBulletTexture();
        this.createResourceTextures();
        this.createParticleTexture();
        this.createBackgroundTextures();
    }

    create() {
        this.scene.start('MenuScene');
    }

    createPlayerTexture() {
        const graphics = this.make.graphics({ x: 0, y: 0, add: false });
        
        // 飞船主体
        graphics.fillStyle(0x0066ff, 1);
        graphics.beginPath();
        graphics.moveTo(20, 0);
        graphics.lineTo(-15, 12);
        graphics.lineTo(-10, 0);
        graphics.lineTo(-15, -12);
        graphics.closePath();
        graphics.fillPath();
        
        // 边框
        graphics.lineStyle(2, 0xffffff, 1);
        graphics.strokePath();
        
        graphics.generateTexture('player', 40, 30);
    }

    createEnemyTextures() {
        // 侦察机
        const scout = this.make.graphics({ x: 0, y: 0, add: false });
        scout.fillStyle(0xffff66, 1);
        scout.beginPath();
        scout.moveTo(15, 0);
        scout.lineTo(0, 10);
        scout.lineTo(-12, 0);
        scout.lineTo(0, -10);
        scout.closePath();
        scout.fillPath();
        scout.lineStyle(2, 0xffffff, 1);
        scout.strokePath();
        scout.generateTexture('enemy_scout', 30, 24);

        // 战斗舰
        const fighter = this.make.graphics({ x: 0, y: 0, add: false });
        fighter.fillStyle(0xff6666, 1);
        fighter.beginPath();
        fighter.moveTo(18, 0);
        fighter.lineTo(-12, 14);
        fighter.lineTo(-12, -14);
        fighter.closePath();
        fighter.fillPath();
        fighter.lineStyle(2, 0xffffff, 1);
        fighter.strokePath();
        fighter.generateTexture('enemy_fighter', 36, 30);

        // BOSS
        const boss = this.make.graphics({ x: 0, y: 0, add: false });
        boss.fillStyle(0xff00ff, 1);
        for (let i = 0; i < 6; i++) {
            const angle = (i * 60) * Math.PI / 180;
            const x = Math.cos(angle) * 40;
            const y = Math.sin(angle) * 40;
            if (i === 0) boss.moveTo(x, y);
            else boss.lineTo(x, y);
        }
        boss.closePath();
        boss.fillPath();
        boss.lineStyle(3, 0xffffff, 1);
        boss.strokePath();
        boss.generateTexture('enemy_boss', 80, 80);
    }

    createBulletTexture() {
        const graphics = this.make.graphics({ x: 0, y: 0, add: false });
        
        // 玩家子弹
        graphics.fillStyle(0xffff00, 1);
        graphics.fillRect(0, 0, 16, 4);
        graphics.generateTexture('bullet_player', 16, 4);
        
        // 敌人子弹
        graphics.clear();
        graphics.fillStyle(0xff0000, 1);
        graphics.fillRect(0, 0, 12, 4);
        graphics.generateTexture('bullet_enemy', 12, 4);
    }

    createResourceTextures() {
        // 矿石
        const mineral = this.make.graphics({ x: 0, y: 0, add: false });
        mineral.fillStyle(0x00ff00, 1);
        mineral.fillCircle(10, 10, 10);
        mineral.lineStyle(2, 0xffffff, 1);
        mineral.strokeCircle(10, 10, 10);
        mineral.fillStyle(0xffffff, 1);
        mineral.fillRect(7, 7, 6, 6);
        mineral.generateTexture('resource_mineral', 20, 20);

        // 燃料
        const fuel = this.make.graphics({ x: 0, y: 0, add: false });
        fuel.fillStyle(0xffaa00, 1);
        fuel.fillCircle(10, 10, 10);
        fuel.lineStyle(2, 0xffffff, 1);
        fuel.strokeCircle(10, 10, 10);
        fuel.fillStyle(0xffffff, 1);
        fuel.beginPath();
        fuel.moveTo(10, 5);
        fuel.lineTo(7, 12);
        fuel.lineTo(13, 12);
        fuel.closePath();
        fuel.fillPath();
        fuel.generateTexture('resource_fuel', 20, 20);

        // 能量
        const energy = this.make.graphics({ x: 0, y: 0, add: false });
        energy.fillStyle(0x00ffff, 1);
        energy.fillCircle(10, 10, 10);
        energy.lineStyle(2, 0xffffff, 1);
        energy.strokeCircle(10, 10, 10);
        energy.lineStyle(2, 0xffffff, 1);
        energy.beginPath();
        energy.moveTo(8, 6);
        energy.lineTo(12, 10);
        energy.lineTo(8, 14);
        energy.strokePath();
        energy.generateTexture('resource_energy', 20, 20);
    }

    createParticleTexture() {
        const graphics = this.make.graphics({ x: 0, y: 0, add: false });
        graphics.fillStyle(0xffffff, 1);
        graphics.fillCircle(4, 4, 4);
        graphics.generateTexture('particle', 8, 8);
    }

    createBackgroundTextures() {
        // 星星
        const star = this.make.graphics({ x: 0, y: 0, add: false });
        star.fillStyle(0xffffff, 1);
        star.fillCircle(2, 2, 2);
        star.generateTexture('star', 4, 4);
    }
}
