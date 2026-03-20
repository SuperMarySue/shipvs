"""
资源实体
"""
import pygame
import math
import random
from config import ResourceType, GREEN, ORANGE, CYAN

class Resource:
    def __init__(self, x, y, resource_type, amount=None):
        self.x = x
        self.y = y
        self.resource_type = resource_type
        self.radius = 10
        self.float_offset = random.uniform(0, 360)
        self.float_speed = random.uniform(0.5, 1.5)
        
        # 根据类型设置属性
        if resource_type == ResourceType.MINERAL:
            self.color = GREEN
            self.amount = amount or random.randint(10, 30)
            self.glow_color = (0, 255, 0, 50)
        elif resource_type == ResourceType.FUEL:
            self.color = ORANGE
            self.amount = amount or random.randint(15, 40)
            self.glow_color = (255, 165, 0, 50)
        elif resource_type == ResourceType.ENERGY:
            self.color = CYAN
            self.amount = amount or random.randint(20, 50)
            self.glow_color = (0, 255, 255, 50)
            
    def update(self, dt):
        """更新资源（浮动效果）"""
        self.float_offset += self.float_speed * dt * 60
        
    def draw(self, screen):
        """绘制资源"""
        # 计算浮动位置
        float_y = math.sin(math.radians(self.float_offset)) * 3
        draw_y = self.y + float_y
        
        # 绘制发光效果
        glow_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, self.glow_color, 
                          (self.radius * 2, self.radius * 2), self.radius * 2)
        screen.blit(glow_surface, (self.x - self.radius * 2, draw_y - self.radius * 2))
        
        # 绘制资源主体
        pygame.draw.circle(screen, self.color, (int(self.x), int(draw_y)), self.radius)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(draw_y)), self.radius, 2)
        
        # 绘制内部细节
        if self.resource_type == ResourceType.MINERAL:
            # 矿石 - 绘制小方块
            pygame.draw.rect(screen, WHITE, 
                           (int(self.x - 3), int(draw_y - 3), 6, 6))
        elif self.resource_type == ResourceType.FUEL:
            # 燃料 - 绘制火焰形状
            points = [
                (self.x, draw_y - 5),
                (self.x - 3, draw_y + 2),
                (self.x + 3, draw_y + 2),
            ]
            pygame.draw.polygon(screen, WHITE, points)
        elif self.resource_type == ResourceType.ENERGY:
            # 能量 - 绘制闪电
            pygame.draw.line(screen, WHITE, 
                           (self.x - 2, draw_y - 4), 
                           (self.x + 2, draw_y), 2)
            pygame.draw.line(screen, WHITE, 
                           (self.x + 2, draw_y), 
                           (self.x - 2, draw_y + 4), 2)
                           
    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                          self.radius * 2, self.radius * 2)
