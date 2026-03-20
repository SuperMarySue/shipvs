/**
 * 子弹类
 */
class Bullet {
    constructor(scene, x, y, angle, damage, isPlayer) {
        this.scene = scene;
        this.damage = damage;
        this.isPlayer = isPlayer;
        this.speed = 400;
        this.active = true;
        this.lifetime = 3000;
        
        // 创建精灵
        const texture = isPlayer ? 'bullet_player' : 'bullet_enemy';
        this.sprite = scene.physics.add.sprite(x, y, texture);
        this.sprite.setRotation(angle);
        
        // 设置速度
        this.sprite.setVelocity(
            Math.cos(angle) * this.speed,
            Math.sin(angle) * this.speed
        );
        
        // 自动销毁定时器
        scene.time.delayedCall(this.lifetime, () => {
            this.destroy();
        });
    }

    update(dt) {
        // 检查边界
        if (this.sprite.x < 0 || this.sprite.x > GameConfig.width ||
            this.sprite.y < 0 || this.sprite.y > GameConfig.height) {
            this.destroy();
        }
    }

    destroy() {
        this.active = false;
        if (this.sprite) {
            this.sprite.destroy();
        }
    }
}
