import pygame
import math
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Sprite és Forgatás Teszt")
clock = pygame.time.Clock()







hajo_kep = pygame.Surface((60, 60), pygame.SRCALPHA)
pygame.draw.polygon(hajo_kep, (0, 255, 255), [(30, 0), (0, 60), (60, 60)]) 

ellenseg_kep = pygame.Surface((40, 40), pygame.SRCALPHA)
pygame.draw.circle(ellenseg_kep, (255, 50, 50), (20, 20), 20) 


hajo_poz = pygame.math.Vector2(400, 300)
sebesseg = 300

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    
    keys = pygame.key.get_pressed()
    move = pygame.math.Vector2(0, 0)
    if keys[pygame.K_w]: move.y -= 1
    if keys[pygame.K_s]: move.y += 1
    if keys[pygame.K_a]: move.x -= 1
    if keys[pygame.K_d]: move.x += 1
    if move.length() > 0:
        hajo_poz += move.normalize() * sebesseg * dt

    
    eger_x, eger_y = pygame.mouse.get_pos()
    
    
    dx, dy = eger_x - hajo_poz.x, eger_y - hajo_poz.y
    szog = math.degrees(math.atan2(-dy, dx)) - 90  

    
    
    forgatott_hajo = pygame.transform.rotate(hajo_kep, szog)
    
    
    hajo_rect = forgatott_hajo.get_rect(center=(int(hajo_poz.x), int(hajo_poz.y)))

    
    screen.fill((10, 10, 20)) 

    
    ellenseg_rect = ellenseg_kep.get_rect(center=(200, 200))
    screen.blit(ellenseg_kep, ellenseg_rect.topleft)

    
    screen.blit(forgatott_hajo, hajo_rect.topleft)

    pygame.display.flip()

pygame.quit()
sys.exit()