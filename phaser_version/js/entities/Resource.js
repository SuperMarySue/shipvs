/**
 * 资源类
 */
class Resource {
    constructor(scene, x, y, type, amount) {
        this.scene = scene;
        this.resourceType = type;
        this.amount = amount || this.getRandomAmount(type);
        
        const textures = {
            mineral: 'resource_mineral',
            fuel: 'resource_fuel',
            energy: 'resource_energy'
        };
        
        this.sprite = scene.physics.add.sprite(x, y, textures[type]);
        
        // 将resourceRef附加到sprite
        this.sprite.resourceRef = this;
        
        // 浮动动画
        this.floatOffset = Phaser.Math.FloatBetween(0, Math.PI * 2);
        this.startY = y;
        
        // 添加浮动动画
        scene.tweens.add({
            targets: this.sprite,
            scaleX: 1.2,
            scaleY: 1.2,
            duration: 1000,
            yoyo: true,
            repeat: -1
        });
    }

    getRandomAmount(type) {
        const amounts = {
            mineral: Phaser.Math.Between(10, 30),
            fuel: Phaser.Math.Between(15, 40),
            energy: Phaser.Math.Between(20, 50)
        };
        return amounts[type] || 10;
    }

    update(dt) {
        this.floatOffset += dt * 2;
        this.sprite.y = this.startY + Math.sin(this.floatOffset) * 5;
    }

    destroy() {
        if (this.sprite) {
            this.sprite.destroy();
        }
    }
}
