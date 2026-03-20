"""
渲染系统 - 处理所有游戏对象的绘制
"""
import pygame
import math
import random
from config import GameState, SCREEN_WIDTH, SCREEN_HEIGHT, GALAXIES, WHITE, BLACK, GRAY, BLUE, GREEN, RED, YELLOW

class RenderSystem:
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.screen = game_manager.screen
        
        # 字体
        pygame.font.init()
        self.font_large = pygame.font.SysFont(None, 72)
        self.font_medium = pygame.font.SysFont(None, 48)
        self.font_small = pygame.font.SysFont(None, 24)
        
        # 视差背景
        self.stars = []
        self.nebulas = []
        self.init_background()
        
        # 屏幕震动效果
        self.shake_amount = 0
        self.shake_decay = 0.9
        
    def init_background(self):
        """初始化背景元素"""
        # 生成星星
        for _ in range(200):
            self.stars.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'size': random.randint(1, 3),
                'speed': random.uniform(0.1, 0.5),
                'brightness': random.randint(150, 255)
            })
            
        # 生成星云
        for _ in range(5):
            self.nebulas.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'radius': random.randint(100, 300),
                'color': (random.randint(20, 80), random.randint(20, 80), random.randint(50, 150)),
                'alpha': random.randint(20, 50)
            })
            
    def add_screen_shake(self, amount):
        """添加屏幕震动"""
        self.shake_amount = amount
        
    def render(self):
        """主渲染函数"""
        # 计算屏幕偏移（震动效果）
        offset_x = random.randint(-int(self.shake_amount), int(self.shake_amount))
        offset_y = random.randint(-int(self.shake_amount), int(self.shake_amount))
        self.shake_amount *= self.shake_decay
        
        # 根据游戏状态渲染不同内容
        if self.game_manager.state == GameState.MENU:
            self.render_menu()
        elif self.game_manager.state == GameState.PLAYING:
            self.render_game(offset_x, offset_y)
        elif self.game_manager.state == GameState.PAUSED:
            self.render_game(0, 0)
            self.render_pause_overlay()
        elif self.game_manager.state == GameState.GAME_OVER:
            self.render_game(0, 0)
            self.render_game_over()
        elif self.game_manager.state == GameState.VICTORY:
            self.render_victory()
        elif self.game_manager.state == GameState.WARP:
            self.render_warp_effect()
            
    def render_menu(self):
        """渲染主菜单"""
        self.draw_background()
        
        # 标题
        title = self.font_large.render("太空探索", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 200))
        self.screen.blit(title, title_rect)
        
        # 副标题
        subtitle = self.font_medium.render("Space Exploration", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 270))
        self.screen.blit(subtitle, subtitle_rect)
        
        # 操作说明
        controls = [
            "WASD / 方向键 - 移动",
            "空格 - 发射激光",
            "Shift - 加速（消耗燃料）",
            "Ctrl - 制动",
            "E - 收集资源",
            "ESC - 暂停/退出"
        ]
        
        y = 350
        for control in controls:
            text = self.font_small.render(control, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH//2, y))
            self.screen.blit(text, text_rect)
            y += 30
            
        # 开始提示
        hint = self.font_medium.render("按 ENTER 开始游戏", True, YELLOW)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, 550))
        self.screen.blit(hint, hint_rect)
        
    def render_game(self, offset_x, offset_y):
        """渲染游戏画面"""
        self.draw_background()
        
        # 绘制小行星
        for asteroid in getattr(self.game_manager, 'asteroids', []):
            if asteroid.active:
                asteroid.draw(self.screen)
                
        # 绘制资源
        for resource in self.game_manager.resources:
            resource.draw(self.screen)
            
        # 绘制粒子效果
        for particle in self.game_manager.particles:
            particle.draw(self.screen)
            
        # 绘制子弹
        for bullet in self.game_manager.bullets:
            if bullet.active:
                bullet.draw(self.screen)
                
        # 绘制敌人
        for enemy in self.game_manager.enemies:
            enemy.draw(self.screen)
            
        # 绘制玩家
        if self.game_manager.player:
            self.game_manager.player.draw(self.screen)
            
        # 绘制UI
        self.render_ui()
        
    def draw_background(self):
        """绘制背景"""
        # 填充背景色
        galaxy = GALAXIES[self.game_manager.current_galaxy]
        bg_color = galaxy["color"]
        self.screen.fill((bg_color[0]//10, bg_color[1]//10, bg_color[2]//10))
        
        # 绘制星云
        for nebula in self.nebulas:
            nebula_surface = pygame.Surface((nebula['radius']*2, nebula['radius']*2), pygame.SRCALPHA)
            for r in range(nebula['radius'], 0, -10):
                alpha = int(nebula['alpha'] * (r / nebula['radius']))
                color_with_alpha = (*nebula['color'], alpha)
                pygame.draw.circle(nebula_surface, color_with_alpha, 
                                 (nebula['radius'], nebula['radius']), r)
            self.screen.blit(nebula_surface, (nebula['x'] - nebula['radius'], 
                                             nebula['y'] - nebula['radius']))
            
        # 绘制星星
        for star in self.stars:
            color = (star['brightness'], star['brightness'], star['brightness'])
            pygame.draw.circle(self.screen, color, (int(star['x']), int(star['y'])), star['size'])
            
            # 星星移动
            star['y'] += star['speed']
            if star['y'] > SCREEN_HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, SCREEN_WIDTH)
                
    def render_ui(self):
        """渲染游戏UI"""
        player = self.game_manager.player
        if not player:
            return
            
        # 顶部信息栏背景
        pygame.draw.rect(self.screen, (0, 0, 0, 128), (0, 0, SCREEN_WIDTH, 50))
        
        # 分数和资源
        score_text = self.font_small.render(f"资源: {self.game_manager.total_resources}/{1000}", True, WHITE)
        self.screen.blit(score_text, (20, 15))
        
        galaxy_text = self.font_small.render(f"星系: {GALAXIES[self.game_manager.current_galaxy]['name']}", True, WHITE)
        self.screen.blit(galaxy_text, (250, 15))
        
        minerals_text = self.font_small.render(f"矿石: {player.minerals}", True, GREEN)
        self.screen.blit(minerals_text, (450, 15))
        
        # 左侧状态条
        bar_x = 20
        bar_y = 70
        bar_width = 200
        bar_height = 20
        
        # 生命值条
        health_percent = player.health / player.max_health
        pygame.draw.rect(self.screen, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, RED, (bar_x, bar_y, int(bar_width * health_percent), bar_height))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        health_text = self.font_small.render(f"HP: {int(player.health)}/{player.max_health}", True, WHITE)
        self.screen.blit(health_text, (bar_x, bar_y + 25))
        
        # 护盾条
        bar_y += 60
        shield_percent = player.shield / player.max_shield
        pygame.draw.rect(self.screen, (0, 0, 100), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, BLUE, (bar_x, bar_y, int(bar_width * shield_percent), bar_height))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        shield_text = self.font_small.render(f"护盾: {int(player.shield)}/{player.max_shield}", True, WHITE)
        self.screen.blit(shield_text, (bar_x, bar_y + 25))
        
        # 燃料条
        bar_y += 60
        fuel_percent = player.fuel / player.max_fuel
        pygame.draw.rect(self.screen, (100, 50, 0), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, YELLOW, (bar_x, bar_y, int(bar_width * fuel_percent), bar_height))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        fuel_text = self.font_small.render(f"燃料: {int(player.fuel)}/{player.max_fuel}", True, WHITE)
        self.screen.blit(fuel_text, (bar_x, bar_y + 25))
        
        # 右侧小地图
        self.render_minimap()
        
    def render_minimap(self):
        """渲染小地图"""
        map_size = 150
        map_x = SCREEN_WIDTH - map_size - 20
        map_y = 70
        
        # 背景
        pygame.draw.rect(self.screen, (0, 0, 0, 180), (map_x, map_y, map_size, map_size))
        pygame.draw.rect(self.screen, WHITE, (map_x, map_y, map_size, map_size), 2)
        
        # 缩放比例
        scale = map_size / max(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # 绘制敌人
        for enemy in self.game_manager.enemies:
            ex = map_x + enemy.x * scale
            ey = map_y + enemy.y * scale
            color = RED if enemy.enemy_type.value == 2 else YELLOW
            pygame.draw.circle(self.screen, color, (int(ex), int(ey)), 3)
            
        # 绘制玩家
        if self.game_manager.player:
            px = map_x + self.game_manager.player.x * scale
            py = map_y + self.game_manager.player.y * scale
            pygame.draw.circle(self.screen, GREEN, (int(px), int(py)), 4)
            
    def render_pause_overlay(self):
        """渲染暂停遮罩"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        text = self.font_large.render("暂停", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(text, text_rect)
        
        hint = self.font_small.render("按 ESC 继续游戏", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60))
        self.screen.blit(hint, hint_rect)
        
    def render_game_over(self):
        """渲染游戏结束画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        text = self.font_large.render("游戏结束", True, RED)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(text, text_rect)
        
        score_text = self.font_medium.render(f"收集资源: {self.game_manager.total_resources}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
        self.screen.blit(score_text, score_rect)
        
        hint = self.font_small.render("按 ESC 退出", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 80))
        self.screen.blit(hint, hint_rect)
        
    def render_victory(self):
        """渲染胜利画面"""
        self.draw_background()
        
        text = self.font_large.render("胜利！", True, GREEN)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, 200))
        self.screen.blit(text, text_rect)
        
        # 统计数据
        stats = [
            f"总资源收集: {self.game_manager.total_resources}",
            f"击败BOSS: {self.game_manager.bosses_defeated}",
            f"游戏时间: {int(self.game_manager.game_time)}秒",
        ]
        
        y = 300
        for stat in stats:
            stat_text = self.font_medium.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH//2, y))
            self.screen.blit(stat_text, stat_rect)
            y += 50
            
        hint = self.font_small.render("按 ESC 退出", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, 500))
        self.screen.blit(hint, hint_rect)
        
    def render_warp_effect(self):
        """渲染跃迁效果"""
        # 简单的淡入淡出效果
        self.draw_background()
        
        text = self.font_large.render("跃迁中...", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(text, text_rect)
        
        galaxy_name = GALAXIES[self.game_manager.current_galaxy]['name']
        name_text = self.font_medium.render(f"目标: {galaxy_name}", True, YELLOW)
        name_rect = name_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60))
        self.screen.blit(name_text, name_rect)
