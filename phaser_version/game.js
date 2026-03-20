const SCREEN_WIDTH = 1200;
const SCREEN_HEIGHT = 800;

const Colors = {
    WHITE: 0xffffff,
    BLACK: 0x000000,
    RED: 0xff0000,
    GREEN: 0x00ff00,
    BLUE: 0x0064ff,
    YELLOW: 0xffff00,
    ORANGE: 0xffa500,
    PURPLE: 0x9600ff,
    CYAN: 0x00ffff,
    GRAY: 0x808080,
    DARK_GRAY: 0x404040,
    LIGHT_BLUE: 0x6496ff,
    DARK_BLUE: 0x142850
};

const GameState = {
    MENU: 'menu',
    PLAYING: 'playing',
    PAUSED: 'paused',
    GAME_OVER: 'gameOver',
    VICTORY: 'victory'
};

const ShipState = {
    NORMAL: 'normal',
    BOOSTING: 'boosting',
    BRAKING: 'braking',
    TURNING: 'turning',
    ATTACKING: 'attacking'
};

const EnemyState = {
    PATROL: 'patrol',
    CHASE: 'chase',
    ATTACK: 'attack',
    FLEE: 'flee'
};

const ResourceType = {
    ORE: 'ore',
    FUEL: 'fuel',
    ENERGY: 'energy'
};

class BootScene extends Phaser.Scene {
    constructor() {
        super({ key: 'BootScene' });
    }

    preload() {
        this.createTextures();
    }

    createTextures() {
        const shipGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        shipGraphics.fillStyle(Colors.LIGHT_BLUE);
        shipGraphics.beginPath();
        shipGraphics.moveTo(30, 0);
        shipGraphics.lineTo(-20, -20);
        shipGraphics.lineTo(-10, 0);
        shipGraphics.lineTo(-20, 20);
        shipGraphics.closePath();
        shipGraphics.fillPath();
        shipGraphics.lineStyle(2, Colors.WHITE);
        shipGraphics.strokePath();
        shipGraphics.generateTexture('ship', 60, 40);
        shipGraphics.destroy();

        const bulletGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        bulletGraphics.fillStyle(Colors.CYAN);
        bulletGraphics.fillRect(0, 0, 20, 4);
        bulletGraphics.generateTexture('bullet', 20, 4);
        bulletGraphics.destroy();

        const enemyBulletGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        enemyBulletGraphics.fillStyle(Colors.RED);
        enemyBulletGraphics.fillRect(0, 0, 20, 4);
        enemyBulletGraphics.generateTexture('enemyBullet', 20, 4);
        enemyBulletGraphics.destroy();

        const scoutGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        scoutGraphics.fillStyle(Colors.GREEN);
        scoutGraphics.beginPath();
        scoutGraphics.moveTo(15, 0);
        scoutGraphics.lineTo(-10, -10);
        scoutGraphics.lineTo(-10, 10);
        scoutGraphics.closePath();
        scoutGraphics.fillPath();
        scoutGraphics.generateTexture('scout', 30, 20);
        scoutGraphics.destroy();

        const fighterGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        fighterGraphics.fillStyle(Colors.ORANGE);
        fighterGraphics.fillCircle(25, 25, 25);
        fighterGraphics.lineStyle(2, Colors.WHITE);
        fighterGraphics.strokeCircle(25, 25, 25);
        fighterGraphics.fillStyle(Colors.ORANGE);
        fighterGraphics.fillCircle(0, 25, 8);
        fighterGraphics.fillCircle(50, 25, 8);
        fighterGraphics.fillCircle(25, 0, 8);
        fighterGraphics.fillCircle(25, 50, 8);
        fighterGraphics.generateTexture('fighter', 60, 50);
        fighterGraphics.destroy();

        const bossGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        bossGraphics.fillStyle(Colors.PURPLE);
        bossGraphics.fillCircle(60, 60, 60);
        bossGraphics.lineStyle(3, Colors.WHITE);
        bossGraphics.strokeCircle(60, 60, 60);
        bossGraphics.fillStyle(Colors.RED);
        for (let i = 0; i < 6; i++) {
            const angle = (i * Math.PI) / 3;
            bossGraphics.fillCircle(60 + Math.cos(angle) * 40, 60 + Math.sin(angle) * 40, 10);
        }
        bossGraphics.generateTexture('boss', 120, 120);
        bossGraphics.destroy();

        const asteroidGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        asteroidGraphics.fillStyle(Colors.DARK_GRAY);
        asteroidGraphics.lineStyle(2, Colors.GRAY);
        asteroidGraphics.beginPath();
        asteroidGraphics.moveTo(25, 0);
        asteroidGraphics.lineTo(40, 15);
        asteroidGraphics.lineTo(35, 40);
        asteroidGraphics.lineTo(15, 50);
        asteroidGraphics.lineTo(0, 35);
        asteroidGraphics.lineTo(5, 10);
        asteroidGraphics.closePath();
        asteroidGraphics.fillPath();
        asteroidGraphics.strokePath();
        asteroidGraphics.generateTexture('asteroid', 50, 50);
        asteroidGraphics.destroy();

        const oreGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        oreGraphics.fillStyle(Colors.GRAY);
        oreGraphics.fillCircle(15, 15, 15);
        oreGraphics.lineStyle(2, Colors.WHITE);
        oreGraphics.strokeCircle(15, 15, 15);
        oreGraphics.generateTexture('ore', 30, 30);
        oreGraphics.destroy();

        const fuelGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        fuelGraphics.fillStyle(Colors.YELLOW);
        fuelGraphics.fillCircle(15, 15, 15);
        fuelGraphics.lineStyle(2, Colors.WHITE);
        fuelGraphics.strokeCircle(15, 15, 15);
        fuelGraphics.generateTexture('fuel', 30, 30);
        fuelGraphics.destroy();

        const energyGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        energyGraphics.fillStyle(Colors.CYAN);
        energyGraphics.fillCircle(15, 15, 15);
        energyGraphics.lineStyle(2, Colors.WHITE);
        energyGraphics.strokeCircle(15, 15, 15);
        energyGraphics.generateTexture('energy', 30, 30);
        energyGraphics.destroy();

        const particleGraphics = this.make.graphics({ x: 0, y: 0, add: false });
        particleGraphics.fillStyle(Colors.WHITE);
        particleGraphics.fillCircle(2, 2, 2);
        particleGraphics.generateTexture('particle', 4, 4);
        particleGraphics.destroy();
    }

    create() {
        this.scene.start('MenuScene');
    }
}

class MenuScene extends Phaser.Scene {
    constructor() {
        super({ key: 'MenuScene' });
    }

    create() {
        this.add.rectangle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT, Colors.DARK_BLUE);

        for (let i = 0; i < 200; i++) {
            const star = this.add.circle(
                Phaser.Math.Between(0, SCREEN_WIDTH),
                Phaser.Math.Between(0, SCREEN_HEIGHT),
                Phaser.Math.Between(1, 3),
                Phaser.Math.Between(0x666666, 0xffffff)
            );
            this.tweens.add({
                targets: star,
                alpha: { from: 0.5, to: 1 },
                duration: Phaser.Math.Between(500, 2000),
                yoyo: true,
                repeat: -1
            });
        }

        this.add.text(SCREEN_WIDTH / 2, 150, 'SPACE EXPLORER', {
            fontSize: '72px',
            fontFamily: 'Arial',
            color: '#ffffff'
        }).setOrigin(0.5);

        this.add.text(SCREEN_WIDTH / 2, 220, '太空探索者', {
            fontSize: '36px',
            fontFamily: 'Arial',
            color: '#00ffff'
        }).setOrigin(0.5);

        const startButton = this.add.text(SCREEN_WIDTH / 2, 350, 'Press ENTER or Click to Start', {
            fontSize: '28px',
            fontFamily: 'Arial',
            color: '#ffffff'
        }).setOrigin(0.5).setInteractive();

        startButton.on('pointerover', () => startButton.setColor('#00ffff'));
        startButton.on('pointerout', () => startButton.setColor('#ffffff'));
        startButton.on('pointerdown', () => this.scene.start('GameScene'));

        const controls = [
            'Controls:',
            'WASD / Arrow Keys - Move',
            'SPACE - Fire',
            'SHIFT - Boost',
            'CTRL - Brake',
            'E - Interact',
            'ESC - Pause'
        ];

        controls.forEach((line, i) => {
            this.add.text(SCREEN_WIDTH / 2, 450 + i * 30, line, {
                fontSize: '20px',
                fontFamily: 'Arial',
                color: '#808080'
            }).setOrigin(0.5);
        });

        this.input.keyboard.on('keydown-ENTER', () => {
            this.scene.start('GameScene');
        });
    }
}

class GameScene extends Phaser.Scene {
    constructor() {
        super({ key: 'GameScene' });
    }

    init() {
        this.gameState = GameState.PLAYING;
        this.score = 0;
        this.totalResources = 0;
        this.currentGalaxyIndex = 0;
    }

    create() {
        this.cameras.main.setBackgroundColor(Colors.DARK_BLUE);

        this.createStarfield();

        this.player = this.createPlayer();
        this.cursors = this.input.keyboard.createCursorKeys();
        this.wasd = this.input.keyboard.addKeys({
            up: Phaser.Input.Keyboard.KeyCodes.W,
            down: Phaser.Input.Keyboard.KeyCodes.S,
            left: Phaser.Input.Keyboard.KeyCodes.A,
            right: Phaser.Input.Keyboard.KeyCodes.D
        });
        this.spaceKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SPACE);
        this.shiftKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SHIFT);
        this.ctrlKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.CTRL);
        this.eKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.E);
        this.escKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.ESC);

        this.bullets = this.physics.add.group();
        this.enemyBullets = this.physics.add.group();
        this.enemies = this.physics.add.group();
        this.asteroids = this.physics.add.group();
        this.resources = this.physics.add.group();

        this.thrusterEmitter = this.createThrusterEmitter();
        this.explosionEmitter = this.createExplosionEmitter();

        this.spawnWorld();

        this.physics.add.overlap(this.bullets, this.enemies, this.bulletHitEnemy, null, this);
        this.physics.add.overlap(this.enemyBullets, this.player, this.enemyBulletHitPlayer, null, this);
        this.physics.add.overlap(this.player, this.asteroids, this.playerHitAsteroid, null, this);
        this.physics.add.overlap(this.player, this.enemies, this.playerHitEnemy, null, this);
        this.physics.add.overlap(this.player, this.resources, this.playerCollectResource, null, this);

        this.createUI();

        this.input.keyboard.on('keydown-ESC', () => {
            if (this.gameState === GameState.PLAYING) {
                this.pauseGame();
            } else if (this.gameState === GameState.PAUSED) {
                this.resumeGame();
            }
        });

        this.input.keyboard.on('keydown-ENTER', () => {
            if (this.gameState === GameState.GAME_OVER || this.gameState === GameState.VICTORY) {
                this.scene.start('MenuScene');
            }
        });
    }

    createStarfield() {
        this.stars = [];
        for (let layer = 0; layer < 3; layer++) {
            for (let i = 0; i < 100; i++) {
                const star = this.add.circle(
                    Phaser.Math.Between(0, SCREEN_WIDTH),
                    Phaser.Math.Between(0, SCREEN_HEIGHT),
                    Phaser.Math.Between(1, 3),
                    Phaser.Math.Between(0x666666, 0xffffff)
                );
                star.layer = layer;
                star.baseX = star.x;
                star.baseY = star.y;
                this.stars.push(star);
            }
        }
    }

    createPlayer() {
        const player = this.physics.add.sprite(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, 'ship');
        player.setCollideWorldBounds(true);
        player.setMaxVelocity(500);
        player.setDrag(100);
        player.shipState = ShipState.NORMAL;
        player.maxHealth = 100;
        player.health = player.maxHealth;
        player.maxShield = 50;
        player.shield = player.maxShield;
        player.maxFuel = 100;
        player.fuel = player.maxFuel;
        player.maxEnergy = 100;
        player.energy = player.maxEnergy;
        player.weaponDamage = 20;
        player.fireRate = 150;
        player.lastFired = 0;
        player.invincibleTime = 0;
        player.shieldFlashTime = 0;
        return player;
    }

    createThrusterEmitter() {
        return this.add.particles(0, 0, 'particle', {
            speed: { min: 50, max: 150 },
            angle: { min: 160, max: 200 },
            scale: { start: 1, end: 0 },
            lifespan: { min: 200, max: 400 },
            tint: [0xffa500, 0xffff00, 0xff0000],
            emitting: false
        });
    }

    createExplosionEmitter() {
        return this.add.particles(0, 0, 'particle', {
            speed: { min: 100, max: 300 },
            angle: { min: 0, max: 360 },
            scale: { start: 2, end: 0 },
            lifespan: { min: 300, max: 600 },
            tint: [0xffa500, 0xffff00, 0xff0000],
            emitting: false
        });
    }

    spawnWorld() {
        for (let i = 0; i < 20; i++) {
            this.spawnAsteroid(
                this.player.x + Phaser.Math.Between(-1500, 1500),
                this.player.y + Phaser.Math.Between(-1500, 1500)
            );
        }

        for (let i = 0; i < 15; i++) {
            this.spawnResource(
                this.player.x + Phaser.Math.Between(-1500, 1500),
                this.player.y + Phaser.Math.Between(-1500, 1500)
            );
        }

        for (let i = 0; i < 5; i++) {
            this.spawnEnemy(
                this.player.x + Phaser.Math.Between(-1000, 1000),
                this.player.y + Phaser.Math.Between(-1000, 1000),
                'scout'
            );
        }

        for (let i = 0; i < 3; i++) {
            this.spawnEnemy(
                this.player.x + Phaser.Math.Between(-1200, 1200),
                this.player.y + Phaser.Math.Between(-1200, 1200),
                'fighter'
            );
        }

        this.spawnEnemy(
            this.player.x + Phaser.Math.RND.pick([-800, 800]),
            this.player.y + Phaser.Math.RND.pick([-800, 800]),
            'boss'
        );
    }

    spawnAsteroid(x, y) {
        const asteroid = this.asteroids.create(x, y, 'asteroid');
        asteroid.setVelocity(Phaser.Math.Between(-50, 50), Phaser.Math.Between(-50, 50));
        asteroid.setAngularVelocity(Phaser.Math.Between(-30, 30));
        asteroid.setCircle(25);
        asteroid.setScale(Phaser.Math.FloatBetween(0.5, 1.5));
        asteroid.body.bounce.set(1);
    }

    spawnResource(x, y) {
        const types = [ResourceType.ORE, ResourceType.FUEL, ResourceType.ENERGY];
        const type = Phaser.Math.RND.pick(types);
        const textureName = type === ResourceType.ORE ? 'ore' : type === ResourceType.FUEL ? 'fuel' : 'energy';
        const resource = this.resources.create(x, y, textureName);
        resource.resourceType = type;
        resource.value = Phaser.Math.Between(10, 30);
        resource.bobOffset = Phaser.Math.Between(0, Math.PI * 2);
        resource.setCircle(15);
    }

    spawnEnemy(x, y, type) {
        const textureName = type === 'scout' ? 'scout' : type === 'fighter' ? 'fighter' : 'boss';
        const enemy = this.enemies.create(x, y, textureName);
        enemy.enemyType = type;
        enemy.enemyState = EnemyState.PATROL;
        enemy.attackCooldown = 0;
        enemy.patrolTarget = { x: x + Phaser.Math.Between(-200, 200), y: y + Phaser.Math.Between(-200, 200) };

        if (type === 'scout') {
            enemy.maxHealth = 30;
            enemy.speed = 200;
            enemy.damage = 5;
            enemy.scoreValue = 100;
            enemy.setCircle(15);
        } else if (type === 'fighter') {
            enemy.maxHealth = 80;
            enemy.speed = 150;
            enemy.damage = 15;
            enemy.scoreValue = 250;
            enemy.setCircle(25);
        } else {
            enemy.maxHealth = 500;
            enemy.speed = 100;
            enemy.damage = 30;
            enemy.scoreValue = 1000;
            enemy.setCircle(60);
            enemy.attackPattern = 0;
        }

        enemy.health = enemy.maxHealth;
        enemy.healthBar = this.add.rectangle(enemy.x, enemy.y - 50, 50, 6, Colors.RED).setOrigin(0.5);
    }

    update(time, delta) {
        if (this.gameState !== GameState.PLAYING) return;

        this.updatePlayer(time, delta);
        this.updateEnemies(time, delta);
        this.updateResources(time, delta);
        this.updateStarfield();
        this.updateUI();
        this.checkWinCondition();
    }

    updatePlayer(time, delta) {
        if (this.player.invincibleTime > 0) {
            this.player.invincibleTime -= delta;
            this.player.setAlpha(this.player.invincibleTime % 200 < 100 ? 1 : 0.5);
        } else {
            this.player.setAlpha(1);
        }

        if (this.player.shieldFlashTime > 0) {
            this.player.shieldFlashTime -= delta;
        }

        const boostActive = this.shiftKey.isDown && this.player.fuel > 0;
        const brakeActive = this.ctrlKey.isDown;
        const speedMult = boostActive ? 1.5 : brakeActive ? 0.3 : 1.0;

        if (boostActive) {
            this.player.fuel -= 0.5 * (delta / 16);
            this.player.shipState = ShipState.BOOSTING;
            this.thrusterEmitter.setPosition(this.player.x, this.player.y);
            this.thrusterEmitter.setAngle({ min: 160 + this.player.angle, max: 200 + this.player.angle });
            this.thrusterEmitter.explode(2);
        } else if (brakeActive) {
            this.player.shipState = ShipState.BRAKING;
            this.player.body.velocity.scale(0.95);
        }

        if (this.cursors.left.isDown || this.wasd.left.isDown) {
            this.player.setAngularVelocity(-300);
            this.player.shipState = ShipState.TURNING;
        } else if (this.cursors.right.isDown || this.wasd.right.isDown) {
            this.player.setAngularVelocity(300);
            this.player.shipState = ShipState.TURNING;
        } else {
            this.player.setAngularVelocity(0);
        }

        const acceleration = 300 * speedMult;
        if (this.cursors.up.isDown || this.wasd.up.isDown) {
            this.physics.velocityFromRotation(this.player.rotation - Math.PI / 2, acceleration, this.player.body.acceleration);
            this.thrusterEmitter.setPosition(this.player.x, this.player.y);
            this.thrusterEmitter.setAngle({ min: 160 + this.player.angle, max: 200 + this.player.angle });
            this.thrusterEmitter.explode(1);
            if (!boostActive && !brakeActive) this.player.shipState = ShipState.NORMAL;
        } else if (this.cursors.down.isDown || this.wasd.down.isDown) {
            this.physics.velocityFromRotation(this.player.rotation + Math.PI / 2, acceleration * 0.5, this.player.body.acceleration);
        } else {
            this.player.setAcceleration(0);
        }

        if (this.spaceKey.isDown) {
            if (time > this.player.lastFired && this.player.energy >= 5) {
                this.fireBullet();
                this.player.lastFired = time + this.player.fireRate;
                this.player.energy -= 5;
                this.player.shipState = ShipState.ATTACKING;
            }
        }

        this.player.energy = Math.min(this.player.maxEnergy, this.player.energy + 0.1 * (delta / 16));
    }

    fireBullet() {
        const velocity = new Phaser.Math.Vector2();
        this.physics.velocityFromRotation(this.player.rotation - Math.PI / 2, 600, velocity);
        const bullet = this.bullets.create(
            this.player.x + velocity.x * 0.05,
            this.player.y + velocity.y * 0.05,
            'bullet'
        );
        bullet.setVelocity(velocity.x, velocity.y);
        bullet.setRotation(this.player.rotation);
        bullet.damage = this.player.weaponDamage;
        bullet.setCircle(4);
        bullet.lifespan = 2000;
    }

    updateEnemies(time, delta) {
        this.enemies.getChildren().forEach(enemy => {
            if (!enemy.active) return;

            const dx = this.player.x - enemy.x;
            const dy = this.player.y - enemy.y;
            const distance = Math.sqrt(dx * dx + dy * dy);

            if (enemy.health < enemy.maxHealth * 0.2) {
                enemy.enemyState = EnemyState.FLEE;
            } else if (distance < 400) {
                enemy.enemyState = EnemyState.ATTACK;
            } else if (distance < 600) {
                enemy.enemyState = EnemyState.CHASE;
            } else {
                enemy.enemyState = EnemyState.PATROL;
            }

            const targetAngle = Math.atan2(dy, dx);

            switch (enemy.enemyState) {
                case EnemyState.PATROL:
                    this.enemyPatrol(enemy, delta);
                    break;
                case EnemyState.CHASE:
                    this.enemyChase(enemy, targetAngle, distance);
                    break;
                case EnemyState.ATTACK:
                    this.enemyAttack(enemy, targetAngle, distance, time);
                    break;
                case EnemyState.FLEE:
                    this.enemyFlee(enemy, targetAngle);
                    break;
            }

            enemy.healthBar.setPosition(enemy.x, enemy.y - enemy.displayWidth / 2 - 15);
            enemy.healthBar.setSize((enemy.health / enemy.maxHealth) * 50, 6);
        });
    }

    enemyPatrol(enemy, delta) {
        const patrolDx = enemy.patrolTarget.x - enemy.x;
        const patrolDy = enemy.patrolTarget.y - enemy.y;
        const patrolDist = Math.sqrt(patrolDx * patrolDx + patrolDy * patrolDy);

        if (patrolDist < 50) {
            enemy.patrolTarget = {
                x: enemy.x + Phaser.Math.Between(-300, 300),
                y: enemy.y + Phaser.Math.Between(-300, 300)
            };
        } else {
            const angle = Math.atan2(patrolDy, patrolDx);
            this.physics.velocityFromRotation(angle, enemy.speed * 0.5, enemy.body.velocity);
            enemy.setRotation(angle + Math.PI / 2);
        }
    }

    enemyChase(enemy, targetAngle, distance) {
        this.physics.velocityFromRotation(targetAngle, enemy.speed, enemy.body.velocity);
        enemy.setRotation(targetAngle + Math.PI / 2);
    }

    enemyAttack(enemy, targetAngle, distance, time) {
        if (distance > 150) {
            this.physics.velocityFromRotation(targetAngle, enemy.speed, enemy.body.velocity);
        } else {
            enemy.body.velocity.scale(0.95);
        }

        enemy.setRotation(targetAngle + Math.PI / 2);

        if (enemy.attackCooldown <= 0) {
            if (enemy.enemyType === 'boss') {
                enemy.attackPattern = (enemy.attackPattern + 1) % 3;
                if (enemy.attackPattern === 0) {
                    for (let i = 0; i < 8; i++) {
                        const angle = (i * Math.PI) / 4;
                        this.enemyFireBullet(enemy, angle);
                    }
                } else if (enemy.attackPattern === 1) {
                    this.enemyFireBullet(enemy, targetAngle);
                    this.enemyFireBullet(enemy, targetAngle + 0.2);
                    this.enemyFireBullet(enemy, targetAngle - 0.2);
                } else {
                    for (let i = 0; i < 3; i++) {
                        this.enemyFireBullet(enemy, targetAngle + i * 0.3 - 0.3);
                    }
                }
                enemy.attackCooldown = 1000;
            } else {
                this.enemyFireBullet(enemy, targetAngle);
                enemy.attackCooldown = enemy.enemyType === 'fighter' ? 1500 : 1000;
            }
        }

        enemy.attackCooldown -= 16;
    }

    enemyFlee(enemy, targetAngle) {
        const fleeAngle = targetAngle + Math.PI;
        this.physics.velocityFromRotation(fleeAngle, enemy.speed * 1.2, enemy.body.velocity);
        enemy.setRotation(fleeAngle + Math.PI / 2);
    }

    enemyFireBullet(enemy, angle) {
        const velocity = new Phaser.Math.Vector2();
        this.physics.velocityFromRotation(angle, 300, velocity);
        const bullet = this.enemyBullets.create(enemy.x, enemy.y, 'enemyBullet');
        bullet.setVelocity(velocity.x, velocity.y);
        bullet.setRotation(angle);
        bullet.damage = enemy.damage;
        bullet.setCircle(4);
    }

    updateResources(time, delta) {
        this.resources.getChildren().forEach(resource => {
            if (!resource.active) return;
            resource.bobOffset += 0.05;
            resource.y += Math.sin(resource.bobOffset) * 0.5;
        });
    }

    updateStarfield() {
        this.stars.forEach(star => {
            const parallax = 0.1 + star.layer * 0.1;
            star.x = star.baseX - (this.player.x - SCREEN_WIDTH / 2) * parallax;
            star.y = star.baseY - (this.player.y - SCREEN_HEIGHT / 2) * parallax;
            
            while (star.x < 0) star.x += SCREEN_WIDTH;
            while (star.x > SCREEN_WIDTH) star.x -= SCREEN_WIDTH;
            while (star.y < 0) star.y += SCREEN_HEIGHT;
            while (star.y > SCREEN_HEIGHT) star.y -= SCREEN_HEIGHT;
        });
    }

    bulletHitEnemy(bullet, enemy) {
        bullet.destroy();
        enemy.health -= bullet.damage;

        if (enemy.health <= 0) {
            this.score += enemy.scoreValue;
            this.explosionEmitter.setPosition(enemy.x, enemy.y);
            this.explosionEmitter.explode(30);
            enemy.healthBar.destroy();
            enemy.destroy();

            for (let i = 0; i < 3; i++) {
                this.spawnResource(
                    enemy.x + Phaser.Math.Between(-30, 30),
                    enemy.y + Phaser.Math.Between(-30, 30)
                );
            }
        }
    }

    enemyBulletHitPlayer(player, bullet) {
        if (player.invincibleTime > 0) return;

        bullet.destroy();
        this.playerTakeDamage(bullet.damage);
    }

    playerHitAsteroid(player, asteroid) {
        if (player.invincibleTime > 0) return;

        this.playerTakeDamage(10);
        player.body.velocity.scale(-0.5);
    }

    playerHitEnemy(player, enemy) {
        if (player.invincibleTime > 0) return;

        this.playerTakeDamage(enemy.damage);
    }

    playerCollectResource(player, resource) {
        this.totalResources += resource.value;

        if (resource.resourceType === ResourceType.ORE) {
            this.score += resource.value;
        } else if (resource.resourceType === ResourceType.FUEL) {
            player.fuel = Math.min(player.maxFuel, player.fuel + resource.value);
        } else {
            player.energy = Math.min(player.maxEnergy, player.energy + resource.value);
        }

        resource.destroy();
    }

    playerTakeDamage(damage) {
        if (this.player.shield > 0) {
            const shieldDamage = Math.min(this.player.shield, damage);
            this.player.shield -= shieldDamage;
            damage -= shieldDamage;
            this.player.shieldFlashTime = 200;
        }

        if (damage > 0) {
            this.player.health -= damage;
        }

        this.player.invincibleTime = 500;

        if (this.player.health <= 0) {
            this.gameOver();
        }
    }

    createUI() {
        this.healthBarBg = this.add.rectangle(120, 30, 200, 20, Colors.DARK_GRAY).setScrollFactor(0);
        this.healthBar = this.add.rectangle(120, 30, 200, 20, Colors.RED).setScrollFactor(0);
        this.healthText = this.add.text(25, 23, 'HP: 100/100', { fontSize: '16px', color: '#ffffff' }).setScrollFactor(0);

        this.shieldBarBg = this.add.rectangle(120, 55, 200, 15, Colors.DARK_GRAY).setScrollFactor(0);
        this.shieldBar = this.add.rectangle(120, 55, 200, 15, Colors.CYAN).setScrollFactor(0);

        this.scoreText = this.add.text(SCREEN_WIDTH / 2, 20, 'Score: 0', { fontSize: '24px', color: '#ffffff' }).setOrigin(0.5).setScrollFactor(0);
        this.resourceText = this.add.text(SCREEN_WIDTH / 2, 50, 'Resources: 0/1000', { fontSize: '20px', color: '#ffff00' }).setOrigin(0.5).setScrollFactor(0);

        this.fuelText = this.add.text(SCREEN_WIDTH - 120, 20, 'Fuel: 100', { fontSize: '16px', color: '#ffff00' }).setScrollFactor(0);
        this.energyText = this.add.text(SCREEN_WIDTH - 120, 45, 'Energy: 100', { fontSize: '16px', color: '#00ffff' }).setScrollFactor(0);

        const minimapSize = 150;
        this.minimapBg = this.add.rectangle(
            SCREEN_WIDTH - minimapSize / 2 - 20,
            SCREEN_HEIGHT - minimapSize / 2 - 20,
            minimapSize,
            minimapSize,
            0x142832
        ).setScrollFactor(0);
        this.minimapBg.setStrokeStyle(2, Colors.WHITE);
    }

    updateUI() {
        this.healthBar.setSize((this.player.health / this.player.maxHealth) * 200, 20);
        this.healthText.setText(`HP: ${Math.floor(this.player.health)}/${this.player.maxHealth}`);

        this.shieldBar.setSize((this.player.shield / this.player.maxShield) * 200, 15);

        this.scoreText.setText(`Score: ${this.score}`);
        this.resourceText.setText(`Resources: ${this.totalResources}/1000`);

        this.fuelText.setText(`Fuel: ${Math.floor(this.player.fuel)}`);
        this.energyText.setText(`Energy: ${Math.floor(this.player.energy)}`);
    }

    checkWinCondition() {
        if (this.totalResources >= 1000) {
            const bossesAlive = this.enemies.getChildren().some(e => e.enemyType === 'boss' && e.active);
            if (!bossesAlive) {
                this.victory();
            }
        }
    }

    pauseGame() {
        this.gameState = GameState.PAUSED;
        this.physics.pause();

        this.pauseOverlay = this.add.rectangle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT, 0x000000, 0.7).setScrollFactor(0);
        this.pauseText = this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50, 'PAUSED', { fontSize: '64px', color: '#ffffff' }).setOrigin(0.5).setScrollFactor(0);
        this.resumeText = this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50, 'Press ESC to Resume', { fontSize: '24px', color: '#808080' }).setOrigin(0.5).setScrollFactor(0);
    }

    resumeGame() {
        this.gameState = GameState.PLAYING;
        this.physics.resume();
        this.pauseOverlay.destroy();
        this.pauseText.destroy();
        this.resumeText.destroy();
    }

    gameOver() {
        this.gameState = GameState.GAME_OVER;
        this.physics.pause();

        this.add.rectangle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT, 0x000000, 0.8).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 100, 'GAME OVER', { fontSize: '72px', color: '#ff0000' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, `Final Score: ${this.score}`, { fontSize: '32px', color: '#ffffff' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50, `Resources Collected: ${this.totalResources}`, { fontSize: '24px', color: '#ffff00' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 120, 'Press ENTER to Return to Menu', { fontSize: '24px', color: '#808080' }).setOrigin(0.5).setScrollFactor(0);
    }

    victory() {
        this.gameState = GameState.VICTORY;
        this.physics.pause();

        this.add.rectangle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT, 0x000000, 0.8).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 100, 'VICTORY!', { fontSize: '72px', color: '#00ff00' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 30, 'You have explored the unknown frontier!', { fontSize: '28px', color: '#00ffff' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 30, `Final Score: ${this.score}`, { fontSize: '32px', color: '#ffffff' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 80, `Resources Collected: ${this.totalResources}`, { fontSize: '24px', color: '#ffff00' }).setOrigin(0.5).setScrollFactor(0);
        this.add.text(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 140, 'Press ENTER to Return to Menu', { fontSize: '24px', color: '#808080' }).setOrigin(0.5).setScrollFactor(0);
    }
}

const config = {
    type: Phaser.AUTO,
    width: SCREEN_WIDTH,
    height: SCREEN_HEIGHT,
    parent: 'game-container',
    physics: {
        default: 'arcade',
        arcade: {
            debug: false
        }
    },
    scene: [BootScene, MenuScene, GameScene]
};

const game = new Phaser.Game(config);
