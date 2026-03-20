"""
输入处理系统 - 处理键盘和鼠标输入
"""
import pygame
from config import ShipState

class InputHandler:
    def __init__(self, game_manager, player):
        self.game_manager = game_manager
        self.player = player
        self.keys_pressed = {}
        self.mouse_pos = (0, 0)
        self.mouse_buttons = [False, False, False]
        
        # 按键映射
        self.key_bindings = {
            pygame.K_w: 'up',
            pygame.K_UP: 'up',
            pygame.K_s: 'down',
            pygame.K_DOWN: 'down',
            pygame.K_a: 'left',
            pygame.K_LEFT: 'left',
            pygame.K_d: 'right',
            pygame.K_RIGHT: 'right',
            pygame.K_SPACE: 'fire',
            pygame.K_LSHIFT: 'boost',
            pygame.K_RSHIFT: 'boost',
            pygame.K_LCTRL: 'brake',
            pygame.K_RCTRL: 'brake',
            pygame.K_e: 'interact',
        }
        
    def set_player(self, player):
        """设置玩家对象"""
        self.player = player
        
    def handle_input(self):
        """处理输入"""
        if not self.player:
            return
            
        keys = pygame.key.get_pressed()
        self.keys_pressed = keys
        self.mouse_pos = pygame.mouse.get_pos()
        self.mouse_buttons = pygame.mouse.get_pressed()
        
        # 处理移动
        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = 1
            
        # 应用移动
        if dx != 0 or dy != 0:
            self.player.move(dx, dy)
            self.player.state = ShipState.TURNING
        else:
            self.player.state = ShipState.NORMAL
            
        # 处理加速
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            if self.player.fuel > 0:
                self.player.boost()
                self.player.state = ShipState.BOOST
                
        # 处理制动
        if keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]:
            self.player.brake()
            self.player.state = ShipState.BRAKE
            
        # 处理射击
        if keys[pygame.K_SPACE]:
            self.player.fire()
            self.player.state = ShipState.ATTACKING
            
        # 处理交互
        if keys[pygame.K_e]:
            self.player.interact()
            
    def is_key_pressed(self, key_name):
        """检查特定按键是否被按下"""
        key_map = {
            'up': [pygame.K_w, pygame.K_UP],
            'down': [pygame.K_s, pygame.K_DOWN],
            'left': [pygame.K_a, pygame.K_LEFT],
            'right': [pygame.K_d, pygame.K_RIGHT],
            'fire': [pygame.K_SPACE],
            'boost': [pygame.K_LSHIFT, pygame.K_RSHIFT],
            'brake': [pygame.K_LCTRL, pygame.K_RCTRL],
            'interact': [pygame.K_e],
        }
        
        if key_name in key_map:
            for key in key_map[key_name]:
                if self.keys_pressed[key]:
                    return True
        return False
        
    def get_mouse_pos(self):
        """获取鼠标位置"""
        return self.mouse_pos
        
    def is_mouse_clicked(self, button=0):
        """检查鼠标是否被点击"""
        return self.mouse_buttons[button]
