import tkinter as tk
from tkinter import ttk, messagebox
import math
import random
import time

class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    PAUSED = 'paused'
    GAME_OVER = 'game_over'
    VICTORY = 'victory'

class ShipState:
    NORMAL = 'normal'
    BOOSTING = 'boosting'
    BRAKING = 'braking'
    ATTACKING = 'attacking'

class EnemyState:
    PATROL = 'patrol'
    CHASE = 'chase'
    ATTACK = 'attack'
    FLEE = 'flee'

class SpaceExplorerGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Space Explorer - 2D Space Exploration Game")
        
        self.width = 1200
        self.height = 800
        
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg='#000011')
        self.canvas.pack()
        
        self.game_state = GameState.MENU
        self.current_galaxy = 1
        self.score = 0
        self.resources = 0
        self.resources_needed = 1000
        
        self.player = None
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.resources_items = []
        self.particles = []
        self.stars = []
        
        self.keys = {}
        self.last_shot = 0
        self.shoot_cooldown = 200
        
        self.setup_ui()
        self.create_stars()
        self.game_loop()
    
    def setup_ui(self):
        self.root.bind('<KeyPress>', self.on_key_press)
        self.root.bind('<KeyRelease>', self.on_key_release)
        
        self.ui_frame = tk.Frame(self.root, bg='#000011')
        self.ui_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        self.top_ui = tk.Frame(self.ui_frame, bg='#000011')
        self.top_ui.place(x=10, y=10, width=self.width-20, height=50)
        
        self.score_label = tk.Label(self.top_ui, text="Score: 0", fg='white', bg='#000011', font=('Arial', 12))
        self.score_label.pack(side=tk.LEFT, padx=20)
        
        self.resources_label = tk.Label(self.top_ui, text="Resources: 0/1000", fg='white', bg='#000011', font=('Arial', 12))
        self.resources_label.pack(side=tk.LEFT, padx=20)
        
        self.galaxy_label = tk.Label(self.top_ui, text="Galaxy: 1/3", fg='white', bg='#000011', font=('Arial', 12))
        self.galaxy_label.pack(side=tk.RIGHT, padx=20)
        
        self.fuel_label = tk.Label(self.top_ui, text="Fuel: 100%", fg='white', bg='#000011', font=('Arial', 12))
        self.fuel_label.pack(side=tk.RIGHT, padx=20)
        
        self.left_ui = tk.Frame(self.ui_frame, bg='#000011')
        self.left_ui.place(x=10, y=80, width=150, height=150)
        
        tk.Label(self.left_ui, text="Health", fg='white', bg='#000011').pack(anchor=tk.W)
        self.health_bar = ttk.Progressbar(self.left_ui, length=140, maximum=100, value=100, style='health.Horizontal.TProgressbar')
        self.health_bar.pack(pady=5)
        
        tk.Label(self.left_ui, text="Shield", fg='white', bg='#000011').pack(anchor=tk.W)
        self.shield_bar = ttk.Progressbar(self.left_ui, length=140, maximum=100, value=100, style='shield.Horizontal.TProgressbar')
        self.shield_bar.pack(pady=5)
        
        tk.Label(self.left_ui, text="Fuel", fg='white', bg='#000011').pack(anchor=tk.W)
        self.fuel_bar = ttk.Progressbar(self.left_ui, length=140, maximum=100, value=100, style='fuel.Horizontal.TProgressbar')
        self.fuel_bar.pack(pady=5)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('health.Horizontal.TProgressbar', background='#ff0000', troughcolor='#333333')
        style.configure('shield.Horizontal.TProgressbar', background='#00ffff', troughcolor='#333333')
        style.configure('fuel.Horizontal.TProgressbar', background='#ffcc00', troughcolor='#333333')
        
        self.menu_frame = tk.Frame(self.ui_frame, bg='#000011')
        self.menu_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        tk.Label(self.menu_frame, text="SPACE EXPLORER", fg='white', bg='#000011', font=('Arial', 36, 'bold')).pack(pady=20)
        tk.Label(self.menu_frame, text="Explore the unknown galaxy!", fg='white', bg='#000011', font=('Arial', 14)).pack(pady=10)
        
        self.start_button = tk.Button(self.menu_frame, text="START GAME", command=self.start_game, 
                                     bg='#0066ff', fg='white', font=('Arial', 14), padx=40, pady=10)
        self.start_button.pack(pady=10)
        
        self.pause_frame = tk.Frame(self.ui_frame, bg='#000011')
        self.pause_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.pause_frame.place_forget()
        
        tk.Label(self.pause_frame, text="PAUSED", fg='white', bg='#000011', font=('Arial', 36, 'bold')).pack(pady=20)
        
        self.resume_button = tk.Button(self.pause_frame, text="RESUME", command=self.resume_game,
                                      bg='#0066ff', fg='white', font=('Arial', 14), padx=40, pady=10)
        self.resume_button.pack(pady=10)
        
        self.restart_button = tk.Button(self.pause_frame, text="RESTART", command=self.restart_game,
                                       bg='#0066ff', fg='white', font=('Arial', 14), padx=40, pady=10)
        self.restart_button.pack(pady=10)
        
        self.game_over_frame = tk.Frame(self.ui_frame, bg='#000011')
        self.game_over_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.game_over_frame.place_forget()
        
        tk.Label(self.game_over_frame, text="GAME OVER", fg='red', bg='#000011', font=('Arial', 36, 'bold')).pack(pady=20)
        self.final_score_label = tk.Label(self.game_over_frame, text="Final Score: 0", fg='white', bg='#000011', font=('Arial', 14))
        self.final_score_label.pack(pady=10)
        
        self.retry_button = tk.Button(self.game_over_frame, text="TRY AGAIN", command=self.restart_game,
                                     bg='#0066ff', fg='white', font=('Arial', 14), padx=40, pady=10)
        self.retry_button.pack(pady=10)
        
        self.victory_frame = tk.Frame(self.ui_frame, bg='#000011')
        self.victory_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.victory_frame.place_forget()
        
        tk.Label(self.victory_frame, text="VICTORY!", fg='#00ff00', bg='#000011', font=('Arial', 36, 'bold')).pack(pady=20)
        tk.Label(self.victory_frame, text="You have explored the Unknown Border!", fg='white', bg='#000011', font=('Arial', 14)).pack(pady=5)
        self.victory_score_label = tk.Label(self.victory_frame, text="Final Score: 0", fg='white', bg='#000011', font=('Arial', 14))
        self.victory_score_label.pack(pady=10)
        
        self.play_again_button = tk.Button(self.victory_frame, text="PLAY AGAIN", command=self.restart_game,
                                          bg='#0066ff', fg='white', font=('Arial', 14), padx=40, pady=10)
        self.play_again_button.pack(pady=10)
    
    def on_key_press(self, event):
        self.keys[event.keysym] = True
        if event.keysym == 'Escape' and self.game_state == GameState.PLAYING:
            self.pause_game()
    
    def on_key_release(self, event):
        self.keys[event.keysym] = False
    
    def create_stars(self):
        self.stars = []
        for i in range(200):
            self.stars.append({
                'x': random.randint(0, self.width),
                'y': random.randint(0, self.height),
                'size': random.random() * 2 + 0.5,
                'speed': random.random() * 0.5 + 0.1,
                'brightness': random.random()
            })
    
    def start_game(self):
        self.game_state = GameState.PLAYING
        self.current_galaxy = 1
        self.score = 0
        self.resources = 0
        self.menu_frame.place_forget()
        self.init_level()
    
    def init_level(self):
        self.player = {
            'x': self.width / 2,
            'y': self.height / 2,
            'width': 40,
            'height': 50,
            'speed': 5,
            'base_speed': 5,
            'boost_speed': 7.5,
            'brake_speed': 1.5,
            'angle': -math.pi / 2,
            'health': 100,
            'max_health': 100,
            'shield': 100,
            'max_shield': 100,
            'fuel': 100,
            'max_fuel': 100,
            'current_weapon': 1,
            'state': ShipState.NORMAL,
            'invincible': False,
            'invincible_time': 0
        }
        
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.resources_items = []
        self.particles = []
        
        self.spawn_enemies()
        self.spawn_resources()
    
    def spawn_enemies(self):
        enemy_count = 5 + self.current_galaxy * 2
        for i in range(enemy_count):
            self.spawn_enemy()
        
        if not any(e['type'] == 'boss' for e in self.enemies) and self.current_galaxy >= 1:
            self.spawn_boss()
    
    def spawn_enemy(self):
        types = ['scout', 'fighter']
        enemy_type = random.choice(types)
        
        enemy = {
            'x': random.randint(0, self.width),
            'y': random.randint(0, self.height),
            'type': enemy_type,
            'state': EnemyState.PATROL,
            'angle': random.random() * math.pi * 2,
            'patrol_angle': random.random() * math.pi * 2,
            'patrol_timer': 0,
            'shoot_timer': 0,
            **self.get_enemy_stats(enemy_type)
        }
        
        dist = math.hypot(enemy['x'] - self.player['x'], enemy['y'] - self.player['y'])
        if dist < 200:
            enemy['x'] = (enemy['x'] + self.width / 2) % self.width
            enemy['y'] = (enemy['y'] + self.height / 2) % self.height
        
        self.enemies.append(enemy)
    
    def spawn_boss(self):
        boss = {
            'x': self.width / 2,
            'y': 100,
            'type': 'boss',
            'state': EnemyState.PATROL,
            'angle': math.pi / 2,
            'patrol_angle': 0,
            'patrol_timer': 0,
            'shoot_timer': 0,
            'attack_pattern': 0,
            **self.get_enemy_stats('boss')
        }
        self.enemies.append(boss)
    
    def get_enemy_stats(self, enemy_type):
        stats = {
            'scout': {
                'width': 25,
                'height': 30,
                'speed': 4,
                'health': 30,
                'max_health': 30,
                'damage': 10,
                'shoot_cooldown': 1500,
                'score': 100
            },
            'fighter': {
                'width': 35,
                'height': 40,
                'speed': 2.5,
                'health': 60,
                'max_health': 60,
                'damage': 20,
                'shoot_cooldown': 1000,
                'score': 200
            },
            'boss': {
                'width': 80,
                'height': 100,
                'speed': 1.5,
                'health': 500 * self.current_galaxy,
                'max_health': 500 * self.current_galaxy,
                'damage': 30,
                'shoot_cooldown': 500,
                'score': 1000
            }
        }
        return stats[enemy_type]
    
    def spawn_resources(self):
        resource_count = 10 + self.current_galaxy * 3
        for i in range(resource_count):
            types = ['ore', 'fuel', 'energy']
            resource_type = random.choice(types)
            
            self.resources_items.append({
                'x': random.randint(0, self.width),
                'y': random.randint(0, self.height),
                'type': resource_type,
                'radius': 15,
                'value': 50 if resource_type == 'ore' else 20 if resource_type == 'fuel' else 30,
                'rotation': 0,
                'rotation_speed': random.random() * 0.02 + 0.01
            })
    
    def update(self, delta_time):
        if self.game_state != GameState.PLAYING:
            return
        
        self.update_player(delta_time)
        self.update_enemies(delta_time)
        self.update_bullets(delta_time)
        self.update_resources(delta_time)
        self.update_particles(delta_time)
        self.update_stars(delta_time)
        self.check_collisions()
        self.update_ui()
        self.check_win_condition()
    
    def update_player(self, delta_time):
        move_x = 0
        move_y = 0
        
        if self.keys.get('Up') or self.keys.get('w') or self.keys.get('W'):
            move_y -= 1
        if self.keys.get('Down') or self.keys.get('s') or self.keys.get('S'):
            move_y += 1
        if self.keys.get('Left') or self.keys.get('a') or self.keys.get('A'):
            move_x -= 1
        if self.keys.get('Right') or self.keys.get('d') or self.keys.get('D'):
            move_x += 1
        
        if self.keys.get('Shift_L') or self.keys.get('Shift_R'):
            if self.player['fuel'] > 0:
                self.player['state'] = ShipState.BOOSTING
                self.player['fuel'] -= 0.1
                self.player['speed'] = self.player['boost_speed']
            else:
                self.player['state'] = ShipState.NORMAL
                self.player['speed'] = self.player['base_speed']
        elif self.keys.get('Control_L') or self.keys.get('Control_R'):
            self.player['state'] = ShipState.BRAKING
            self.player['speed'] = self.player['brake_speed']
        else:
            self.player['state'] = ShipState.NORMAL
            self.player['speed'] = self.player['base_speed']
        
        if self.player['state'] == ShipState.NORMAL and self.player['fuel'] < self.player['max_fuel']:
            self.player['fuel'] += 0.05
        
        if move_x != 0 or move_y != 0:
            length = math.hypot(move_x, move_y)
            self.player['x'] += (move_x / length) * self.player['speed']
            self.player['y'] += (move_y / length) * self.player['speed']
            self.player['angle'] = math.atan2(move_y, move_x)
            
            if random.random() > 0.5:
                self.create_thruster_particle()
        
        self.player['x'] = max(self.player['width'] / 2, min(self.width - self.player['width'] / 2, self.player['x']))
        self.player['y'] = max(self.player['height'] / 2, min(self.height - self.player['height'] / 2, self.player['y']))
        
        if self.keys.get('space'):
            self.player_shoot()
        
        if self.player['invincible']:
            self.player['invincible_time'] -= delta_time
            if self.player['invincible_time'] <= 0:
                self.player['invincible'] = False
    
    def player_shoot(self):
        now = time.time() * 1000
        if now - self.last_shot < self.shoot_cooldown:
            return
        if self.player['fuel'] < 5:
            return
        
        self.last_shot = now
        self.player['fuel'] -= 5
        
        bullet_speed = 12
        offset = 25
        
        self.bullets.append({
            'x': self.player['x'] + math.cos(self.player['angle']) * offset,
            'y': self.player['y'] + math.sin(self.player['angle']) * offset,
            'vx': math.cos(self.player['angle']) * bullet_speed,
            'vy': math.sin(self.player['angle']) * bullet_speed,
            'damage': 20,
            'width': 4,
            'height': 15,
            'color': '#00ffff',
            'type': 'laser'
        })
    
    def create_thruster_particle(self):
        angle = self.player['angle'] + math.pi + (random.random() - 0.5) * 0.5
        self.particles.append({
            'x': self.player['x'] - math.cos(self.player['angle']) * 20,
            'y': self.player['y'] - math.sin(self.player['angle']) * 20,
            'vx': math.cos(angle) * (random.random() * 3 + 2),
            'vy': math.sin(angle) * (random.random() * 3 + 2),
            'life': 1,
            'decay': 0.02 + random.random() * 0.02,
            'size': random.random() * 4 + 2,
            'color': '#ff6600' if self.player['state'] == ShipState.BOOSTING else '#ffcc00'
        })
    
    def update_enemies(self, delta_time):
        for enemy in self.enemies:
            dist_to_player = math.hypot(enemy['x'] - self.player['x'], enemy['y'] - self.player['y'])
            angle_to_player = math.atan2(self.player['y'] - enemy['y'], self.player['x'] - enemy['x'])
            
            if enemy['health'] < enemy['max_health'] * 0.2 and enemy['type'] != 'boss':
                enemy['state'] = EnemyState.FLEE
            elif dist_to_player < 400:
                enemy['state'] = EnemyState.ATTACK if dist_to_player < 250 else EnemyState.CHASE
            else:
                enemy['state'] = EnemyState.PATROL
            
            if enemy['state'] == EnemyState.PATROL:
                enemy['patrol_timer'] += delta_time
                if enemy['patrol_timer'] > 2000:
                    enemy['patrol_angle'] += (random.random() - 0.5) * math.pi
                    enemy['patrol_timer'] = 0
                enemy['x'] += math.cos(enemy['patrol_angle']) * enemy['speed'] * 0.5
                enemy['y'] += math.sin(enemy['patrol_angle']) * enemy['speed'] * 0.5
                enemy['angle'] = enemy['patrol_angle']
            elif enemy['state'] == EnemyState.CHASE:
                enemy['angle'] = angle_to_player
                enemy['x'] += math.cos(angle_to_player) * enemy['speed']
                enemy['y'] += math.sin(angle_to_player) * enemy['speed']
            elif enemy['state'] == EnemyState.ATTACK:
                enemy['angle'] = angle_to_player
                enemy['x'] += math.cos(angle_to_player) * enemy['speed'] * 0.3
                enemy['y'] += math.sin(angle_to_player) * enemy['speed'] * 0.3
                
                enemy['shoot_timer'] += delta_time
                if enemy['shoot_timer'] >= enemy['shoot_cooldown']:
                    self.enemy_shoot(enemy)
                    enemy['shoot_timer'] = 0
            elif enemy['state'] == EnemyState.FLEE:
                flee_angle = angle_to_player + math.pi
                enemy['x'] += math.cos(flee_angle) * enemy['speed'] * 1.5
                enemy['y'] += math.sin(flee_angle) * enemy['speed'] * 1.5
            
            enemy['x'] = max(enemy['width'] / 2, min(self.width - enemy['width'] / 2, enemy['x']))
            enemy['y'] = max(enemy['height'] / 2, min(self.height - enemy['height'] / 2, enemy['y']))
        
        self.enemies = [e for e in self.enemies if e['health'] > 0]
        
        if len(self.enemies) < 3 and random.random() < 0.01:
            self.spawn_enemy()
    
    def enemy_shoot(self, enemy):
        bullet_speed = 8 if enemy['type'] == 'boss' else 6
        bullet_count = 3 if enemy['type'] == 'boss' else 1
        
        for i in range(bullet_count):
            spread = (i - 1) * 0.2 if enemy['type'] == 'boss' else 0
            angle = enemy['angle'] + spread
            
            self.enemy_bullets.append({
                'x': enemy['x'] + math.cos(angle) * (enemy['width'] / 2 + 10),
                'y': enemy['y'] + math.sin(angle) * (enemy['height'] / 2 + 10),
                'vx': math.cos(angle) * bullet_speed,
                'vy': math.sin(angle) * bullet_speed,
                'damage': enemy['damage'],
                'radius': 6 if enemy['type'] == 'boss' else 4,
                'color': '#ff0000' if enemy['type'] == 'boss' else '#ff3333'
            })
    
    def update_bullets(self, delta_time):
        self.bullets = [b for b in self.bullets if 0 < b['x'] < self.width and 0 < b['y'] < self.height]
        for bullet in self.bullets:
            bullet['x'] += bullet['vx']
            bullet['y'] += bullet['vy']
        
        self.enemy_bullets = [b for b in self.enemy_bullets if 0 < b['x'] < self.width and 0 < b['y'] < self.height]
        for bullet in self.enemy_bullets:
            bullet['x'] += bullet['vx']
            bullet['y'] += bullet['vy']
    
    def update_resources(self, delta_time):
        for resource in self.resources_items:
            resource['rotation'] += resource['rotation_speed']
    
    def update_particles(self, delta_time):
        self.particles = [p for p in self.particles if p['life'] > 0]
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= particle['decay']
            particle['vx'] *= 0.98
            particle['vy'] *= 0.98
    
    def update_stars(self, delta_time):
        for star in self.stars:
            star['y'] += star['speed']
            if star['y'] > self.height:
                star['y'] = 0
                star['x'] = random.randint(0, self.width)
    
    def check_collisions(self):
        bullets_to_remove = []
        for i, bullet in enumerate(self.bullets):
            for enemy in self.enemies:
                if self.check_collision(bullet, enemy):
                    enemy['health'] -= bullet['damage']
                    bullets_to_remove.append(i)
                    self.create_explosion(bullet['x'], bullet['y'], '#00ffff', 10)
                    
                    if enemy['health'] <= 0:
                        self.score += enemy['score']
                        self.create_explosion(enemy['x'], enemy['y'], '#ff6600', 30)
                        
                        if random.random() > 0.5:
                            self.resources_items.append({
                                'x': enemy['x'],
                                'y': enemy['y'],
                                'type': 'ore',
                                'radius': 15,
                                'value': 30,
                                'rotation': 0,
                                'rotation_speed': 0.02
                            })
                    break
        
        for i in reversed(bullets_to_remove):
            if i < len(self.bullets):
                del self.bullets[i]
        
        if not self.player['invincible']:
            bullets_to_remove = []
            for i, bullet in enumerate(self.enemy_bullets):
                if self.check_circle_collision(bullet, self.player):
                    bullets_to_remove.append(i)
                    self.damage_player(bullet['damage'])
                    self.create_explosion(bullet['x'], bullet['y'], '#ff0000', 10)
            
            for i in reversed(bullets_to_remove):
                if i < len(self.enemy_bullets):
                    del self.enemy_bullets[i]
        
        if not self.player['invincible']:
            for enemy in self.enemies:
                if self.check_collision(self.player, enemy):
                    self.damage_player(20)
                    enemy['health'] -= 30
                    self.create_explosion(
                        (self.player['x'] + enemy['x']) / 2,
                        (self.player['y'] + enemy['y']) / 2,
                        '#ffff00',
                        20
                    )
        
        resources_to_remove = []
        for i, resource in enumerate(self.resources_items):
            if self.check_circle_collision(resource, self.player):
                resources_to_remove.append(i)
                if resource['type'] == 'ore':
                    self.resources += resource['value']
                elif resource['type'] == 'fuel':
                    self.player['fuel'] = min(self.player['max_fuel'], self.player['fuel'] + resource['value'])
                elif resource['type'] == 'energy':
                    self.player['shield'] = min(self.player['max_shield'], self.player['shield'] + resource['value'])
                self.score += 10
        
        for i in reversed(resources_to_remove):
            if i < len(self.resources_items):
                del self.resources_items[i]
    
    def check_collision(self, obj1, obj2):
        return (obj1['x'] < obj2['x'] + obj2['width'] / 2 and
                obj1['x'] + obj1.get('width', 10) > obj2['x'] - obj2['width'] / 2 and
                obj1['y'] < obj2['y'] + obj2['height'] / 2 and
                obj1['y'] + obj1.get('height', 10) > obj2['y'] - obj2['height'] / 2)
    
    def check_circle_collision(self, circle, rect):
        closest_x = max(rect['x'] - rect['width'] / 2, min(circle['x'], rect['x'] + rect['width'] / 2))
        closest_y = max(rect['y'] - rect['height'] / 2, min(circle['y'], rect['y'] + rect['height'] / 2))
        distance = math.hypot(circle['x'] - closest_x, circle['y'] - closest_y)
        return distance < (circle.get('radius', 10))
    
    def damage_player(self, damage):
        if self.player['shield'] > 0:
            shield_damage = min(self.player['shield'], damage)
            self.player['shield'] -= shield_damage
            damage -= shield_damage
        
        self.player['health'] -= damage
        self.player['invincible'] = True
        self.player['invincible_time'] = 1000
        
        if self.player['health'] <= 0:
            self.game_over()
    
    def create_explosion(self, x, y, color, count):
        for i in range(count):
            angle = random.random() * math.pi * 2
            speed = random.random() * 5 + 2
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': 1,
                'decay': 0.02 + random.random() * 0.02,
                'size': random.random() * 5 + 2,
                'color': color
            })
    
    def update_ui(self):
        self.score_label.config(text=f"Score: {self.score}")
        self.resources_label.config(text=f"Resources: {self.resources}/{self.resources_needed}")
        self.galaxy_label.config(text=f"Galaxy: {self.current_galaxy}/3")
        self.fuel_label.config(text=f"Fuel: {round(self.player['fuel'])}%")
        
        self.health_bar['value'] = self.player['health']
        self.shield_bar['value'] = self.player['shield']
        self.fuel_bar['value'] = self.player['fuel']
    
    def check_win_condition(self):
        if self.resources >= self.resources_needed:
            boss_defeated = not any(e['type'] == 'boss' for e in self.enemies)
            if boss_defeated:
                if self.current_galaxy < 3:
                    self.current_galaxy += 1
                    self.resources = 0
                    self.init_level()
                else:
                    self.victory()
    
    def pause_game(self):
        self.game_state = GameState.PAUSED
        self.pause_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def resume_game(self):
        self.game_state = GameState.PLAYING
        self.pause_frame.place_forget()
    
    def restart_game(self):
        self.pause_frame.place_forget()
        self.game_over_frame.place_forget()
        self.victory_frame.place_forget()
        self.start_game()
    
    def game_over(self):
        self.game_state = GameState.GAME_OVER
        self.final_score_label.config(text=f"Final Score: {self.score}")
        self.game_over_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def victory(self):
        self.game_state = GameState.VICTORY
        self.victory_score_label.config(text=f"Final Score: {self.score}")
        self.victory_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def render(self):
        self.canvas.delete('all')
        
        self.render_stars()
        
        if self.game_state == GameState.MENU:
            return
        
        self.render_resources()
        self.render_bullets()
        self.render_enemies()
        self.render_player()
        self.render_particles()
    
    def render_stars(self):
        for star in self.stars:
            alpha = int((0.3 + star['brightness'] * 0.7) * 255)
            color = f'#{alpha:02x}{alpha:02x}{alpha:02x}'
            self.canvas.create_oval(
                star['x'] - star['size'],
                star['y'] - star['size'],
                star['x'] + star['size'],
                star['y'] + star['size'],
                fill=color,
                outline=''
            )
    
    def render_player(self):
        if not self.player:
            return
        
        x, y = self.player['x'], self.player['y']
        angle = self.player['angle'] + math.pi / 2
        
        points = [
            (x, y - self.player['height'] / 2),
            (x - self.player['width'] / 2, y + self.player['height'] / 2),
            (x + self.player['width'] / 2, y + self.player['height'] / 2)
        ]
        
        rotated_points = []
        for px, py in points:
            dx = px - x
            dy = py - y
            rx = dx * math.cos(angle) - dy * math.sin(angle)
            ry = dx * math.sin(angle) + dy * math.cos(angle)
            rotated_points.append((x + rx, y + ry))
        
        if self.player['invincible'] and int(time.time() * 10) % 2 == 0:
            fill_color = '#6699ff'
        else:
            fill_color = '#3366ff'
        
        self.canvas.create_polygon(rotated_points, fill=fill_color, outline='#6699ff', width=2)
        
        cockpit_points = [
            (x, y - self.player['height'] / 2 + 10),
            (x - self.player['width'] / 3, y + self.player['height'] / 4),
            (x + self.player['width'] / 3, y + self.player['height'] / 4)
        ]
        
        rotated_cockpit = []
        for px, py in cockpit_points:
            dx = px - x
            dy = py - y
            rx = dx * math.cos(angle) - dy * math.sin(angle)
            ry = dx * math.sin(angle) + dy * math.cos(angle)
            rotated_cockpit.append((x + rx, y + ry))
        
        self.canvas.create_polygon(rotated_cockpit, fill='#00ffff', outline='')
        
        if self.player['shield'] > 0:
            shield_intensity = self.player['shield'] / self.player['max_shield']
            if shield_intensity > 0.5:
                shield_color = '#00ffff'
            elif shield_intensity > 0.25:
                shield_color = '#00cccc'
            else:
                shield_color = '#009999'
            self.canvas.create_oval(
                x - self.player['width'] / 2 - 10,
                y - self.player['height'] / 2 - 10,
                x + self.player['width'] / 2 + 10,
                y + self.player['height'] / 2 + 10,
                outline=shield_color,
                width=3
            )
    
    def render_enemies(self):
        for enemy in self.enemies:
            x, y = enemy['x'], enemy['y']
            angle = enemy['angle'] + math.pi / 2
            
            if enemy['type'] == 'scout':
                points = [
                    (x, y - enemy['height'] / 2),
                    (x - enemy['width'] / 2, y + enemy['height'] / 2),
                    (x + enemy['width'] / 2, y + enemy['height'] / 2)
                ]
                color = '#ff3333'
            elif enemy['type'] == 'fighter':
                points = [
                    (x, y - enemy['height'] / 2),
                    (x - enemy['width'] / 2, y),
                    (x - enemy['width'] / 3, y + enemy['height'] / 2),
                    (x + enemy['width'] / 3, y + enemy['height'] / 2),
                    (x + enemy['width'] / 2, y)
                ]
                color = '#ff6600'
            else:
                points = [
                    (x, y - enemy['height'] / 2),
                    (x - enemy['width'] / 2, y - enemy['height'] / 4),
                    (x - enemy['width'] / 2, y + enemy['height'] / 4),
                    (x - enemy['width'] / 3, y + enemy['height'] / 2),
                    (x + enemy['width'] / 3, y + enemy['height'] / 2),
                    (x + enemy['width'] / 2, y + enemy['height'] / 4),
                    (x + enemy['width'] / 2, y - enemy['height'] / 4)
                ]
                color = '#cc0000'
            
            rotated_points = []
            for px, py in points:
                dx = px - x
                dy = py - y
                rx = dx * math.cos(angle) - dy * math.sin(angle)
                ry = dx * math.sin(angle) + dy * math.cos(angle)
                rotated_points.append((x + rx, y + ry))
            
            self.canvas.create_polygon(rotated_points, fill=color, outline='#ff6666', width=2)
            
            if enemy['type'] == 'boss':
                self.canvas.create_oval(x - 20, y - 20, x + 20, y + 20, fill='#ff0000', outline='')
            
            health_percent = enemy['health'] / enemy['max_health']
            bar_color = '#00ff00' if health_percent > 0.5 else '#ffff00' if health_percent > 0.25 else '#ff0000'
            self.canvas.create_rectangle(x - 25, y - enemy['height'] / 2 - 15, x + 25, y - enemy['height'] / 2 - 10, fill='#333333', outline='')
            self.canvas.create_rectangle(x - 25, y - enemy['height'] / 2 - 15, x - 25 + 50 * health_percent, y - enemy['height'] / 2 - 10, fill=bar_color, outline='')
    
    def render_bullets(self):
        for bullet in self.bullets:
            x, y = bullet['x'], bullet['y']
            angle = math.atan2(bullet['vy'], bullet['vx']) + math.pi / 2
            
            if bullet['type'] == 'laser':
                points = [
                    (x - bullet['width'] / 2, y - bullet['height'] / 2),
                    (x + bullet['width'] / 2, y - bullet['height'] / 2),
                    (x + bullet['width'] / 2, y + bullet['height'] / 2),
                    (x - bullet['width'] / 2, y + bullet['height'] / 2)
                ]
                
                rotated_points = []
                for px, py in points:
                    dx = px - x
                    dy = py - y
                    rx = dx * math.cos(angle) - dy * math.sin(angle)
                    ry = dx * math.sin(angle) + dy * math.cos(angle)
                    rotated_points.append((x + rx, y + ry))
                
                self.canvas.create_polygon(rotated_points, fill=bullet['color'], outline='')
            else:
                self.canvas.create_oval(x - 4, y - 6, x + 4, y + 6, fill=bullet['color'], outline='')
        
        for bullet in self.enemy_bullets:
            self.canvas.create_oval(
                bullet['x'] - bullet['radius'],
                bullet['y'] - bullet['radius'],
                bullet['x'] + bullet['radius'],
                bullet['y'] + bullet['radius'],
                fill=bullet['color'],
                outline=''
            )
    
    def render_resources(self):
        for resource in self.resources_items:
            x, y = resource['x'], resource['y']
            rotation = resource['rotation']
            
            colors = {
                'ore': '#ffcc00',
                'fuel': '#00ff00',
                'energy': '#00ccff'
            }
            color = colors[resource['type']]
            
            points = []
            for i in range(6):
                angle = (i / 6) * math.pi * 2 + rotation
                px = x + math.cos(angle) * resource['radius']
                py = y + math.sin(angle) * resource['radius']
                points.append((px, py))
            
            self.canvas.create_polygon(points, fill=color, outline='', stipple='gray50')
    
    def render_particles(self):
        for particle in self.particles:
            color = particle['color']
            size = particle['size'] * particle['life']
            if size > 0.5:
                self.canvas.create_oval(
                    particle['x'] - size,
                    particle['y'] - size,
                    particle['x'] + size,
                    particle['y'] + size,
                    fill=color,
                    outline=''
                )
    
    def game_loop(self):
        current_time = time.time() * 1000
        delta_time = current_time - getattr(self, 'last_time', current_time)
        self.last_time = current_time
        
        self.update(delta_time)
        self.render()
        
        self.root.after(16, self.game_loop)

if __name__ == '__main__':
    root = tk.Tk()
    game = SpaceExplorerGame(root)
    root.mainloop()