import pygame
import random

#Időzítő és képernyő inicializálása
pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

hajo_pos = pygame.math.Vector2(0, 0)
enemies = []


pygame.time.set_timer(pygame.USEREVENT + 1, 1000) # Másodpercenkénti spawn


# FŐ CIKLUS
running = True
while running:
    dt = clock.tick(60) / 1000.0

    # 1. Események és Spawn (Képernyőn kívül)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.USEREVENT + 1:
            cam_x, cam_y = hajo_pos.x - 400, hajo_pos.y - 300
            side = random.choice([1, 2, 3, 4])
            if side == 1:   pos = (cam_x + random.randint(0, 800), cam_y - 50)
            elif side == 2: pos = (cam_x + random.randint(0, 800), cam_y + 650)
            elif side == 3: pos = (cam_x - 50, cam_y + random.randint(0, 600))
            else:           pos = (cam_x + 850, cam_y + random.randint(0, 600))
            enemies.append(pygame.math.Vector2(pos))

    # 2. Hajo mozgása (WASD)
    keys = pygame.key.get_pressed()
    move = pygame.math.Vector2(0, 0)
    if keys[pygame.K_w]: move.y -= 1
    if keys[pygame.K_s]: move.y += 1
    if keys[pygame.K_a]: move.x -= 1
    if keys[pygame.K_d]: move.x += 1

    if move.length() > 0:
        hajo_pos += move.normalize() * 300 * dt

    # 3. Kamera offset és Ütközés (Collision)
    cam_offset_x = hajo_pos.x - 400 + 20
    cam_offset_y = hajo_pos.y - 300 + 20
    hajo_rect = pygame.Rect(hajo_pos.x, hajo_pos.y, 40, 40)

    for enemy_pos in enemies:
        direction = hajo_pos - enemy_pos
        if direction.length() > 0:
            enemy_pos += direction.normalize() * 150 * dt
        
        if hajo_rect.colliderect(pygame.Rect(enemy_pos.x, enemy_pos.y, 30, 30)):
            print("Sebződés!")

    # 4. Rajzolás (Kamera eltolással)
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 255, 0), (hajo_pos.x - cam_offset_x, hajo_pos.y - cam_offset_y, 40, 40))
    
    for enemy_pos in enemies:
        pygame.draw.rect(screen, (255, 0, 0), (enemy_pos.x - cam_offset_x, enemy_pos.y - cam_offset_y, 30, 30))

    pygame.display.flip()

pygame.quit()