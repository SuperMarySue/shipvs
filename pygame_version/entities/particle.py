"""
粒子效果实体
"""
import pygame
import math
import random
from config import PARTICLE_LIFETIME, PARTICLE_FADE_RATE

class Particle:
    def __init__(self, x, y, color, speed, lifetime=PARTICLE_LIFETIME):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        
        # 随机方向
        angle = random.uniform(0, 360)
        angle_rad = math.radians(angle)
        self.velocity_x = math.cos(angle_rad) * speed * random.uniform(0.5, 1.5)
        self.velocity_y = -math.sin(angle_rad) * speed * random.uniform(0.5, 1.5)
        
        self.size = random.randint(2, 6)
        self.fade_rate = PARTICLE_FADE_RATE
        
    def update(self, dt):
        """更新粒子"""
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.lifetime -= self.fade_rate * dt * 60
        
        # 减速
        self.velocity_x *= 0.98
        self.velocity_y *= 0.98
        
    def draw(self, screen):
        """绘制粒子"""
        if self.lifetime <= 0:
            return
            
        # 计算透明度
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        
        # 创建带透明度的表面
        particle_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        
        # 处理颜色
        if isinstance(self.color, tuple):
            if len(self.color) == 3:
                color_with_alpha = (*self.color, alpha)
            else:
                color_with_alpha = self.color
        else:
            color_with_alpha = (255, 255, 255, alpha)
            
        pygame.draw.circle(particle_surface, color_with_alpha, 
                          (self.size, self.size), int(self.size * (self.lifetime / self.max_lifetime)))
        screen.blit(particle_surface, (int(self.x - self.size), int(self.y - self.size)))

class Explosion:
    """爆炸效果"""
    def __init__(self, x, y, size=30):
        self.x = x
        self.y = y
        self.size = size
        self.particles = []
        self.active = True
        
        # 创建爆炸粒子
        colors = [(255, 100, 0), (255, 200, 0), (255, 50, 0), (200, 200, 200)]
        for _ in range(size):
            color = random.choice(colors)
            speed = random.uniform(2, 8)
            particle = Particle(x, y, color, speed, random.uniform(20, 40))
            self.particles.append(particle)
            
    def update(self, dt):
        """更新爆炸效果"""
        for particle in self.particles[:]:
            particle.update(dt)
            if particle.lifetime <= 0:
                self.particles.remove(particle)
                
        if len(self.particles) == 0:
            self.active = False
            
    def draw(self, screen):
        """绘制爆炸效果"""
        for particle in self.particles:
            particle.draw(screen)
