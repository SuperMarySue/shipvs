"""
生成系统 - 管理敌人和资源的生成
"""
import random
import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, EnemyType, ResourceType, GALAXIES
from entities.enemy import Enemy
from entities.resource import Resource
from entities.asteroid import Asteroid

class SpawnSystem:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 3.0  # 秒
        self.resource_spawn_timer = 0
        self.resource_spawn_interval = 5.0
        self.asteroid_spawn_timer = 0
        self.asteroid_spawn_interval = 8.0
        
        self.boss_spawned = False
        self.enemies_killed = 0
        self.enemies_to_boss = 10  # 击杀多少敌人后生成BOSS
        
        # 初始化小行星列表
        if not hasattr(self.game_manager, 'asteroids'):
            self.game_manager.asteroids = []
            
    def update(self, dt):
        """更新生成逻辑"""
        if self.game_manager.state.value != 2:  # 非PLAYING状态
            return
            
        self.enemy_spawn_timer += dt
        self.resource_spawn_timer += dt
        self.asteroid_spawn_timer += dt
        
        # 生成敌人
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.spawn_enemy()
            self.enemy_spawn_timer = 0
            
        # 生成资源
        if self.resource_spawn_timer >= self.resource_spawn_interval:
            self.spawn_resource()
            self.resource_spawn_timer = 0
            
        # 生成小行星
        if self.asteroid_spawn_timer >= self.asteroid_spawn_interval:
            self.spawn_asteroid()
            self.asteroid_spawn_timer = 0
            
        # 检查是否应该生成BOSS
        if not self.boss_spawned and self.enemies_killed >= self.enemies_to_boss:
            self.spawn_boss()
            
    def spawn_enemy(self):
        """生成普通敌人"""
        if self.boss_spawned:
            return
            
        # 在屏幕边缘随机位置生成
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            x = random.randint(0, SCREEN_WIDTH)
            y = -50
        elif side == 'bottom':
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT + 50
        elif side == 'left':
            x = -50
            y = random.randint(0, SCREEN_HEIGHT)
        else:  # right
            x = SCREEN_WIDTH + 50
            y = random.randint(0, SCREEN_HEIGHT)
            
        # 根据当前星系决定敌人类型
        galaxy = GALAXIES[self.game_manager.current_galaxy]
        enemy_type = random.choice([EnemyType.SCOUT, EnemyType.FIGHTER])
        
        enemy = Enemy(x, y, enemy_type, self.game_manager)
        self.game_manager.enemies.append(enemy)
        
    def spawn_boss(self):
        """生成BOSS"""
        self.boss_spawned = True
        
        # BOSS从屏幕上方中央出现
        x = SCREEN_WIDTH // 2
        y = -100
        
        boss = Enemy(x, y, EnemyType.BOSS, self.game_manager)
        # 根据星系设置BOSS血量
        galaxy = GALAXIES[self.game_manager.current_galaxy]
        boss.max_health = galaxy["boss_health"]
        boss.health = boss.max_health
        
        self.game_manager.enemies.append(boss)
        
    def spawn_resource(self):
        """生成资源"""
        x = random.randint(100, SCREEN_WIDTH - 100)
        y = random.randint(100, SCREEN_HEIGHT - 100)
        
        resource_type = random.choice([ResourceType.MINERAL, ResourceType.FUEL, ResourceType.ENERGY])
        resource = Resource(x, y, resource_type)
        self.game_manager.resources.append(resource)
        
    def spawn_asteroid(self):
        """生成小行星"""
        asteroid = Asteroid()
        self.game_manager.asteroids.append(asteroid)
        
        # 限制小行星数量
        if len(self.game_manager.asteroids) > 10:
            self.game_manager.asteroids.pop(0)
            
    def reset_for_new_galaxy(self):
        """进入新星系时重置"""
        self.boss_spawned = False
        self.enemies_killed = 0
        self.enemy_spawn_interval = max(1.0, self.enemy_spawn_interval - 0.2)
        
        # 清除所有敌人和资源
        self.game_manager.enemies.clear()
        self.game_manager.resources.clear()
        
    def on_enemy_killed(self):
        """敌人被击杀时调用"""
        self.enemies_killed += 1
