# By submitting this assignment, I agree to the following:
# "Aggies do not lie, cheat, or steal, or tolerate those who do."
# "I have not given or received any unauthorized aid on this assignment."
#
# Names: Akhil Yadavalli
#        Rohan Kishore
#        Samarth Mathur
#        Nolan Vo
# Section: 210
# Assignment: Lab 13 - Team
# Date: 29 NOV 2026


import pygame
import random
import os


# -------------------- INITIALIZATION --------------------

pygame.init()

WIDTH = 1000
HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Aggie Dino Game")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
MAROON = (80, 0, 0)

# Fonts
try:
    title_font = pygame.font.Font("PressStart2P-Regular.ttf", 60)
    font = pygame.font.Font("PressStart2P-Regular.ttf", 30)
    small_font = pygame.font.Font("PressStart2P-Regular.ttf", 20)
except:
    title_font = pygame.font.SysFont(None, 60)
    font = pygame.font.SysFont(None, 30)
    small_font = pygame.font.SysFont(None, 20)


# -------------------- ASSET LOADING --------------------

def load_image(filename):
    return pygame.image.load(filename).convert_alpha()


# Rev
rev_image = load_image("miss_rev.png")

rev_height = 75
rev_width = int(
    rev_image.get_width() * rev_height / rev_image.get_height()
)

rev_image = pygame.transform.scale(
    rev_image, (rev_width, rev_height)
)


# Obstacles
ground_image = load_image("running_bevo.png")
air_image = load_image("jumping_bevo.png")

ground_height = 65
ground_width = int(
    ground_image.get_width() * ground_height / ground_image.get_height()
)

ground_image = pygame.transform.scale(
    ground_image, (ground_width, ground_height)
)

air_height = 55
air_width = int(
    air_image.get_width() * air_height / air_image.get_height()
)

air_image = pygame.transform.scale(
    air_image, (air_width, air_height)
)


# Backgrounds
background1 = load_image("kyle1.png")
background2 = load_image("kyle2.png")

backgrounds = [background1, background2]

# Scale backgrounds to screen height
scaled_backgrounds = []

for bg in backgrounds:

    bg_width = int(bg.get_width() * HEIGHT / bg.get_height())

    bg = pygame.transform.scale(
        bg, (bg_width, HEIGHT)
    )

    scaled_backgrounds.append(bg)

backgrounds = scaled_backgrounds


# -------------------- GAME SETTINGS --------------------

FLOOR_Y = HEIGHT - 100

BASE_SPEED = 400
MAX_SPEED = BASE_SPEED * 2

GRAVITY = 2000
JUMP_STRENGTH = -850

PAST_GAMES_FILE = "past_games.txt"


# -------------------- BACKGROUND --------------------

def reset_background():

    global bg_tiles, next_bg_index

    bg_tiles = []
    x = 0
    index = 0

    # Add alternating backgrounds until the screen is covered
    while x < WIDTH + max(bg.get_width() for bg in backgrounds):

        image = backgrounds[index]

        bg_tiles.append({
            "image": image,
            "x": x
        })

        x += image.get_width()
        index = (index + 1) % len(backgrounds)

    next_bg_index = index


def update_background(speed, dt):

    global next_bg_index

    # Move backgrounds left
    for tile in bg_tiles:
        tile["x"] -= speed * dt

    # Replace backgrounds that have left the screen
    while bg_tiles[0]["x"] + bg_tiles[0]["image"].get_width() <= 0:

        bg_tiles.pop(0)

        last_tile = bg_tiles[-1]

        new_image = backgrounds[next_bg_index]

        new_x = (
            last_tile["x"] +
            last_tile["image"].get_width()
        )

        bg_tiles.append({
            "image": new_image,
            "x": new_x
        })

        next_bg_index = (next_bg_index + 1) % len(backgrounds)


def draw_background(surface):

    for tile in bg_tiles:

        surface.blit(
            tile["image"],
            (int(tile["x"]), 0)
        )


# -------------------- REV CLASS --------------------

class Rev:

    def __init__(self):

        self.image = rev_image

        self.x = 120
        self.y = FLOOR_Y - self.image.get_height()

        self.velocity_y = 0
        self.jumping = False

    def jump(self):

        if not self.jumping:

            self.velocity_y = JUMP_STRENGTH
            self.jumping = True

    def update(self, dt):

        if self.jumping:

            self.velocity_y += GRAVITY * dt
            self.y += self.velocity_y * dt

            ground_position = FLOOR_Y - self.image.get_height()

            if self.y >= ground_position:

                self.y = ground_position
                self.velocity_y = 0
                self.jumping = False

    def get_bounding_rect(self):

        rect = self.image.get_bounding_rect()
        rect.x += int(self.x)
        rect.x -= 20
        rect.y += int(self.y) -5

        return rect

    def draw(self, surface):

        surface.blit(
            self.image,
            (int(self.x), int(self.y))
        )


# -------------------- OBSTACLE CLASS --------------------

class Obstacle:

    def __init__(self, obstacle_type):

        self.x = WIDTH

        if obstacle_type == "ground":

            self.image = ground_image
            self.y = FLOOR_Y - self.image.get_height()

        else:

            self.image = air_image

            self.y = random.randint(
                FLOOR_Y - 190,
                FLOOR_Y - 150
            )

    def update(self, speed, dt):

        self.x -= speed * dt

    def get_bounding_rect(self):

        rect = self.image.get_bounding_rect()
        rect.scale_by_ip(0.9, 0.9)
        pygame.display.flip()

        rect.x += int(self.x)
        rect.y += int(self.y) + 0.2

        return rect

    def draw(self, surface):

        surface.blit(
            self.image,
            (int(self.x), int(self.y))
        )


# -------------------- GAME HISTORY --------------------

def load_history():

    if not os.path.exists(PAST_GAMES_FILE):
        return []

    with open(PAST_GAMES_FILE, "r") as file:

        scores = file.readlines()

    return [int(score.strip()) for score in scores]


def save_score(score):

    with open(PAST_GAMES_FILE, "a") as file:

        file.write(str(score) + "\n")


# -------------------- GAME RESET --------------------

def reset_game():

    global rev, obstacles
    global score, distance
    global speed, obstacle_timer
    global game_time, score_saved

    rev = Rev()

    obstacles = []

    score = 0
    distance = 0

    speed = BASE_SPEED

    obstacle_timer = random.uniform(1.0, 2.0)

    game_time = 0

    score_saved = False

    reset_background()


# -------------------- BUTTONS --------------------

history_button = pygame.Rect(
    WIDTH // 2 - 110,
    390,
    220,
    55
)

back_button = pygame.Rect(
    WIDTH // 2 - 110,
    500,
    220,
    55
)


def draw_button(surface, rect, text):

    pygame.draw.rect(
        surface, MAROON, rect, border_radius=8
    )

    pygame.draw.rect(
        surface, WHITE, rect, 2, border_radius=8
    )

    button_text = font.render(text, True, WHITE)
    button_text = pygame.transform.scale_by(button_text, 0.5)

    surface.blit(
        button_text,
        button_text.get_rect(center=rect.center)
    )


# -------------------- START SCREEN --------------------

def draw_start_screen():

    draw_background(screen)

    title = title_font.render(
        "AGGIE DINO GAME", True, MAROON
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 180))
    )

    instructions = [
        "Press SPACE or UP ARROW to jump",
        "Avoid the obstacles!",
        "Your speed increases as you survive."
    ]

    for i, line in enumerate(instructions):

        text = font.render(line, True, BLACK)
        text = pygame.transform.scale_by(text, 0.8)
        screen.blit(
            text,
            text.get_rect(
                center=(WIDTH // 2, 260 + i * 40)
            )
        )

    draw_button(screen, history_button, "Past Games")

    start_text = small_font.render(
        "Press SPACE or UP ARROW to start",
        True,
        BLACK
    )
    screen.blit(
        start_text,
        start_text.get_rect(
            center=(WIDTH // 2, 485)
        )
    )


# -------------------- HISTORY SCREEN --------------------

def draw_history_screen():

    # Draw background
    draw_background(screen)

    # Gray out the background, matching death screen
    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 170))

    screen.blit(overlay, (0, 0))

    # Title
    title = title_font.render(
        "PAST GAMES", True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 90))
    )

    # Load previous scores
    scores = load_history()

    if len(scores) == 0:

        message = font.render(
            "No games played yet!",
            True,
            WHITE
        )

        screen.blit(
            message,
            message.get_rect(
                center=(WIDTH // 2, 260)
            )
        )

    else:

        # Show most recent 8 scores, newest first
        recent_scores = scores[-8:][::-1]

        for i, past_score in enumerate(recent_scores):

            text = font.render(
                f"Game {len(scores) - i}: {past_score}",
                True,
                WHITE
            )

            screen.blit(
                text,
                text.get_rect(
                    center=(WIDTH // 2, 170 + i * 40)
                )
            )

    # Back button
    draw_button(screen, back_button, "Back to Start")


# -------------------- DEATH SCREEN --------------------

def draw_death_screen():

    draw_background(screen)

    rev.draw(screen)

    for obstacle in obstacles:
        obstacle.draw(screen)

    # Gray out the background
    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 170))

    screen.blit(overlay, (0, 0))

    title = title_font.render(
        "GAME OVER", True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 200))
    )

    score_text = font.render(
        f"Final Score: {score}",
        True,
        WHITE
    )

    screen.blit(
        score_text,
        score_text.get_rect(center=(WIDTH // 2, 290))
    )

    restart_text = font.render(
        "Press SPACE or UP ARROW to restart",
        True,
        WHITE
    )
    restart_text = pygame.transform.scale_by(restart_text, 0.9)

    screen.blit(
        restart_text,
        restart_text.get_rect(center=(WIDTH // 2, 370))
    )


# -------------------- GAME OBJECTS --------------------

reset_game()

game_state = "start"

running = True


# -------------------- MAIN GAME LOOP --------------------

while running:

    dt = clock.tick(FPS) / 1000

    # -------------------- EVENTS --------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if game_state == "history":
                    game_state = "start"

                elif game_state == "start":
                    running = False

            if event.key in (pygame.K_SPACE, pygame.K_UP):

                if game_state == "start":

                    game_state = "playing"
                    rev.jump()

                elif game_state == "playing":

                    rev.jump()

                elif game_state == "dead":

                    reset_game()
                    game_state = "start"
                    #rev.jump()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if game_state == "start":

                if history_button.collidepoint(event.pos):
                    game_state = "history"

            elif game_state == "history":

                if back_button.collidepoint(event.pos):
                    game_state = "start"


    # -------------------- START SCREEN --------------------

    if game_state == "start":

        draw_start_screen()


    # -------------------- HISTORY SCREEN --------------------

    elif game_state == "history":

        draw_history_screen()


    # -------------------- PLAYING --------------------

    elif game_state == "playing":

        # Increase game time
        game_time += dt

        # Increase speed over time, up to twice the starting speed
        speed = min(
            BASE_SPEED + game_time * 10,
            MAX_SPEED
        )

        # Update background
        update_background(speed, dt)

        # Update score
        distance += speed * dt

        score = int(distance / 10)

        # Update Rev
        rev.update(dt)

        # Spawn obstacles
        obstacle_timer -= dt

        if obstacle_timer <= 0:

            obstacle_type = random.choice(
                ["ground", "air"]
            )

            obstacles.append(
                Obstacle(obstacle_type)
            )

            obstacle_timer = random.uniform(1.0, 2.0)

        # Update obstacles
        for obstacle in obstacles:

            obstacle.update(speed, dt)

        # Remove obstacles off screen
        obstacles = [
            obstacle for obstacle in obstacles
            if obstacle.x + obstacle.image.get_width() > 0
        ]

        # -------------------- COLLISION DETECTION --------------------

        rev_rect = rev.get_bounding_rect()

        rev_rect = rev_rect.scale_by(0.8)

        for obstacle in obstacles:

            obstacle_rect = obstacle.get_bounding_rect()

            # Only check obstacles currently on screen
            if obstacle_rect.right > 0 and obstacle_rect.left < WIDTH:

                if rev_rect.colliderect(obstacle_rect):

                    game_state = "dead"

                    if not score_saved:

                        save_score(score)
                        score_saved = True

                    break

        # -------------------- DRAW GAME --------------------

        draw_background(screen)


        rev.draw(screen)

        for obstacle in obstacles:
            obstacle.draw(screen)

        # Score
        score_text = font.render(
            f"Score: {score}",
            True,
            BLACK
        )

        screen.blit(
            score_text,
            (20, 20)
        )


    # -------------------- DEATH SCREEN --------------------

    elif game_state == "dead":

        draw_death_screen()


    pygame.display.flip()


# -------------------- QUIT --------------------

pygame.quit()

