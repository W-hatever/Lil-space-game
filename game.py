import pygame
import math
import random


pygame.init()

# Window setup
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Enemy Follow and Shoot")

background = pygame.image.load("assets/background.jpg")
background = pygame.transform.scale(background, (WIDTH + 100, HEIGHT + 100))

# Colors
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

score_seconds = 0
score_timer = 0
score_increment = 100
score_text = 0

font = pygame.font.SysFont(None, 40)

# Player rectangle
player_x = 500
player_y = 500
player_size = 50
player_speed = 5
player_currentspeed = player_speed
player_health = 470
player_rect = pygame.Rect(player_x, player_y, player_size, player_size)

stamina = 100          # current stamina
max_stamina = 100      # max stamina
stamina_depletion = 30  # per second while boosting
stamina_recovery = 10  # per second when not boosting
canboost = True
stamina_recovery_threshold = 14

playerimg = pygame.image.load("assets/Player.png").convert_alpha()
playerimg = pygame.transform.scale(playerimg, (player_size, player_size))

# Enmy rectangle
enemy_x = 100
enemy_y = 100
enemy_size = 50
enemy_speed = 2
enemy_offset = (0, 0)
enemy_health = 200

enemy_img = pygame.image.load("assets/Enemy.png").convert()
enemy_img.set_colorkey((255, 255, 255))
enemy_img = pygame.transform.scale(enemy_img, (enemy_size, enemy_size))

# enym 2 rectangle
enemy2_x = 700
enemy2_y = 600
enemy2_size = 70
enemy2_speed = 1.4
enemy2_offset = (random.randint(-400, 350), random.randint(-542, 400))
enemy2_health = 200


# Bullets list
bullets = []
bullet_speed = 7
shoot_cooldown = 60  # fram between shots basicly every sec
enemy1_shoot_timer = 0
enemy2_shoot_timer = 0

hit_flashduration = 0.1
hit_flashtimer = 0

coin_flashduration = 0.1
coin_flashtimer = 0
# collectables

# macht eine random position für dennspawnpunkt für "coin"
coins = []
coin_size = 30
coin_spawn_time = 0
coin_spawn_interval = 3  # spawn every 3 seconds

coinimg = pygame.image.load("assets/coin.png").convert_alpha()
coinimg = pygame.transform.scale(coinimg, (coin_size, coin_size))


clock = pygame.time.Clock()
running = True
while running:
    clock.tick(60)  # 60 FPS
    screen.fill(WHITE)

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            print(score_text)
            running = False

    # Player movement
    keys = pygame.key.get_pressed()
    move_x = 0
    move_y = 0

    if keys[pygame.K_a]:
        move_x -= 1
    if keys[pygame.K_d]:
        move_x += 1
    if keys[pygame.K_w]:
        move_y -= 1
    if keys[pygame.K_s]:
        move_y += 1

    if move_x != 0 or move_y != 0:
        length = (move_x**2 + move_y**2)**0.5  # Pythagoras
        move_x /= length
        move_y /= length

    player_x += move_x * player_currentspeed
    player_y += move_y * player_currentspeed

    # stamina for boost
    delta_time = clock.get_time() / 1000  # seconds since last frame dletatime

    if keys[pygame.K_LSHIFT] and stamina > 0 and canboost:
        player_currentspeed = player_speed + 10
        stamina -= stamina_depletion * delta_time
        if stamina < 0:
            stamina = 0
            canboost = False

    else:
        player_currentspeed = player_speed
        stamina += stamina_recovery * delta_time
        if stamina >= stamina_recovery_threshold:
            canboost = True
        if stamina > max_stamina:
            stamina = max_stamina

    # Keep player in bounds
    player_x = max(0, min(WIDTH - player_size, player_x))
    player_y = max(0, min(HEIGHT - player_size, player_y))

    # Enemy follows player
    dx = player_x - enemy_x
    dy = player_y - enemy_y
    distance = math.hypot(dx, dy)
    if distance != 0:
        dx /= distance
        dy /= distance
    enemy_x += dx * enemy_speed
    enemy_y += dy * enemy_speed

    dx2 = (player_x + enemy2_offset[0]) - enemy2_x
    dy2 = (player_y + enemy2_offset[1]) - enemy2_y
    distance = math.hypot(dx2, dy2)
    if distance != 0:
        dx2 /= distance
        dy2 /= distance
    enemy2_x += dx2 * enemy2_speed
    enemy2_y += dy2 * enemy2_speed

    # Enemy shooting
    # Enemy 1 shooting
    if enemy1_shoot_timer <= 0:
        bullets.append({
            "x": enemy_x + enemy_size/2,
            "y": enemy_y + enemy_size/2,
            "dx": dx * bullet_speed,
            "dy": dy * bullet_speed
        })
        enemy1_shoot_timer = shoot_cooldown
    else:
        enemy1_shoot_timer -= 1

        # Enemy 2 shooting
    # Enemy 2 shooting
    if enemy2_shoot_timer <= 0:
        bullets.append({
            "x": enemy2_x + enemy2_size/2,
            "y": enemy2_y + enemy2_size/2,
            "dx": dx2 * bullet_speed,
            "dy": dy2 * bullet_speed
        })
        enemy2_shoot_timer = shoot_cooldown
    else:
        enemy2_shoot_timer -= 1

    # Move bullets
        # --- Move bullets ---
    player_rect = pygame.Rect(player_x, player_y, player_size, player_size)

    for bullet in bullets[:]:
        bullet["x"] += bullet["dx"]
        bullet["y"] += bullet["dy"]

        bullet_rect = pygame.Rect(bullet["x"], bullet["y"], 10, 10)

        # --- Check if bullet hits player ---
        if bullet_rect.colliderect(player_rect):
            player_health -= 47  # damage amount
            bullets.remove(bullet)
            hit_flashtimer = hit_flashduration
            print(f"Player hit! Health: {player_health}")

            if player_health <= 0:
                print("You died!")
                running = False
                break

        # --- Remove bullets that leave screen ---
        elif bullet["x"] < 0 or bullet["x"] > WIDTH or bullet["y"] < 0 or bullet["y"] > HEIGHT:
            bullets.remove(bullet)

    # --- Update flash timer ---
    if hit_flashtimer > 0:
        hit_flashtimer -= delta_time

    # --- Update score ---
    score_timer += delta_time
    if score_timer >= 0.01:  # every 0.5 seconds
        score_seconds += score_increment
        score_timer -= 0.01
        print(score_seconds)

    # --- Spawn new coins ---
    coin_spawn_time += delta_time
    if coin_spawn_time >= coin_spawn_interval:
        coin_spawn_time = 0
        new_coin = {
            "x": random.randint(0, WIDTH - coin_size),
            "y": random.randint(0, HEIGHT - coin_size)
        }
        coins.append(new_coin)

    # --- Check coin collisions ---
    for coin in coins[:]:
        coin_rect = pygame.Rect(coin["x"], coin["y"], coin_size, coin_size)
        if player_rect.colliderect(coin_rect):
            coins.remove(coin)
            score_seconds += 100000  # add points for coin
            coin_flashtimer = coin_flashduration
            print("Coin collected!")

    # --- DRAW SECTION ---
    screen.blit(background, (0, 0))
    screen.blit(playerimg, (player_x, player_y))
    screen.blit(enemy_img, (enemy_x, enemy_y))
    screen.blit(enemy_img, (enemy2_x, enemy2_y))

    # Draw bullets
    for bullet in bullets:
        pygame.draw.circle(
            screen, RED, (int(bullet["x"]), int(bullet["y"])), 10)

    # Draw coins
    for coin in coins:
        screen.blit(coinimg, (coin["x"], coin["y"]))

    # HP bar
    pygame.draw.rect(screen, BLACK, (20, 20, 200, 20))
    pygame.draw.rect(screen, GREEN, (20, 20, 2 * player_health, 20))

    # Stamina bar
    pygame.draw.rect(screen, BLACK, (20, 45, 200, 20))
    pygame.draw.rect(screen, YELLOW, (20, 45, 2 * stamina, 20))

    # Score text
    score_text = font.render(f"Score: {score_seconds} Points", True, WHITE)
    screen.blit(score_text, (20, 70))

    # Delta time text
    delta_text = font.render(
        f"Delta: {round(delta_time*1000, 1)} ms", True, WHITE)
    screen.blit(delta_text, (20, 100))

    # Flash red when hit
    if hit_flashtimer > 0:
        alpha = int(100 * (hit_flashtimer / hit_flashduration))
        flash_surface = pygame.Surface((WIDTH, HEIGHT))
        flash_surface.set_alpha(alpha)
        flash_surface.fill((255, 0, 0))
        screen.blit(flash_surface, (0, 0))

    pygame.display.flip()

pygame.quit()
