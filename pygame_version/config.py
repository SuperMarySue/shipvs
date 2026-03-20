"""
太空探索游戏 - Pygame版本配置
"""
import pygame
from enum import Enum, auto

# 屏幕设置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# 游戏状态枚举
class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    WARP = auto()

# 飞船状态枚举
class ShipState(Enum):
    NORMAL = auto()
    BOOST = auto()
    BRAKE = auto()
    TURNING = auto()
    ATTACKING = auto()

# 敌人AI状态枚举
class EnemyAIState(Enum):
    PATROL = auto()
    CHASE = auto()
    ATTACK = auto()
    FLEE = auto()

# 资源类型枚举
class ResourceType(Enum):
    MINERAL = auto()
    FUEL = auto()
    ENERGY = auto()

# 敌人类型枚举
class EnemyType(Enum):
    SCOUT = auto()
    FIGHTER = auto()
    BOSS = auto()

# 星系设置
GALAXIES = [
    {"name": "阿尔法星系", "color": (50, 100, 200), "enemy_count": 10, "boss_health": 500},
    {"name": "贝塔星系", "color": (200, 100, 50), "enemy_count": 15, "boss_health": 800},
    {"name": "伽马星系", "color": (100, 200, 50), "enemy_count": 20, "boss_health": 1200},
]

# 飞船基础属性
SHIP_BASE_STATS = {
    "max_health": 100,
    "max_shield": 100,
    "max_fuel": 100,
    "speed": 5,
    "rotation_speed": 5,
    "weapon_damage": 10,
    "shield_strength": 1.0,
}

# 升级成本
UPGRADE_COSTS = {
    "speed": 100,
    "weapon": 150,
    "shield": 120,
}

# 胜利条件
VICTORY_RESOURCE_TARGET = 1000

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# 粒子效果设置
PARTICLE_LIFETIME = 30
PARTICLE_FADE_RATE = 5
