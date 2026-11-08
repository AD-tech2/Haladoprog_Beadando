import pygame
import sys
import math
import random

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Fegyverrendszer Teszt")
clock = pygame.time.Clock()

# Játékos és bábuk
player_pos = (WIDTH // 2, HEIGHT // 2)
dummies = []

def spawn_dummy():
    x = random.randint(50, WIDTH - 50)
    y = random.randint(50, HEIGHT - 50)
    dummies.append(pygame.Rect(x, y, 20, 20))

for _ in range(10):  
    spawn_dummy()

# Fegyver paraméterek és időzítők
projectiles = []
PROJECTILE_COOLDOWN = 1000  # 1 másodperc
projectile_last_fired = 0
projectile_speed = 7

AOE_COOLDOWN = 3000
aoe_last_fired = 0
aoe_radius = 120
aoe_active_frames = 0 

running = True
while running:
    screen.fill((30, 30, 30))
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    #Projectile logika
    if current_time - projectile_last_fired >= PROJECTILE_COOLDOWN and dummies:
        closest_dummy = min(dummies, key=lambda d: math.hypot(d.centerx - player_pos[0], d.centery - player_pos[1]))
        
        dx = closest_dummy.centerx - player_pos[0]
        dy = closest_dummy.centery - player_pos[1]
        dist = math.hypot(dx, dy)
        
        if dist > 0:
            vx = (dx / dist) * projectile_speed
            vy = (dy / dist) * projectile_speed
            projectiles.append({"x": player_pos[0], "y": player_pos[1], "vx": vx, "vy": vy, "rect": pygame.Rect(player_pos[0], player_pos[1], 10, 10)})
        
        projectile_last_fired = current_time

    #AOE logika
    if current_time - aoe_last_fired >= AOE_COOLDOWN:
        aoe_active_frames = 15
        aoe_last_fired = current_time

        survivors = []
        for dummy in dummies:
            dist = math.hypot(dummy.centerx - player_pos[0], dummy.centery - player_pos[1])
            if dist > aoe_radius:
                survivors.append(dummy)
        dummies = survivors  

    active_projectiles = []
    for p in projectiles:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["rect"].x = int(p["x"])
        p["rect"].y = int(p["y"])
        
        hit = p["rect"].collidelist(dummies)
        if hit != -1:
            dummies.pop(hit)
        elif 0 <= p["x"] <= WIDTH and 0 <= p["y"] <= HEIGHT:
            active_projectiles.append(p)
            
    projectiles = active_projectiles

    while len(dummies) < 10:
        spawn_dummy()

    if aoe_active_frames > 0:
        pygame.draw.circle(screen, (100, 200, 255, 128), player_pos, aoe_radius, 3)
        aoe_active_frames -= 1

    pygame.draw.circle(screen, (220, 20, 60), player_pos, 15)

    for dummy in dummies:
        pygame.draw.rect(screen, (200, 150, 50), dummy)

    for p in projectiles:
        pygame.draw.circle(screen, (255, 255, 0), p["rect"].center, 5)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()