import pygame
import random
import json
import os
import math
import struct
import array

# ============================================================
# VIOLET GAMES STUDIO
# BLOCKFALL - complete phone-friendly falling-block puzzle
# ============================================================

pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 400, 740
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BLOCKFALL | VIOLET Games Studio")
clock = pygame.time.Clock()

# Palette
BLACK = (8, 6, 17)
BACKGROUND = (12, 8, 25)
PANEL = (25, 17, 43)
PANEL_LIGHT = (39, 27, 65)
WHITE = (247, 241, 255)
GREY = (160, 148, 180)
VIOLET = (153, 75, 245)
LIGHT_PURPLE = (211, 174, 255)
CYAN = (75, 220, 245)
GREEN = (90, 225, 155)
YELLOW = (255, 215, 95)
PINK = (255, 80, 180)
RED = (245, 90, 110)

# Fonts
font = pygame.font.SysFont("arial", 22, bold=True)
small_font = pygame.font.SysFont("arial", 16)
tiny_font = pygame.font.SysFont("arial", 12)
logo_font = pygame.font.SysFont("arial", 48, bold=True)
big_font = pygame.font.SysFont("arial", 34, bold=True)
title_font = pygame.font.SysFont("arial", 38, bold=True)

# Board
COLS, ROWS = 10, 20
CELL = 25
BOARD_X = 30
BOARD_Y = 110
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL

SAVE_FILE = "blockfall_progress.json"

SHAPES = [
    ([[1, 1, 1, 1]], CYAN),
    ([[1, 0, 0], [1, 1, 1]], (75, 115, 245)),
    ([[0, 0, 1], [1, 1, 1]], (245, 155, 65)),
    ([[1, 1], [1, 1]], YELLOW),
    ([[0, 1, 1], [1, 1, 0]], GREEN),
    ([[0, 1, 0], [1, 1, 1]], (180, 100, 245)),
    ([[1, 1, 0], [0, 1, 1]], RED),
]

def load_progress():
    default = {
        "best_score": 0,
        "total_lines": 0,
        "games_played": 0,
        "best_level": 1
    }
    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
            default.update({k: data.get(k, v) for k, v in default.items()})
    except (OSError, ValueError, TypeError):
        pass
    return default

progress = load_progress()

def save_progress():
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(progress, f, indent=4)
    except OSError:
        pass

def draw_text(text, fnt, color, x, y, center=True):
    surf = fnt.render(str(text), True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)
    return rect

def centered_text(text, fnt, color, y):
    return draw_text(text, fnt, color, WIDTH // 2, y)

def draw_background():
    screen.fill(BACKGROUND)
    # quiet star field
    for i in range(34):
        x = (i * 67 + 19) % WIDTH
        y = (i * 113 + 31) % HEIGHT
        pygame.draw.circle(screen, (48, 34, 72), (x, y), 1)
    pygame.draw.circle(screen, (24, 14, 43), (WIDTH // 2, 220), 180, 1)

def draw_button(rect, label, selected=False, sublabel=None):
    color = PANEL_LIGHT if selected else PANEL
    pygame.draw.rect(screen, color, rect, border_radius=12)
    pygame.draw.rect(screen, VIOLET if selected else (76, 54, 105), rect, 2, border_radius=12)
    draw_text(label, font, WHITE, rect.centerx, rect.centery - (8 if sublabel else 0))
    if sublabel:
        draw_text(sublabel, tiny_font, GREY, rect.centerx, rect.centery + 15)

def draw_violet_logo(y=190, scale=1):
    cx = WIDTH // 2
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (125, 35, 220, 35), (cx - 145, y - 105, 290, 230))
    pygame.draw.ellipse(glow, (170, 70, 255, 22), (cx - 115, y - 85, 230, 190))
    screen.blit(glow, (0, 0))

    orbit = pygame.Rect(cx - 125, y - 72, 250, 155)
    pygame.draw.ellipse(screen, (65, 25, 115), orbit, 12)
    pygame.draw.ellipse(screen, (105, 45, 190), orbit, 7)
    pygame.draw.ellipse(screen, LIGHT_PURPLE, orbit, 3)
    pygame.draw.arc(screen, WHITE, orbit, math.radians(205), math.radians(305), 2)

    points = [
        (cx - 75, y - 75), (cx - 43, y - 75), (cx, y + 35),
        (cx + 43, y - 75), (cx + 75, y - 75),
        (cx + 12, y + 80), (cx - 12, y + 80)
    ]
    shadow_points = [(x + 5, yy + 7) for x, yy in points]
    pygame.draw.polygon(screen, (55, 20, 100), shadow_points)
    pygame.draw.polygon(screen, (135, 45, 220), points)
    pygame.draw.polygon(screen, (220, 175, 255), points, 3)
    pygame.draw.polygon(screen, (190, 105, 255), [
        (cx - 42, y - 66), (cx - 27, y - 66), (cx, y + 28), (cx - 12, y + 48)
    ])
    pygame.draw.polygon(screen, (105, 35, 185), [
        (cx + 43, y - 66), (cx + 60, y - 66), (cx + 8, y + 54), (cx, y + 35)
    ])
    pygame.draw.line(screen, (235, 205, 255), (cx - 20, y - 30), (cx, y + 32), 3)

    # Controller integrated into the orbital ring
    controller = pygame.Surface((112, 76), pygame.SRCALPHA)
    pygame.draw.rect(controller, (45, 25, 75), (5, 10, 102, 55), border_radius=20)
    pygame.draw.rect(controller, (205, 155, 255), (5, 10, 102, 55), 3, border_radius=20)
    pygame.draw.circle(controller, (45, 25, 75), (24, 57), 13)
    pygame.draw.circle(controller, (205, 155, 255), (24, 57), 13, 2)
    pygame.draw.rect(controller, WHITE, (27, 28, 6, 25), border_radius=2)
    pygame.draw.rect(controller, WHITE, (18, 37, 24, 6), border_radius=2)
    pygame.draw.circle(controller, PINK, (75, 29), 5)
    pygame.draw.circle(controller, CYAN, (88, 40), 5)
    pygame.draw.circle(controller, GREEN, (75, 51), 5)
    pygame.draw.circle(controller, YELLOW, (62, 40), 5)
    screen.blit(controller, (cx + 55, y - 5))

# Load the exact studio logo image placed beside this Python file.
# Keeping the image as a separate asset preserves its original artwork and text.
try:
    _asset_dir = os.path.dirname(os.path.abspath(__file__))
    _logo_path = os.path.join(_asset_dir, "Violet_Games_Studio_Logo.png")
    studio_logo = pygame.image.load(_logo_path).convert()
    _logo_w, _logo_h = studio_logo.get_size()
    _fit = min(WIDTH / _logo_w, HEIGHT / _logo_h)
    studio_logo = pygame.transform.smoothscale(
        studio_logo, (max(1, int(_logo_w * _fit)), max(1, int(_logo_h * _fit)))
    )
except (pygame.error, OSError, NameError):
    studio_logo = None

def draw_studio_screen():
    # The uploaded square artwork is shown intact, centered on a black screen.
    screen.fill((0, 0, 0))
    if studio_logo is not None:
        logo_rect = studio_logo.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(studio_logo, logo_rect)
    else:
        # Fallback only if the PNG is missing; the game itself remains playable.
        draw_background()
        draw_violet_logo(195, 1)
        centered_text("VIOLET GAMES STUDIO", font, WHITE, 390)
        centered_text("Creating games. Inspiring worlds.", small_font, WHITE, 430)

def new_board():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]

def new_piece():
    shape, color = random.choice(SHAPES)
    return {"shape": [row[:] for row in shape], "color": color,
            "x": COLS // 2 - len(shape[0]) // 2, "y": 0}

def rotate_shape(shape):
    return [list(row) for row in zip(*shape[::-1])]

def valid_position(board, piece, dx=0, dy=0, shape=None):
    shape = shape if shape is not None else piece["shape"]
    for r, row in enumerate(shape):
        for c, value in enumerate(row):
            if not value:
                continue
            x = piece["x"] + c + dx
            y = piece["y"] + r + dy
            if x < 0 or x >= COLS or y >= ROWS:
                return False
            if y >= 0 and board[y][x] is not None:
                return False
    return True

def lock_piece(board, piece):
    for r, row in enumerate(piece["shape"]):
        for c, value in enumerate(row):
            if value:
                x, y = piece["x"] + c, piece["y"] + r
                if 0 <= y < ROWS and 0 <= x < COLS:
                    board[y][x] = piece["color"]

def clear_lines(board):
    kept = [row for row in board if any(cell is None for cell in row)]
    cleared = ROWS - len(kept)
    return [[None for _ in range(COLS)] for _ in range(cleared)] + kept, cleared

def draw_cell(x, y, color, size=CELL):
    rect = pygame.Rect(x, y, size, size)
    pygame.draw.rect(screen, color, rect.inflate(-2, -2), border_radius=4)
    shine = tuple(min(255, c + 35) for c in color)
    pygame.draw.line(screen, shine, (x + 4, y + 4), (x + size - 5, y + 4), 2)
    pygame.draw.rect(screen, (20, 12, 32), rect.inflate(-1, -1), 1, border_radius=4)

def draw_board(board, piece):
    pygame.draw.rect(screen, (7, 5, 14), (BOARD_X - 4, BOARD_Y - 4, BOARD_W + 8, BOARD_H + 8), border_radius=8)
    pygame.draw.rect(screen, (76, 52, 106), (BOARD_X - 4, BOARD_Y - 4, BOARD_W + 8, BOARD_H + 8), 2, border_radius=8)
    for r in range(ROWS):
        for c in range(COLS):
            x, y = BOARD_X + c * CELL, BOARD_Y + r * CELL
            pygame.draw.rect(screen, (22, 16, 35), (x, y, CELL, CELL), 1)
            if board[r][c] is not None:
                draw_cell(x, y, board[r][c])
    for r, row in enumerate(piece["shape"]):
        for c, value in enumerate(row):
            if value:
                x = BOARD_X + (piece["x"] + c) * CELL
                y = BOARD_Y + (piece["y"] + r) * CELL
                if y >= BOARD_Y:
                    draw_cell(x, y, piece["color"])

def draw_next_piece(piece):
    draw_text("NEXT", small_font, GREY, 326, 122)
    if not piece:
        return
    shape = piece["shape"]
    cell = 16
    start_x = 326 - len(shape[0]) * cell // 2
    start_y = 155
    for r, row in enumerate(shape):
        for c, value in enumerate(row):
            if value:
                draw_cell(start_x + c * cell, start_y + r * cell, piece["color"], cell)

def draw_game_header(score, level, lines):
    draw_text("BLOCKFALL", font, WHITE, 30, 28, False)
    draw_text(f"SCORE  {score}", small_font, LIGHT_PURPLE, 30, 62, False)
    draw_text(f"LEVEL  {level}", small_font, CYAN, 30, 84, False)
    draw_text(f"LINES  {lines}", small_font, GREY, 215, 84, False)

def draw_control(rect, label, accent=False):
    pygame.draw.rect(screen, PANEL_LIGHT if accent else PANEL, rect, border_radius=10)
    pygame.draw.rect(screen, VIOLET if accent else (83, 66, 105), rect, 2, border_radius=10)
    draw_text(label, small_font, WHITE, rect.centerx, rect.centery)

def draw_game_controls():
    # On-screen controls for touch devices
    controls = {
        "LEFT": pygame.Rect(12, 660, 68, 58),
        "RIGHT": pygame.Rect(88, 660, 68, 58),
        "ROTATE": pygame.Rect(164, 660, 68, 58),
        "DOWN": pygame.Rect(240, 660, 68, 58),
        "DROP": pygame.Rect(316, 660, 72, 58),
    }
    for label, rect in controls.items():
        draw_control(rect, label, label in ("ROTATE", "DROP"))
    return controls

def draw_pause_home_buttons():
    pause_rect = pygame.Rect(270, 20, 56, 38)
    home_rect = pygame.Rect(334, 20, 56, 38)
    draw_control(pause_rect, "PAUSE", True)
    draw_control(home_rect, "HOME")
    return pause_rect, home_rect

def reset_game():
    return {
        "board": new_board(),
        "piece": new_piece(),
        "next_piece": new_piece(),
        "score": 0,
        "lines": 0,
        "level": 1,
        "fall_timer": 0,
        "fall_speed": 550,
        "last_drop": pygame.time.get_ticks(),
    }

game = reset_game()
state = "splash"
splash_start = pygame.time.get_ticks()
menu_buttons = {}
control_rects = {}

def start_new_game():
    global game, state
    game = reset_game()
    progress["games_played"] += 1
    save_progress()
    state = "playing"

def place_next_piece():
    game["piece"] = game["next_piece"]
    game["next_piece"] = new_piece()
    if not valid_position(game["board"], game["piece"]):
        finish_game()

def finish_game():
    global state
    progress["best_score"] = max(progress["best_score"], game["score"])
    progress["total_lines"] += game["lines"]
    progress["best_level"] = max(progress["best_level"], game["level"])
    save_progress()
    state = "gameover"

def move_piece(dx, dy):
    piece = game["piece"]
    if valid_position(game["board"], piece, dx, dy):
        piece["x"] += dx
        piece["y"] += dy
        return True
    return False

def rotate_piece():
    piece = game["piece"]
    rotated = rotate_shape(piece["shape"])
    if valid_position(game["board"], piece, shape=rotated):
        piece["shape"] = rotated

def hard_drop():
    while move_piece(0, 1):
        game["score"] += 2
    lock_piece(game["board"], game["piece"])
    game["board"], cleared = clear_lines(game["board"])
    if cleared:
        game["lines"] += cleared
        game["score"] += [0, 100, 300, 500, 800][min(cleared, 4)] * game["level"]
        game["level"] = 1 + game["lines"] // 10
        game["fall_speed"] = max(90, 550 - (game["level"] - 1) * 42)
    place_next_piece()

def soft_drop():
    if move_piece(0, 1):
        game["score"] += 1
    else:
        hard_lock_current()

def hard_lock_current():
    lock_piece(game["board"], game["piece"])
    game["board"], cleared = clear_lines(game["board"])
    if cleared:
        game["lines"] += cleared
        game["score"] += [0, 100, 300, 500, 800][min(cleared, 4)] * game["level"]
        game["level"] = 1 + game["lines"] // 10
        game["fall_speed"] = max(90, 550 - (game["level"] - 1) * 42)
    place_next_piece()

def draw_menu():
    draw_background()
    centered_text("BLOCKFALL", title_font, WHITE, 92)
    centered_text("VIOLET GAMES STUDIO", tiny_font, LIGHT_PURPLE, 126)
    labels = [
        ("NEW GAME", "Start a fresh game"),
        ("CONTINUE", "Resume current game"),
        ("LEVELS", "Level information"),
        ("MY PROGRESS", "Your personal records"),
        ("OPTIONS", "Game settings"),
        ("HOW TO PLAY", "Controls and rules"),
    ]
    menu_buttons.clear()
    y = 175
    for label, sub in labels:
        rect = pygame.Rect(48, y, 304, 62)
        draw_button(rect, label, label == "NEW GAME", sub)
        menu_buttons[label] = rect
        y += 76
    centered_text("A VIOLET GAMES STUDIO ORIGINAL", tiny_font, GREY, 650)

def draw_levels():
    draw_background()
    centered_text("LEVELS", title_font, WHITE, 90)
    centered_text("Every 10 cleared lines advances a level.", small_font, GREY, 150)
    for i in range(1, 6):
        y = 225 + (i - 1) * 65
        draw_button(pygame.Rect(55, y, 290, 48), f"LEVEL {i}", i == game["level"],
                    f"Faster falling speed" if i > 1 else "Starting speed")
    draw_button(pygame.Rect(105, 610, 190, 52), "BACK")

def draw_progress():
    draw_background()
    centered_text("MY PROGRESS", title_font, WHITE, 100)
    stats = [
        ("BEST SCORE", progress["best_score"]),
        ("TOTAL LINES", progress["total_lines"]),
        ("GAMES PLAYED", progress["games_played"]),
        ("BEST LEVEL", progress["best_level"]),
    ]
    y = 205
    for label, value in stats:
        draw_button(pygame.Rect(45, y, 310, 62), label, False, str(value))
        y += 83
    draw_button(pygame.Rect(105, 610, 190, 52), "BACK")

def draw_options():
    draw_background()
    centered_text("OPTIONS", title_font, WHITE, 110)
    centered_text("Sound effects are generated locally.", small_font, GREY, 190)
    centered_text("Keyboard and touch controls are supported.", small_font, GREY, 225)
    draw_button(pygame.Rect(105, 610, 190, 52), "BACK")

def draw_how_to_play():
    draw_background()
    centered_text("HOW TO PLAY", title_font, WHITE, 90)
    instructions = [
        "Arrange falling blocks to complete rows.",
        "A complete row disappears and earns points.",
        "Clear more rows at once for more points.",
        "Every 10 cleared lines advances your level.",
        "",
        "TOUCH: LEFT / RIGHT to move",
        "ROTATE to turn a block",
        "DOWN to soft-drop; DROP to hard-drop",
        "KEYBOARD: arrows, UP to rotate, SPACE to drop",
        "P or ESC to pause; HOME returns to menu",
    ]
    y = 175
    for line in instructions:
        draw_text(line, small_font, WHITE if line else GREY, WIDTH // 2, y)
        y += 37
    draw_button(pygame.Rect(105, 630, 190, 52), "BACK")

def draw_overlay(title, subtitle, buttons):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 190))
    screen.blit(shade, (0, 0))
    pygame.draw.rect(screen, PANEL, (35, 235, 330, 280), border_radius=18)
    pygame.draw.rect(screen, VIOLET, (35, 235, 330, 280), 2, border_radius=18)
    centered_text(title, big_font, WHITE, 290)
    centered_text(subtitle, small_font, GREY, 340)
    rects = {}
    y = 390
    for label in buttons:
        rect = pygame.Rect(75, y, 250, 48)
        draw_button(rect, label, label == buttons[0])
        rects[label] = rect
        y += 58
    return rects

def draw_playing():
    draw_background()
    draw_game_header(game["score"], game["level"], game["lines"])
    draw_board(game["board"], game["piece"])
    draw_next_piece(game["next_piece"])
    pause_home = draw_pause_home_buttons()
    controls = draw_game_controls()
    draw_text("Complete rows to score points", tiny_font, GREY, WIDTH // 2, 640)
    return controls, pause_home

def hit(rect, pos):
    return rect.collidepoint(pos)

running = True
while running:
    dt = clock.tick(FPS)
    now = pygame.time.get_ticks()
    mouse_pos = None

    if state == "splash":
        draw_studio_screen()
        if now - splash_start >= 3500:
            state = "menu"

    elif state == "menu":
        draw_menu()

    elif state == "playing":
        control_rects, pause_home_rects = draw_playing()
        pause_rect, home_rect = pause_home_rects

        game["fall_timer"] += dt
        if game["fall_timer"] >= game["fall_speed"]:
            game["fall_timer"] = 0
            if not move_piece(0, 1):
                hard_lock_current()

    elif state == "paused":
        draw_playing()
        overlay_buttons = draw_overlay("PAUSED", "Take your time.", ["RESUME", "RESTART", "HOME"])

    elif state == "gameover":
        draw_playing()
        overlay_buttons = draw_overlay("GAME OVER", f"Final score: {game['score']}", ["PLAY AGAIN", "HOME"])

    elif state == "levels":
        draw_levels()
    elif state == "progress":
        draw_progress()
    elif state == "options":
        draw_options()
    elif state == "howto":
        draw_how_to_play()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                if state == "playing":
                    state = "paused"
                elif state == "paused":
                    state = "playing"
            elif state == "playing":
                if event.key == pygame.K_LEFT:
                    move_piece(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    move_piece(1, 0)
                elif event.key == pygame.K_DOWN:
                    soft_drop()
                elif event.key == pygame.K_UP:
                    rotate_piece()
                elif event.key == pygame.K_SPACE:
                    hard_drop()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if state == "splash":
                state = "menu"

            elif state == "menu":
                if menu_buttons.get("NEW GAME", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    start_new_game()
                elif menu_buttons.get("CONTINUE", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    state = "playing"
                elif menu_buttons.get("LEVELS", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    state = "levels"
                elif menu_buttons.get("MY PROGRESS", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    state = "progress"
                elif menu_buttons.get("OPTIONS", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    state = "options"
                elif menu_buttons.get("HOW TO PLAY", pygame.Rect(0,0,0,0)).collidepoint(pos):
                    state = "howto"

            elif state == "playing":
                pause_rect, home_rect = pause_home_rects
                if hit(pause_rect, pos):
                    state = "paused"
                elif hit(home_rect, pos):
                    state = "menu"
                else:
                    for label, rect in control_rects.items():
                        if hit(rect, pos):
                            if label == "LEFT":
                                move_piece(-1, 0)
                            elif label == "RIGHT":
                                move_piece(1, 0)
                            elif label == "ROTATE":
                                rotate_piece()
                            elif label == "DOWN":
                                soft_drop()
                            elif label == "DROP":
                                hard_drop()
                            break

            elif state == "paused":
                if overlay_buttons["RESUME"].collidepoint(pos):
                    state = "playing"
                elif overlay_buttons["RESTART"].collidepoint(pos):
                    start_new_game()
                elif overlay_buttons["HOME"].collidepoint(pos):
                    state = "menu"

            elif state == "gameover":
                if overlay_buttons["PLAY AGAIN"].collidepoint(pos):
                    start_new_game()
                elif overlay_buttons["HOME"].collidepoint(pos):
                    state = "menu"

            elif state in ("levels", "progress", "options", "howto"):
                back_rect = pygame.Rect(105, 610 if state in ("levels", "progress", "options") else 630, 190, 52)
                if back_rect.collidepoint(pos):
                    state = "menu"

    pygame.display.flip()

save_progress()
pygame.quit()
