import random
import sys
import importlib

try:
    pygame = importlib.import_module("pygame")
except ModuleNotFoundError as exc:
    if exc.name != "pygame":
        raise
    raise SystemExit(
        f"pygame is not installed. Install it with: {sys.executable} -m pip install pygame"
    ) from exc

# ---------------- INITIALIZATION ----------------
pygame.init()

WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PIXEL DASH - Endless Runner")

clock = pygame.time.Clock()

# ---------------- COLORS ----------------
SKY = (135, 206, 235)
WHITE = (255, 255, 255)
BLACK = (25, 25, 35)
GREEN = (60, 180, 75)
DARK_GREEN = (30, 110, 50)
BROWN = (130, 75, 35)
RED = (220, 55, 55)
YELLOW = (255, 210, 40)
BLUE = (50, 90, 210)
ORANGE = (255, 140, 40)

GROUND_Y = 410
PLAYER_W, PLAYER_H = 40, 55

# ---------------- FONTS ----------------
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 75)
small_font = pygame.font.Font(None, 27)

# ---------------- GAME VARIABLES ----------------
player = pygame.Rect(100, GROUND_Y - PLAYER_H, PLAYER_W, PLAYER_H)
player_y = float(player.y)

velocity_y = 0.0
gravity = 0.8
jump_power = -16.0

obstacles = []
coins = []
clouds = []

score = 0
high_score = 0
speed = 6

game_over = False
started = False

obstacle_timer = 0
next_obstacle_delay = random.randint(75, 115)
coin_timer = 0


# ---------------- PIXEL CHARACTER ----------------
def draw_player():
    x, y = player.x, player.y

    # Body
    pygame.draw.rect(screen, BLUE, (x + 7, y + 15, 27, 30))

    # Head
    pygame.draw.rect(screen, ORANGE, (x + 8, y, 25, 23))

    # Eyes
    pygame.draw.rect(screen, BLACK, (x + 25, y + 6, 5, 5))

    # Legs
    pygame.draw.rect(screen, BLACK, (x + 8, y + 43, 9, 12))
    pygame.draw.rect(screen, BLACK, (x + 25, y + 43, 9, 12))

    # Arms
    pygame.draw.rect(screen, ORANGE, (x, y + 22, 9, 8))
    pygame.draw.rect(screen, ORANGE, (x + 32, y + 22, 9, 8))


# ---------------- DRAW BACKGROUND ----------------
def draw_background():
    screen.fill(SKY)

    # Sun
    pygame.draw.circle(screen, YELLOW, (750, 85), 40)

    # Clouds
    for cloud in clouds:
        x, y = cloud
        pygame.draw.rect(screen, WHITE, (x, y, 55, 18))
        pygame.draw.rect(screen, WHITE, (x + 12, y - 12, 30, 18))

    # Ground
    pygame.draw.rect(screen, GREEN, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    pygame.draw.rect(screen, DARK_GREEN, (0, GROUND_Y, WIDTH, 9))


# ---------------- DRAW OBSTACLES ----------------
def draw_obstacle(rect):
    pygame.draw.rect(screen, DARK_GREEN, rect)
    pygame.draw.rect(screen, GREEN, (rect.x + 5, rect.y + 5, rect.width - 10, 10))


# ---------------- DRAW COINS ----------------
def draw_coin(coin):
    pygame.draw.rect(screen, YELLOW, (coin.x, coin.y, 18, 18))
    pygame.draw.rect(screen, ORANGE, (coin.x + 5, coin.y + 5, 8, 8))


# ---------------- RESET GAME ----------------
def reset_game():
    global player, player_y, velocity_y, obstacles, coins
    global score, speed, game_over, started
    global obstacle_timer, next_obstacle_delay, coin_timer

    player = pygame.Rect(100, GROUND_Y - PLAYER_H, PLAYER_W, PLAYER_H)
    player_y = float(player.y)

    velocity_y = 0.0
    obstacles = []
    coins = []

    score = 0
    speed = 6

    game_over = False
    started = True

    obstacle_timer = 0
    next_obstacle_delay = random.randint(75, 115)
    coin_timer = 0


# ---------------- CLOUD GENERATION ----------------
for _ in range(5):
    clouds.append([random.randint(0, WIDTH), random.randint(40, 160)])


# ---------------- MAIN GAME LOOP ----------------
running = True

while running:
    clock.tick(60)

    # -------- EVENTS --------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if not started:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    reset_game()

            elif game_over:
                if event.key in (pygame.K_r, pygame.K_SPACE):
                    reset_game()

            elif event.key == pygame.K_SPACE:
                if player.bottom >= GROUND_Y:
                    velocity_y = jump_power

    # -------- GAME LOGIC --------
    if started and not game_over:
        # Player jumping with smooth float physics
        velocity_y += gravity
        player_y += velocity_y
        player.y = round(player_y)

        if player.bottom >= GROUND_Y:
            player.bottom = GROUND_Y
            player_y = float(player.y)
            velocity_y = 0.0

        # Increasing difficulty
        speed = 6 + score // 100

        # Create obstacles
        obstacle_timer += 1
        if obstacle_timer >= next_obstacle_delay:
            obs_height = random.randint(35, 65)
            obstacles.append(pygame.Rect(WIDTH, GROUND_Y - obs_height, 35, obs_height))
            obstacle_timer = 0
            next_obstacle_delay = random.randint(75, 115)

        # Create coins without overlapping obstacles
        coin_timer += 1
        if coin_timer > 90:
            candidate_coin = pygame.Rect(
                WIDTH,
                random.choice([GROUND_Y - 130, GROUND_Y - 175]),
                18,
                18,
            )
            if not any(candidate_coin.colliderect(o.inflate(16, 16)) for o in obstacles):
                coins.append(candidate_coin)
                coin_timer = 0

        # Move obstacles and coins
        for obstacle in obstacles:
            obstacle.x -= speed

        for coin in coins:
            coin.x -= speed

        # Remove objects outside screen
        obstacles = [o for o in obstacles if o.right > 0]
        coins = [c for c in coins if c.right > 0]

        # Collision detection
        for obstacle in obstacles:
            if player.colliderect(obstacle):
                game_over = True
                high_score = max(high_score, score)
                break

        # Collect coins
        for coin in coins[:]:
            if player.colliderect(coin):
                coins.remove(coin)
                score += 20

        # Score increases
        score += 1

        # Move clouds
        for cloud in clouds:
            cloud[0] -= 1
            if cloud[0] < -70:
                cloud[0] = WIDTH + random.randint(20, 100)
                cloud[1] = random.randint(40, 160)

    # -------- DRAW EVERYTHING --------
    draw_background()

    for obstacle in obstacles:
        draw_obstacle(obstacle)

    for coin in coins:
        draw_coin(coin)

    if started:
        draw_player()

    # Score display
    score_text = font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (25, 20))

    high_text = small_font.render(f"Best: {high_score}", True, BLACK)
    screen.blit(high_text, (25, 58))

    speed_text = small_font.render(f"Speed: {speed}", True, BLACK)
    screen.blit(speed_text, (25, 85))

    # -------- START SCREEN --------
    if not started:
        title = big_font.render("PIXEL DASH", True, BLUE)
        instruction = font.render("Press SPACE to Start", True, BLACK)
        help_text = small_font.render("Jump: SPACE | Quit: ESC", True, BLACK)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 170))
        screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, 260))
        screen.blit(help_text, (WIDTH // 2 - help_text.get_width() // 2, 310))

    # -------- GAME OVER SCREEN --------
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = big_font.render("GAME OVER!", True, RED)
        final_score = font.render(f"Your Score: {score}", True, WHITE)
        restart = font.render("Press R or SPACE to Restart", True, YELLOW)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, 235))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 300))

    pygame.display.update()

pygame.quit()
sys.exit()
