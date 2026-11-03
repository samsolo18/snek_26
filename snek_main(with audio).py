import array
import math
import random
import sys
import pygame

pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

WIDTH = 800
HEIGHT = 600
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Cosmic Odyssey")

font = pygame.font.SysFont("consolas", 28)
big_font = pygame.font.SysFont("consolas", 56, bold=True)
clock = pygame.time.Clock()


def make_chime(notes, note_duration=0.08, volume=0.15):
    sample_rate = 44100
    buf = array.array("h")
    for freq in notes:
        n_samples = int(sample_rate * note_duration)
        for i in range(n_samples):
            t = float(i) / sample_rate
            fade = math.sin((float(i) / n_samples) * math.pi)  # Smooth fade-in & fade-out
            sample = int(32767.0 * volume * fade * math.sin(2.0 * math.pi * freq * t))
            buf.append(sample)
    return pygame.mixer.Sound(buffer=buf)

def make_thud(start_freq=120, end_freq=40, duration=0.25, volume=0.25):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = array.array("h")
    for i in range(n_samples):
        frac = float(i) / n_samples
        freq = start_freq + (end_freq - start_freq) * frac
        fade = (1.0 - frac) ** 2  # Exponential decay for a soft low rumble
        sample = int(32767.0 * volume * fade * math.sin(2.0 * math.pi * freq * (float(i) / sample_rate)))
        buf.append(sample)
    return pygame.mixer.Sound(buffer=buf)

collect_sound = make_chime([523.25, 659.25, 783.99], note_duration=0.05, volume=0.12)
crash_sound = make_thud(start_freq=110, end_freq=35, duration=0.28, volume=0.2)


def create_player_surf():
    surf = pygame.Surface((100, 50), pygame.SRCALPHA)
    pygame.draw.polygon(surf, (0, 255, 255), [(10, 45), (90, 45), (70, 20), (30, 20)])
    pygame.draw.circle(surf, (200, 255, 255), (50, 20), 15)
    return surf

def create_star_surf():
    surf = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(surf, (255, 255, 50), (20, 20), 16)
    pygame.draw.circle(surf, (255, 255, 200), (20, 20), 8)
    return surf

def create_meteor_surf():
    surf = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(surf, (255, 50, 50), (20, 20), 18)
    pygame.draw.circle(surf, (255, 120, 0), (20, 20), 10)
    return surf

player_img = create_player_surf()
star_img = create_star_surf()
meteor_img = create_meteor_surf()


game_state = 1
score = 0
high_score = 0

player_x = 350
player_y = 500
player_vel_x = 0

star_x = random.randint(50, 750)
star_y = -40
star_speed = 4

meteor_x = random.randint(50, 750)
meteor_y = -200
meteor_speed = 5

stars = []
for _ in range(60):
    stars.append([random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)])

particles = []

def add_particles(x, y, color):
    for _ in range(12):
        particles.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-3, 3),
            "vy": random.uniform(-3, 3),
            "radius": random.randint(2, 4),
            "color": color,
            "life": 18
        })

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == 1:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player_vel_x = -8
                elif event.key == pygame.K_RIGHT:
                    player_vel_x = 8
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    player_vel_x = 0

        elif game_state == 2:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                score = 0
                player_x = 350
                star_x = random.randint(50, 750)
                star_y = -40
                meteor_x = random.randint(50, 750)
                meteor_y = -200
                star_speed = 4
                meteor_speed = 5
                player_vel_x = 0
                particles.clear()
                game_state = 1

    #starfield
    for s in stars:
        s[1] += s[2]
        if s[1] > HEIGHT:
            s[1] = 0
            s[0] = random.randint(0, WIDTH)

    if game_state == 1:
        player_x += player_vel_x
        if player_x < 0:
            player_x = 0
        if player_x > WIDTH - 100:
            player_x = WIDTH - 100

        # Falling star
        star_y += star_speed
        player_rect = pygame.Rect(player_x, player_y, 100, 50)
        star_rect = pygame.Rect(star_x, star_y, 40, 40)
        meteor_rect = pygame.Rect(meteor_x, meteor_y, 40, 40)

        if player_rect.colliderect(star_rect):
            score += 1
            if score > high_score:
                high_score = score
            add_particles(star_x + 20, star_y + 20, (255, 255, 100))
            collect_sound.play()  # Play star sound!
            star_y = -40
            star_x = random.randint(50, 750)
            star_speed = 4 + (score * 0.2)

        if star_y > HEIGHT:
            star_y = -40
            star_x = random.randint(50, 750)

        # Falling meteor
        meteor_y += meteor_speed
        if meteor_rect.colliderect(player_rect):
            add_particles(player_x + 50, player_y + 25, (255, 60, 60))
            crash_sound.play()  # Play crash sound!
            game_state = 2

        if meteor_y > HEIGHT:
            meteor_y = -100
            meteor_x = random.randint(50, 750)
            meteor_speed = 5 + (score * 0.2)

    # Particle physics
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)

    window.fill((10, 10, 25))

    for s in stars:
        color = (180, 180, 220) if s[2] == 1 else (255, 255, 255)
        pygame.draw.circle(window, color, (s[0], s[1]), s[2])

    if game_state == 1:
        window.blit(player_img, (player_x, player_y))
        window.blit(star_img, (star_x, star_y))
        window.blit(meteor_img, (meteor_x, meteor_y))

        score_txt = font.render(f"STARS: {score}", True, (0, 255, 255))
        high_txt = font.render(f"RECORD: {high_score}", True, (255, 215, 0))
        window.blit(score_txt, (20, 20))
        window.blit(high_txt, (20, 55))

    elif game_state == 2:
        game_over_txt = big_font.render("CRITICAL HIT", True, (255, 60, 60))
        sub_txt = font.render(f"SCORE: {score}  |  BEST: {high_score}", True, (255, 255, 255))
        restart_txt = font.render("PRESS 'R' TO RESTART", True, (0, 255, 255))

        window.blit(game_over_txt, (210, 200))
        window.blit(sub_txt, (220, 280))
        window.blit(restart_txt, (235, 340))

    for p in particles:
        pygame.draw.circle(window, p["color"], (int(p["x"]), int(p["y"])), p["radius"])

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()