import pygame
import random
import sys
import os
from PIL import Image

pygame.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

font_mini = pygame.font.Font(os.path.join(BASE_DIR, "font.ttf"), 10)
font_small = pygame.font.Font(os.path.join(BASE_DIR, "font.ttf"), 30)
font_big = pygame.font.Font(os.path.join(BASE_DIR, "font.ttf"), 60)

WIDTH, HEIGHT = 600, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Totoro no Ame")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
PINK = (240, 165, 199)

def load_gif(path):
    frames = []
    gif = Image.open(path)

    try:
        while True:
            frame = gif.convert("RGBA")
            frame = frame.resize((WIDTH, HEIGHT))

            mode = frame.mode
            size = frame.size
            data = frame.tobytes()

            py_image = pygame.image.fromstring(data, size, mode)
            frames.append(py_image)

            gif.seek(gif.tell() + 1)
    except EOFError:
        pass

    return frames

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.image.load(
            os.path.join(BASE_DIR, "assets", "totoro.png")
        ).convert_alpha()       

        w, h = self.image.get_size()
        new_height = 165
        new_width = int(w * (new_height / h))
        self.image = pygame.transform.smoothscale(self.image, (new_width, new_height))

        self.rect = self.image.get_rect(midbottom=(WIDTH//2, HEIGHT - 10))
        self.speed = 5

        self.mask = pygame.mask.from_surface(self.image)
        self.rect.inflate_ip(-20, -20)

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed

    def draw(self):
        screen.blit(self.image, self.rect)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()

        self.image = pygame.image.load(
            os.path.join(BASE_DIR, "assets", "air.png")
        ).convert_alpha()

        w, h = self.image.get_size()
        new_height = 82
        new_width = int(w * (new_height / h))
        self.image = pygame.transform.smoothscale(self.image, (new_width, new_height))

        x = random.randint(0, WIDTH - new_width)
        self.rect = self.image.get_rect(topleft=(x, 0))

        self.speed = speed
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.inflate_ip(-10, -10)

    def move(self):
        self.rect.y += self.speed

    def draw(self):
        screen.blit(self.image, self.rect)

def game_over_screen(score):
    while True:
        screen.fill((0, 0, 0))

        text = font_big.render("GAME OVER", True, PINK)
        score_text = font_small.render(f"Score: {int(score)}", True, WHITE)
        info = font_small.render("Press R to Restart", True, WHITE)
        extra = font_mini.render("Dibuat oleh Rehill", True, PINK)


        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        info_rect = info.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
        extra_rect = extra.get_rect(bottomright=(WIDTH - 10, HEIGHT - 10))
        
        screen.blit(text, text_rect)
        screen.blit(score_text, score_rect)
        screen.blit(info, info_rect)
        screen.blit(extra, extra_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return

def main():
    bg_frames = load_gif(os.path.join(BASE_DIR, "assets", "oke.gif"))
    bg_index = 0

    while True:
        player = Player()
        enemies = []

        score = 0
        running = True
        spawn_timer = 0

        start_time = pygame.time.get_ticks()

        while running:
            clock.tick(60)

            bg_index += 0.1
            if bg_index >= len(bg_frames):
                bg_index = 0

            screen.blit(bg_frames[int(bg_index)], (0, 0))

            score += 0.02

            time_survive = (pygame.time.get_ticks() - start_time) // 1000
            level = time_survive // 5 + 1
            enemy_speed = 1 + (level * 0.3)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            keys = pygame.key.get_pressed()
            player.move(keys)

            spawn_timer += 1
            if spawn_timer > 60 and len(enemies) < 6:
                enemies.append(Enemy(enemy_speed))
                spawn_timer = 0

            for enemy in enemies[:]:
                enemy.move()

                if pygame.sprite.collide_mask(player, enemy):
                    running = False

                if enemy.rect.y > HEIGHT:
                    enemies.remove(enemy)

            player.draw()

            for enemy in enemies:
                enemy.draw()

            font = pygame.font.Font(os.path.join(BASE_DIR, "font.ttf"), 30)
            score_text = font.render(f"Score: {int(score)}", True, WHITE)
            screen.blit(score_text, (10, 10))

            pygame.display.flip()

        game_over_screen(score)

if __name__ == "__main__":
    main() 