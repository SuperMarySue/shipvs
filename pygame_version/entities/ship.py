"""
飞船实体 - 玩家控制的宇宙飞船
"""
import pygame
import math
from config import ShipState, SHIP_BASE_STATS, SCREEN_WIDTH, SCREEN_HEIGHT, BLUE, CYAN, WHITE

class Ship:
    def __init__(self, x, y, game_manager):
        self.game_manager = game_manager
        self.x = x
        self.y = y
        self.angle = 0  # 角度（度）
        self.velocity_x = 0
        self.velocity_y = 0
        
        # 状态
        self.state = ShipState.NORMAL
        self.state_timer = 0
        
        # 属性
        self.max_health = SHIP_BASE_STATS["max_health"]
        self.health = self.max_health
        self.max_shield = SHIP_BASE_STATS["max_shield"]
        self.shield = self.max_shield
        self.max_fuel = SHIP_BASE_STATS["max_fuel"]
        self.fuel = self.max_fuel
        
        # 升级属性
        self.base_speed = SHIP_BASE_STATS["speed"]
        self.speed_multiplier = 1.0
        self.weapon_damage = SHIP_BASE_STATS["weapon_damage"]
        self.shield_strength = SHIP_BASE_STATS["shield_strength"]
        self.weapon_cooldown = 0.3  # 秒
        self.last_fire_time = 0
        
        # 外观
        self.radius = 15
        self.color = BLUE
        self.thrust_particles = []
        
        # 资源
        self.minerals = 0
        self.energy = 0
        
    @property
    def speed(self):
        return self.base_speed * self.speed_multiplier
        
    @property
    def position(self):
        return (self.x, self.y)
        
    def move(self, dx, dy):
        """移动飞船"""
        # 计算目标角度
        if dx != 0 or dy != 0:
            target_angle = math.degrees(math.atan2(-dy, dx))
            # 平滑转向
            angle_diff = (target_angle - self.angle + 180) % 360 - 180
            self.angle += angle_diff * 0.1
            
        # 应用加速度
        accel = self.speed * 0.1
        self.velocity_x += dx * accel
        self.velocity_y += dy * accel
        
        # 限制最大速度
        max_vel = self.speed
        vel_mag = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
        if vel_mag > max_vel:
            self.velocity_x = (self.velocity_x / vel_mag) * max_vel
            self.velocity_y = (self.velocity_y / vel_mag) * max_vel
            
    def boost(self):
        """加速（消耗燃料）"""
        if self.fuel > 0:
            self.fuel -= 0.5
            self.speed_multiplier = 1.5
            self.create_thrust_particles(2)
        else:
            self.speed_multiplier = 1.0
            
    def brake(self):
        """制动"""
        self.velocity_x *= 0.9
        self.velocity_y *= 0.9
        self.speed_multiplier = 0.3
        
    def fire(self):
        """发射武器"""
        current_time = pygame.time.get_ticks() / 1000.0
        if current_time - self.last_fire_time >= self.weapon_cooldown:
            if self.energy >= 5:
                self.energy -= 5
                self.last_fire_time = current_time
                self.create_bullet()
                self.state = ShipState.ATTACKING
                
    def create_bullet(self):
        """创建子弹"""
        from entities.bullet import Bullet
        angle_rad = math.radians(self.angle)
        bullet_x = self.x + math.cos(angle_rad) * 20
        bullet_y = self.y - math.sin(angle_rad) * 20
        bullet = Bullet(bullet_x, bullet_y, self.angle, self.weapon_damage, True)
        self.game_manager.bullets.append(bullet)
        
    def create_thrust_particles(self, intensity=1):
        """创建推进器粒子"""
        from entities.particle import Particle
        angle_rad = math.radians(self.angle + 180)  # 反向
        for _ in range(intensity * 3):
            offset = (pygame.math.Vector2(1, 0).rotate(self.angle + 180 + (pygame.math.Vector2().rotate(pygame.random.randint(-30, 30)).x))) * 10
            px = self.x + offset.x
            py = self.y + offset.y
            particle = Particle(px, py, ORANGE, 2.0, 20)
            self.game_manager.particles.append(particle)
            
    def interact(self):
        """与附近物体交互"""
        # 检查附近的资源
        for resource in self.game_manager.resources[:]:
            dist = math.sqrt((self.x - resource.x)**2 + (self.y - resource.y)**2)
            if dist < 50:
                self.collect_resource(resource)
                
    def collect_resource(self, resource):
        """收集资源"""
        from config import ResourceType
        if resource.resource_type == ResourceType.MINERAL:
            self.minerals += resource.amount
            self.game_manager.total_resources += resource.amount
        elif resource.resource_type == ResourceType.FUEL:
            self.fuel = min(self.max_fuel, self.fuel + resource.amount)
        elif resource.resource_type == ResourceType.ENERGY:
            self.energy += resource.amount
            
        if resource in self.game_manager.resources:
            self.game_manager.resources.remove(resource)
            
    def take_damage(self, damage):
        """受到伤害"""
        # 先扣护盾
        shield_absorb = damage * self.shield_strength
        if self.shield >= shield_absorb:
            self.shield -= shield_absorb
            damage = 0
        else:
            damage -= self.shield / self.shield_strength
            self.shield = 0
            
        # 再扣生命值
        self.health -= damage
        
        # 创建受击效果
        from entities.particle import Particle
        for _ in range(5):
            particle = Particle(self.x, self.y, RED, 3.0, 15)
            self.game_manager.particles.append(particle)
            
    def heal(self, amount):
        """恢复生命值"""
        self.health = min(self.max_health, self.health + amount)
        
    def recharge_shield(self, amount):
        """恢复护盾"""
        self.shield = min(self.max_shield, self.shield + amount)
        
    def upgrade(self, upgrade_type):
        """升级飞船"""
        from config import UPGRADE_COSTS
        cost = UPGRADE_COSTS.get(upgrade_type, 0)
        
        if self.minerals >= cost:
            self.minerals -= cost
            if upgrade_type == "speed":
                self.base_speed += 1
                self.speed_multiplier += 0.1
            elif upgrade_type == "weapon":
                self.weapon_damage += 5
                self.weapon_cooldown = max(0.1, self.weapon_cooldown - 0.02)
            elif upgrade_type == "shield":
                self.max_shield += 20
                self.shield_strength += 0.1
                self.shield = self.max_shield
                
    def update(self, dt):
        """更新飞船状态"""
        # 更新位置
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # 边界检查
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
        
        # 摩擦力
        if self.state != ShipState.BOOST:
            self.velocity_x *= 0.98
            self.velocity_y *= 0.98
            self.speed_multiplier = max(1.0, self.speed_multiplier - 0.05)
            
        # 燃料自然恢复（很慢）
        if self.fuel < self.max_fuel:
            self.fuel += 0.02
            
        # 护盾自然恢复
        if self.shield < self.max_shield:
            self.shield += 0.05 * self.shield_strength
            
        # 状态计时
        if self.state != ShipState.NORMAL:
            self.state_timer += dt
            if self.state_timer > 0.5:
                self.state = ShipState.NORMAL
                self.state_timer = 0
                
        # 创建推进器粒子
        if self.state == ShipState.BOOST or abs(self.velocity_x) > 1 or abs(self.velocity_y) > 1:
            self.create_thrust_particles(1)
            
    def draw(self, screen):
        """绘制飞船"""
        # 绘制护盾（如果还有护盾值）
        if self.shield > 0:
            shield_alpha = int(100 * (self.shield / self.max_shield))
            shield_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(shield_surface, (0, 100, 255, shield_alpha), 
                             (self.radius * 2, self.radius * 2), self.radius * 2)
            screen.blit(shield_surface, (self.x - self.radius * 2, self.y - self.radius * 2))
            
        # 绘制飞船主体（三角形）
        points = []
        angle_rad = math.radians(self.angle)
        # 顶点
        points.append((self.x + math.cos(angle_rad) * self.radius,
                      self.y - math.sin(angle_rad) * self.radius))
        # 左底点
        points.append((self.x + math.cos(angle_rad + 2.5) * self.radius * 0.7,
                      self.y - math.sin(angle_rad + 2.5) * self.radius * 0.7))
        # 右底点
        points.append((self.x + math.cos(angle_rad - 2.5) * self.radius * 0.7,
                      self.y - math.sin(angle_rad - 2.5) * self.radius * 0.7))
                      
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # 绘制推进器火焰
        if self.state == ShipState.BOOST or abs(self.velocity_x) > 0.5 or abs(self.velocity_y) > 0.5:
            flame_points = []
            flame_length = self.radius * (1.5 if self.state == ShipState.BOOST else 0.8)
            # 火焰顶点
            flame_points.append((self.x + math.cos(angle_rad + math.pi) * flame_length,
                               self.y - math.sin(angle_rad + math.pi) * flame_length))
            # 左点
            flame_points.append(points[1])
            # 右点
            flame_points.append(points[2])
            
            flame_color = (255, 100, 0) if self.state == ShipState.BOOST else (255, 200, 0)
            pygame.draw.polygon(screen, flame_color, flame_points)
