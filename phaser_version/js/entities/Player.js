/**
 * 玩家飞船类
 */
class Player {
    constructor(scene, x, y) {
        this.scene = scene;
        
        // 创建精灵
        this.sprite = scene.physics.add.sprite(x, y, 'player');
        this.sprite.setCollideWorldBounds(true);
        
        // 属性
        this.maxHealth = GameConfig.player.maxHealth;
        this.health = this.maxHealth;
        this.maxShield = GameConfig.player.maxShield;
        this.shield = this.maxShield;
        this.maxFuel = GameConfig.player.maxFuel;
        this.fuel = this.maxFuel;
        
        this.baseSpeed = GameConfig.player.speed;
        this.speedMultiplier = 1;
        this.weaponDamage = GameConfig.player.weaponDamage;
        this.shieldStrength = GameConfig.player.shieldStrength;
        
        this.minerals = 0;
        this.energy = 100;
        
        // 状态
        this.state = 'normal';
        this.lastFireTime = 0;
        this.fireCooldown = 300; // 毫秒
        
        // 推进器粒子
        this.thrustEmitter = null;
        this.createThrustEffect();
    }

    createThrustEffect() {
        // 创建推进器粒子效果
        const particles = this.scene.add.particles(0, 0, 'particle', {
            speed: 100,
            scale: { start: 1, end: 0 },
            blendMode: 'ADD',
            lifespan: 300,
            tint: [0xff6600, 0xffaa00]
        });
        this.thrustEmitter = particles;
        this.thrustEmitter.stop();
    }

    update(dt) {
        // 燃料恢复
        if (this.fuel < this.maxFuel) {
            this.fuel += 0.02;
        }
        
        // 护盾恢复
        if (this.shield < this.maxShield) {
            this.shield += 0.05 * this.shieldStrength;
        }
        
        // 速度衰减
        if (this.state !== 'boost') {
            this.speedMultiplier = Math.max(1, this.speedMultiplier - 0.05);
        }
        
        // 更新推进器效果位置
        if (this.thrustEmitter && this.thrustEmitter.emitting) {
            const angle = this.sprite.rotation;
            const offsetX = Math.cos(angle + Math.PI) * 20;
            const offsetY = Math.sin(angle + Math.PI) * 20;
            this.thrustEmitter.setPosition(this.sprite.x + offsetX, this.sprite.y + offsetY);
        }
    }

    move(dx, dy) {
        // 计算目标角度
        const targetAngle = Math.atan2(dy, dx);
        
        // 平滑转向
        let angleDiff = targetAngle - this.sprite.rotation;
        while (angleDiff > Math.PI) angleDiff -= Math.PI * 2;
        while (angleDiff < -Math.PI) angleDiff += Math.PI * 2;
        this.sprite.rotation += angleDiff * 0.1;
        
        // 应用速度
        const speed = this.baseSpeed * this.speedMultiplier;
        this.sprite.setVelocity(
            Math.cos(this.sprite.rotation) * speed,
            Math.sin(this.sprite.rotation) * speed
        );
        
        // 启动推进器效果
        if (this.thrustEmitter) {
            this.thrustEmitter.start();
        }
    }

    boost() {
        if (this.fuel > 0) {
            this.fuel -= 0.5;
            this.speedMultiplier = 1.5;
            this.state = 'boost';
            
            // 增强推进器效果
            if (this.thrustEmitter) {
                this.thrustEmitter.setParticleTint([0xff3300, 0xff6600]);
            }
        }
    }

    brake() {
        this.sprite.setVelocity(
            this.sprite.body.velocity.x * 0.9,
            this.sprite.body.velocity.y * 0.9
        );
        this.speedMultiplier = 0.3;
        this.state = 'brake';
    }

    fire() {
        const now = this.scene.time.now;
        if (now - this.lastFireTime < this.fireCooldown) return;
        if (this.energy < 5) return;
        
        this.energy -= 5;
        this.lastFireTime = now;
        
        // 创建子弹
        const angle = this.sprite.rotation;
        const bulletX = this.sprite.x + Math.cos(angle) * 30;
        const bulletY = this.sprite.y + Math.sin(angle) * 30;
        
        const bullet = new Bullet(
            this.scene, 
            bulletX, 
            bulletY, 
            angle, 
            this.weaponDamage, 
            true
        );
        
        // 将bulletRef附加到sprite上
        bullet.sprite.bulletRef = bullet;
        this.scene.bullets.add(bullet.sprite);
    }

    interact() {
        // 收集附近资源
        this.scene.resources.children.entries.forEach(resourceSprite => {
            if (resourceSprite.active && resourceSprite.resourceRef) {
                const dist = Phaser.Math.Distance.Between(
                    this.sprite.x, this.sprite.y,
                    resourceSprite.x, resourceSprite.y
                );
                if (dist < 50) {
                    this.collectResource(resourceSprite.resourceRef);
                    resourceSprite.resourceRef.destroy();
                }
            }
        });
    }

    collectResource(resource) {
        const type = resource.resourceType;
        const amount = resource.amount;
        
        switch(type) {
            case 'mineral':
                this.minerals += amount;
                this.scene.gameState.totalResources += amount;
                break;
            case 'fuel':
                this.fuel = Math.min(this.maxFuel, this.fuel + amount);
                break;
            case 'energy':
                this.energy += amount;
                break;
        }
        
        // 创建收集效果
        this.createCollectEffect(resource.sprite.x, resource.sprite.y, type);
    }

    createCollectEffect(x, y, type) {
        const colors = {
            mineral: 0x00ff00,
            fuel: 0xffaa00,
            energy: 0x00ffff
        };
        
        for (let i = 0; i < 5; i++) {
            const particle = this.scene.add.circle(x, y, 3, colors[type]);
            this.scene.tweens.add({
                targets: particle,
                x: x + Phaser.Math.Between(-30, 30),
                y: y + Phaser.Math.Between(-30, 30),
                alpha: 0,
                duration: 500,
                onComplete: () => particle.destroy()
            });
        }
    }

    takeDamage(damage) {
        // 先扣护盾
        const shieldAbsorb = damage * this.shieldStrength;
        if (this.shield >= shieldAbsorb) {
            this.shield -= shieldAbsorb;
            damage = 0;
        } else {
            damage -= this.shield / this.shieldStrength;
            this.shield = 0;
        }
        
        // 再扣生命值
        this.health -= damage;
        
        // 创建受击效果
        this.createHitEffect();
        
        // 检查死亡
        if (this.health <= 0) {
            this.die();
        }
    }

    createHitEffect() {
        // 闪烁效果
        this.scene.tweens.add({
            targets: this.sprite,
            alpha: 0.3,
            duration: 100,
            yoyo: true,
            repeat: 3
        });
        
        // 粒子效果
        for (let i = 0; i < 5; i++) {
            const particle = this.scene.add.circle(
                this.sprite.x, this.sprite.y, 
                3, 0xff0000
            );
            const angle = Phaser.Math.FloatBetween(0, Math.PI * 2);
            const speed = Phaser.Math.FloatBetween(50, 150);
            this.scene.tweens.add({
                targets: particle,
                x: this.sprite.x + Math.cos(angle) * speed,
                y: this.sprite.y + Math.sin(angle) * speed,
                alpha: 0,
                duration: 300,
                onComplete: () => particle.destroy()
            });
        }
    }

    die() {
        // 创建爆炸效果
        for (let i = 0; i < 20; i++) {
            const particle = this.scene.add.circle(
                this.sprite.x, this.sprite.y,
                Phaser.Math.Between(3, 8),
                Phaser.Math.RND.pick([0xff0000, 0xffaa00, 0xffffff])
            );
            const angle = Phaser.Math.FloatBetween(0, Math.PI * 2);
            const speed = Phaser.Math.FloatBetween(100, 300);
            this.scene.tweens.add({
                targets: particle,
                x: this.sprite.x + Math.cos(angle) * speed,
                y: this.sprite.y + Math.sin(angle) * speed,
                alpha: 0,
                scale: 0,
                duration: 800,
                onComplete: () => particle.destroy()
            });
        }
        
        this.sprite.destroy();
        if (this.thrustEmitter) {
            this.thrustEmitter.destroy();
        }
        
        // 切换到游戏结束场景
        this.scene.scene.start('GameOverScene', { 
            gameState: this.scene.gameState 
        });
    }

    upgrade(type) {
        const costs = { speed: 100, weapon: 150, shield: 120 };
        const cost = costs[type];
        
        if (this.minerals >= cost) {
            this.minerals -= cost;
            
            switch(type) {
                case 'speed':
                    this.baseSpeed += 20;
                    break;
                case 'weapon':
                    this.weaponDamage += 5;
                    this.fireCooldown = Math.max(100, this.fireCooldown - 20);
                    break;
                case 'shield':
                    this.maxShield += 20;
                    this.shieldStrength += 0.1;
                    this.shield = this.maxShield;
                    break;
            }
            return true;
        }
        return false;
    }
}
