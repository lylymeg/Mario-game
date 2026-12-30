import array
import math
import random
import sys
import pygame

pygame.init()
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    AUDIO_OK = True
except pygame.error:
    AUDIO_OK = False

WIDTH, HEIGHT = 920, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cute Mario Run — Pink Dash Edition")
clock = pygame.time.Clock()

# Palette bébé rose & nuages tout doux
SKY_TOP = (255, 216, 232)
SKY_BOTTOM = (255, 240, 246)
CLOUD_WHITE = (255, 252, 254)
CLOUD_SHADOW = (244, 216, 228)
HILL_BACK = (238, 198, 224)
HILL_FRONT = (248, 182, 208)
GROUND_TOP = (255, 226, 236)
GROUND_DIRT = (176, 132, 138)

RAINBOW_COLORS = [
    (255, 178, 204, 72),
    (255, 204, 178, 68),
    (255, 238, 184, 64),
    (186, 236, 212, 62),
    (186, 216, 252, 60),
    (218, 198, 248, 58),
]

FLOWER_COLORS = [
    (255, 148, 188),
    (212, 178, 255),
    (255, 224, 142),
    (174, 226, 255),
]

CONFETTI_COLORS = [
    (255, 152, 194),
    (255, 216, 138),
    (166, 232, 206),
    (174, 212, 255),
    (218, 184, 255),
    (255, 246, 214),
]

MARIO_RED = (238, 102, 142)
MARIO_SKIN = (255, 224, 204)
MARIO_BLUE = (132, 158, 226)
PIPE_GREEN = (146, 214, 188)
PIPE_LIGHT = (186, 236, 216)
BLOCK_GOLD = (255, 216, 128)
HEART_PINK = (248, 104, 154)
DASH_PINK = (255, 152, 198)
SHROOM_CAP = (236, 118, 158)
SHROOM_SPOT = (255, 246, 250)
SHROOM_STEM = (255, 236, 222)
BIRD_BODY = (255, 248, 252)
BIRD_WING = (255, 190, 216)
BIRD_BEAK = (255, 198, 92)
OUTLINE = (74, 52, 68)
TEXT_DARK = (74, 52, 68)

font_big = pygame.font.SysFont("Arial", 32, bold=True)
font_hud = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 15)


class CuteSoundEngine:
    def __init__(self, enabled=True):
        self.enabled = enabled and AUDIO_OK
        self.sr = 22050
        self.sounds = {}
        if self.enabled:
            self.sounds = {
                "jump": self._tone(520, 0.11, 0.14),
                "double": self._tone(740, 0.13, 0.15),
                "dash": self._tone(880, 0.09, 0.13),
                "coin": self._tone(988, 0.14, 0.15),
                "heart": self._tone(660, 0.22, 0.16),
                "stomp": self._tone(420, 0.10, 0.14),
                "hurt": self._tone(240, 0.18, 0.16),
                "record": self._tone(1046, 0.26, 0.16),
            }

    def _tone(self, freq, dur, vol):
        n = int(self.sr * dur)
        buf = array.array("h")
        for i in range(n):
            t = i / self.sr
            env = math.exp(-t * (7.0 / max(0.04, dur)))
            val = math.sin(2.0 * math.pi * freq * t) * env * vol
            buf.append(max(-32767, min(32767, int(val * 32767))))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()


class DashGhost:
    def __init__(self, x, y, w, h):
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.life = 14
        self.max_life = 14

    def update(self, scroll_speed):
        self.x -= scroll_speed * 0.45
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = int(155 * (self.life / self.max_life))
        ghost = pygame.Surface((self.w + 4, self.h + 4), pygame.SRCALPHA)
        pygame.draw.rect(ghost, (*DASH_PINK, alpha), (2, 2, self.w, self.h), border_radius=8)
        surface.blit(ghost, (int(self.x) - 2, int(self.y) - 2))


class ConfettiPiece:
    def __init__(self):
        self.x = float(random.randint(10, WIDTH - 10))
        self.y = float(random.randint(-90, -10))
        self.vx = random.uniform(-1.1, 1.1)
        self.vy = random.uniform(1.8, 3.8)
        self.w = random.randint(6, 11)
        self.h = random.randint(4, 8)
        self.phase = random.uniform(0, math.pi * 2)
        self.spin = random.uniform(0.08, 0.18)
        self.color = random.choice(CONFETTI_COLORS)
        self.life = random.randint(140, 230)

    def update(self):
        self.phase += self.spin
        self.x += self.vx + math.sin(self.phase) * 0.9
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        scale_h = max(2, int(abs(math.cos(self.phase)) * self.h))
        rect = pygame.Rect(int(self.x), int(self.y), self.w, scale_h)
        pygame.draw.rect(surface, self.color, rect, border_radius=2)


class GroundFlower:
    def __init__(self, x, ground_y):
        self.x = float(x)
        self.ground_y = ground_y
        self.color = random.choice(FLOWER_COLORS)
        self.scale = random.uniform(0.75, 1.15)

    def draw(self, surface):
        ix = int(self.x)
        iy = self.ground_y + 10
        r = int(4 * self.scale)
        for dx, dy in [(-r, 0), (r, 0), (0, -r), (0, r)]:
            pygame.draw.circle(surface, self.color, (ix + dx, iy + dy), r)
        pygame.draw.circle(surface, (255, 246, 198), (ix, iy), max(2, r - 1))


class Sparkle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-2.6, 2.6)
        self.vy = random.uniform(-3.8, -0.8)
        self.life = 24
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.16
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        sz = max(3, int(self.life / 4))
        pygame.draw.rect(surface, self.color, (int(self.x), int(self.y), sz, sz), border_radius=2)


class CuteBird:
    def __init__(self, x=None):
        self.x = float(x if x is not None else WIDTH + random.randint(30, 180))
        self.base_y = float(random.randint(68, 205))
        self.y = self.base_y
        self.speed = random.uniform(1.8, 3.2)
        self.phase = random.uniform(0, math.pi * 2)
        self.cheer_timer = 0

    def update(self):
        self.x -= self.speed
        self.phase += 0.14
        self.y = self.base_y + math.sin(self.phase * 0.45) * 10
        if self.cheer_timer > 0:
            self.cheer_timer -= 1

    def rect(self):
        return pygame.Rect(int(self.x - 16), int(self.y - 12), 32, 24)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        flap_speed = 1.6 if self.cheer_timer > 0 else 1.0
        wing_dy = int(math.sin(self.phase * flap_speed) * 7)

        pygame.draw.polygon(surface, OUTLINE, [(ix - 14, iy), (ix - 23, iy - 5), (ix - 21, iy + 5)])
        pygame.draw.polygon(surface, BIRD_WING, [(ix - 13, iy), (ix - 20, iy - 3), (ix - 19, iy + 3)])
        pygame.draw.ellipse(surface, OUTLINE, (ix - 15, iy - 11, 30, 22))
        pygame.draw.ellipse(surface, BIRD_BODY, (ix - 13, iy - 9, 26, 18))
        pygame.draw.circle(surface, (255, 168, 198), (ix + 2, iy + 2), 3)
        pygame.draw.circle(surface, OUTLINE, (ix + 7, iy - 2), 2)
        pygame.draw.polygon(surface, OUTLINE, [(ix + 12, iy - 2), (ix + 20, iy + 1), (ix + 12, iy + 5)])
        pygame.draw.polygon(surface, BIRD_BEAK, [(ix + 13, iy - 1), (ix + 18, iy + 1), (ix + 13, iy + 4)])
        pygame.draw.ellipse(surface, OUTLINE, (ix - 8, iy - 5 + wing_dy, 15, 10))
        pygame.draw.ellipse(surface, BIRD_WING, (ix - 6, iy - 3 + wing_dy, 11, 6))


class Player:
    def __init__(self, ground_y):
        self.ground_y = ground_y
        self.x = 130
        self.w = 34
        self.h = 44
        self.y = float(ground_y - self.h)
        self.vy = 0.0
        self.on_ground = True
        self.jumps_left = 2
        self.invuln = 0
        self.dash_timer = 0
        self.dash_cooldown = 0

    def jump(self, sparkles, sound):
        if self.jumps_left > 0:
            is_double = not self.on_ground
            self.vy = -13.2 if is_double else -14.6
            self.on_ground = False
            self.jumps_left -= 1
            sound.play("double" if is_double else "jump")
            if is_double:
                for _ in range(7):
                    sparkles.append(Sparkle(self.x + self.w // 2, self.y + self.h, CLOUD_WHITE))

    def dash(self, ghosts, sparkles, sound):
        if self.dash_cooldown == 0 and self.dash_timer == 0:
            self.dash_timer = 12
            self.dash_cooldown = 55
            self.vy = min(self.vy, 0.0)
            sound.play("dash")
            for _ in range(6):
                sparkles.append(Sparkle(self.x, self.y + self.h // 2, DASH_PINK))
            ghosts.append(DashGhost(self.x, self.y, self.w, self.h))

    def bounce(self):
        self.vy = -10.8
        self.on_ground = False
        self.jumps_left = 1

    def update(self, ghosts):
        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.vy = 0.0
            if self.dash_timer % 2 == 0:
                ghosts.append(DashGhost(self.x, self.y, self.w, self.h))
        else:
            self.vy += 0.68
            self.y += self.vy

        floor = self.ground_y - self.h
        if self.y >= floor:
            self.y = float(floor)
            self.vy = 0.0
            self.on_ground = True
            self.jumps_left = 2

        if self.invuln > 0:
            self.invuln -= 1
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface, ticks):
        if self.invuln > 0 and self.dash_timer == 0 and (ticks // 80) % 2 == 0:
            return
        ix, iy = int(self.x), int(self.y)
        step = int(ticks * 0.012) % 2 if self.on_ground else 0

        pygame.draw.rect(surface, OUTLINE, (ix + 5, iy + 32, 10, 12))
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 6, iy + 33 + (step * 2 if self.on_ground else 0), 8, 9))
        pygame.draw.rect(surface, OUTLINE, (ix + 19, iy + 32, 10, 12))
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 20, iy + 33 - (step * 2 if self.on_ground else 0), 8, 9))
        pygame.draw.rect(surface, OUTLINE, (ix + 4, iy + 18, 26, 17), border_radius=5)
        pygame.draw.rect(surface, MARIO_RED, (ix + 5, iy + 19, 24, 15), border_radius=4)
        pygame.draw.rect(surface, MARIO_BLUE, (ix + 9, iy + 25, 16, 9), border_radius=2)
        pygame.draw.rect(surface, OUTLINE, (ix + 6, iy + 6, 22, 16), border_radius=5)
        pygame.draw.rect(surface, MARIO_SKIN, (ix + 7, iy + 7, 20, 14), border_radius=4)
        pygame.draw.rect(surface, OUTLINE, (ix + 20, iy + 12, 3, 4))
        pygame.draw.rect(surface, (255, 154, 184), (ix + 14, iy + 15, 5, 3))
        pygame.draw.rect(surface, OUTLINE, (ix + 4, iy, 28, 10), border_radius=5)
        pygame.draw.rect(surface, MARIO_RED, (ix + 5, iy + 1, 26, 8), border_radius=4)


class MushroomEnemy:
    def __init__(self, x, ground_y):
        self.x = float(x)
        self.ground_y = ground_y
        self.w = 34
        self.h = 30
        self.y = float(ground_y - self.h)
        self.extra_speed = random.uniform(1.1, 1.9)
        self.squashed = False
        self.squash_timer = 0
        self.hit = False

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, scroll_speed):
        self.x -= scroll_speed + (0.0 if self.squashed else self.extra_speed)
        if self.squashed:
            self.squash_timer -= 1

    def draw(self, surface, ticks):
        ix, iy = int(self.x), int(self.y)
        if self.squashed:
            pygame.draw.rect(surface, OUTLINE, (ix, iy + 20, self.w, 10), border_radius=5)
            pygame.draw.rect(surface, SHROOM_CAP, (ix + 2, iy + 22, self.w - 4, 6), border_radius=3)
            return

        waddle = int(ticks * 0.01) % 2
        pygame.draw.rect(surface, OUTLINE, (ix + 6, iy + 22 + waddle, 9, 8), border_radius=3)
        pygame.draw.rect(surface, (148, 106, 118), (ix + 7, iy + 23 + waddle, 7, 6), border_radius=2)
        pygame.draw.rect(surface, OUTLINE, (ix + 19, iy + 23 - waddle, 9, 8), border_radius=3)
        pygame.draw.rect(surface, (148, 106, 118), (ix + 20, iy + 24 - waddle, 7, 6), border_radius=2)
        pygame.draw.rect(surface, OUTLINE, (ix + 7, iy + 13, 20, 12), border_radius=5)
        pygame.draw.rect(surface, SHROOM_STEM, (ix + 9, iy + 14, 16, 10), border_radius=4)
        pygame.draw.rect(surface, OUTLINE, (ix + 12, iy + 17, 3, 4))
        pygame.draw.rect(surface, OUTLINE, (ix + 19, iy + 17, 3, 4))
        pygame.draw.rect(surface, (255, 168, 194), (ix + 10, iy + 20, 4, 2))
        pygame.draw.rect(surface, (255, 168, 194), (ix + 20, iy + 20, 4, 2))
        pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, 16), border_radius=8)
        pygame.draw.rect(surface, SHROOM_CAP, (ix + 2, iy + 2, self.w - 4, 12), border_radius=6)
        pygame.draw.circle(surface, SHROOM_SPOT, (ix + 10, iy + 8), 3)
        pygame.draw.circle(surface, SHROOM_SPOT, (ix + 23, iy + 7), 4)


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
        self.hit = False

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        if self.kind == "pipe":
            pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h), border_radius=6)
            pygame.draw.rect(surface, PIPE_GREEN, (ix + 3, iy + 3, self.w - 6, self.h - 6), border_radius=4)
            pygame.draw.rect(surface, OUTLINE, (ix - 4, iy, self.w + 8, 16), border_radius=4)
            pygame.draw.rect(surface, PIPE_LIGHT, (ix - 1, iy + 3, self.w + 2, 10), border_radius=3)
        else:
            pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h), border_radius=5)
            pygame.draw.rect(surface, BLOCK_GOLD, (ix + 3, iy + 3, self.w - 6, self.h - 6), border_radius=3)
            pygame.draw.circle(surface, OUTLINE, (ix + 8, iy + 8), 2)
            pygame.draw.circle(surface, OUTLINE, (ix + self.w - 8, iy + 8), 2)


class CollectItem:
    def __init__(self, x, y, kind="coin"):
        self.x = float(x)
        self.y = float(y)
        self.kind = kind
        self.r = 11
        self.collected = False

    def rect(self):
        return pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r * 2, self.r * 2)

    def draw(self, surface, ticks):
        if self.collected:
            return
        bob = int((ticks * 0.006) % 2) * 2
        ix, iy = int(self.x), int(self.y) - bob
        if self.kind == "coin":
            pygame.draw.circle(surface, OUTLINE, (ix, iy), self.r + 2)
            pygame.draw.circle(surface, BLOCK_GOLD, (ix, iy), self.r)
            pygame.draw.rect(surface, (255, 248, 220), (ix - 2, iy - 6, 4, 12), border_radius=2)
        else:
            pygame.draw.circle(surface, OUTLINE, (ix - 5, iy - 2), 8)
            pygame.draw.circle(surface, OUTLINE, (ix + 5, iy - 2), 8)
            pygame.draw.circle(surface, HEART_PINK, (ix - 5, iy - 2), 6)
            pygame.draw.circle(surface, HEART_PINK, (ix + 5, iy - 2), 6)
            pygame.draw.polygon(surface, HEART_PINK, [(ix - 11, iy), (ix + 11, iy), (ix, iy + 12)])


def draw_sky(surface):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOTTOM[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOTTOM[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_sky_stars(surface, ticks):
    coords = [(95, 52), (240, 88), (380, 44), (560, 74), (710, 48), (850, 92)]
    for idx, (sx, sy) in enumerate(coords):
        pulse = 0.5 + 0.5 * math.sin(ticks * 0.005 + idx * 1.4)
        sz = 3 if pulse > 0.65 else 2
        col = (255, 250, 224) if pulse > 0.5 else (255, 210, 232)
        pygame.draw.rect(surface, col, (sx - sz, sy, sz * 2 + 1, 2))
        pygame.draw.rect(surface, col, (sx, sy - sz, 2, sz * 2 + 1))


def draw_pastel_rainbow(surface):
    rainbow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    cx = int(WIDTH * 0.62)
    cy = HEIGHT - 78
    base_radius = 290
    band_width = 16
    for i, col in enumerate(RAINBOW_COLORS):
        r = base_radius - i * (band_width - 2)
        rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
        pygame.draw.arc(rainbow_surf, col, rect, 0, math.pi, band_width)
    surface.blit(rainbow_surf, (0, 0))


def draw_cloud(surface, x, y, scale=1.0):
    w = int(84 * scale)
    h = int(28 * scale)
    pygame.draw.ellipse(surface, CLOUD_SHADOW, (x, y + int(6 * scale), w, h))
    pygame.draw.ellipse(surface, CLOUD_WHITE, (x, y, w, h))
    pygame.draw.circle(surface, CLOUD_WHITE, (x + int(22 * scale), y + int(4 * scale)), int(18 * scale))
    pygame.draw.circle(surface, CLOUD_WHITE, (x + int(48 * scale), y - int(2 * scale)), int(22 * scale))
    pygame.draw.circle(surface, CLOUD_WHITE, (x + int(68 * scale), y + int(7 * scale)), int(14 * scale))


def draw_hearts(surface, lives):
    for i in range(3):
        hx = 26 + i * 30
        hy = 56
        col = HEART_PINK if i < lives else (232, 206, 218)
        pygame.draw.circle(surface, OUTLINE, (hx - 5, hy - 2), 8)
        pygame.draw.circle(surface, OUTLINE, (hx + 5, hy - 2), 8)
        pygame.draw.circle(surface, col, (hx - 5, hy - 2), 6)
        pygame.draw.circle(surface, col, (hx + 5, hy - 2), 6)
        pygame.draw.polygon(surface, col, [(hx - 11, hy), (hx + 11, hy), (hx, hy + 12)])


def main():
    ground_y = HEIGHT - 84
    sound = CuteSoundEngine(enabled=True)
    player = Player(ground_y)
    obstacles = []
    mushrooms = []
    items = []
    sparkles = []
    ghosts = []
    confetti = []
    birds = [CuteBird(random.randint(320, WIDTH + 120)) for _ in range(3)]
    flowers = [GroundFlower(i * 68 + random.randint(0, 26), ground_y) for i in range(16)]

    scroll = 0.0
    speed = 5.4
    score = 0
    best_score = 0
    had_prior_record = False
    record_celebrated = False
    record_banner_timer = 0
    lives = 3
    spawn_timer = 45
    shroom_timer = 115
    bird_timer = 180
    paused = False
    game_over = False

    def trigger_confetti():
        for _ in range(55):
            confetti.append(ConfettiPiece())

    def reset_game():
        nonlocal obstacles, mushrooms, items, sparkles, ghosts, confetti, birds
        nonlocal speed, score, had_prior_record, record_celebrated, record_banner_timer
        nonlocal lives, spawn_timer, shroom_timer, bird_timer, paused, game_over
        if best_score > 0:
            had_prior_record = True
        player.y = float(ground_y - player.h)
        player.vy = 0.0
        player.on_ground = True
        player.jumps_left = 2
        player.invuln = 0
        player.dash_timer = 0
        player.dash_cooldown = 0
        obstacles = []
        mushrooms = []
        items = []
        sparkles = []
        ghosts = []
        confetti = []
        birds = [CuteBird(random.randint(320, WIDTH + 120)) for _ in range(3)]
        speed = 5.4
        score = 0
        record_celebrated = False
        record_banner_timer = 0
        lives = 3
        spawn_timer = 40
        shroom_timer = 110
        bird_timer = 180
        paused = False
        game_over = False

    running = True
    while running:
        ticks = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    sound.enabled = not sound.enabled
                elif event.key == pygame.K_p and not game_over:
                    paused = not paused
                elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    if not game_over and not paused:
                        player.dash(ghosts, sparkles, sound)
                elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if game_over:
                        reset_game()
                    elif not paused:
                        player.jump(sparkles, sound)
                elif event.key == pygame.K_r:
                    reset_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_over:
                    reset_game()
                elif not paused:
                    player.jump(sparkles, sound)

        if not game_over and not paused:
            active_speed = speed * (1.75 if player.dash_timer > 0 else 1.0)
            scroll += active_speed
            speed = min(10.5, speed + 0.0018)
            player.update(ghosts)

            for fl in flowers:
                fl.x -= active_speed
                if fl.x < -20:
                    fl.x = WIDTH + random.randint(10, 45)
                    fl.color = random.choice(FLOWER_COLORS)

            spawn_timer -= 1
            if spawn_timer <= 0:
                kind = random.choice(["pipe", "pipe", "block"])
                obs = Obstacle(WIDTH + 40, ground_y, kind=kind)
                obstacles.append(obs)
                if random.random() < 0.78:
                    item_kind = "heart" if (lives < 3 and random.random() < 0.18) else "coin"
                    item_y = ground_y - obs.h - random.choice([48, 82])
                    items.append(CollectItem(WIDTH + 62, item_y, kind=item_kind))
                spawn_timer = random.randint(64, 112)

            shroom_timer -= 1
            if shroom_timer <= 0:
                too_close = any(abs(o.x - (WIDTH + 40)) < 110 for o in obstacles)
                if not too_close:
                    mushrooms.append(MushroomEnemy(WIDTH + 40, ground_y))
                shroom_timer = random.randint(120, 210)

            bird_timer -= 1
            if bird_timer <= 0 and len(birds) < 5:
                birds.append(CuteBird())
                bird_timer = random.randint(200, 340)

            p_rect = player.rect()
            for bird in birds[:]:
                bird.update()
                if bird.cheer_timer == 0 and bird.rect().inflate(24, 24).colliderect(p_rect):
                    bird.cheer_timer = 45
                    for _ in range(5):
                        sparkles.append(Sparkle(bird.x, bird.y, BIRD_WING))
                if bird.x < -60:
                    birds.remove(bird)

            for obs in obstacles[:]:
                obs.x -= active_speed
                if (
                    not obs.hit
                    and player.invuln == 0
                    and player.dash_timer == 0
                    and obs.rect().inflate(-6, -4).colliderect(p_rect)
                ):
                    obs.hit = True
                    lives -= 1
                    player.invuln = 75
                    sound.play("hurt")
                    for _ in range(10):
                        sparkles.append(Sparkle(player.x + 16, player.y + 20, HEART_PINK))
                    if lives <= 0:
                        game_over = True
                        best_score = max(best_score, score)
                if obs.x < -90:
                    obstacles.remove(obs)
                    if not obs.hit:
                        score += 1

            for sh in mushrooms[:]:
                sh.update(active_speed)
                sh_rect = sh.rect()
                if not sh.squashed and sh_rect.inflate(-4, -4).colliderect(p_rect):
                    if player.dash_timer > 0 or (player.vy > 0 and p_rect.bottom <= sh_rect.centery + 8):
                        sh.squashed = True
                        sh.squash_timer = 18
                        if player.dash_timer == 0:
                            player.bounce()
                        score += 2
                        sound.play("stomp")
                        for _ in range(9):
                            sparkles.append(Sparkle(sh_rect.centerx, sh_rect.top, SHROOM_CAP))
                    elif not sh.hit and player.invuln == 0:
                        sh.hit = True
                        lives -= 1
                        player.invuln = 75
                        sound.play("hurt")
                        for _ in range(10):
                            sparkles.append(Sparkle(player.x + 16, player.y + 20, HEART_PINK))
                        if lives <= 0:
                            game_over = True
                            best_score = max(best_score, score)
                if sh.x < -60 or (sh.squashed and sh.squash_timer <= 0):
                    mushrooms.remove(sh)

            for it in items[:]:
                it.x -= active_speed
                if not it.collected and it.rect().inflate(8, 8).colliderect(p_rect):
                    it.collected = True
                    if it.kind == "heart":
                        lives = min(3, lives + 1)
                        spark_col = HEART_PINK
                        sound.play("heart")
                    else:
                        score += 3
                        spark_col = BLOCK_GOLD
                        sound.play("coin")
                    for _ in range(8):
                        sparkles.append(Sparkle(it.x, it.y, spark_col))
                if it.x < -40:
                    items.remove(it)

            if had_prior_record and score > best_score and not record_celebrated:
                record_celebrated = True
                best_score = score
                record_banner_timer = 150
                sound.play("record")
                trigger_confetti()
            elif score > best_score:
                best_score = score

            for gh in ghosts[:]:
                gh.update(active_speed)
                if gh.life <= 0:
                    ghosts.remove(gh)

            for sp in sparkles[:]:
                sp.update()
                if sp.life <= 0:
                    sparkles.remove(sp)

            for cf in confetti[:]:
                cf.update()
                if cf.life <= 0 or cf.y > ground_y + 10:
                    confetti.remove(cf)

            if record_banner_timer > 0:
                record_banner_timer -= 1

        draw_sky(screen)
        draw_sky_stars(screen, ticks)
        draw_pastel_rainbow(screen)

        for i in range(6):
            cx = int((i * 205 - scroll * 0.22) % (WIDTH + 160)) - 90
            cy = 58 + (i % 3) * 34
            sc = 0.85 if i % 2 == 0 else 1.15
            draw_cloud(screen, cx, cy, scale=sc)

        for bird in birds:
            bird.draw(screen)

        for i in range(8):
            hx = int((i * 160 - scroll * 0.35) % (WIDTH + 180)) - 90
            pygame.draw.circle(screen, HILL_BACK, (hx, ground_y), 95)
        for i in range(7):
            hx = int((i * 190 - scroll * 0.6) % (WIDTH + 200)) - 100
            pygame.draw.circle(surface=screen, color=HILL_FRONT, center=(hx, ground_y + 12), radius=72)

        pygame.draw.rect(screen, GROUND_DIRT, (0, ground_y, WIDTH, HEIGHT - ground_y))
        pygame.draw.rect(screen, GROUND_TOP, (0, ground_y, WIDTH, 18))
        pygame.draw.line(screen, OUTLINE, (0, ground_y), (WIDTH, ground_y), 3)
        for fl in flowers:
            fl.draw(screen)

        for it in items:
            it.draw(screen, ticks)
        for obs in obstacles:
            obs.draw(screen)
        for sh in mushrooms:
            sh.draw(screen, ticks)
        for gh in ghosts:
            gh.draw(screen)
        player.draw(screen, ticks)
        for sp in sparkles:
            sp.draw(screen)
        for cf in confetti:
            cf.draw(screen)

        hud = font_hud.render(f"Score : {score}   |   Record : {best_score}", True, TEXT_DARK)
        screen.blit(hud, (24, 16))
        draw_hearts(screen, lives)

        dash_state = "PRÊT" if player.dash_cooldown == 0 else f"{int((1 - player.dash_cooldown / 55) * 100)}%"
        audio_lbl = "ON" if sound.enabled else "OFF"
        tip = font_small.render(f"Dash (Shift) : {dash_state}   |   Son : {audio_lbl} (M)   |   P : Pause", True, TEXT_DARK)
        screen.blit(tip, (WIDTH - tip.get_width() - 24, 22))

        if record_banner_timer > 0:
            badge = font_hud.render("NOUVEAU RECORD !", True, HEART_PINK)
            screen.blit(badge, (WIDTH // 2 - badge.get_width() // 2, 18))

        if paused and not game_over:
            msg = font_big.render("Pause — Appuie sur P pour reprendre", True, TEXT_DARK)
            screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 26))
        elif game_over:
            over = font_big.render("Oups ! Clique ou Espace pour rejouer", True, TEXT_DARK)
            screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 26))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()