"""
碰撞检测系统
"""
import math
import pygame

class CollisionSystem:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        
    def check_all_collisions(self):
        """检查所有碰撞"""
        if not self.game_manager.player:
            return
            
        player = self.game_manager.player
        
        # 1. 玩家与敌人子弹碰撞
        for bullet in self.game_manager.bullets[:]:
            if not bullet.is_player and bullet.active:
                if self.circle_collision(player, bullet):
                    player.take_damage(bullet.damage)
                    bullet.active = False
                    
        # 2. 玩家与敌人碰撞
        for enemy in self.game_manager.enemies[:]:
            if self.circle_collision(player, enemy):
                # 碰撞伤害
                player.take_damage(enemy.damage)
                enemy.take_damage(20)  # 敌人也受到碰撞伤害
                
                # 推开效果
                dx = player.x - enemy.x
                dy = player.y - enemy.y
                dist = math.sqrt(dx**2 + dy**2)
                if dist > 0:
                    push_force = 5
                    player.velocity_x += (dx / dist) * push_force
                    player.velocity_y += (dy / dist) * push_force
                    
        # 3. 玩家与资源碰撞（自动拾取）
        for resource in self.game_manager.resources[:]:
            if self.circle_collision(player, resource):
                player.collect_resource(resource)
                
        # 4. 敌人与玩家子弹碰撞
        for bullet in self.game_manager.bullets[:]:
            if bullet.is_player and bullet.active:
                for enemy in self.game_manager.enemies[:]:
                    if self.circle_collision(bullet, enemy):
                        enemy.take_damage(bullet.damage)
                        bullet.active = False
                        break
                        
        # 5. 玩家与小行星碰撞
        for asteroid in getattr(self.game_manager, 'asteroids', []):
            if asteroid.active and self.circle_collision(player, asteroid):
                player.take_damage(asteroid.damage)
                player.velocity_x *= 0.5  # 减速
                player.velocity_y *= 0.5
                asteroid.take_damage(10)
                
        # 6. 子弹与小行星碰撞
        for bullet in self.game_manager.bullets[:]:
            if bullet.active:
                for asteroid in getattr(self.game_manager, 'asteroids', []):
                    if asteroid.active and self.circle_collision(bullet, asteroid):
                        asteroid.take_damage(bullet.damage)
                        bullet.active = False
                        break
                        
    def circle_collision(self, obj1, obj2):
        """圆形碰撞检测"""
        dx = obj1.x - obj2.x
        dy = obj1.y - obj2.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # 获取半径
        r1 = getattr(obj1, 'radius', 10)
        r2 = getattr(obj2, 'radius', 10)
        
        return distance < (r1 + r2)
        
    def rect_collision(self, obj1, obj2):
        """矩形碰撞检测"""
        rect1 = obj1.get_rect() if hasattr(obj1, 'get_rect') else obj1
        rect2 = obj2.get_rect() if hasattr(obj2, 'get_rect') else obj2
        return rect1.colliderect(rect2)
        
    def point_in_circle(self, point_x, point_y, circle_x, circle_y, radius):
        """点是否在圆内"""
        dx = point_x - circle_x
        dy = point_y - circle_y
        return math.sqrt(dx**2 + dy**2) < radius
