"""
太空探索游戏 - Pygame版本主入口
"""
import pygame
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import SCREEN_WIDTH, SCREEN_HEIGHT, GameState
from core.game_manager import GameManager
from core.input_handler import InputHandler
from systems.render_system import RenderSystem
from systems.collision_system import CollisionSystem
from systems.spawn_system import SpawnSystem
from entities.ship import Ship

def main():
    """主函数"""
    # 创建游戏管理器
    game = GameManager()
    
    # 创建玩家飞船
    player = Ship(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, game)
    game.set_player(player)
    
    # 创建系统
    input_handler = InputHandler(game, player)
    input_handler.set_player(player)
    
    render_system = RenderSystem(game)
    collision_system = CollisionSystem(game)
    spawn_system = SpawnSystem(game)
    
    # 初始化系统
    game.initialize_systems(input_handler, render_system, collision_system, None)
    
    # 存储生成系统引用以便更新
    game.spawn_system = spawn_system
    
    # 修改游戏管理器的update方法以包含生成系统更新
    original_update = game.update
    def updated_update(dt):
        original_update(dt)
        if hasattr(game, 'spawn_system'):
            game.spawn_system.update(dt)
    game.update = updated_update
    
    # 运行游戏
    print("=" * 50)
    print("太空探索游戏 - Pygame版本")
    print("=" * 50)
    print("控制方式:")
    print("  WASD / 方向键 - 移动飞船")
    print("  空格 - 发射激光")
    print("  Shift - 加速（消耗燃料）")
    print("  Ctrl - 制动")
    print("  E - 收集附近资源")
    print("  ESC - 暂停/退出")
    print("=" * 50)
    print("目标: 收集1000单位资源，击败3个星系的BOSS")
    print("=" * 50)
    
    game.run()

if __name__ == "__main__":
    main()
