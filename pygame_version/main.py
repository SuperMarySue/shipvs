import pygame
import math
import random
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Tuple, Optional

pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

class Colors:
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 100, 255)
    YELLOW = (255, 255, 0)
    ORANGE = (255, 165, 0)
    PURPLE = (150, 0, 255)
    CYAN = (0, 255, 255)
    GRAY = (128, 128, 128)
    DARK_GRAY = (64, 64, 64)
    LIGHT_BLUE = (100, 150, 255)
    DARK_BLUE = (20, 40, 80)

class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()

class ShipState(Enum):
    NORMAL = auto()
    BOOSTING = auto()
    BRAKING = auto()
    TURNING = auto()
    ATTACKING = auto()

class EnemyState(Enum):
    PATROL = auto()
    CHASE = auto()
    ATTACK = auto()
    FLEE = auto()

class ResourceType(Enum):
    ORE = auto()
    FUEL = auto()
    ENERGY = auto()

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: Tuple[int, int, int]
    size: float

class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []
    
    def emit(self, x: float, y: float, count: int, color: Tuple[int, int, int], 
             spread: float = 5.0, speed: float = 3.0, life: float = 30.0, size: float = 3.0):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            vel = random.uniform(speed * 0.5, speed)
            self.particles.append(Particle(
                x=x + random.uniform(-spread, spread),
                y=y + random.uniform(-spread, spread),
                vx=math.cos(angle) * vel,
                vy=math.sin(angle) * vel,
                life=life,
                max_life=life,
                color=color,
                size=size
            ))
    
    def emit_thruster(self, x: float, y: float, angle: float, intensity: float = 1.0):
        count = int(3 * intensity)
        for _ in range(count):
            spread_angle = angle + random.uniform(-0.3, 0.3)
            vel = random.uniform(2, 5) * intensity
            self.particles.append(Particle(
                x=x + random.uniform(-3, 3),
                y=y + random.uniform(-3, 3),
                vx=math.cos(spread_angle) * vel,
                vy=math.sin(spread_angle) * vel,
                life=random.uniform(15, 30),
                max_life=30,
                color=random.choice([Colors.ORANGE, Colors.YELLOW, Colors.RED]),
                size=random.uniform(2, 4)
            ))
    
    def emit_explosion(self, x: float, y: float, size: float = 1.0):
        count = int(30 * size)
        self.emit(x, y, count, Colors.ORANGE, spread=10 * size, speed=6 * size, life=40, size=4)
        self.emit(x, y, count // 2, Colors.YELLOW, spread=5 * size, speed=4 * size, life=30, size=3)
    
    def update(self):
        for p in self.particles[:]:
            p.x += p.vx
            p.y += p.vy
            p.life -= 1
            p.vx *= 0.98
            p.vy *= 0.98
            if p.life <= 0:
                self.particles.remove(p)
    
    def draw(self, surface: pygame.Surface):
        for p in self.particles:
            alpha = int(255 * (p.life / p.max_life))
            color = (*p.color[:3], alpha)
            size = int(p.size * (p.life / p.max_life))
            if size > 0:
                pygame.draw.circle(surface, p.color, (int(p.x), int(p.y)), size)

class Star:
    def __init__(self, x: float, y: float, size: float, brightness: float, layer: int):
        self.x = x
        self.y = y
        self.size = size
        self.brightness = brightness
        self.layer = layer
        self.twinkle = random.uniform(0, 2 * math.pi)
    
    def update(self, camera_x: float, camera_y: float):
        parallax = 0.1 + self.layer * 0.1
        self.screen_x = self.x - camera_x * parallax
        self.screen_y = self.y - camera_y * parallax
        self.twinkle += 0.05
    
    def draw(self, surface: pygame.Surface):
        brightness = int(self.brightness * (0.7 + 0.3 * math.sin(self.twinkle)))
        color = (brightness, brightness, brightness)
        if 0 <= self.screen_x <= SCREEN_WIDTH and 0 <= self.screen_y <= SCREEN_HEIGHT:
            pygame.draw.circle(surface, color, (int(self.screen_x), int(self.screen_y)), int(self.size))

class Background:
    def __init__(self):
        self.stars: List[Star] = []
        for layer in range(3):
            for _ in range(100):
                self.stars.append(Star(
                    x=random.uniform(-2000, 2000),
                    y=random.uniform(-2000, 2000),
                    size=random.uniform(1, 3),
                    brightness=random.randint(100, 255),
                    layer=layer
                ))
        self.nebula_offset = random.uniform(0, 1000)
    
    def update(self, camera_x: float, camera_y: float):
        for star in self.stars:
            star.update(camera_x, camera_y)
    
    def draw(self, surface: pygame.Surface):
        surface.fill(Colors.DARK_BLUE)
        for star in self.stars:
            star.draw(surface)

class Resource:
    def __init__(self, x: float, y: float, resource_type: ResourceType):
        self.x = x
        self.y = y
        self.type = resource_type
        self.radius = 15
        self.collected = False
        self.bob_offset = random.uniform(0, 2 * math.pi)
        self.value = random.randint(10, 30)
        
        if resource_type == ResourceType.ORE:
            self.color = Colors.GRAY
        elif resource_type == ResourceType.FUEL:
            self.color = Colors.YELLOW
        else:
            self.color = Colors.CYAN
    
    def update(self):
        self.bob_offset += 0.05
    
    def draw(self, surface: pygame.Surface, camera_x: float, camera_y: float):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y + math.sin(self.bob_offset) * 3
        
        if -50 <= screen_x <= SCREEN_WIDTH + 50 and -50 <= screen_y <= SCREEN_HEIGHT + 50:
            pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), self.radius)
            pygame.draw.circle(surface, Colors.WHITE, (int(screen_x), int(screen_y)), self.radius, 2)

class Asteroid:
    def __init__(self, x: float, y: float, size: float = None):
        self.x = x
        self.y = y
        self.radius = size or random.uniform(20, 50)
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-1, 1)
        self.rotation = random.uniform(0, 2 * math.pi)
        self.rotation_speed = random.uniform(-0.02, 0.02)
        self.vertices = self._generate_vertices()
    
    def _generate_vertices(self) -> List[Tuple[float, float]]:
        vertices = []
        num_vertices = random.randint(7, 12)
        for i in range(num_vertices):
            angle = (2 * math.pi / num_vertices) * i
            dist = self.radius * random.uniform(0.7, 1.0)
            vertices.append((math.cos(angle) * dist, math.sin(angle) * dist))
        return vertices
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rotation += self.rotation_speed
    
    def draw(self, surface: pygame.Surface, camera_x: float, camera_y: float):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if -100 <= screen_x <= SCREEN_WIDTH + 100 and -100 <= screen_y <= SCREEN_HEIGHT + 100:
            rotated_vertices = []
            for vx, vy in self.vertices:
                rx = vx * math.cos(self.rotation) - vy * math.sin(self.rotation)
                ry = vx * math.sin(self.rotation) + vy * math.cos(self.rotation)
                rotated_vertices.append((screen_x + rx, screen_y + ry))
            
            pygame.draw.polygon(surface, Colors.DARK_GRAY, rotated_vertices)
            pygame.draw.polygon(surface, Colors.GRAY, rotated_vertices, 2)

class Bullet:
    def __init__(self, x: float, y: float, angle: float, speed: float, damage: float, is_enemy: bool = False):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = speed
        self.damage = damage
        self.is_enemy = is_enemy
        self.radius = 5
        self.life = 120
        self.color = Colors.RED if is_enemy else Colors.CYAN
    
    def update(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        self.life -= 1
    
    def draw(self, surface: pygame.Surface, camera_x: float, camera_y: float):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if 0 <= screen_x <= SCREEN_WIDTH and 0 <= screen_y <= SCREEN_HEIGHT:
            end_x = screen_x - math.cos(self.angle) * 15
            end_y = screen_y - math.sin(self.angle) * 15
            pygame.draw.line(surface, self.color, (screen_x, screen_y), (end_x, end_y), 3)

class Enemy:
    def __init__(self, x: float, y: float, enemy_type: str = "scout"):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.state = EnemyState.PATROL
        self.angle = random.uniform(0, 2 * math.pi)
        self.vx = 0.0
        self.vy = 0.0
        self.attack_cooldown = 0
        self.patrol_target = (x + random.uniform(-200, 200), y + random.uniform(-200, 200))
        
        if enemy_type == "scout":
            self.max_health = 30
            self.speed = 4.0
            self.damage = 5
            self.radius = 15
            self.color = Colors.GREEN
            self.score_value = 100
        elif enemy_type == "fighter":
            self.max_health = 80
            self.speed = 2.5
            self.damage = 15
            self.radius = 25
            self.color = Colors.ORANGE
            self.score_value = 250
        else:
            self.max_health = 500
            self.speed = 1.5
            self.damage = 30
            self.radius = 60
            self.color = Colors.PURPLE
            self.score_value = 1000
            self.attack_pattern = 0
        
        self.health = self.max_health
    
    def update(self, player_x: float, player_y: float, bullets: List[Bullet]):
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if self.health < self.max_health * 0.2:
            self.state = EnemyState.FLEE
        elif distance < 400:
            self.state = EnemyState.ATTACK
        elif distance < 600:
            self.state = EnemyState.CHASE
        else:
            self.state = EnemyState.PATROL
        
        target_angle = math.atan2(dy, dx)
        
        if self.state == EnemyState.PATROL:
            patrol_dx = self.patrol_target[0] - self.x
            patrol_dy = self.patrol_target[1] - self.y
            patrol_dist = math.sqrt(patrol_dx * patrol_dx + patrol_dy * patrol_dy)
            
            if patrol_dist < 50:
                self.patrol_target = (
                    self.x + random.uniform(-300, 300),
                    self.y + random.uniform(-300, 300)
                )
            else:
                target_angle = math.atan2(patrol_dy, patrol_dx)
                self.vx = math.cos(target_angle) * self.speed * 0.5
                self.vy = math.sin(target_angle) * self.speed * 0.5
        
        elif self.state == EnemyState.CHASE:
            angle_diff = target_angle - self.angle
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            self.angle += angle_diff * 0.05
            self.vx = math.cos(self.angle) * self.speed
            self.vy = math.sin(self.angle) * self.speed
        
        elif self.state == EnemyState.ATTACK:
            if distance > 150:
                self.vx = math.cos(target_angle) * self.speed
                self.vy = math.sin(target_angle) * self.speed
            else:
                self.vx *= 0.95
                self.vy *= 0.95
            
            if self.attack_cooldown <= 0:
                if self.enemy_type == "boss":
                    self.attack_pattern = (self.attack_pattern + 1) % 3
                    if self.attack_pattern == 0:
                        for i in range(8):
                            angle = self.angle + i * math.pi / 4
                            bullets.append(Bullet(self.x, self.y, angle, 5, self.damage, True))
                    elif self.attack_pattern == 1:
                        bullets.append(Bullet(self.x, self.y, target_angle, 8, self.damage, True))
                        bullets.append(Bullet(self.x, self.y, target_angle + 0.2, 8, self.damage, True))
                        bullets.append(Bullet(self.x, self.y, target_angle - 0.2, 8, self.damage, True))
                    else:
                        for i in range(3):
                            bullets.append(Bullet(self.x, self.y, target_angle + i * 0.3 - 0.3, 6, self.damage, True))
                    self.attack_cooldown = 60
                else:
                    bullets.append(Bullet(self.x, self.y, target_angle, 6, self.damage, True))
                    self.attack_cooldown = 90 if self.enemy_type == "fighter" else 60
        
        elif self.state == EnemyState.FLEE:
            flee_angle = target_angle + math.pi
            self.vx = math.cos(flee_angle) * self.speed * 1.2
            self.vy = math.sin(flee_angle) * self.speed * 1.2
        
        self.x += self.vx
        self.y += self.vy
        self.attack_cooldown -= 1
        
        if self.state in [EnemyState.CHASE, EnemyState.ATTACK]:
            self.angle = math.atan2(dy, dx)
    
    def draw(self, surface: pygame.Surface, camera_x: float, camera_y: float):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if -100 <= screen_x <= SCREEN_WIDTH + 100 and -100 <= screen_y <= SCREEN_HEIGHT + 100:
            if self.enemy_type == "scout":
                points = [
                    (screen_x + math.cos(self.angle) * self.radius, 
                     screen_y + math.sin(self.angle) * self.radius),
                    (screen_x + math.cos(self.angle + 2.5) * self.radius * 0.7, 
                     screen_y + math.sin(self.angle + 2.5) * self.radius * 0.7),
                    (screen_x + math.cos(self.angle - 2.5) * self.radius * 0.7, 
                     screen_y + math.sin(self.angle - 2.5) * self.radius * 0.7)
                ]
                pygame.draw.polygon(surface, self.color, points)
            
            elif self.enemy_type == "fighter":
                pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), int(self.radius))
                pygame.draw.circle(surface, Colors.WHITE, (int(screen_x), int(screen_y)), int(self.radius), 2)
                for i in range(4):
                    wing_angle = self.angle + i * math.pi / 2
                    wx = screen_x + math.cos(wing_angle) * self.radius * 1.3
                    wy = screen_y + math.sin(wing_angle) * self.radius * 1.3
                    pygame.draw.circle(surface, self.color, (int(wx), int(wy)), 8)
            
            else:
                pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), int(self.radius))
                pygame.draw.circle(surface, Colors.WHITE, (int(screen_x), int(screen_y)), int(self.radius), 3)
                for i in range(6):
                    turret_angle = self.angle + i * math.pi / 3
                    tx = screen_x + math.cos(turret_angle) * self.radius * 0.7
                    ty = screen_y + math.sin(turret_angle) * self.radius * 0.7
                    pygame.draw.circle(surface, Colors.RED, (int(tx), int(ty)), 10)
            
            health_width = self.radius * 2
            health_height = 4
            health_x = screen_x - health_width / 2
            health_y = screen_y - self.radius - 15
            pygame.draw.rect(surface, Colors.DARK_GRAY, (health_x, health_y, health_width, health_height))
            health_fill = (self.health / self.max_health) * health_width
            pygame.draw.rect(surface, Colors.RED, (health_x, health_y, health_fill, health_height))

class Spaceship:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = -math.pi / 2
        self.state = ShipState.NORMAL
        
        self.max_health = 100
        self.health = self.max_health
        self.max_shield = 50
        self.shield = self.max_shield
        self.max_fuel = 100
        self.fuel = self.max_fuel
        self.max_energy = 100
        self.energy = self.max_energy
        
        self.base_speed = 5.0
        self.current_speed = self.base_speed
        self.boost_multiplier = 1.5
        self.brake_multiplier = 0.3
        
        self.weapon_damage = 20
        self.fire_rate = 15
        self.fire_cooldown = 0
        
        self.radius = 20
        self.invincible_timer = 0
        self.shield_flash_timer = 0
    
    def update(self, keys, bullets: List[Bullet], particle_system: ParticleSystem):
        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.shield_flash_timer > 0:
            self.shield_flash_timer -= 1
        
        rotation_speed = 0.08
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.angle -= rotation_speed
            self.state = ShipState.TURNING
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.angle += rotation_speed
            self.state = ShipState.TURNING
        
        speed_mult = 1.0
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            if self.fuel > 0:
                speed_mult = self.boost_multiplier
                self.fuel -= 0.5
                self.state = ShipState.BOOSTING
                particle_system.emit_thruster(
                    self.x - math.cos(self.angle) * 25,
                    self.y - math.sin(self.angle) * 25,
                    self.angle + math.pi,
                    2.0
                )
        elif keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]:
            speed_mult = self.brake_multiplier
            self.state = ShipState.BRAKING
            self.vx *= 0.95
            self.vy *= 0.95
        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vx += math.cos(self.angle) * 0.3 * speed_mult
            self.vy += math.sin(self.angle) * 0.3 * speed_mult
            if self.state not in [ShipState.BOOSTING, ShipState.BRAKING]:
                self.state = ShipState.NORMAL
            particle_system.emit_thruster(
                self.x - math.cos(self.angle) * 25,
                self.y - math.sin(self.angle) * 25,
                self.angle + math.pi,
                1.0
            )
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.vx -= math.cos(self.angle) * 0.2
            self.vy -= math.sin(self.angle) * 0.2
        
        if keys[pygame.K_SPACE]:
            if self.fire_cooldown <= 0 and self.energy >= 5:
                bullets.append(Bullet(
                    self.x + math.cos(self.angle) * 30,
                    self.y + math.sin(self.angle) * 30,
                    self.angle,
                    10,
                    self.weapon_damage
                ))
                self.fire_cooldown = self.fire_rate
                self.energy -= 5
                self.state = ShipState.ATTACKING
        
        max_speed = self.base_speed * speed_mult
        current_speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
        if current_speed > max_speed:
            self.vx = (self.vx / current_speed) * max_speed
            self.vy = (self.vy / current_speed) * max_speed
        
        self.x += self.vx
        self.y += self.vy
        
        self.vx *= 0.99
        self.vy *= 0.99
        
        self.energy = min(self.max_energy, self.energy + 0.1)
    
    def take_damage(self, damage: float):
        if self.invincible_timer > 0:
            return
        
        if self.shield > 0:
            shield_damage = min(self.shield, damage)
            self.shield -= shield_damage
            damage -= shield_damage
            self.shield_flash_timer = 10
        
        if damage > 0:
            self.health -= damage
        
        self.invincible_timer = 30
    
    def draw(self, surface: pygame.Surface, camera_x: float, camera_y: float):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        points = [
            (screen_x + math.cos(self.angle) * self.radius * 1.5, 
             screen_y + math.sin(self.angle) * self.radius * 1.5),
            (screen_x + math.cos(self.angle + 2.3) * self.radius, 
             screen_y + math.sin(self.angle + 2.3) * self.radius),
            (screen_x + math.cos(self.angle + math.pi) * self.radius * 0.5, 
             screen_y + math.sin(self.angle + math.pi) * self.radius * 0.5),
            (screen_x + math.cos(self.angle - 2.3) * self.radius, 
             screen_y + math.sin(self.angle - 2.3) * self.radius)
        ]
        
        ship_color = Colors.LIGHT_BLUE
        if self.invincible_timer > 0 and self.invincible_timer % 6 < 3:
            ship_color = Colors.WHITE
        
        pygame.draw.polygon(surface, ship_color, points)
        pygame.draw.polygon(surface, Colors.WHITE, points, 2)
        
        if self.shield_flash_timer > 0:
            pygame.draw.circle(surface, Colors.CYAN, (int(screen_x), int(screen_y)), int(self.radius * 1.5), 2)

class Galaxy:
    def __init__(self, name: str, difficulty: int):
        self.name = name
        self.difficulty = difficulty
        self.explored = False
        self.boss_defeated = False

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Explorer - 太空探索者")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 72)
        
        self.state = GameState.MENU
        self.background = Background()
        self.particle_system = ParticleSystem()
        
        self.reset_game()
    
    def reset_game(self):
        self.player = Spaceship(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.camera_x = self.player.x - SCREEN_WIDTH // 2
        self.camera_y = self.player.y - SCREEN_HEIGHT // 2
        
        self.bullets: List[Bullet] = []
        self.enemies: List[Enemy] = []
        self.asteroids: List[Asteroid] = []
        self.resources: List[Resource] = []
        
        self.score = 0
        self.total_resources = 0
        
        self.galaxies = [
            Galaxy("Alpha星系", 1),
            Galaxy("Beta星系", 2),
            Galaxy("Gamma星系", 3)
        ]
        self.current_galaxy_index = 0
        
        self.spawn_world()
    
    def spawn_world(self):
        for _ in range(20):
            self.asteroids.append(Asteroid(
                self.player.x + random.uniform(-1500, 1500),
                self.player.y + random.uniform(-1500, 1500)
            ))
        
        for _ in range(15):
            self.resources.append(Resource(
                self.player.x + random.uniform(-1500, 1500),
                self.player.y + random.uniform(-1500, 1500),
                random.choice(list(ResourceType))
            ))
        
        for _ in range(5):
            self.enemies.append(Enemy(
                self.player.x + random.uniform(-1000, 1000),
                self.player.y + random.uniform(-1000, 1000),
                "scout"
            ))
        
        for _ in range(3):
            self.enemies.append(Enemy(
                self.player.x + random.uniform(-1200, 1200),
                self.player.y + random.uniform(-1200, 1200),
                "fighter"
            ))
        
        self.enemies.append(Enemy(
            self.player.x + random.choice([-800, 800]),
            self.player.y + random.choice([-800, 800]),
            "boss"
        ))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.PLAYING
                        self.reset_game()
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_e:
                        self.try_interact()
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                
                elif self.state in [GameState.GAME_OVER, GameState.VICTORY]:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.MENU
        
        return True
    
    def try_interact(self):
        for resource in self.resources:
            if not resource.collected:
                dx = resource.x - self.player.x
                dy = resource.y - self.player.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < self.player.radius + resource.radius + 30:
                    resource.collected = True
                    self.total_resources += resource.value
                    
                    if resource.type == ResourceType.ORE:
                        self.score += resource.value
                    elif resource.type == ResourceType.FUEL:
                        self.player.fuel = min(self.player.max_fuel, self.player.fuel + resource.value)
                    else:
                        self.player.energy = min(self.player.max_energy, self.player.energy + resource.value)
                    
                    self.particle_system.emit(resource.x, resource.y, 10, resource.color)
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.bullets, self.particle_system)
        
        self.camera_x += (self.player.x - SCREEN_WIDTH // 2 - self.camera_x) * 0.1
        self.camera_y += (self.player.y - SCREEN_HEIGHT // 2 - self.camera_y) * 0.1
        
        self.background.update(self.camera_x, self.camera_y)
        self.particle_system.update()
        
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.life <= 0:
                self.bullets.remove(bullet)
        
        for enemy in self.enemies[:]:
            enemy.update(self.player.x, self.player.y, self.bullets)
        
        for asteroid in self.asteroids:
            asteroid.update()
        
        for resource in self.resources:
            resource.update()
        
        self.check_collisions()
        
        if self.player.health <= 0:
            self.state = GameState.GAME_OVER
        
        if self.total_resources >= 1000:
            bosses_alive = any(e.enemy_type == "boss" and e.health > 0 for e in self.enemies)
            if not bosses_alive and self.current_galaxy_index >= len(self.galaxies) - 1:
                self.state = GameState.VICTORY
    
    def check_collisions(self):
        for bullet in self.bullets[:]:
            if not bullet.is_enemy:
                for enemy in self.enemies[:]:
                    dx = bullet.x - enemy.x
                    dy = bullet.y - enemy.y
                    dist = math.sqrt(dx * dx + dy * dy)
                    if dist < bullet.radius + enemy.radius:
                        enemy.health -= bullet.damage
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        
                        if enemy.health <= 0:
                            self.score += enemy.score_value
                            self.particle_system.emit_explosion(enemy.x, enemy.y, 2 if enemy.enemy_type == "boss" else 1)
                            self.enemies.remove(enemy)
                            
                            for _ in range(3):
                                self.resources.append(Resource(
                                    enemy.x + random.uniform(-30, 30),
                                    enemy.y + random.uniform(-30, 30),
                                    random.choice(list(ResourceType))
                                ))
                        break
            else:
                dx = bullet.x - self.player.x
                dy = bullet.y - self.player.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < bullet.radius + self.player.radius:
                    self.player.take_damage(bullet.damage)
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
        
        for asteroid in self.asteroids:
            dx = asteroid.x - self.player.x
            dy = asteroid.y - self.player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < asteroid.radius + self.player.radius:
                self.player.take_damage(10)
                self.player.vx *= -0.5
                self.player.vy *= -0.5
        
        for resource in self.resources:
            if not resource.collected:
                dx = resource.x - self.player.x
                dy = resource.y - self.player.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < resource.radius + self.player.radius:
                    resource.collected = True
                    self.total_resources += resource.value
                    
                    if resource.type == ResourceType.ORE:
                        self.score += resource.value
                    elif resource.type == ResourceType.FUEL:
                        self.player.fuel = min(self.player.max_fuel, self.player.fuel + resource.value)
                    else:
                        self.player.energy = min(self.player.max_energy, self.player.energy + resource.value)
                    
                    self.particle_system.emit(resource.x, resource.y, 10, resource.color)
        
        for enemy in self.enemies:
            dx = enemy.x - self.player.x
            dy = enemy.y - self.player.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < enemy.radius + self.player.radius:
                self.player.take_damage(enemy.damage)
    
    def draw_ui(self):
        health_bar_width = 200
        health_bar_height = 20
        pygame.draw.rect(self.screen, Colors.DARK_GRAY, (20, 20, health_bar_width, health_bar_height))
        health_fill = (self.player.health / self.player.max_health) * health_bar_width
        pygame.draw.rect(self.screen, Colors.RED, (20, 20, health_fill, health_bar_height))
        pygame.draw.rect(self.screen, Colors.WHITE, (20, 20, health_bar_width, health_bar_height), 2)
        health_text = self.small_font.render(f"HP: {int(self.player.health)}/{self.player.max_health}", True, Colors.WHITE)
        self.screen.blit(health_text, (25, 23))
        
        shield_bar_width = 200
        shield_bar_height = 15
        pygame.draw.rect(self.screen, Colors.DARK_GRAY, (20, 45, shield_bar_width, shield_bar_height))
        shield_fill = (self.player.shield / self.player.max_shield) * shield_bar_width
        pygame.draw.rect(self.screen, Colors.CYAN, (20, 45, shield_fill, shield_bar_height))
        pygame.draw.rect(self.screen, Colors.WHITE, (20, 45, shield_bar_width, shield_bar_height), 2)
        
        score_text = self.font.render(f"Score: {self.score}", True, Colors.WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 20))
        
        resource_text = self.font.render(f"Resources: {self.total_resources}/1000", True, Colors.YELLOW)
        self.screen.blit(resource_text, (SCREEN_WIDTH // 2 - resource_text.get_width() // 2, 50))
        
        fuel_text = self.small_font.render(f"Fuel: {int(self.player.fuel)}", True, Colors.YELLOW)
        self.screen.blit(fuel_text, (SCREEN_WIDTH - 120, 20))
        
        energy_text = self.small_font.render(f"Energy: {int(self.player.energy)}", True, Colors.CYAN)
        self.screen.blit(energy_text, (SCREEN_WIDTH - 120, 45))
        
        minimap_size = 150
        minimap_x = SCREEN_WIDTH - minimap_size - 20
        minimap_y = SCREEN_HEIGHT - minimap_size - 20
        pygame.draw.rect(self.screen, (20, 40, 60), (minimap_x, minimap_y, minimap_size, minimap_size))
        pygame.draw.rect(self.screen, Colors.WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
        
        scale = minimap_size / 3000.0
        player_minimap_x = minimap_x + minimap_size // 2
        player_minimap_y = minimap_y + minimap_size // 2
        pygame.draw.circle(self.screen, Colors.LIGHT_BLUE, (player_minimap_x, player_minimap_y), 3)
        
        for enemy in self.enemies:
            ex = minimap_x + minimap_size // 2 + (enemy.x - self.player.x) * scale
            ey = minimap_y + minimap_size // 2 + (enemy.y - self.player.y) * scale
            if minimap_x < ex < minimap_x + minimap_size and minimap_y < ey < minimap_y + minimap_size:
                color = Colors.RED if enemy.enemy_type == "boss" else Colors.ORANGE
                pygame.draw.circle(self.screen, color, (int(ex), int(ey)), 2)
        
        for resource in self.resources:
            if not resource.collected:
                rx = minimap_x + minimap_size // 2 + (resource.x - self.player.x) * scale
                ry = minimap_y + minimap_size // 2 + (resource.y - self.player.y) * scale
                if minimap_x < rx < minimap_x + minimap_size and minimap_y < ry < minimap_y + minimap_size:
                    pygame.draw.circle(self.screen, resource.color, (int(rx), int(ry)), 2)
    
    def draw_menu(self):
        self.background.update(0, 0)
        self.background.draw(self.screen)
        
        title = self.large_font.render("SPACE EXPLORER", True, Colors.WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
        
        subtitle = self.font.render("太空探索者", True, Colors.CYAN)
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 280))
        
        start_text = self.font.render("Press ENTER to Start", True, Colors.WHITE)
        self.screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, 400))
        
        controls = [
            "Controls:",
            "WASD / Arrow Keys - Move",
            "SPACE - Fire",
            "SHIFT - Boost",
            "CTRL - Brake",
            "E - Interact",
            "ESC - Pause"
        ]
        for i, line in enumerate(controls):
            text = self.small_font.render(line, True, Colors.GRAY)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 500 + i * 25))
    
    def draw_pause(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(Colors.BLACK)
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.large_font.render("PAUSED", True, Colors.WHITE)
        self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 300))
        
        resume_text = self.font.render("Press ESC to Resume", True, Colors.GRAY)
        self.screen.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 400))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(Colors.BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.large_font.render("GAME OVER", True, Colors.RED)
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 250))
        
        score_text = self.font.render(f"Final Score: {self.score}", True, Colors.WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 350))
        
        resource_text = self.font.render(f"Resources Collected: {self.total_resources}", True, Colors.YELLOW)
        self.screen.blit(resource_text, (SCREEN_WIDTH // 2 - resource_text.get_width() // 2, 400))
        
        restart_text = self.font.render("Press ENTER to Return to Menu", True, Colors.GRAY)
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 500))
    
    def draw_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(Colors.BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        victory_text = self.large_font.render("VICTORY!", True, Colors.GREEN)
        self.screen.blit(victory_text, (SCREEN_WIDTH // 2 - victory_text.get_width() // 2, 200))
        
        congrats = self.font.render("You have explored the unknown frontier!", True, Colors.CYAN)
        self.screen.blit(congrats, (SCREEN_WIDTH // 2 - congrats.get_width() // 2, 280))
        
        score_text = self.font.render(f"Final Score: {self.score}", True, Colors.WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 350))
        
        resource_text = self.font.render(f"Resources Collected: {self.total_resources}", True, Colors.YELLOW)
        self.screen.blit(resource_text, (SCREEN_WIDTH // 2 - resource_text.get_width() // 2, 400))
        
        restart_text = self.font.render("Press ENTER to Return to Menu", True, Colors.GRAY)
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 500))
    
    def draw(self):
        if self.state == GameState.MENU:
            self.draw_menu()
        else:
            self.background.draw(self.screen)
            
            for asteroid in self.asteroids:
                asteroid.draw(self.screen, self.camera_x, self.camera_y)
            
            for resource in self.resources:
                if not resource.collected:
                    resource.draw(self.screen, self.camera_x, self.camera_y)
            
            for bullet in self.bullets:
                bullet.draw(self.screen, self.camera_x, self.camera_y)
            
            for enemy in self.enemies:
                enemy.draw(self.screen, self.camera_x, self.camera_y)
            
            self.player.draw(self.screen, self.camera_x, self.camera_y)
            
            self.particle_system.draw(self.screen)
            
            self.draw_ui()
            
            if self.state == GameState.PAUSED:
                self.draw_pause()
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()
            elif self.state == GameState.VICTORY:
                self.draw_victory()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
