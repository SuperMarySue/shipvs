/**
 * 敌人类
 */
class Enemy {
    constructor(scene, x, y, type) {
        this.scene = scene;
        this.enemyType = type;
        this.aiState = 'patrol';
        this.stateTimer = 0;
        
        // 根据类型设置属性
        const config = GameConfig.enemies[type];
        this.maxHealth = config.health;
        this.health = this.maxHealth;
        this.speed = config.speed;
        this.damage = config.damage;
        this.scoreValue = config.scoreValue;
        this.detectionRange = config.detectionRange;
        this.attackRange = config.attackRange;
        
        // 创建精灵
        const texture = type === 'scout' ? 'enemy_scout' : 
                       type === 'fighter' ? 'enemy_fighter' : 'enemy_boss';
        this.sprite = scene.physics.add.sprite(x, y, texture);
        
        // 将enemyRef附加到sprite
        this.sprite.enemyRef = this;
        
        // AI相关
        this.patrolCenter = { x, y };
        this.patrolAngle = Phaser.Math.FloatBetween(0, Math.PI * 2);
        this.attackCooldown = 0;
        this.attackCooldownMax = type === 'boss' ? 300 : 1000;
        
        // 血条（仅BOSS）
        if (type === 'boss') {
            this.createHealthBar();
        }
    }

    createHealthBar() {
        this.healthBarBg = this.scene.add.rectangle(0, 0, 80, 8, 0x333333);
        this.healthBar = this.scene.add.rectangle(0, 0, 80, 8, 0xff0000);
    }

    update(dt, player) {
        this.stateTimer += dt;
        
        // 更新AI状态
        this.updateAIState(player);
        
        // 执行行为
        switch(this.aiState) {
            case 'patrol':
                this.patrolBehavior(dt);
                break;
            case 'chase':
                this.chaseBehavior(dt, player);
                break;
            case 'attack':
                this.attackBehavior(dt, player);
                break;
            case 'flee':
                this.fleeBehavior(dt, player);
                break;
        }
        
        // 更新攻击冷却
        if (this.attackCooldown > 0) {
            this.attackCooldown -= dt * 1000;
        }
        
        // 更新血条位置
        if (this.healthBar) {
            this.healthBarBg.x = this.sprite.x;
            this.healthBarBg.y = this.sprite.y - 50;
            this.healthBar.x = this.sprite.x - (1 - this.health / this.maxHealth) * 40;
            this.healthBar.y = this.sprite.y - 50;
            this.healthBar.width = 80 * (this.health / this.maxHealth);
        }
    }

    updateAIState(player) {
        if (!player || !player.sprite) return;
        
        const dist = Phaser.Math.Distance.Between(
            this.sprite.x, this.sprite.y,
            player.sprite.x, player.sprite.y
        );
        
        const healthPercent = this.health / this.maxHealth;
        
        // 状态转换
        if (healthPercent < 0.3 && this.enemyType !== 'boss') {
            this.aiState = 'flee';
        } else if (dist < this.attackRange) {
            this.aiState = 'attack';
        } else if (dist < this.detectionRange) {
            this.aiState = 'chase';
        } else {
            if (this.aiState !== 'patrol' && this.stateTimer > 3) {
                this.aiState = 'patrol';
                this.stateTimer = 0;
            }
        }
    }

    patrolBehavior(dt) {
        this.patrolAngle += 0.5 * dt;
        const targetX = this.patrolCenter.x + Math.cos(this.patrolAngle) * 100;
        const targetY = this.patrolCenter.y + Math.sin(this.patrolAngle) * 100;
        
        const angle = Phaser.Math.Angle.Between(this.sprite.x, this.sprite.y, targetX, targetY);
        this.sprite.setVelocity(
            Math.cos(angle) * this.speed * 0.5,
            Math.sin(angle) * this.speed * 0.5
        );
        this.sprite.rotation = angle;
    }

    chaseBehavior(dt, player) {
        const angle = Phaser.Math.Angle.Between(
            this.sprite.x, this.sprite.y,
            player.sprite.x, player.sprite.y
        );
        this.sprite.setVelocity(
            Math.cos(angle) * this.speed,
            Math.sin(angle) * this.speed
        );
        this.sprite.rotation = angle;
    }

    attackBehavior(dt, player) {
        const angle = Phaser.Math.Angle.Between(
            this.sprite.x, this.sprite.y,
            player.sprite.x, player.sprite.y
        );
        this.sprite.rotation = angle;
        
        const dist = Phaser.Math.Distance.Between(
            this.sprite.x, this.sprite.y,
            player.sprite.x, player.sprite.y
        );
        
        // 保持距离
        if (dist > this.attackRange * 0.7) {
            this.sprite.setVelocity(
                Math.cos(angle) * this.speed * 0.7,
                Math.sin(angle) * this.speed * 0.7
            );
        } else {
            this.sprite.setVelocity(0, 0);
        }
        
        // 射击
        if (this.attackCooldown <= 0) {
            this.fire();
        }
    }

    fleeBehavior(dt, player) {
        const angle = Phaser.Math.Angle.Between(
            player.sprite.x, player.sprite.y,
            this.sprite.x, this.sprite.y
        );
        this.sprite.setVelocity(
            Math.cos(angle) * this.speed * 1.2,
            Math.sin(angle) * this.speed * 1.2
        );
        this.sprite.rotation = angle;
    }

    fire() {
        if (this.enemyType === 'boss') {
            // BOSS扇形射击
            for (let offset of [-0.3, 0, 0.3]) {
                const bullet = new Bullet(
                    this.scene,
                    this.sprite.x,
                    this.sprite.y,
                    this.sprite.rotation + offset,
                    this.damage,
                    false
                );
                bullet.sprite.bulletRef = bullet;
                this.scene.enemyBullets.add(bullet.sprite);
            }
        } else {
            const bullet = new Bullet(
                this.scene,
                this.sprite.x,
                this.sprite.y,
                this.sprite.rotation,
                this.damage,
                false
            );
            bullet.sprite.bulletRef = bullet;
            this.scene.enemyBullets.add(bullet.sprite);
        }
        this.attackCooldown = this.attackCooldownMax;
    }

    takeDamage(damage) {
        this.health -= damage;
        
        // 闪烁效果
        this.scene.tweens.add({
            targets: this.sprite,
            alpha: 0.3,
            duration: 100,
            yoyo: true
        });
        
        if (this.health <= 0) {
            this.die();
        }
    }

    die() {
        // 创建爆炸效果
        for (let i = 0; i < 10; i++) {
            const particle = this.scene.add.circle(
                this.sprite.x, this.sprite.y,
                Phaser.Math.Between(3, 6),
                Phaser.Math.RND.pick([0xff0000, 0xffaa00])
            );
            const angle = Phaser.Math.FloatBetween(0, Math.PI * 2);
            const speed = Phaser.Math.FloatBetween(50, 150);
            this.scene.tweens.add({
                targets: particle,
                x: this.sprite.x + Math.cos(angle) * speed,
                y: this.sprite.y + Math.sin(angle) * speed,
                alpha: 0,
                duration: 500,
                onComplete: () => particle.destroy()
            });
        }
        
        // 掉落资源
        this.dropResources();
        
        // 清理
        this.sprite.destroy();
        if (this.healthBar) {
            this.healthBarBg.destroy();
            this.healthBar.destroy();
        }
        
        // 如果是BOSS，通知场景
        if (this.enemyType === 'boss') {
            this.scene.onBossDefeated();
        }
    }

    dropResources() {
        const drops = {
            scout: [{ type: 'mineral', amount: 20 }],
            fighter: [{ type: 'energy', amount: 30 }],
            boss: [
                { type: 'mineral', amount: 50 },
                { type: 'fuel', amount: 50 },
                { type: 'energy', amount: 50 }
            ]
        };
        
        const dropList = drops[this.enemyType] || [];
        dropList.forEach(drop => {
            const resource = new Resource(
                this.scene,
                this.sprite.x + Phaser.Math.Between(-30, 30),
                this.sprite.y + Phaser.Math.Between(-30, 30),
                drop.type,
                drop.amount
            );
            this.scene.resources.add(resource.sprite);
        });
    }
}
