import pgzrun
from pgzero.actor import Actor
from pgzero.keyboard import keys
from pgzero.screen import screen
from pgzero.clock import clock
from pgzero.music import play as play_music, stop as stop_music
from pgzero.sound import play as play_sound
from pygame import Rect
import math
import random


WIDTH = 800
HEIGHT = 600
GRID_SIZE = 32
HERO_SPEED = 2
ENEMY_SPEED = 1
ANIMATION_SPEED = 10  


game_state = "menu" 
music_on = True
sound_on = True
hero = None
enemies = []
buttons = []

class Button:
    def __init__(self, image, x, y, action):
        self.actor = Actor(image, (x, y))
        self.action = action

    def draw(self):
        self.actor.draw()

    def check_click(self, pos):
        if self.actor.colliderect(Rect(pos[0], pos[1], 1, 1)):
            self.action()

class Character:
    def __init__(self, x, y, idle_images, walk_images):
        self.x = x
        self.y = y
        self.target_x = x
        self.target_y = y
        self.idle_images = idle_images
        self.walk_images = walk_images
        self.is_moving = False
        self.direction = "right"
        self.animation_frame = 0
        self.animation_timer = 0

    def update_animation(self):
        self.animation_timer += 1
        if self.animation_timer >= ANIMATION_SPEED:
            self.animation_timer = 0
            images = self.walk_images if self.is_moving else self.idle_images
            self.animation_frame = (self.animation_frame + 1) % len(images)

    def get_image(self):
        images = self.walk_images if self.is_moving else self.idle_images
        return images[self.animation_frame]

    def move_towards_target(self):
        if self.x < self.target_x:
            self.x += HERO_SPEED if isinstance(self, Hero) else ENEMY_SPEED
            self.direction = "right"
        elif self.x > self.target_x:
            self.x -= HERO_SPEED if isinstance(self, Hero) else ENEMY_SPEED
            self.direction = "left"
        if self.y < self.target_y:
            self.y += HERO_SPEED if isinstance(self, Hero) else ENEMY_SPEED
        elif self.y > self.target_y:
            self.y -= HERO_SPEED if isinstance(self, Hero) else ENEMY_SPEED
        self.is_moving = (self.x != self.target_x or self.y != self.target_y)

class Hero(Character):
    def __init__(self, x, y):
        super().__init__(x, y, ["heroi_idle1", "heroi_idle2"], ["heroi_walk1", "heroi_walk2"])

    def update(self):
        if game_state == "playing":
            if keyboard.left and self.x > 0:
                self.target_x = max(0, self.x - GRID_SIZE)
            elif keyboard.right and self.x < WIDTH - GRID_SIZE:
                self.target_x = min(WIDTH - GRID_SIZE, self.x + GRID_SIZE)
            elif keyboard.up and self.y > 0:
                self.target_y = max(0, self.y - GRID_SIZE)
            elif keyboard.down and self.y < HEIGHT - GRID_SIZE:
                self.target_y = min(HEIGHT - GRID_SIZE, self.y + GRID_SIZE)
            self.move_towards_target()
            self.update_animation()
            if self.is_moving and sound_on:
                play_sound("walk_sound")

class Enemy(Character):
    def __init__(self, x, y):
        super().__init__(x, y, ["yeti_idle1", "yeti_idle2"], ["yeti_walk1", "yeti_walk2"])
        self.territory = Rect(x - GRID_SIZE * 2, y - GRID_SIZE * 2, GRID_SIZE * 5, GRID_SIZE * 5)

    def update(self):
        if game_state == "playing":
            if random.random() < 0.02:  # Random movement
                self.target_x = random.randint(self.territory.left, self.territory.right - GRID_SIZE)
                self.target_y = random.randint(self.territory.top, self.territory.bottom - GRID_SIZE)
            self.move_towards_target()
            self.update_animation()

def start_game():
    global game_state, hero, enemies
    game_state = "playing"
    hero = Hero(WIDTH // 2, HEIGHT // 2)
    enemies = [Enemy(random.randint(0, WIDTH - GRID_SIZE), random.randint(0, HEIGHT - GRID_SIZE)) for _ in range(3)]
    if music_on:
        play_music("background_music", loop=True)

def toggle_music_sound():
    global music_on, sound_on
    music_on = not music_on
    sound_on = not sound_on
    if not music_on:
        stop_music()

def exit_game():
    exit()

def setup_menu():
    global buttons
    buttons = [
        Button("button_start", WIDTH // 2, HEIGHT // 2 - 50, start_game),
        Button("button_toggle", WIDTH // 2, HEIGHT // 2, toggle_music_sound),
        Button("button_exit", WIDTH // 2, HEIGHT // 2 + 50, exit_game)
    ]

def draw():
    screen.clear()
    if game_state == "menu":
        screen.blit("background", (0, 0))
        for button in buttons:
            button.draw()
    elif game_state == "playing":
        screen.blit("background", (0, 0))
        hero_actor = Actor(hero.get_image(), (hero.x, hero.y))
        hero_actor.draw()
        for enemy in enemies:
            enemy_actor = Actor(enemy.get_image(), (enemy.x, enemy.y))
            enemy_actor.draw()
            if hero_actor.colliderect(enemy_actor):
                if sound_on:
                    play_sound("collision_sound")
                # Simple collision: reset hero position
                hero.x = WIDTH // 2
                hero.y = HEIGHT // 2

def update():
    if game_state == "playing":
        hero.update()
        for enemy in enemies:
            enemy.update()

def on_mouse_down(pos):
    if game_state == "menu":
        for button in buttons:
            button.check_click(pos)

setup_menu()
pgzrun.go()
