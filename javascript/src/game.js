const GameState = {
    MENU: 'menu',
    PLAYING: 'playing',
    PAUSED: 'paused',
    GAME_OVER: 'game_over',
    VICTORY: 'victory'
};

const ShipState = {
    NORMAL: 'normal',
    BOOSTING: 'boosting',
    BRAKING: 'braking',
    ATTACKING: 'attacking'
};

const EnemyState = {
    PATROL: 'patrol',
    CHASE: 'chase',
    ATTACK: 'attack',
    FLEE: 'flee'
};

class SpaceExplorerGame {
    constructor() {
        this.canvas = document.getElementById('game-canvas');
        if (!this.canvas) {
            console.error('Canvas element not found!');
            throw new Error('Canvas element not found');
        }
        
        this.ctx = this.canvas.getContext('2d');
        if (!this.ctx) {
            console.error('Failed to get 2D context!');
            throw new Error('Failed to get 2D context');
        }
        
        this.width = 1200;
        this.height = 800;
        this.canvas.width = this.width;
        this.canvas.height = this.height;
        
        console.log('Canvas initialized:', this.width, 'x', this.height);
        
        this.gameState = GameState.MENU;
        this.currentGalaxy = 1;
        this.score = 0;
        this.resources = 0;
        this.resourcesNeeded = 1000;
        
        this.player = null;
        this.enemies = [];
        this.bullets = [];
        this.enemyBullets = [];
        this.resources_items = [];
        this.particles = [];
        this.stars = [];
        
        this.keys = {};
        this.lastShot = 0;
        this.shootCooldown = 200;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.createStars();
        this.render();
        this.gameLoop();
        console.log('Game initialized and rendering started');
    }
    
    setupEventListeners() {
        console.log('Setting up event listeners...');
        
        window.addEventListener('keydown', (e) => {
            this.keys[e.code] = true;
            if (e.code === 'Escape' && this.gameState === GameState.PLAYING) {
                this.pauseGame();
            }
            if (e.code === 'Digit1') {
                this.switchWeapon(1);
            }
            if (e.code === 'Digit2') {
                this.switchWeapon(2);
            }
        });
        
        window.addEventListener('keyup', (e) => {
            this.keys[e.code] = false;
        });
        
        const startBtn = document.getElementById('start-button');
        if (startBtn) {
            startBtn.addEventListener('click', () => this.startGame());
            console.log('Start button listener added');
        } else {
            console.error('Start button not found!');
        }
        
        const resumeBtn = document.getElementById('resume-button');
        if (resumeBtn) resumeBtn.addEventListener('click', () => this.resumeGame());
        
        const restartBtn = document.getElementById('restart-button');
        if (restartBtn) restartBtn.addEventListener('click', () => this.restartGame());
        
        const retryBtn = document.getElementById('retry-button');
        if (retryBtn) retryBtn.addEventListener('click', () => this.restartGame());
        
        const playAgainBtn = document.getElementById('play-again-button');
        if (playAgainBtn) playAgainBtn.addEventListener('click', () => this.restartGame());
        
        const weapon1 = document.getElementById('weapon-1');
        if (weapon1) weapon1.addEventListener('click', () => this.switchWeapon(1));
        
        const weapon2 = document.getElementById('weapon-2');
        if (weapon2) weapon2.addEventListener('click', () => this.switchWeapon(2));
    }
    
    createStars() {
        this.stars = [];
        for (let i = 0; i < 200; i++) {
            this.stars.push({
                x: Math.random() * this.width,
                y: Math.random() * this.height,
                size: Math.random() * 2 + 0.5,
                speed: Math.random() * 0.5 + 0.1,
                brightness: Math.random()
            });
        }
    }
    
    startGame() {
        console.log('Starting game...');
        this.gameState = GameState.PLAYING;
        this.currentGalaxy = 1;
        this.score = 0;
        this.resources = 0;
        this.initLevel();
        
        const startMenu = document.getElementById('start-menu');
        if (startMenu) {
            startMenu.classList.add('hidden');
            console.log('Start menu hidden');
        } else {
            console.error('Start menu element not found!');
        }
    }
    
    initLevel() {
        this.player = {
            x: this.width / 2,
            y: this.height / 2,
            width: 40,
            height: 50,
            speed: 5,
            baseSpeed: 5,
            boostSpeed: 7.5,
            brakeSpeed: 1.5,
            angle: -Math.PI / 2,
            health: 100,
            maxHealth: 100,
            shield: 100,
            maxShield: 100,
            fuel: 100,
            maxFuel: 100,
            currentWeapon: 1,
            state: ShipState.NORMAL,
            invincible: false,
            invincibleTime: 0
        };
        
        this.enemies = [];
        this.bullets = [];
        this.enemyBullets = [];
        this.resources_items = [];
        this.particles = [];
        
        this.spawnEnemies();
        this.spawnResources();
    }
    
    spawnEnemies() {
        const enemyCount = 5 + this.currentGalaxy * 2;
        for (let i = 0; i < enemyCount; i++) {
            this.spawnEnemy();
        }
        
        if (this.enemies.filter(e => e.type === 'boss').length === 0 && this.currentGalaxy >= 1) {
            this.spawnBoss();
        }
    }
    
    spawnEnemy() {
        const types = ['scout', 'fighter'];
        const type = types[Math.floor(Math.random() * types.length)];
        
        const enemy = {
            x: Math.random() * this.width,
            y: Math.random() * this.height,
            type: type,
            state: EnemyState.PATROL,
            angle: Math.random() * Math.PI * 2,
            patrolAngle: Math.random() * Math.PI * 2,
            patrolTimer: 0,
            shootTimer: 0,
            ...this.getEnemyStats(type)
        };
        
        const dist = Math.hypot(enemy.x - this.player.x, enemy.y - this.player.y);
        if (dist < 200) {
            enemy.x = (enemy.x + this.width / 2) % this.width;
            enemy.y = (enemy.y + this.height / 2) % this.height;
        }
        
        this.enemies.push(enemy);
    }
    
    spawnBoss() {
        const boss = {
            x: this.width / 2,
            y: 100,
            type: 'boss',
            state: EnemyState.PATROL,
            angle: Math.PI / 2,
            patrolAngle: 0,
            patrolTimer: 0,
            shootTimer: 0,
            attackPattern: 0,
            ...this.getEnemyStats('boss')
        };
        this.enemies.push(boss);
    }
    
    getEnemyStats(type) {
        switch(type) {
            case 'scout':
                return {
                    width: 25,
                    height: 30,
                    speed: 4,
                    health: 30,
                    maxHealth: 30,
                    damage: 10,
                    shootCooldown: 1500,
                    score: 100
                };
            case 'fighter':
                return {
                    width: 35,
                    height: 40,
                    speed: 2.5,
                    health: 60,
                    maxHealth: 60,
                    damage: 20,
                    shootCooldown: 1000,
                    score: 200
                };
            case 'boss':
                return {
                    width: 80,
                    height: 100,
                    speed: 1.5,
                    health: 500 * this.currentGalaxy,
                    maxHealth: 500 * this.currentGalaxy,
                    damage: 30,
                    shootCooldown: 500,
                    score: 1000
                };
            default:
                return {};
        }
    }
    
    spawnResources() {
        const resourceCount = 10 + this.currentGalaxy * 3;
        for (let i = 0; i < resourceCount; i++) {
            const types = ['ore', 'fuel', 'energy'];
            const type = types[Math.floor(Math.random() * types.length)];
            
            this.resources_items.push({
                x: Math.random() * this.width,
                y: Math.random() * this.height,
                type: type,
                radius: 15,
                value: type === 'ore' ? 50 : type === 'fuel' ? 20 : 30,
                rotation: 0,
                rotationSpeed: Math.random() * 0.02 + 0.01
            });
        }
    }
    
    switchWeapon(weaponNum) {
        this.player.currentWeapon = weaponNum;
        document.querySelectorAll('.weapon-slot').forEach((slot, i) => {
            slot.classList.toggle('active', i + 1 === weaponNum);
        });
    }
    
    update(deltaTime) {
        if (this.gameState !== GameState.PLAYING) return;
        
        this.updatePlayer(deltaTime);
        this.updateEnemies(deltaTime);
        this.updateBullets(deltaTime);
        this.updateResources(deltaTime);
        this.updateParticles(deltaTime);
        this.updateStars(deltaTime);
        this.checkCollisions();
        this.updateUI();
        this.checkWinCondition();
    }
    
    updatePlayer(deltaTime) {
        let moveX = 0;
        let moveY = 0;
        
        if (this.keys['ArrowUp'] || this.keys['KeyW']) moveY -= 1;
        if (this.keys['ArrowDown'] || this.keys['KeyS']) moveY += 1;
        if (this.keys['ArrowLeft'] || this.keys['KeyA']) moveX -= 1;
        if (this.keys['ArrowRight'] || this.keys['KeyD']) moveX += 1;
        
        if (this.keys['ShiftLeft'] || this.keys['ShiftRight']) {
            if (this.player.fuel > 0) {
                this.player.state = ShipState.BOOSTING;
                this.player.fuel -= 0.1;
                this.player.speed = this.player.boostSpeed;
            } else {
                this.player.state = ShipState.NORMAL;
                this.player.speed = this.player.baseSpeed;
            }
        } else if (this.keys['ControlLeft'] || this.keys['ControlRight']) {
            this.player.state = ShipState.BRAKING;
            this.player.speed = this.player.brakeSpeed;
        } else {
            this.player.state = ShipState.NORMAL;
            this.player.speed = this.player.baseSpeed;
        }
        
        if (this.player.state === ShipState.NORMAL && this.player.fuel < this.player.maxFuel) {
            this.player.fuel += 0.05;
        }
        
        if (moveX !== 0 || moveY !== 0) {
            const length = Math.hypot(moveX, moveY);
            this.player.x += (moveX / length) * this.player.speed;
            this.player.y += (moveY / length) * this.player.speed;
            this.player.angle = Math.atan2(moveY, moveX);
            
            if (Math.random() > 0.5) {
                this.createThrusterParticle();
            }
        }
        
        this.player.x = Math.max(this.player.width / 2, Math.min(this.width - this.player.width / 2, this.player.x));
        this.player.y = Math.max(this.player.height / 2, Math.min(this.height - this.player.height / 2, this.player.y));
        
        if (this.keys['Space']) {
            this.playerShoot();
        }
        
        if (this.player.invincible) {
            this.player.invincibleTime -= deltaTime;
            if (this.player.invincibleTime <= 0) {
                this.player.invincible = false;
            }
        }
    }
    
    playerShoot() {
        const now = Date.now();
        if (now - this.lastShot < this.shootCooldown) return;
        if (this.player.fuel < 5) return;
        
        this.lastShot = now;
        this.player.fuel -= 5;
        
        const bulletSpeed = 12;
        const offset = 25;
        
        if (this.player.currentWeapon === 1) {
            this.bullets.push({
                x: this.player.x + Math.cos(this.player.angle) * offset,
                y: this.player.y + Math.sin(this.player.angle) * offset,
                vx: Math.cos(this.player.angle) * bulletSpeed,
                vy: Math.sin(this.player.angle) * bulletSpeed,
                damage: 20,
                width: 4,
                height: 15,
                color: '#00ffff',
                type: 'laser'
            });
        } else {
            this.bullets.push({
                x: this.player.x + Math.cos(this.player.angle) * offset,
                y: this.player.y + Math.sin(this.player.angle) * offset,
                vx: Math.cos(this.player.angle) * bulletSpeed * 0.8,
                vy: Math.sin(this.player.angle) * bulletSpeed * 0.8,
                damage: 50,
                width: 8,
                height: 12,
                color: '#ff6600',
                type: 'missile'
            });
        }
    }
    
    createThrusterParticle() {
        const angle = this.player.angle + Math.PI + (Math.random() - 0.5) * 0.5;
        this.particles.push({
            x: this.player.x - Math.cos(this.player.angle) * 20,
            y: this.player.y - Math.sin(this.player.angle) * 20,
            vx: Math.cos(angle) * (Math.random() * 3 + 2),
            vy: Math.sin(angle) * (Math.random() * 3 + 2),
            life: 1,
            decay: 0.02 + Math.random() * 0.02,
            size: Math.random() * 4 + 2,
            color: this.player.state === ShipState.BOOSTING ? '#ff6600' : '#ffcc00'
        });
    }
    
    updateEnemies(deltaTime) {
        this.enemies.forEach(enemy => {
            const distToPlayer = Math.hypot(enemy.x - this.player.x, enemy.y - this.player.y);
            const angleToPlayer = Math.atan2(this.player.y - enemy.y, this.player.x - enemy.x);
            
            if (enemy.health < enemy.maxHealth * 0.2 && enemy.type !== 'boss') {
                enemy.state = EnemyState.FLEE;
            } else if (distToPlayer < 400) {
                enemy.state = distToPlayer < 250 ? EnemyState.ATTACK : EnemyState.CHASE;
            } else {
                enemy.state = EnemyState.PATROL;
            }
            
            switch(enemy.state) {
                case EnemyState.PATROL:
                    enemy.patrolTimer += deltaTime;
                    if (enemy.patrolTimer > 2000) {
                        enemy.patrolAngle += (Math.random() - 0.5) * Math.PI;
                        enemy.patrolTimer = 0;
                    }
                    enemy.x += Math.cos(enemy.patrolAngle) * enemy.speed * 0.5;
                    enemy.y += Math.sin(enemy.patrolAngle) * enemy.speed * 0.5;
                    enemy.angle = enemy.patrolAngle;
                    break;
                    
                case EnemyState.CHASE:
                    enemy.angle = angleToPlayer;
                    enemy.x += Math.cos(angleToPlayer) * enemy.speed;
                    enemy.y += Math.sin(angleToPlayer) * enemy.speed;
                    break;
                    
                case EnemyState.ATTACK:
                    enemy.angle = angleToPlayer;
                    enemy.x += Math.cos(angleToPlayer) * enemy.speed * 0.3;
                    enemy.y += Math.sin(angleToPlayer) * enemy.speed * 0.3;
                    
                    enemy.shootTimer += deltaTime;
                    if (enemy.shootTimer >= enemy.shootCooldown) {
                        this.enemyShoot(enemy);
                        enemy.shootTimer = 0;
                    }
                    break;
                    
                case EnemyState.FLEE:
                    const fleeAngle = angleToPlayer + Math.PI;
                    enemy.x += Math.cos(fleeAngle) * enemy.speed * 1.5;
                    enemy.y += Math.sin(fleeAngle) * enemy.speed * 1.5;
                    break;
            }
            
            enemy.x = Math.max(enemy.width / 2, Math.min(this.width - enemy.width / 2, enemy.x));
            enemy.y = Math.max(enemy.height / 2, Math.min(this.height - enemy.height / 2, enemy.y));
        });
        
        this.enemies = this.enemies.filter(e => e.health > 0);
        
        if (this.enemies.length < 3 && Math.random() < 0.01) {
            this.spawnEnemy();
        }
    }
    
    enemyShoot(enemy) {
        const bulletSpeed = enemy.type === 'boss' ? 8 : 6;
        const bulletCount = enemy.type === 'boss' ? 3 : 1;
        
        for (let i = 0; i < bulletCount; i++) {
            const spread = enemy.type === 'boss' ? (i - 1) * 0.2 : 0;
            const angle = enemy.angle + spread;
            
            this.enemyBullets.push({
                x: enemy.x + Math.cos(angle) * (enemy.width / 2 + 10),
                y: enemy.y + Math.sin(angle) * (enemy.height / 2 + 10),
                vx: Math.cos(angle) * bulletSpeed,
                vy: Math.sin(angle) * bulletSpeed,
                damage: enemy.damage,
                radius: enemy.type === 'boss' ? 6 : 4,
                color: enemy.type === 'boss' ? '#ff0000' : '#ff3333'
            });
        }
    }
    
    updateBullets(deltaTime) {
        this.bullets = this.bullets.filter(bullet => {
            bullet.x += bullet.vx;
            bullet.y += bullet.vy;
            
            if (bullet.type === 'missile' && Math.random() > 0.7) {
                this.particles.push({
                    x: bullet.x,
                    y: bullet.y,
                    vx: (Math.random() - 0.5) * 2,
                    vy: (Math.random() - 0.5) * 2,
                    life: 1,
                    decay: 0.1,
                    size: Math.random() * 3 + 1,
                    color: '#ff9900'
                });
            }
            
            return bullet.x > 0 && bullet.x < this.width && 
                   bullet.y > 0 && bullet.y < this.height;
        });
        
        this.enemyBullets = this.enemyBullets.filter(bullet => {
            bullet.x += bullet.vx;
            bullet.y += bullet.vy;
            
            return bullet.x > 0 && bullet.x < this.width && 
                   bullet.y > 0 && bullet.y < this.height;
        });
    }
    
    updateResources(deltaTime) {
        this.resources_items.forEach(resource => {
            resource.rotation += resource.rotationSpeed;
        });
    }
    
    updateParticles(deltaTime) {
        this.particles = this.particles.filter(particle => {
            particle.x += particle.vx;
            particle.y += particle.vy;
            particle.life -= particle.decay;
            particle.vx *= 0.98;
            particle.vy *= 0.98;
            return particle.life > 0;
        });
    }
    
    updateStars(deltaTime) {
        this.stars.forEach(star => {
            star.y += star.speed;
            if (star.y > this.height) {
                star.y = 0;
                star.x = Math.random() * this.width;
            }
        });
    }
    
    checkCollisions() {
        this.bullets.forEach((bullet, bIndex) => {
            this.enemies.forEach(enemy => {
                if (this.checkCollision(bullet, enemy)) {
                    enemy.health -= bullet.damage;
                    this.bullets.splice(bIndex, 1);
                    
                    this.createExplosion(bullet.x, bullet.y, '#00ffff', 10);
                    
                    if (enemy.health <= 0) {
                        this.score += enemy.score;
                        this.createExplosion(enemy.x, enemy.y, '#ff6600', 30);
                        
                        if (Math.random() > 0.5) {
                            this.resources_items.push({
                                x: enemy.x,
                                y: enemy.y,
                                type: 'ore',
                                radius: 15,
                                value: 30,
                                rotation: 0,
                                rotationSpeed: 0.02
                            });
                        }
                    }
                }
            });
        });
        
        if (!this.player.invincible) {
            this.enemyBullets.forEach((bullet, bIndex) => {
                if (this.checkCircleCollision(bullet, this.player)) {
                    this.enemyBullets.splice(bIndex, 1);
                    this.damagePlayer(bullet.damage);
                    this.createExplosion(bullet.x, bullet.y, '#ff0000', 10);
                }
            });
        }
        
        if (!this.player.invincible) {
            this.enemies.forEach(enemy => {
                if (this.checkCollision(this.player, enemy)) {
                    this.damagePlayer(20);
                    enemy.health -= 30;
                    this.createExplosion(
                        (this.player.x + enemy.x) / 2,
                        (this.player.y + enemy.y) / 2,
                        '#ffff00',
                        20
                    );
                }
            });
        }
        
        this.resources_items = this.resources_items.filter(resource => {
            if (this.checkCircleCollision(resource, this.player)) {
                if (resource.type === 'ore') {
                    this.resources += resource.value;
                } else if (resource.type === 'fuel') {
                    this.player.fuel = Math.min(this.player.maxFuel, this.player.fuel + resource.value);
                } else if (resource.type === 'energy') {
                    this.player.shield = Math.min(this.player.maxShield, this.player.shield + resource.value);
                }
                this.score += 10;
                return false;
            }
            return true;
        });
    }
    
    checkCollision(obj1, obj2) {
        return obj1.x < obj2.x + obj2.width / 2 &&
               obj1.x + obj1.width > obj2.x - obj2.width / 2 &&
               obj1.y < obj2.y + obj2.height / 2 &&
               obj1.y + obj1.height > obj2.y - obj2.height / 2;
    }
    
    checkCircleCollision(circle, rect) {
        const closestX = Math.max(rect.x - rect.width / 2, Math.min(circle.x, rect.x + rect.width / 2));
        const closestY = Math.max(rect.y - rect.height / 2, Math.min(circle.y, rect.y + rect.height / 2));
        const distance = Math.hypot(circle.x - closestX, circle.y - closestY);
        return distance < (circle.radius || 10);
    }
    
    damagePlayer(damage) {
        if (this.player.shield > 0) {
            const shieldDamage = Math.min(this.player.shield, damage);
            this.player.shield -= shieldDamage;
            damage -= shieldDamage;
        }
        
        this.player.health -= damage;
        this.player.invincible = true;
        this.player.invincibleTime = 1000;
        
        if (this.player.health <= 0) {
            this.gameOver();
        }
    }
    
    createExplosion(x, y, color, count) {
        for (let i = 0; i < count; i++) {
            const angle = Math.random() * Math.PI * 2;
            const speed = Math.random() * 5 + 2;
            this.particles.push({
                x: x,
                y: y,
                vx: Math.cos(angle) * speed,
                vy: Math.sin(angle) * speed,
                life: 1,
                decay: 0.02 + Math.random() * 0.02,
                size: Math.random() * 5 + 2,
                color: color
            });
        }
    }
    
    updateUI() {
        document.getElementById('score').textContent = this.score;
        document.getElementById('resources').textContent = this.resources;
        document.getElementById('galaxy').textContent = this.currentGalaxy;
        document.getElementById('fuel').textContent = Math.round(this.player.fuel);
        
        document.getElementById('health-bar').style.width = `${(this.player.health / this.player.maxHealth) * 100}%`;
        document.getElementById('shield-bar').style.width = `${(this.player.shield / this.player.maxShield) * 100}%`;
        document.getElementById('fuel-bar').style.width = `${(this.player.fuel / this.player.maxFuel) * 100}%`;
        
        this.updateMinimap();
    }
    
    updateMinimap() {
        const minimap = document.getElementById('minimap');
        const minimapWidth = minimap.offsetWidth;
        const minimapHeight = minimap.offsetHeight;
        
        const playerDot = document.getElementById('minimap-player');
        playerDot.style.left = `${(this.player.x / this.width) * minimapWidth}px`;
        playerDot.style.top = `${(this.player.y / this.height) * minimapHeight}px`;
        
        minimap.querySelectorAll('.minimap-enemy, .minimap-resource').forEach(el => el.remove());
        
        this.enemies.forEach(enemy => {
            const dot = document.createElement('div');
            dot.className = 'minimap-enemy';
            dot.style.left = `${(enemy.x / this.width) * minimapWidth}px`;
            dot.style.top = `${(enemy.y / this.height) * minimapHeight}px`;
            if (enemy.type === 'boss') {
                dot.style.width = '8px';
                dot.style.height = '8px';
            }
            minimap.appendChild(dot);
        });
        
        this.resources_items.forEach(resource => {
            const dot = document.createElement('div');
            dot.className = 'minimap-resource';
            dot.style.left = `${(resource.x / this.width) * minimapWidth}px`;
            dot.style.top = `${(resource.y / this.height) * minimapHeight}px`;
            minimap.appendChild(dot);
        });
    }
    
    checkWinCondition() {
        if (this.resources >= this.resourcesNeeded) {
            const bossDefeated = !this.enemies.some(e => e.type === 'boss');
            if (bossDefeated) {
                if (this.currentGalaxy < 3) {
                    this.currentGalaxy++;
                    this.resources = 0;
                    this.initLevel();
                } else {
                    this.victory();
                }
            }
        }
    }
    
    pauseGame() {
        this.gameState = GameState.PAUSED;
        document.getElementById('pause-menu').classList.remove('hidden');
    }
    
    resumeGame() {
        this.gameState = GameState.PLAYING;
        document.getElementById('pause-menu').classList.add('hidden');
    }
    
    restartGame() {
        document.getElementById('pause-menu').classList.add('hidden');
        document.getElementById('game-over-menu').classList.add('hidden');
        document.getElementById('victory-menu').classList.add('hidden');
        this.startGame();
    }
    
    gameOver() {
        this.gameState = GameState.GAME_OVER;
        document.getElementById('final-score').textContent = this.score;
        document.getElementById('game-over-menu').classList.remove('hidden');
    }
    
    victory() {
        this.gameState = GameState.VICTORY;
        document.getElementById('victory-score').textContent = this.score;
        document.getElementById('victory-menu').classList.remove('hidden');
    }
    
    render() {
        this.ctx.fillStyle = '#000022';
        this.ctx.fillRect(0, 0, this.width, this.height);
        
        this.ctx.strokeStyle = '#ff0000';
        this.ctx.lineWidth = 5;
        this.ctx.strokeRect(10, 10, this.width - 20, this.height - 20);
        
        this.ctx.fillStyle = '#00ff00';
        this.ctx.font = 'bold 24px Arial';
        this.ctx.fillText('CANVAS RENDERING ACTIVE', 50, 50);
        
        this.renderStars();
        
        if (this.gameState === GameState.MENU) {
            this.renderMenuBackground();
        } else if (this.gameState === GameState.PLAYING || this.gameState === GameState.PAUSED) {
            this.renderResources();
            this.renderBullets();
            this.renderEnemies();
            this.renderPlayer();
            this.renderParticles();
        }
    }
    
    renderMenuBackground() {
        this.ctx.fillStyle = 'rgba(0, 0, 20, 0.8)';
        this.ctx.fillRect(0, 0, this.width, this.height);
        
        this.ctx.fillStyle = '#00ffff';
        this.ctx.font = 'bold 48px Arial';
        this.ctx.textAlign = 'center';
        this.ctx.fillText('SPACE EXPLORER', this.width / 2, this.height / 3);
        
        this.ctx.fillStyle = '#ffffff';
        this.ctx.font = '18px Arial';
        this.ctx.fillText('探索未知星系！', this.width / 2, this.height / 2);
        
        this.ctx.fillStyle = '#666666';
        this.ctx.font = '14px Arial';
        this.ctx.fillText('点击"START GAME"开始游戏', this.width / 2, this.height / 2 + 50);
    }
    
    renderStars() {
        this.stars.forEach(star => {
            const alpha = 0.3 + star.brightness * 0.7;
            this.ctx.fillStyle = `rgba(255, 255, 255, ${alpha})`;
            this.ctx.beginPath();
            this.ctx.arc(star.x, star.y, star.size, 0, Math.PI * 2);
            this.ctx.fill();
        });
    }
    
    renderPlayer() {
        if (!this.player) return;
        
        this.ctx.save();
        this.ctx.translate(this.player.x, this.player.y);
        this.ctx.rotate(this.player.angle + Math.PI / 2);
        
        if (this.player.invincible && Math.floor(Date.now() / 100) % 2 === 0) {
            this.ctx.globalAlpha = 0.5;
        }
        
        this.ctx.fillStyle = '#3366ff';
        this.ctx.beginPath();
        this.ctx.moveTo(0, -this.player.height / 2);
        this.ctx.lineTo(-this.player.width / 2, this.player.height / 2);
        this.ctx.lineTo(this.player.width / 2, this.player.height / 2);
        this.ctx.closePath();
        this.ctx.fill();
        
        this.ctx.fillStyle = '#6699ff';
        this.ctx.beginPath();
        this.ctx.moveTo(0, -this.player.height / 2 + 10);
        this.ctx.lineTo(-this.player.width / 3, this.player.height / 4);
        this.ctx.lineTo(this.player.width / 3, this.player.height / 4);
        this.ctx.closePath();
        this.ctx.fill();
        
        this.ctx.fillStyle = '#00ffff';
        this.ctx.beginPath();
        this.ctx.ellipse(0, -5, 8, 12, 0, 0, Math.PI * 2);
        this.ctx.fill();
        
        if (this.player.shield > 0) {
            this.ctx.strokeStyle = `rgba(0, 255, 255, ${this.player.shield / this.player.maxShield * 0.5})`;
            this.ctx.lineWidth = 3;
            this.ctx.beginPath();
            this.ctx.arc(0, 0, this.player.width / 2 + 10, 0, Math.PI * 2);
            this.ctx.stroke();
        }
        
        this.ctx.restore();
    }
    
    renderEnemies() {
        this.enemies.forEach(enemy => {
            this.ctx.save();
            this.ctx.translate(enemy.x, enemy.y);
            this.ctx.rotate(enemy.angle + Math.PI / 2);
            
            if (enemy.type === 'scout') {
                this.ctx.fillStyle = '#ff3333';
                this.ctx.beginPath();
                this.ctx.moveTo(0, -enemy.height / 2);
                this.ctx.lineTo(-enemy.width / 2, enemy.height / 2);
                this.ctx.lineTo(enemy.width / 2, enemy.height / 2);
                this.ctx.closePath();
                this.ctx.fill();
            } else if (enemy.type === 'fighter') {
                this.ctx.fillStyle = '#ff6600';
                this.ctx.beginPath();
                this.ctx.moveTo(0, -enemy.height / 2);
                this.ctx.lineTo(-enemy.width / 2, 0);
                this.ctx.lineTo(-enemy.width / 3, enemy.height / 2);
                this.ctx.lineTo(enemy.width / 3, enemy.height / 2);
                this.ctx.lineTo(enemy.width / 2, 0);
                this.ctx.closePath();
                this.ctx.fill();
            } else if (enemy.type === 'boss') {
                this.ctx.fillStyle = '#cc0000';
                this.ctx.beginPath();
                this.ctx.moveTo(0, -enemy.height / 2);
                this.ctx.lineTo(-enemy.width / 2, -enemy.height / 4);
                this.ctx.lineTo(-enemy.width / 2, enemy.height / 4);
                this.ctx.lineTo(-enemy.width / 3, enemy.height / 2);
                this.ctx.lineTo(enemy.width / 3, enemy.height / 2);
                this.ctx.lineTo(enemy.width / 2, enemy.height / 4);
                this.ctx.lineTo(enemy.width / 2, -enemy.height / 4);
                this.ctx.closePath();
                this.ctx.fill();
                
                this.ctx.fillStyle = '#ff0000';
                this.ctx.beginPath();
                this.ctx.arc(0, 0, 20, 0, Math.PI * 2);
                this.ctx.fill();
            }
            
            this.ctx.restore();
            
            const healthPercent = enemy.health / enemy.maxHealth;
            this.ctx.fillStyle = '#333';
            this.ctx.fillRect(enemy.x - 25, enemy.y - enemy.height / 2 - 15, 50, 5);
            this.ctx.fillStyle = healthPercent > 0.5 ? '#00ff00' : healthPercent > 0.25 ? '#ffff00' : '#ff0000';
            this.ctx.fillRect(enemy.x - 25, enemy.y - enemy.height / 2 - 15, 50 * healthPercent, 5);
        });
    }
    
    renderBullets() {
        this.bullets.forEach(bullet => {
            this.ctx.save();
            this.ctx.translate(bullet.x, bullet.y);
            this.ctx.rotate(Math.atan2(bullet.vy, bullet.vx) + Math.PI / 2);
            
            if (bullet.type === 'laser') {
                this.ctx.fillStyle = bullet.color;
                this.ctx.shadowColor = bullet.color;
                this.ctx.shadowBlur = 10;
                this.ctx.fillRect(-bullet.width / 2, -bullet.height / 2, bullet.width, bullet.height);
            } else {
                this.ctx.fillStyle = bullet.color;
                this.ctx.beginPath();
                this.ctx.ellipse(0, 0, bullet.width / 2, bullet.height / 2, 0, 0, Math.PI * 2);
                this.ctx.fill();
            }
            
            this.ctx.restore();
        });
        
        this.enemyBullets.forEach(bullet => {
            this.ctx.fillStyle = bullet.color;
            this.ctx.shadowColor = bullet.color;
            this.ctx.shadowBlur = 10;
            this.ctx.beginPath();
            this.ctx.arc(bullet.x, bullet.y, bullet.radius, 0, Math.PI * 2);
            this.ctx.fill();
            this.ctx.shadowBlur = 0;
        });
    }
    
    renderResources() {
        this.resources_items.forEach(resource => {
            this.ctx.save();
            this.ctx.translate(resource.x, resource.y);
            this.ctx.rotate(resource.rotation);
            
            let color;
            switch(resource.type) {
                case 'ore': color = '#ffcc00'; break;
                case 'fuel': color = '#00ff00'; break;
                case 'energy': color = '#00ccff'; break;
            }
            
            this.ctx.fillStyle = color;
            this.ctx.shadowColor = color;
            this.ctx.shadowBlur = 15;
            
            this.ctx.beginPath();
            for (let i = 0; i < 6; i++) {
                const angle = (i / 6) * Math.PI * 2;
                const x = Math.cos(angle) * resource.radius;
                const y = Math.sin(angle) * resource.radius;
                if (i === 0) {
                    this.ctx.moveTo(x, y);
                } else {
                    this.ctx.lineTo(x, y);
                }
            }
            this.ctx.closePath();
            this.ctx.fill();
            this.ctx.shadowBlur = 0;
            
            this.ctx.restore();
        });
    }
    
    renderParticles() {
        this.particles.forEach(particle => {
            this.ctx.fillStyle = particle.color;
            this.ctx.globalAlpha = particle.life;
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.size * particle.life, 0, Math.PI * 2);
            this.ctx.fill();
            this.ctx.globalAlpha = 1;
        });
    }
    
    gameLoop() {
        const now = Date.now();
        const deltaTime = now - (this.lastTime || now);
        this.lastTime = now;
        
        this.update(deltaTime);
        this.render();
        
        requestAnimationFrame(() => this.gameLoop());
    }
}

