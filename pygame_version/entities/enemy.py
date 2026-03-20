"""
敌人实体 - 包含AI状态机
"""
import pygame
import math
import random
from config import EnemyAIState, EnemyType, SCREEN_WIDTH, SCREEN_HEIGHT, RED, MAGENTA, ORANGE

class Enemy:
    def __init__(self, x, y, enemy_type, game_manager):
        self.game_manager = game_manager
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.ai_state = EnemyAIState.PATROL
        self.state_timer = 0
        
        # 根据类型设置属性
        if enemy_type == EnemyType.SCOUT:
            self.max_health = 30
            self.speed = 4
            self.damage = 10
            self.radius = 12
            self.color = (255, 255, 100)
            self.detection_range = 200
            self.attack_range = 150
            self.score_value = 50
        elif enemy_type == EnemyType.FIGHTER:
            self.max_health = 60
            self.speed = 3
            self.damage = 20
            self.radius = 15
            self.color = (255, 100, 100)
            self.detection_range = 250
            self.attack_range = 200
            self.score_value = 100
        elif enemy_type == EnemyType.BOSS:
            self.max_health = 500
            self.speed = 1.5
            self.damage = 50
            self.radius = 40
            self.color = MAGENTA
            self.detection_range = 400
            self.attack_range = 300
            self.score_value = 1000
            
        self.health = self.max_health
        self.angle = 0
        self.velocity_x = 0
        self.velocity_y = 0
        
        # AI相关
        self.patrol_center = (x, y)
        self.patrol_radius = 100
        self.patrol_angle = random.uniform(0, 360)
        self.attack_cooldown = 0
        self.attack_cooldown_max = 1.0 if enemy_type != EnemyType.BOSS else 0.3
        self.flee_threshold = 0.3  # 生命值低于30%时逃跑
        
        # 动画
        self.animation_frame = 0
        self.animation_timer = 0
        
    def update(self, dt, player):
        """更新敌人状态和AI"""
        self.state_timer += dt
        self.animation_timer += dt
        
        # 更新AI状态
        self.update_ai_state(player)
        
        # 执行当前状态的行为
        if self.ai_state == EnemyAIState.PATROL:
            self.patrol_behavior(dt)
        elif self.ai_state == EnemyAIState.CHASE:
            self.chase_behavior(dt, player)
        elif self.ai_state == EnemyAIState.ATTACK:
            self.attack_behavior(dt, player)
        elif self.ai_state == EnemyAIState.FLEE:
            self.flee_behavior(dt, player)
            
        # 更新攻击冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
            
        # 更新位置
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # 边界检查
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
        
    def update_ai_state(self, player):
        """更新AI状态"""
        if not player:
            return
            
        distance = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        health_percent = self.health / self.max_health
        
        # 状态转换逻辑
        if health_percent < self.flee_threshold and self.enemy_type != EnemyType.BOSS:
            # 生命值低，逃跑
            self.ai_state = EnemyAIState.FLEE
        elif distance < self.attack_range:
            # 在攻击范围内
            self.ai_state = EnemyAIState.ATTACK
        elif distance < self.detection_range:
            # 在检测范围内，追击
            self.ai_state = EnemyAIState.CHASE
        else:
            # 返回巡逻
            if self.ai_state != EnemyAIState.PATROL:
                if self.state_timer > 3.0:  # 3秒后返回巡逻
                    self.ai_state = EnemyAIState.PATROL
                    self.state_timer = 0
                    
    def patrol_behavior(self, dt):
        """巡逻行为"""
        self.patrol_angle += 0.5 * dt * 60
        target_x = self.patrol_center[0] + math.cos(math.radians(self.patrol_angle)) * self.patrol_radius
        target_y = self.patrol_center[1] + math.sin(math.radians(self.patrol_angle)) * self.patrol_radius
        
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist > 0:
            self.velocity_x = (dx / dist) * self.speed * 0.5
            self.velocity_y = (dy / dist) * self.speed * 0.5
            self.angle = math.degrees(math.atan2(-dy, dx))
            
    def chase_behavior(self, dt, player):
        """追击行为"""
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist > 0:
            self.velocity_x = (dx / dist) * self.speed
            self.velocity_y = (dy / dist) * self.speed
            self.angle = math.degrees(math.atan2(-dy, dx))
            
    def attack_behavior(self, dt, player):
        """攻击行为"""
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        
        # 保持一定距离
        if dist > self.attack_range * 0.7:
            if dist > 0:
                self.velocity_x = (dx / dist) * self.speed * 0.7
                self.velocity_y = (dy / dist) * self.speed * 0.7
        else:
            # 后退
            if dist > 0:
                self.velocity_x = -(dx / dist) * self.speed * 0.5
                self.velocity_y = -(dy / dist) * self.speed * 0.5
                
        self.angle = math.degrees(math.atan2(-dy, dx))
        
        # 发射子弹
        if self.attack_cooldown <= 0:
            self.fire()
            
    def flee_behavior(self, dt, player):
        """逃跑行为"""
        dx = self.x - player.x
        dy = self.y - player.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist > 0:
            self.velocity_x = (dx / dist) * self.speed * 1.2
            self.velocity_y = (dy / dist) * self.speed * 1.2
            self.angle = math.degrees(math.atan2(-dy, dx))
            
    def fire(self):
        """发射子弹"""
        from entities.bullet import Bullet
        
        if self.enemy_type == EnemyType.BOSS:
            # BOSS发射扇形子弹
            for offset in [-20, 0, 20]:
                angle = self.angle + offset
                bullet = Bullet(self.x, self.y, angle, self.damage, False)
                self.game_manager.bullets.append(bullet)
        else:
            bullet = Bullet(self.x, self.y, self.angle, self.damage, False)
            self.game_manager.bullets.append(bullet)
            
        self.attack_cooldown = self.attack_cooldown_max
        
    def take_damage(self, damage):
        """受到伤害"""
        self.health -= damage
        
        # 创建受击效果
        from entities.particle import Particle
        for _ in range(3):
            particle = Particle(self.x, self.y, self.color, 2.0, 10)
            self.game_manager.particles.append(particle)
            
        # 检查死亡
        if self.health <= 0:
            self.die()
            
    def die(self):
        """死亡处理"""
        # 创建爆炸效果
        from entities.particle import Explosion
        explosion = Explosion(self.x, self.y, int(self.radius))
        self.game_manager.particles.append(explosion)
        
        # 掉落资源
        from entities.resource import Resource
        from config import ResourceType
        
        if self.enemy_type == EnemyType.SCOUT:
            resource = Resource(self.x, self.y, ResourceType.MINERAL, 20)
            self.game_manager.resources.append(resource)
        elif self.enemy_type == EnemyType.FIGHTER:
            resource = Resource(self.x, self.y, ResourceType.ENERGY, 30)
            self.game_manager.resources.append(resource)
        elif self.enemy_type == EnemyType.BOSS:
            # BOSS掉落多种资源
            for _ in range(5):
                rx = self.x + random.randint(-50, 50)
                ry = self.y + random.randint(-50, 50)
                resource_type = random.choice([ResourceType.MINERAL, ResourceType.FUEL, ResourceType.ENERGY])
                resource = Resource(rx, ry, resource_type, 50)
                self.game_manager.resources.append(resource)
                
    def draw(self, screen):
        """绘制敌人"""
        # 绘制BOSS的血条
        if self.enemy_type == EnemyType.BOSS:
            bar_width = 80
            bar_height = 8
            health_percent = self.health / self.max_health
            
            # 背景
            pygame.draw.rect(screen, (100, 100, 100), 
                           (self.x - bar_width//2, self.y - self.radius - 15, bar_width, bar_height))
            # 血量
            pygame.draw.rect(screen, RED, 
                           (self.x - bar_width//2, self.y - self.radius - 15, 
                            int(bar_width * health_percent), bar_height))
            
        # 绘制敌人主体
        if self.enemy_type == EnemyType.SCOUT:
            # 侦察机 - 菱形
            points = [
                (self.x + math.cos(math.radians(self.angle)) * self.radius,
                 self.y - math.sin(math.radians(self.angle)) * self.radius),
                (self.x + math.cos(math.radians(self.angle + 90)) * self.radius * 0.5,
                 self.y - math.sin(math.radians(self.angle + 90)) * self.radius * 0.5),
                (self.x + math.cos(math.radians(self.angle + 180)) * self.radius * 0.7,
                 self.y - math.sin(math.radians(self.angle + 180)) * self.radius * 0.7),
                (self.x + math.cos(math.radians(self.angle - 90)) * self.radius * 0.5,
                 self.y - math.sin(math.radians(self.angle - 90)) * self.radius * 0.5),
            ]
        elif self.enemy_type == EnemyType.FIGHTER:
            # 战斗舰 - 三角形
            points = [
                (self.x + math.cos(math.radians(self.angle)) * self.radius,
                 self.y - math.sin(math.radians(self.angle)) * self.radius),
                (self.x + math.cos(math.radians(self.angle + 140)) * self.radius,
                 self.y - math.sin(math.radians(self.angle + 140)) * self.radius),
                (self.x + math.cos(math.radians(self.angle - 140)) * self.radius,
                 self.y - math.sin(math.radians(self.angle - 140)) * self.radius),
            ]
        else:  # BOSS
            # BOSS - 六角星
            points = []
            for i in range(12):
                angle = self.angle + i * 30
                r = self.radius if i % 2 == 0 else self.radius * 0.5
                points.append((self.x + math.cos(math.radians(angle)) * r,
                              self.y - math.sin(math.radians(angle)) * r))
                              
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # 绘制AI状态指示器（调试用，可选）
        # state_text = str(self.ai_state).split('.')[-1]
        # font = pygame.font.SysFont(None, 20)
        # text = font.render(state_text, True, WHITE)
        # screen.blit(text, (self.x - 20, self.y - self.radius - 25))
        
    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                          self.radius * 2, self.radius * 2)
