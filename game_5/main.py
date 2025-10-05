import pygame
from utils import  *
from classes import *
from world import *

pygame.init()

WIDTH = 800
HEIGHT = 800
FPS = 60
FlOOR_Y=600
LEFT_THRESH = 100
RIGHT_THRESH = WIDTH - 100

bg = pygame.image.load("fon.png")
bg = pygame.transform.scale(bg, (WIDTH * 2, HEIGHT * 2))
bg_x= - WIDTH // 2

clock = pygame.time.Clock()

screen = pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("Шутер")

player = Player(100,100)
health_bar = HealthBar(1120,10)

world = World()
world.process_data(world_data)

running = True

direction = 0
scroll = 0

bullet_group = pygame.sprite.Group()
grenade_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
item_group = pygame.sprite.Group()
enemy_group = pygame.sprite.Group()

enemy = Enemy(800, 618, 100, "Archer", 9, True)
enemy_group.add(enemy)

ammo_box = Item(300,618,"ammobox", 40,40)
item_group.add(ammo_box)
grenade_box = Item(500,618,"greenadesbox",40,40)
item_group.add(grenade_box)

while running:
    scroll = player.move(direction, world)
    screen.blit(bg,(bg_x,0))
    world.draw(screen)
    if bg_x >= 0 and scroll > 0 :
        bg_x=0
        scroll = 0
    elif bg_x <= - WIDTH and scroll < 0 :
        bg_x = -WIDTH
        scroll = 0
    bg_x += scroll
    for tile in world.list_of_objects:
        tile[1].x += scroll

player.draw(screen)
player.update_animation()
player.check_bullet_collision(bullet_group)

item_group.draw(screen)
item_group.update(player,scroll)

enemy_group.draw(screen)
enemy_group.update(player,bullet_group, scroll)

explosion_group.draw(screen)
explosion_group.update(enemy_group,scroll)

health_bar.draw(screen,player)

bullet_group.draw(screen)
bullet_group.update(scroll)

grenade_group.draw(screen)
grenade_group.update(explosion_group,scroll,world)

show_text(screen,"Amm0: %s" % player.ammo, 10, 10, 36, "red")
show_text(screen,"Grenades: %s" % player.grenades, 10, 40, 36, "red")
pygame.display.flip()
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        running = False
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_d:
            direction = 1
        if event.key == pygame.K_a:
            direction = -1
        if event.key == pygame.K_SPACE and player.on_ground:
            player.is_jumping = True
    if event.type == pygame.KEYUP:
        if event.key == pygame.K_a or event.key == pygame.K_d:
            direction = 0
    if event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1 :
            player.shoot(direction,bullet_group)
        if event.button == 3 :
            player.throw(direction, grenade_group)

    clock.tick(FPS)

pygame.quit()