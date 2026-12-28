import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 920, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cute Mario Run — Pygame")
clock = pygame.time.Clock()

# Palette cute & douce
SKY_TOP = (255, 224, 238)
SKY_BOTTOM = (212, 234, 255)
CLOUD_WHITE = (255, 252, 255)
HILL_BACK = (182, 214, 246)
HILL_FRONT = (146, 206, 178)
GROUND_TOP = (128, 214, 164)
GROUND_DIRT = (164, 118, 96)

MARIO_RED = (232, 86, 108)
MARIO_SKIN = (255, 214, 184)
MARIO_BLUE = (78, 128, 218)
PIPE_GREEN = (72, 186, 132)
BLOCK_GOLD = (255, 206, 86)
OUTLINE = (46, 36, 54)
TEXT_DARK = (54, 42, 68)

font_big = pygame.font.SysFont("Arial", 32, bold=True)
font_hud = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 15)


class Player:
    def __init__(self, ground_y):
        self.ground_y = ground_y
        self.x = 130
        self.w = 34
        self.h = 44
        self.y = float(ground_y - self.h)
        self.vy = 0.0
        self.on_ground = True
        self.anim = 0.0

    def jump(self):
        if self.on_ground:
            self.vy = -14.5
            self.on_ground = False

    def update(self):
        self.vy += 0.68
        self.y += self.vy
        floor = self.ground_y - self.h
        if self.y >= floor:
            self.y = float(floor)
            self.vy = 0.0
            self.on_ground = True
        self.anim += 0.18

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        step = int(math_step := (pygame.time.get_ticks() * 0.012)) % 2 if self.on_ground else 0

        # Jambes
        pygame.draw.rect(surface, OUTLINE, (ix + 5, iy + 32, 10, 12))
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 6, iy + 33 + (step * 2 if self.on_ground else 0), 8, 9))
        pygame.draw.rect(surface, OUTLINE, (ix + 19, iy + 32, 10, 12))
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 20, iy + 33 - (step * 2 if self.on_ground else 0), 8, 9))

        # Corps / salopette
        pygame.draw.rect(surface, OUTLINE, (ix + 4, iy + 18, 26, 17), border_radius=5)
        pygame.draw.rect(surface, MARIO_RED, (ix + 5, iy + 19, 24, 15), border_radius=4)
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 9, iy + 25, 16, 9), border_radius=2)

        # Tête
        pygame.draw.rect(surface, OUTLINE, (ix + 6, iy + 6, 22, 16), border_radius=5)
        pygame.draw.rect(surface, MARIO_SKIN, (ix + 7, iy + 7, 20, 14), border_radius=4)
        pygame.draw.rect(surface, OUTLINE, (ix + 20, iy + 12, 3, 4))  # œil

        # Casquette cute
        pygame.draw.rect(surface, OUTLINE, (ix + 4, iy, 28, 10), border_radius=5)
        pygame.draw.rect(surface, MARIO_RED, (ix + 5, iy + 1, 26, 8), border_radius=4)


class Obstacle:
    def __init__(self, x, ground_y, kind="pipe"):
        self.kind = kind
        self.x = float(x)
        self.ground_y = ground_y
        if kind == "pipe":
            self.w = 42
            self.h = random.choice([46, 62, 74])
        else:
            self.w = 34
            self.h = 34
        self.y = float(ground_y - self.h)

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        if self.kind == "pipe":
            pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h), border_radius=6)
            pygame.draw.rect(surface, PIPE_GREEN, (ix + 3, iy + 3, self.w - 6, self.h - 6), border_radius=4)
            pygame.draw.rect(surface, OUTLINE, (ix - 4, iy, self.w + 8, 16), border_radius=4)
            pygame.draw.rect(surface, (112, 214, 162), (ix - 1, iy + 3, self.w + 2, 10), border_radius=3)
        else:
            pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h), border_radius=5)
            pygame.draw.rect(surface, BLOCK_GOLD, (ix + 3, iy + 3, self.w - 6, self.h - 6), border_radius=3)
            pygame.draw.circle(surface, OUTLINE, (ix + 8, iy + 8), 2)
            pygame.draw.circle(surface, OUTLINE, (ix + self.w - 8, iy + 8), 2)


class Coin:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.r = 11
        self.collected = False

    def rect(self):
        return pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r * 2, self.r * 2)

    def draw(self, surface, ticks):
        if self.collected:
            return
        bob = int((ticks * 0.006) % 2) * 2
        ix, iy = int(self.x), int(self.y) - bob
        pygame.draw.circle(surface, OUTLINE, (ix, iy), self.r + 2)
        pygame.draw.circle(surface, BLOCK_GOLD, (ix, iy), self.r)
        pygame.draw.rect(surface, (255, 245, 196), (ix - 2, iy - 6, 4, 12), border_radius=2)


def draw_sky(surface):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOTTOM[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOTTOM[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def main():
    ground_y = HEIGHT - 84
    player = Player(ground_y)
    obstacles = []
    coins = []

    scroll = 0.0
    speed = 5.4
    score = 0
    best_score = 0
    spawn_timer = 45
    game_over = False

    def reset_game():
        nonlocal obstacles, coins, speed, score, spawn_timer, game_over
        player.y = float(ground_y - player.h)
        player.vy = 0.0
        player.on_ground = True
        obstacles = []
        coins = []
        speed = 5.4
        score = 0
        spawn_timer = 40
        game_over = False

    running = True
    while running:
        ticks = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if game_over:
                        reset_game()
                    else:
                        player.jump()
                elif event.key == pygame.K_r:
                    reset_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_over:
                    reset_game()
                else:
                    player.jump()

        if not game_over:
            scroll += speed
            speed = min(10.5, speed + 0.0018)
            player.update()

            spawn_timer -= 1
            if spawn_timer <= 0:
                kind = random.choice(["pipe", "pipe", "block"])
                obs = Obstacle(WIDTH + 40, ground_y, kind=kind)
                obstacles.append(obs)
                if random.random() < 0.75:
                    coin_y = ground_y - obs.h - random.choice([45, 75])
                    coins.append(Coin(WIDTH + 62, coin_y))
                spawn_timer = random.randint(58, 105)

            p_rect = player.rect()
            for obs in obstacles[:]:
                obs.x -= speed
                if obs.rect().inflate(-6, -4).colliderect(p_rect):
                    game_over = True
                    best_score = max(best_score, score)
                if obs.x < -90:
                    obstacles.remove(obs)
                    score += 1

            for c in coins[:]:
                c.x -= speed
                if not c.collected and c.rect().inflate(6, 6).colliderect(p_rect):
                    c.collected = True
                    score += 3
                if c.x < -40:
                    coins.remove(c)

        # Rendu
        draw_sky(screen)

        # Nuages doux
        for i in range(5):
            cx = int((i * 230 - scroll * 0.22) % (WIDTH + 140)) - 70
            cy = 72 + (i % 2) * 34
            pygame.draw.ellipse(screen, CLOUD_WHITE, (cx, cy, 92, 34))

        # Collines pastel
        for i in range(8):
            hx = int((i * 160 - scroll * 0.35) % (WIDTH + 180)) - 90
            pygame.draw.circle(screen, HILL_BACK, (hx, ground_y), 95)
        for i in range(7):
            hx = int((i * 190 - scroll * 0.6) % (WIDTH + 200)) - 100
            pygame.draw.circle(screen, HILL_FRONT, (hx, ground_y + 12), 72)

        # Sol
        pygame.draw.rect(screen, GROUND_DIRT, (0, ground_y, WIDTH, HEIGHT - ground_y))
        pygame.draw.rect(screen, GROUND_TOP, (0, ground_y, WIDTH, 18))
        pygame.draw.line(screen, OUTLINE, (0, ground_y), (WIDTH, ground_y), 3)

        for c in coins:
            c.draw(screen, ticks)
        for obs in obstacles:
            obs.draw(screen)
        player.draw(screen)

        # HUD
        hud = font_hud.render(f"Score : {score}   |   Record : {best_score}", True, TEXT_DARK)
        screen.blit(hud, (24, 18))
        tip = font_small.render("Espace / Clic : Sauter   |   R : Recommencer", True, TEXT_DARK)
        screen.blit(tip, (WIDTH - tip.get_width() - 24, 22))

        if game_over:
            over = font_big.render("Oups ! Clique ou Espace pour rejouer", True, TEXT_DARK)
            screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 26))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()