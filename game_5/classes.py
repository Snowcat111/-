import  pygame


WIDTH = 800
HEIGHT = 800
GRAVITY = 0.5
FlOOR_Y= 600
LEFT_THRESH = 100
RIGHT_THRESH = WIDTH-100

class HealthBar:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self,screen, player):
        pygame.draw.rect(screen, "RED",(self.x,self.y, 150, 20))
        k = player.health / player.max_health
        pygame.draw.rect(screen, "GREEN",(self.x,self.y, 150 * k, 20))

class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type, width, height):
        pygame.sprite.Sprite.__init__(self)
        self.item_type = item_type
        self.image = pygame.image.load(item_type + ".png")
        self.image = pygame.transform.scale(self.image, (width,height))
        self.rect = self.image.get_rect(center = (x,y))
    def update(self, player, scroll):
        self.rect.x += scroll
        if self.rect.colliderect(player.rect):
            if self.item_type == "коробка_защиты":
                player.ammo += 10
            if self.item_type == "ящик_гранад":
                player.grenades += 3
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.size = 1
        self.x = x
        self.y = y
        self.image = pygame.image.load("взрыв.png")
        self.image = pygame.transform.scale(self.image,(self.size,self.size))
        self.rect = self.image.get_rect(center=(x,y))
    def update(self, enemy_group, scroll):
        self.rect.x += scroll
        self.size += 5
        self.image = pygame.image.load("взрыв.png")
        self.image = pygame.transform.scale(self.image,(self.size,self.size))
        self.rect = self.image.get_rect(center = (self.x, self.y))
        for enemy in enemy_group:
            if self.rect.colliderect(enemy.rect):
                enemy.health -= 5
                if enemy.health < 0 :
                    enemy.kill()
        if self.size > 100:
            self.kill()

class Grenade(pygame.sprite.Sprite):
    def __int__(self, x, y, direction):
        pygame.sprite.Sprite.__init__(self)
        self.timer = 100
        self.vel_y = -10
        self.speed = 10
        self.image = pygame.image.load("Граната-пиксель-арт.png")
        self.rect = self.image.get_rect(center=(x,y))
        self.direction = direction
        self.width = self.image.get_width()
        self.height = self.image.get_height()
    def update(self,explosion_group, scroll,world):
        self.rect.x += scroll
        self.vel_y += GRAVITY
        dx = self.direction * self.speed
        dy = self.vel_y

        for tile in world.list_of_objects:
            if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                self.direction *= -1
                dx = self.direction * self.speed
            if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                self.vel_y = 0
                self.rect.bottom = tile[1].top

        self.rect.x += dx
        self.rect.y += dy

        self.timer -= 1
        if self.timer <= 0 :
            self.kill()
            explosion = Explosion(self.rect.x, self.rect.y)
            explosion_group.add(explosion)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, source):
        pygame.sprite.Sprite.__init__(self)
        self.speed = 10
        self.source = source
        self.image = pygame.image.load("супер_удар.png")
        self.image = pygame.transform.scale(self.image, (50,50))
        self.rect = self.image.get_rect(center=(x,y))
        self.direction = direction
    def update(self, scroll):
        self.rect.x += scroll
        self.direction = self.direction if self.direction != 0 else 1
        self.rect.x += self.direction * self.speed
        if self.rect.right < 0 or self.rect.left > WIDTH:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, health, name, frames, flipped):
        pygame.sprite.Sprite.__init__(self)
        self.health = health
        self.flipped= flipped
        self.ammo = 20
        self.animation_list = []
        self.frame = 0
        for i in range(1,frames+1):
            img = pygame.image.load(f"Enemies/{name}/{i}.png")
            self.animation_list.append(img)
        self.image = self.animation_list[self.frame]
        self.image = pygame.transform.flip(self.image, self.flipped, False)
        self.rect = self.image.get_rect(center=(x,y))
        self.update_time = pygame.time.get_ticks()
    def update(self, player, bullet_group,scroll):
        self.rect.x += scroll

        self.check_bullet_collision(bullet_group)

        player_pos = player.Vector2(player.rect.center)
        my_pos = pygame.Vector2(self.rect.center)
        if player_pos.distance_to(my_pos)> 250:
            return
        if self.rect.x > player.rect.x :
            self.flipped = True
        else:
            self.flipped = False

        self.image = self.animation_list[self.frame]
        if pygame.time.get_ticks()  - self.update_time > 100:
            self.update_time = pygame.time.get_ticks()
            self.frame += 1
            if self.frame > len(self.animation_list)-1:
                d = -1 if self.flipped else 1
                bullet = Bullet(self.rect.centerx,self.rect.center, d,"Enemy")
                bullet_group.add(bullet)
                self.frame = 0
        if self.flipped:
            self.image = pygame.transform.flip(self.image,self.flipped,False)


    def check_bullet_collision(self, bullet_group):
        for bullet in bullet_group:
            if self.rect.colliderect(bullet.rect):
                if bullet.source == "Player":
                    self.health -= 10
                    self.kill()
                    if bullet.health <= 0:
                        self.kill()

class Player(pygame.sprite.Sprite):
    def __init__(self, x , y):
        pygame.sprite.Sprite.__init__(self)
        self.speed = 3
        self.vel_y = 0
        self.ammo = 20
        self.health = 100
        self.max_health = 100
        self.grenades = 3
        self.is_jumping = False
        self.can_shooting = False
        self.on_ground = True
        self.animation_list = {"Idle": [],
                               "Run": [],
                               "Jump": []}
        self.action = "Idle"
        self.frame =  0
        for animation_type in self.animation_list:
            for i in range(1,9):
                img = pygame.image.load (f"Player/{animation_type}/image_part_00{i}.png")
                self.animation_list[animation_type].append(img)
        self.image = self.animation_list[self.action][self.frame]
        self.rect = self.image.get_rect(center=(x,y))
        self.flip = False
        self.update_time = pygame.time.get_ticks()
        self.width = self.image.get_width()
        self.height = self.image.get_height()

    def update_animation(self):
        self.image = self.animation_list[self.action][self.frame]
        if pygame.time.get_ticks() - self.update_time > 100:
            self.update_time = pygame.time.get_ticks()
            self.frame +=1
            if self.frame > 7:
                self.frame = 1

    def move(self, d, world ):
        dx = self.speed * d
        self.rect.x = dx
        self.flip = True if d == -1 else False
        self.action = "Run" if d != 0 else "Idle"
        if self.is_jumping:
            self.is_jumping = False
            self.vel_y = -11
        self.vel_y += GRAVITY
        for tile in world.list_of_objects:
            if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                dx = 0
            if tile[1].colliderect(self.rect.x, self.rect.y + self.vel_y, self.width, self.height):
                if self.vel_y < 0:
                    self.vel_y = 0
                    self.rect.bottom = tile[1].top
                    self.action = "Jump"
                else:
                    self.vel_y = 0
                    self.rect.bottom = tile[1].top
                    self.on_ground = True
        self.rect.y += self.vel_y
        self.rect.x += dx
        scroll = 0
        if self.rect.centerx <= LEFT_THRESH:
            scroll = 5
            self.rect.x -= dx
        elif self.rect.centerx >= RIGHT_THRESH:
            self.rect.x -= dx
            scroll = -5
        return scroll

    def draw(self, screen):
        screen.blit(pygame.transform.flip(self.image,self.flip,False),self.rect)

    def shoot(self, d, bullet_group):
        if self.ammo > 0 :
            self.ammo -=1
            bullet =  Bullet (self.rect.center, self.rect.centery, d, "Player")
            bullet_group.add(bullet)

    def throw(self, d ,grenade_group):
        if self.grenades > 0:
            self.grenades-=1
            grenade = Grenade (self.rect.centerx, self.rect.centery, d)
            grenade_group.add(grenade)

    def check_bullet_collision(self, bullet_group):
        for bullet in bullet_group:
            if self.rect.colliderect(bullet.rect):
                if bullet.source == "Enemy":
                    self.health -= 10
                    self.kill()
                    if bullet.health <= 0:
                        pygame.quit()