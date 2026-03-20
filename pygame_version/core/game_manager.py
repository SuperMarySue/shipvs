"""
游戏管理器 - 负责游戏状态管理和主循环
"""
import pygame
import sys
from config import GameState, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, VICTORY_RESOURCE_TARGET, GALAXIES

class GameManager:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("太空探索 - Pygame版本")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        # 游戏数据
        self.current_galaxy = 0
        self.total_resources = 0
        self.bosses_defeated = 0
        self.game_time = 0
        
        # 游戏对象引用
        self.player = None
        self.enemies = []
        self.resources = []
        self.particles = []
        self.bullets = []
        self.stars = []
        
        # 系统引用
        self.input_system = None
        self.render_system = None
        self.collision_system = None
        self.ui_system = None
        
    def initialize_systems(self, input_sys, render_sys, collision_sys, ui_sys):
        """初始化各个系统"""
        self.input_system = input_sys
        self.render_system = render_sys
        self.collision_system = collision_sys
        self.ui_system = ui_sys
        
    def set_player(self, player):
        """设置玩家对象"""
        self.player = player
        
    def change_state(self, new_state):
        """切换游戏状态"""
        self.state = new_state
        if new_state == GameState.PLAYING:
            pygame.mouse.set_visible(False)
        else:
            pygame.mouse.set_visible(True)
            
    def start_game(self):
        """开始新游戏"""
        self.current_galaxy = 0
        self.total_resources = 0
        self.bosses_defeated = 0
        self.game_time = 0
        self.enemies.clear()
        self.resources.clear()
        self.particles.clear()
        self.bullets.clear()
        self.change_state(GameState.PLAYING)
        
    def next_galaxy(self):
        """进入下一个星系"""
        self.current_galaxy += 1
        if self.current_galaxy >= len(GALAXIES):
            self.change_state(GameState.VICTORY)
        else:
            self.change_state(GameState.WARP)
            
    def check_victory_condition(self):
        """检查胜利条件"""
        if self.total_resources >= VICTORY_RESOURCE_TARGET:
            if self.bosses_defeated >= len(GALAXIES):
                self.change_state(GameState.VICTORY)
                return True
        return False
        
    def update(self, dt):
        """更新游戏逻辑"""
        if self.state == GameState.PLAYING:
            self.game_time += dt
            
            # 更新玩家
            if self.player:
                self.player.update(dt)
                
            # 更新敌人
            for enemy in self.enemies[:]:
                enemy.update(dt, self.player)
                if enemy.health <= 0:
                    self.enemies.remove(enemy)
                    if enemy.enemy_type.value == 2:  # BOSS
                        self.bosses_defeated += 1
                        if self.current_galaxy < len(GALAXIES) - 1:
                            self.next_galaxy()
                        else:
                            self.check_victory_condition()
                            
            # 更新子弹
            for bullet in self.bullets[:]:
                bullet.update(dt)
                if not bullet.active:
                    self.bullets.remove(bullet)
                    
            # 更新资源
            for resource in self.resources[:]:
                resource.update(dt)
                
            # 更新粒子效果
            for particle in self.particles[:]:
                particle.update(dt)
                if particle.lifetime <= 0:
                    self.particles.remove(particle)
                    
            # 碰撞检测
            if self.collision_system:
                self.collision_system.check_all_collisions()
                
            # 检查玩家死亡
            if self.player and self.player.health <= 0:
                self.change_state(GameState.GAME_OVER)
                
    def handle_events(self):
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.change_state(GameState.PAUSED)
                    elif self.state == GameState.PAUSED:
                        self.change_state(GameState.PLAYING)
                    elif self.state in [GameState.MENU, GameState.GAME_OVER, GameState.VICTORY]:
                        self.running = False
                        
        if self.input_system:
            self.input_system.handle_input()
            
    def render(self):
        """渲染游戏画面"""
        if self.render_system:
            self.render_system.render()
        else:
            self.screen.fill((0, 0, 0))
            
        pygame.display.flip()
        
    def run(self):
        """主游戏循环"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 转换为秒
            self.handle_events()
            self.update(dt)
            self.render()
            
        pygame.quit()
        sys.exit()
