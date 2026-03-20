/**
 * 主游戏场景
 */
class GameScene extends Phaser.Scene {
    constructor() {
        super({ key: 'GameScene' });
    }

    create() {
        // 游戏状态
        this.gameState = {
            currentGalaxy: 0,
            totalResources: 0,
            bossesDefeated: 0,
            gameTime: 0
        };

        // 创建背景
        this.createBackground();

        // 创建玩家
        this.player = new Player(this, GameConfig.width / 2, GameConfig.height / 2);

        // 创建组
        this.bullets = this.physics.add.group();
        this.enemyBullets = this.physics.add.group();
        this.enemies = this.physics.add.group();
        this.resources = this.physics.add.group();
        this.particles = this.add.group();
        this.asteroids = this.physics.add.group();

        // 生成系统
        this.spawnSystem = new SpawnSystem(this);

        // 输入处理
        this.cursors = this.input.keyboard.createCursorKeys();
        this.wasd = this.input.keyboard.addKeys({
            up: Phaser.Input.Keyboard.KeyCodes.W,
            down: Phaser.Input.Keyboard.KeyCodes.S,
            left: Phaser.Input.Keyboard.KeyCodes.A,
            right: Phaser.Input.Keyboard.KeyCodes.D,
            fire: Phaser.Input.Keyboard.KeyCodes.SPACE,
            boost: Phaser.Input.Keyboard.KeyCodes.SHIFT,
            brake: Phaser.Input.Keyboard.KeyCodes.CTRL,
            interact: Phaser.Input.Keyboard.KeyCodes.E,
            pause: Phaser.Input.Keyboard.KeyCodes.ESC
        });

        // 碰撞检测
        this.setupCollisions();

        // UI - 确保UI在最上层
        this.createUI();

        // 暂停监听
        this.input.keyboard.on('keydown-ESC', () => {
            this.scene.launch('PauseScene');
            this.scene.pause();
        });

        // 生成定时器
        this.time.addEvent({
            delay: 3000,
            callback: () => this.spawnSystem.spawnEnemy(),
            callbackScope: this,
            loop: true
        });

        this.time.addEvent({
            delay: 5000,
            callback: () => this.spawnSystem.spawnResource(),
            callbackScope: this,
            loop: true
        });
    }

    update(time, delta) {
        const dt = delta / 1000;
        this.gameState.gameTime += dt;

        // 更新玩家
        this.handleInput();
        this.player.update(dt);

        // 更新敌人
        this.enemies.children.entries.forEach(enemySprite => {
            if (enemySprite.enemyRef && enemySprite.enemyRef.update) {
                enemySprite.enemyRef.update(dt, this.player);
            }
        });

        // 更新子弹
        this.bullets.children.entries.forEach(bulletSprite => {
            if (bulletSprite.bulletRef && bulletSprite.bulletRef.update) {
                bulletSprite.bulletRef.update(dt);
            }
        });
        this.enemyBullets.children.entries.forEach(bulletSprite => {
            if (bulletSprite.bulletRef && bulletSprite.bulletRef.update) {
                bulletSprite.bulletRef.update(dt);
            }
        });

        // 更新资源
        this.resources.children.entries.forEach(resourceSprite => {
            if (resourceSprite.resourceRef && resourceSprite.resourceRef.update) {
                resourceSprite.resourceRef.update(dt);
            }
        });

        // 更新UI
        this.updateUI();

        // 检查胜利条件
        this.checkVictory();
    }

    handleInput() {
        const player = this.player;

        // 移动
        let dx = 0;
        let dy = 0;

        if (this.cursors.up.isDown || this.wasd.up.isDown) dy = -1;
        if (this.cursors.down.isDown || this.wasd.down.isDown) dy = 1;
        if (this.cursors.left.isDown || this.wasd.left.isDown) dx = -1;
        if (this.cursors.right.isDown || this.wasd.right.isDown) dx = 1;

        if (dx !== 0 || dy !== 0) {
            player.move(dx, dy);
        } else {
            // 停止推进器效果
            if (player.thrustEmitter) {
                player.thrustEmitter.stop();
            }
        }

        // 加速
        if (this.wasd.boost.isDown) {
            player.boost();
        }

        // 制动
        if (this.wasd.brake.isDown) {
            player.brake();
        }

        // 射击 - 使用isDown实现连发
        if (this.wasd.fire.isDown) {
            player.fire();
        }

        // 交互
        if (Phaser.Input.Keyboard.JustDown(this.wasd.interact)) {
            player.interact();
        }
    }

    setupCollisions() {
        // 玩家子弹击中敌人
        this.physics.add.overlap(this.bullets, this.enemies, (bulletSprite, enemySprite) => {
            if (bulletSprite.active && enemySprite.active && enemySprite.enemyRef) {
                enemySprite.enemyRef.takeDamage(bulletSprite.bulletRef.damage);
                bulletSprite.bulletRef.destroy();
            }
        });

        // 敌人子弹击中玩家
        this.physics.add.overlap(this.enemyBullets, this.player.sprite, (bulletSprite, playerSprite) => {
            if (bulletSprite.active && bulletSprite.bulletRef) {
                this.player.takeDamage(bulletSprite.bulletRef.damage);
                bulletSprite.bulletRef.destroy();
            }
        });

        // 玩家与敌人碰撞
        this.physics.add.collider(this.player.sprite, this.enemies, (playerSprite, enemySprite) => {
            if (enemySprite.enemyRef) {
                this.player.takeDamage(enemySprite.enemyRef.damage || 20);
                enemySprite.enemyRef.takeDamage(20);
            }
        });

        // 玩家与资源碰撞
        this.physics.add.overlap(this.player.sprite, this.resources, (playerSprite, resourceSprite) => {
            if (resourceSprite.resourceRef) {
                this.player.collectResource(resourceSprite.resourceRef);
                resourceSprite.resourceRef.destroy();
            }
        });
    }

    createBackground() {
        // 创建星空
        for (let i = 0; i < 200; i++) {
            const x = Phaser.Math.Between(0, GameConfig.width);
            const y = Phaser.Math.Between(0, GameConfig.height);
            const star = this.add.circle(x, y, Phaser.Math.Between(1, 3), 0xffffff);
            star.setAlpha(Phaser.Math.FloatBetween(0.3, 1));
        }
    }

    createUI() {
        // 创建UI容器并设置深度在最上层
        this.uiContainer = this.add.container(0, 0);
        this.uiContainer.setDepth(1000);

        // 顶部信息栏背景
        const topBarBg = this.add.graphics();
        topBarBg.fillStyle(0x000000, 0.7);
        topBarBg.fillRect(0, 0, GameConfig.width, 60);
        this.uiContainer.add(topBarBg);

        // 资源显示
        this.resourceText = this.add.text(20, 20, '资源: 0/1000', {
            fontSize: '20px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        });
        this.uiContainer.add(this.resourceText);

        // 星系显示
        this.galaxyText = this.add.text(280, 20, '星系: 阿尔法星系', {
            fontSize: '20px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        });
        this.uiContainer.add(this.galaxyText);

        // 矿石显示
        this.mineralsText = this.add.text(520, 20, '矿石: 0', {
            fontSize: '20px',
            fill: '#00ff00',
            fontFamily: 'Arial'
        });
        this.uiContainer.add(this.mineralsText);

        // 左侧状态条
        this.createStatusBars();

        // 小地图
        this.createMinimap();

        // 操作提示
        this.createControlsHint();
    }

    createStatusBars() {
        const barX = 20;
        const barY = 80;
        const barWidth = 220;
        const barHeight = 24;
        const spacing = 50;

        // 生命值条
        this.healthBarBg = this.add.graphics();
        this.healthBar = this.add.graphics();
        this.healthText = this.add.text(barX, barY - 22, '生命值', {
            fontSize: '14px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        });
        this.uiContainer.add([this.healthBarBg, this.healthBar, this.healthText]);

        // 护盾条
        this.shieldBarBg = this.add.graphics();
        this.shieldBar = this.add.graphics();
        this.shieldText = this.add.text(barX, barY + spacing - 22, '护盾', {
            fontSize: '14px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        });
        this.uiContainer.add([this.shieldBarBg, this.shieldBar, this.shieldText]);

        // 燃料条
        this.fuelBarBg = this.add.graphics();
        this.fuelBar = this.add.graphics();
        this.fuelText = this.add.text(barX, barY + spacing * 2 - 22, '燃料', {
            fontSize: '14px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        });
        this.uiContainer.add([this.fuelBarBg, this.fuelBar, this.fuelText]);

        // 保存位置和尺寸供update使用
        this.barConfig = {
            x: barX,
            y: barY,
            width: barWidth,
            height: barHeight,
            spacing: spacing
        };
    }

    createMinimap() {
        const mapSize = 180;
        const mapX = GameConfig.width - mapSize - 20;
        const mapY = 80;

        // 小地图背景
        this.minimapBg = this.add.graphics();
        this.minimapBg.fillStyle(0x000000, 0.8);
        this.minimapBg.fillRect(mapX, mapY, mapSize, mapSize);
        this.minimapBg.lineStyle(2, 0xffffff, 1);
        this.minimapBg.strokeRect(mapX, mapY, mapSize, mapSize);
        this.uiContainer.add(this.minimapBg);

        // 小地图标题
        this.minimapTitle = this.add.text(mapX + mapSize/2, mapY - 10, '雷达', {
            fontSize: '14px',
            fill: '#ffffff',
            fontFamily: 'Arial'
        }).setOrigin(0.5, 1);
        this.uiContainer.add(this.minimapTitle);

        this.minimapConfig = {
            x: mapX,
            y: mapY,
            size: mapSize
        };
    }

    createControlsHint() {
        // 底部操作提示
        const hintY = GameConfig.height - 30;
        const hints = [
            { key: 'WASD', action: '移动' },
            { key: '空格', action: '射击' },
            { key: 'Shift', action: '加速' },
            { key: 'E', action: '收集' },
            { key: 'ESC', action: '暂停' }
        ];

        let x = GameConfig.width / 2 - 250;
        hints.forEach(hint => {
            const keyText = this.add.text(x, hintY, `[${hint.key}]`, {
                fontSize: '14px',
                fill: '#ffff00',
                fontFamily: 'Arial'
            });
            const actionText = this.add.text(x + 50, hintY, hint.action, {
                fontSize: '14px',
                fill: '#ffffff',
                fontFamily: 'Arial'
            });
            this.uiContainer.add([keyText, actionText]);
            x += 100;
        });
    }

    updateUI() {
        const player = this.player;
        const cfg = this.barConfig;

        // 更新顶部文本
        this.resourceText.setText(`资源: ${this.gameState.totalResources}/1000`);
        this.mineralsText.setText(`矿石: ${player.minerals}`);
        
        const galaxyNames = ['阿尔法星系', '贝塔星系', '伽马星系'];
        this.galaxyText.setText(`星系: ${galaxyNames[this.gameState.currentGalaxy] || '未知'}`);

        // 更新状态条
        this.drawStatusBar(
            this.healthBarBg, this.healthBar,
            cfg.x, cfg.y, cfg.width, cfg.height,
            player.health / player.maxHealth,
            0x333333, 0xff0000,
            `${Math.floor(player.health)}/${player.maxHealth}`
        );

        this.drawStatusBar(
            this.shieldBarBg, this.shieldBar,
            cfg.x, cfg.y + cfg.spacing, cfg.width, cfg.height,
            player.shield / player.maxShield,
            0x333333, 0x0066ff,
            `${Math.floor(player.shield)}/${player.maxShield}`
        );

        this.drawStatusBar(
            this.fuelBarBg, this.fuelBar,
            cfg.x, cfg.y + cfg.spacing * 2, cfg.width, cfg.height,
            player.fuel / player.maxFuel,
            0x333333, 0xffff00,
            `${Math.floor(player.fuel)}/${player.maxFuel}`
        );

        // 更新小地图
        this.updateMinimap();
    }

    drawStatusBar(bgGraphics, fillGraphics, x, y, width, height, percent, bgColor, fillColor, text) {
        // 清空
        bgGraphics.clear();
        fillGraphics.clear();

        // 绘制背景
        bgGraphics.fillStyle(bgColor, 1);
        bgGraphics.fillRect(x, y, width, height);
        bgGraphics.lineStyle(2, 0xffffff, 1);
        bgGraphics.strokeRect(x, y, width, height);

        // 绘制填充
        fillGraphics.fillStyle(fillColor, 1);
        fillGraphics.fillRect(x + 2, y + 2, (width - 4) * Math.max(0, percent), height - 4);

        // 绘制文字
        // 注意：文字是单独的对象，这里不需要重绘
    }

    updateMinimap() {
        // 清除旧的小地图内容（除了背景和边框）
        if (this.minimapObjects) {
            this.minimapObjects.forEach(obj => obj.destroy());
        }
        this.minimapObjects = [];

        const cfg = this.minimapConfig;
        const scale = cfg.size / GameConfig.width;

        // 绘制敌人
        this.enemies.children.entries.forEach(enemySprite => {
            if (enemySprite.active && enemySprite.enemyRef) {
                const ex = cfg.x + enemySprite.x * scale;
                const ey = cfg.y + enemySprite.y * scale;
                const isBoss = enemySprite.enemyRef.enemyType === 'boss';
                const color = isBoss ? 0xff00ff : 0xff0000;
                const size = isBoss ? 6 : 3;
                
                const dot = this.add.circle(ex, ey, size, color);
                dot.setDepth(1001);
                this.minimapObjects.push(dot);
            }
        });

        // 绘制资源
        this.resources.children.entries.forEach(resourceSprite => {
            if (resourceSprite.active) {
                const rx = cfg.x + resourceSprite.x * scale;
                const ry = cfg.y + resourceSprite.y * scale;
                const dot = this.add.circle(rx, ry, 2, 0x00ff00);
                dot.setDepth(1001);
                this.minimapObjects.push(dot);
            }
        });

        // 绘制玩家
        if (this.player && this.player.sprite && this.player.sprite.active) {
            const px = cfg.x + this.player.sprite.x * scale;
            const py = cfg.y + this.player.sprite.y * scale;
            const playerDot = this.add.circle(px, py, 4, 0x00ffff);
            playerDot.setDepth(1002);
            this.minimapObjects.push(playerDot);
        }
    }

    checkVictory() {
        if (this.gameState.totalResources >= 1000 && 
            this.gameState.bossesDefeated >= 3) {
            this.scene.start('VictoryScene', { gameState: this.gameState });
        }
    }

    onBossDefeated() {
        this.gameState.bossesDefeated++;
        if (this.gameState.currentGalaxy < 2) {
            this.gameState.currentGalaxy++;
            this.scene.launch('WarpScene', { 
                galaxy: GameConfig.galaxies[this.gameState.currentGalaxy] 
            });
            this.scene.pause();
        }
    }
}
