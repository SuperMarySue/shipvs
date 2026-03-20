"""
小行星实体 - 太空障碍物
"""
import pygame
import math
import random
from config import SCREEN_WIDTH, SCREEN_HEIGHT, GRAY, DARK_GRAY

class Asteroid:
    def __init__(self, x=None, y=None, size=None):
        # 随机位置（如果在屏幕外生成）
        if x is None:
            self.x = random.choice([-50, SCREEN_WIDTH + 50])
            self.y = random.randint(0, SCREEN_HEIGHT)
        else:
            self.x = x
            self.y = y
            
        # 大小
        self.size = size or random.choice(["small", "medium", "large"])
        if self.size == "small":
            self.radius = random.randint(15, 25)
            self.health = 20
            self.damage = 10
        elif self.size == "medium":
            self.radius = random.randint(30, 45)
            self.health = 50
            self.damage = 20
        else:  # large
            self.radius = random.randint(50, 70)
            self.health = 100
            self.damage = 40
            
        # 速度
        angle = random.uniform(0, 360)
        speed = random.uniform(0.5, 2.0)
        self.velocity_x = math.cos(math.radians(angle)) * speed
        self.velocity_y = -math.sin(math.radians(angle)) * speed
        self.rotation = 0
        self.rotation_speed = random.uniform(-1, 1)
        
        # 生成不规则形状
        self.vertices = []
        num_vertices = random.randint(6, 10)
        for i in range(num_vertices):
            angle = (360 / num_vertices) * i + random.uniform(-20, 20)
            r = self.radius * random.uniform(0.7, 1.0)
            vx = math.cos(math.radians(angle)) * r
            vy = -math.sin(math.radians(angle)) * r
            self.vertices.append((vx, vy))
            
        self.color = random.choice([GRAY, DARK_GRAY, (100, 100, 100)])
        self.active = True
        
    def update(self, dt):
        """更新小行星"""
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.rotation += self.rotation_speed * dt * 60
        
        # 边界循环
        if self.x < -100:
            self.x = SCREEN_WIDTH + 100
        elif self.x > SCREEN_WIDTH + 100:
            self.x = -100
        if self.y < -100:
            self.y = SCREEN_HEIGHT + 100
        elif self.y > SCREEN_HEIGHT + 100:
            self.y = -100
            
    def take_damage(self, damage):
        """受到伤害"""
        self.health -= damage
        if self.health <= 0:
            self.break_apart()
            
    def break_apart(self):
        """碎裂成小碎片"""
        self.active = False
        
        # 创建碎片
        if self.size == "large":
            # 大石头碎成中等石头
            for _ in range(2):
                asteroid = Asteroid(self.x + random.randint(-20, 20), 
                                  self.y + random.randint(-20, 20), "medium")
                asteroid.velocity_x = random.uniform(-2, 2)
                asteroid.velocity_y = random.uniform(-2, 2)
        elif self.size == "medium":
            # 中等石头碎成小石头
            for _ in range(2):
                asteroid = Asteroid(self.x + random.randint(-10, 10), 
                                  self.y + random.randint(-10, 10), "small")
                asteroid.velocity_x = random.uniform(-2, 2)
                asteroid.velocity_y = random.uniform(-2, 2)
                
    def draw(self, screen):
        """绘制小行星"""
        # 计算旋转后的顶点
        rotated_vertices = []
        for vx, vy in self.vertices:
            angle_rad = math.radians(self.rotation)
            rx = vx * math.cos(angle_rad) - vy * math.sin(angle_rad)
            ry = vx * math.sin(angle_rad) + vy * math.cos(angle_rad)
            rotated_vertices.append((self.x + rx, self.y + ry))
            
        pygame.draw.polygon(screen, self.color, rotated_vertices)
        pygame.draw.polygon(screen, DARK_GRAY, rotated_vertices, 2)
        
        # 绘制一些细节（陨石坑）
        for i in range(2):
            offset_x = math.cos(i * 2) * self.radius * 0.4
            offset_y = math.sin(i * 2) * self.radius * 0.4
            pygame.draw.circle(screen, DARK_GRAY, 
                             (int(self.x + offset_x), int(self.y + offset_y)), 
                             int(self.radius * 0.2))
                             
    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                          self.radius * 2, self.radius * 2)
