"""
子弹实体
"""
import pygame
import math
from config import YELLOW, RED

class Bullet:
    def __init__(self, x, y, angle, damage, is_player=True):
        self.x = x
        self.y = y
        self.angle = angle
        self.damage = damage
        self.is_player = is_player
        self.speed = 10
        self.radius = 4
        self.active = True
        self.lifetime = 3.0  # 秒
        
        # 计算速度向量
        angle_rad = math.radians(angle)
        self.velocity_x = math.cos(angle_rad) * self.speed
        self.velocity_y = -math.sin(angle_rad) * self.speed
        
        self.color = YELLOW if is_player else RED
        
    def update(self, dt):
        """更新子弹位置"""
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.lifetime -= dt
        
        # 检查生命周期
        if self.lifetime <= 0:
            self.active = False
            
        # 检查边界
        from config import SCREEN_WIDTH, SCREEN_HEIGHT
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT:
            self.active = False
            
    def draw(self, screen):
        """绘制子弹"""
        # 绘制光束效果
        angle_rad = math.radians(self.angle)
        end_x = self.x - self.velocity_x * 2
        end_y = self.y - self.velocity_y * 2
        
        pygame.draw.line(screen, self.color, (self.x, self.y), (end_x, end_y), 3)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius)
        
    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)
