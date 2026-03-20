/**
 * 生成系统
 */
class SpawnSystem {
    constructor(scene) {
        this.scene = scene;
        this.bossSpawned = false;
        this.enemiesKilled = 0;
        this.enemiesToBoss = 10;
    }

    spawnEnemy() {
        if (this.bossSpawned) return;
        
        // 随机生成位置（屏幕边缘）
        const side = Phaser.Math.Between(0, 3);
        let x, y;
        
        switch(side) {
            case 0: // 上
                x = Phaser.Math.Between(0, GameConfig.width);
                y = -50;
                break;
            case 1: // 下
                x = Phaser.Math.Between(0, GameConfig.width);
                y = GameConfig.height + 50;
                break;
            case 2: // 左
                x = -50;
                y = Phaser.Math.Between(0, GameConfig.height);
                break;
            case 3: // 右
                x = GameConfig.width + 50;
                y = Phaser.Math.Between(0, GameConfig.height);
                break;
        }
        
        // 随机敌人类型
        const types = ['scout', 'fighter'];
        const type = Phaser.Math.RND.pick(types);
        
        const enemy = new Enemy(this.scene, x, y, type);
        this.scene.enemies.add(enemy.sprite);
        enemy.sprite.enemyRef = enemy;
    }

    spawnBoss() {
        this.bossSpawned = true;
        
        const x = GameConfig.width / 2;
        const y = -100;
        
        const boss = new Enemy(this.scene, x, y, 'boss');
        const galaxy = GameConfig.galaxies[this.scene.gameState.currentGalaxy];
        boss.maxHealth = galaxy.bossHealth;
        boss.health = boss.maxHealth;
        
        this.scene.enemies.add(boss.sprite);
        boss.sprite.enemyRef = boss;
    }

    spawnResource() {
        const x = Phaser.Math.Between(100, GameConfig.width - 100);
        const y = Phaser.Math.Between(100, GameConfig.height - 100);
        
        const types = ['mineral', 'fuel', 'energy'];
        const type = Phaser.Math.RND.pick(types);
        
        const resource = new Resource(this.scene, x, y, type, null);
        this.scene.resources.add(resource.sprite);
        resource.sprite.resourceRef = resource;
    }

    onEnemyKilled() {
        this.enemiesKilled++;
        if (this.enemiesKilled >= this.enemiesToBoss && !this.bossSpawned) {
            this.spawnBoss();
        }
    }

    resetForNewGalaxy() {
        this.bossSpawned = false;
        this.enemiesKilled = 0;
    }
}
