
import os
import json
import random
import logging
import traceback

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.uix.widget import Widget
from kivy.utils import platform

# =====================================================
# BLOCKFALL
# VIOLET GAMES STUDIO
# Android-first edition
# =====================================================

COLS = 10
ROWS = 20

BG = (0.035, 0.025, 0.075, 1)
PANEL = (0.10, 0.065, 0.17, 1)
PURPLE = (0.58, 0.25, 0.95, 1)
WHITE = (0.96, 0.94, 1, 1)
GREY = (0.65, 0.60, 0.75, 1)
CYAN = (0.2, 0.8, 0.95, 1)

SHAPES = [
    ([[1, 1, 1, 1]], (0.2, 0.8, 0.95, 1)),
    ([[1, 0, 0], [1, 1, 1]], (0.3, 0.4, 0.95, 1)),
    ([[0, 0, 1], [1, 1, 1]], (0.95, 0.5, 0.2, 1)),
    ([[1, 1], [1, 1]], (1, 0.8, 0.2, 1)),
    ([[0, 1, 1], [1, 1, 0]], (0.3, 0.85, 0.5, 1)),
    ([[0, 1, 0], [1, 1, 1]], (0.7, 0.35, 0.95, 1)),
    ([[1, 1, 0], [0, 1, 1]], (0.95, 0.3, 0.4, 1)),
]


def new_board():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]


def new_piece():
    shape, color = random.choice(SHAPES)
    return {
        "shape": [row[:] for row in shape],
        "color": color,
        "x": COLS // 2 - len(shape[0]) // 2,
        "y": 0
    }


def new_game():
    return {
        "board": new_board(),
        "piece": new_piece(),
        "next": new_piece(),
        "score": 0,
        "lines": 0,
        "level": 1,
        "timer": 0
    }


def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]


class Blockfall(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.state = "splash"
        self.splash_timer = 0

        self.game = new_game()

        self.progress = {
            "best_score": 0,
            "total_lines": 0,
            "games_played": 0,
            "best_level": 1
        }

        self.saved_game = None
        self.sound_enabled = True

        self.hitboxes = {}
        self.text_cache = {}

        self.scale = 1
        self.offset_x = 0
        self.offset_y = 0

        self.load_progress()

        self.bind(size=self.redraw, pos=self.redraw)

        Clock.schedule_interval(self.update, 1 / 30)

        self.redraw()

    # -------------------------------------------------
    # ERROR LOGGING
    # -------------------------------------------------

    def log_error(self, message):
        try:
            path = os.path.join(
                App.get_running_app().user_data_dir,
                "blockfall_error.log"
            )

            with open(path, "a", encoding="utf-8") as f:
                f.write("\n" + message + "\n")
        except Exception:
            pass

    # -------------------------------------------------
    # SAVING
    # -------------------------------------------------

    def save_path(self):
        return os.path.join(
            App.get_running_app().user_data_dir,
            "blockfall_progress.json"
        )

    def load_progress(self):
        try:
            with open(self.save_path(), "r", encoding="utf-8") as f:
                data = json.load(f)

            self.progress.update(data.get("progress", {}))
            self.sound_enabled = data.get("sound_enabled", True)

            saved = data.get("game")
            if isinstance(saved, dict):
                self.saved_game = saved

        except (OSError, ValueError, TypeError):
            self.saved_game = None

    def save_progress(self):
        try:
            data = {
                "progress": self.progress,
                "sound_enabled": self.sound_enabled,
                "game": self.game if self.state in
                ("playing", "paused") else self.saved_game
            }

            with open(self.save_path(), "w", encoding="utf-8") as f:
                json.dump(data, f)

        except Exception:
            self.log_error(traceback.format_exc())

    # -------------------------------------------------
    # GAME ENGINE
    # -------------------------------------------------

    def valid(self, dx=0, dy=0, shape=None):
        piece = self.game["piece"]
        shape = shape or piece["shape"]
        board = self.game["board"]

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

    def move(self, dx, dy):
        if self.valid(dx, dy):
            self.game["piece"]["x"] += dx
            self.game["piece"]["y"] += dy
            return True

        return False

    def turn_piece(self):
        shape = rotate(self.game["piece"]["shape"])

        if self.valid(shape=shape):
            self.game["piece"]["shape"] = shape

    def clear_rows(self):
        board = self.game["board"]

        remaining = [
            row for row in board
            if any(cell is None for cell in row)
        ]

        cleared = ROWS - len(remaining)

        self.game["board"] = (
            [[None for _ in range(COLS)] for _ in range(cleared)]
            + remaining
        )

        if cleared:
            points = [0, 100, 300, 500, 800]
            self.game["score"] += points[min(cleared, 4)] * self.game["level"]

            self.game["lines"] += cleared
            self.game["level"] = 1 + self.game["lines"] // 10

    def lock_piece(self):
        piece = self.game["piece"]

        for r, row in enumerate(piece["shape"]):
            for c, value in enumerate(row):
                if value:
                    x = piece["x"] + c
                    y = piece["y"] + r

                    if 0 <= y < ROWS and 0 <= x < COLS:
                        self.game["board"][y][x] = piece["color"]

        self.clear_rows()

        self.game["piece"] = self.game["next"]
        self.game["next"] = new_piece()

        if not self.valid():
            self.end_game()

        self.save_progress()

    def drop(self):
        while self.move(0, 1):
            self.game["score"] += 2

        self.lock_piece()

    def soft_drop(self):
        if self.move(0, 1):
            self.game["score"] += 1
        else:
            self.lock_piece()

    def start_game(self):
        self.game = new_game()
        self.progress["games_played"] += 1
        self.saved_game = self.game
        self.state = "playing"
        self.save_progress()

    def continue_game(self):
        if self.saved_game:
            try:
                self.game = self.saved_game
                self.state = "playing"
            except Exception:
                self.start_game()
        else:
            self.start_game()

    def end_game(self):
        self.progress["best_score"] = max(
            self.progress["best_score"],
            self.game["score"]
        )

        self.progress["total_lines"] += self.game["lines"]

        self.progress["best_level"] = max(
            self.progress["best_level"],
            self.game["level"]
        )

        self.saved_game = None
        self.state = "gameover"
        self.save_progress()

    # -------------------------------------------------
    # GAME LOOP
    # -------------------------------------------------

    def update(self, dt):
        try:
            if self.state == "splash":
                self.splash_timer += dt

                if self.splash_timer >= 3:
                    self.state = "menu"

            elif self.state == "playing":
                self.game["timer"] += dt

                speed = max(
                    0.09,
                    0.55 - (self.game["level"] - 1) * 0.04
                )

                if self.game["timer"] >= speed:
                    self.game["timer"] = 0

                    if not self.move(0, 1):
                        self.lock_piece()

            self.redraw()

        except Exception:
            self.log_error(traceback.format_exc())
            self.state = "error"
            self.redraw()

    # -------------------------------------------------
    # DRAWING SYSTEM
    # -------------------------------------------------

    def layout(self):
        self.scale = min(
            self.width / 400,
            self.height / 740
        )

        self.scale = max(self.scale, 0.1)

        self.offset_x = self.x + (
            self.width - 400 * self.scale
        ) / 2

        self.offset_y = self.y + (
            self.height - 740 * self.scale
        ) / 2

    def rect(self, x, y, w, h, color, radius=0):
        Color(*color)

        pos = (
            self.offset_x + x * self.scale,
            self.offset_y + (740 - y - h) * self.scale
        )

        size = (w * self.scale, h * self.scale)

        if radius:
            RoundedRectangle(
                pos=pos,
                size=size,
                radius=[radius * self.scale]
            )
        else:
            Rectangle(pos=pos, size=size)

    def text(self, value, x, y, size=18, color=WHITE, bold=False):
        key = (str(value), size, color, bold)

        if key not in self.text_cache:
            label = CoreLabel(
                text=str(value),
                font_size=size,
                color=color,
                bold=bold
            )
            label.refresh()
            self.text_cache[key] = label.texture

        texture = self.text_cache[key]

        Color(1, 1, 1, 1)

        Rectangle(
            texture=texture,
            pos=(
                self.offset_x + x * self.scale - texture.width * self.scale / 2,
                self.offset_y + (740-y) * self.scale - texture.height * self.scale / 2
            ),
            size=(
                texture.width * self.scale,
                texture.height * self.scale
            )
        )

    def button(self, label, x, y, w, h, subtitle=None):
        self.rect(x, y, w, h, PANEL, 12)
        self.rect(x, y, w, 3, PURPLE)

        if subtitle:
            self.text(label, x+w/2, y+h/2-8, 17, WHITE, True)
            self.text(subtitle, x+w/2, y+h/2+14, 10, GREY)
        else:
            self.text(label, x+w/2, y+h/2, 16, WHITE, True)

        self.hitboxes[label] = (x, y, w, h)

    def cell(self, x, y, color, size=25):
        self.rect(x+1, y+1, size-2, size-2, color, 4)
        shine = tuple(min(1, c+0.15) for c in color[:3]) + (1,)
        self.rect(x+4, y+4, size-8, 2, shine)

    def background(self):
        self.rect(0, 0, 400, 740, BG)

        for i in range(25):
            x = (i * 67 + 19) % 400
            y = (i * 113 + 31) % 740
            self.rect(x, y, 2, 2, PANEL)

    # -------------------------------------------------
    # SCREENS
    # -------------------------------------------------

    def draw_splash(self):
        self.rect(0, 0, 400, 740, (0.015, 0.01, 0.035, 1))

        self.rect(145, 220, 110, 110, PANEL, 25)
        self.text("V", 200, 275, 90, PURPLE, True)

        self.text("VIOLET", 200, 370, 32, WHITE, True)
        self.text("GAMES STUDIO", 200, 405, 15, PURPLE, True)
        self.text("Creating games. Inspiring worlds.", 200, 480, 12)

    def draw_menu(self):
        self.background()

        self.text("BLOCKFALL", 200, 83, 39, WHITE, True)
        self.text("VIOLET GAMES STUDIO", 200, 120, 12, PURPLE, True)

        items = [
            ("NEW GAME", "Start a fresh game"),
            ("CONTINUE", "Resume your game"),
            ("LEVELS", "Game difficulty"),
            ("MY PROGRESS", "Your records"),
            ("OPTIONS", "Game settings"),
            ("HOW TO PLAY", "Learn the controls")
        ]

        y = 155

        for name, subtitle in items:
            self.button(name, 48, y, 304, 65, subtitle)
            y += 77

        self.text("A VIOLET GAMES STUDIO ORIGINAL", 200, 650, 10, GREY)

    def draw_board(self):
        self.rect(25, 110, 258, 508, (0.015, 0.01, 0.03, 1), 8)

        for r in range(ROWS):
            for c in range(COLS):
                x = 30 + c * 25
                y = 115 + r * 25

                self.rect(x, y, 24, 24, PANEL)

                color = self.game["board"][r][c]

                if color:
                    self.cell(x, y, color)

        piece = self.game["piece"]

        for r, row in enumerate(piece["shape"]):
            for c, value in enumerate(row):
                if value:
                    self.cell(
                        30 + (piece["x"]+c)*25,
                        115 + (piece["y"]+r)*25,
                        piece["color"]
                    )

    def draw_game(self):
        self.text("BLOCKFALL", 100, 35, 21, WHITE, True)
        self.text("SCORE " + str(self.game["score"]), 100, 70, 14, PURPLE)
        self.text("LEVEL " + str(self.game["level"]), 100, 90, 13, CYAN)

        self.text("NEXT", 335, 130, 14, WHITE)

        nxt = self.game["next"]

        for r, row in enumerate(nxt["shape"]):
            for c, value in enumerate(row):
                if value:
                    self.cell(
                        320 + c*17,
                        160 + r*17,
                        nxt["color"],
                        17
                    )

        self.draw_board()

        self.button("PAUSE", 275, 20, 55, 40)
        self.button("HOME", 337, 20, 55, 40)

        controls = [
            ("LEFT", 10, 70),
            ("RIGHT", 86, 70),
            ("ROTATE", 162, 70),
            ("DOWN", 238, 70),
            ("DROP", 314, 76)
        ]

        for name, x, w in controls:
            self.button(name, x, 660, w, 58)

    def draw_info(self, title, lines):
        self.background()
        self.text(title, 200, 100, 30, WHITE, True)

        y = 190

        for line in lines:
            self.text(line, 200, y, 13, WHITE)
            y += 48

        self.button("BACK", 105, 625, 190, 55)

    def draw_overlay(self, title, subtitle, choices):
        self.rect(30, 220, 340, 300, PANEL, 18)

        self.text(title, 200, 275, 32, WHITE, True)
        self.text(subtitle, 200, 325, 14, GREY)

        y = 370

        for choice in choices:
            self.button(choice, 75, y, 250, 45)
            y += 55

    # -------------------------------------------------
    # MAIN RENDER
    # -------------------------------------------------

    def redraw(self, *args):
        try:
            self.layout()
            self.canvas.clear()
            self.hitboxes = {}

            with self.canvas:
                if self.state == "splash":
                    self.draw_splash()

                elif self.state == "menu":
                    self.draw_menu()

                elif self.state == "playing":
                    self.background()
                    self.draw_game()

                elif self.state == "paused":
                    self.background()
                    self.draw_game()
                    self.draw_overlay(
                        "PAUSED",
                        "Game paused",
                        ["RESUME", "RESTART", "HOME"]
                    )

                elif self.state == "gameover":
                    self.background()
                    self.draw_overlay(
                        "GAME OVER",
                        "Score: " + str(self.game["score"]),
                        ["PLAY AGAIN", "HOME"]
                    )

                elif self.state == "levels":
                    self.draw_info("LEVELS", [
                        "Every 10 lines increases your level.",
                        "Higher levels increase falling speed.",
                        "Reach the highest level possible."
                    ])

                elif self.state == "progress":
                    self.draw_info("MY PROGRESS", [
                        "BEST SCORE: " + str(self.progress["best_score"]),
                        "TOTAL LINES: " + str(self.progress["total_lines"]),
                        "GAMES: " + str(self.progress["games_played"]),
                        "BEST LEVEL: " + str(self.progress["best_level"])
                    ])

                elif self.state == "options":
                    self.draw_info("OPTIONS", [
                        "Touch controls enabled.",
                        "Sound: " + ("ON" if self.sound_enabled else "OFF")
                    ])
                    self.button("SOUND", 105, 530, 190, 50)

                elif self.state == "howto":
                    self.draw_info("HOW TO PLAY", [
                        "Complete horizontal rows.",
                        "LEFT and RIGHT move blocks.",
                        "ROTATE turns blocks.",
                        "DOWN moves one row.",
                        "DROP drops instantly.",
                        "PAUSE stops the game."
                    ])

                elif self.state == "error":
                    self.background()
                    self.text("GAME ERROR", 200, 250, 30, WHITE, True)
                    self.text("Check blockfall_error.log", 200, 310, 14)

        except Exception:
            self.log_error(traceback.format_exc())

    # -------------------------------------------------
    # TOUCH CONTROLS
    # -------------------------------------------------

    def pressed(self, name, x, y):
        box = self.hitboxes.get(name)

        if not box:
            return False

        bx, by, bw, bh = box

        return bx <= x <= bx+bw and by <= y <= by+bh

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False

        sx = (touch.x - self.offset_x) / self.scale
        sy = 740 - (touch.y - self.offset_y) / self.scale

        if self.state == "splash":
            self.state = "menu"

        elif self.state == "menu":
            if self.pressed("NEW GAME", sx, sy):
                self.start_game()

            elif self.pressed("CONTINUE", sx, sy):
                self.continue_game()

            elif self.pressed("LEVELS", sx, sy):
                self.state = "levels"

            elif self.pressed("MY PROGRESS", sx, sy):
                self.state = "progress"

            elif self.pressed("OPTIONS", sx, sy):
                self.state = "options"

            elif self.pressed("HOW TO PLAY", sx, sy):
                self.state = "howto"

        elif self.state == "playing":
            if self.pressed("LEFT", sx, sy):
                self.move(-1, 0)

            elif self.pressed("RIGHT", sx, sy):
                self.move(1, 0)

            elif self.pressed("ROTATE", sx, sy):
                self.turn_piece()

            elif self.pressed("DOWN", sx, sy):
                self.soft_drop()

            elif self.pressed("DROP", sx, sy):
                self.drop()

            elif self.pressed("PAUSE", sx, sy):
                self.state = "paused"

            elif self.pressed("HOME", sx, sy):
                self.saved_game = self.game
                self.state = "menu"
                self.save_progress()

        elif self.state == "paused":
            if self.pressed("RESUME", sx, sy):
                self.state = "playing"

            elif self.pressed("RESTART", sx, sy):
                self.start_game()

            elif self.pressed("HOME", sx, sy):
                self.saved_game = self.game
                self.state = "menu"
                self.save_progress()

        elif self.state == "gameover":
            if self.pressed("PLAY AGAIN", sx, sy):
                self.start_game()

            elif self.pressed("HOME", sx, sy):
                self.state = "menu"

        elif self.state in ("levels", "progress", "options", "howto"):
            if self.pressed("BACK", sx, sy):
                self.state = "menu"

            elif self.state == "options" and self.pressed("SOUND", sx, sy):
                self.sound_enabled = not self.sound_enabled
                self.save_progress()

        self.redraw()
        return True

    # -------------------------------------------------
    # KEYBOARD
    # -------------------------------------------------

    def on_key_down(self, window, key, *args):
        if self.state == "playing":
            if key == 276:
                self.move(-1, 0)
            elif key == 275:
                self.move(1, 0)
            elif key == 274:
                self.soft_drop()
            elif key == 273:
                self.turn_piece()
            elif key == 32:
                self.drop()

        elif key == 27:
            if self.state == "playing":
                self.state = "paused"
            elif self.state == "paused":
                self.state = "playing"

        self.redraw()
        return True


class BlockfallApp(App):

    title = "BLOCKFALL - Violet Games Studio"

    def build(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)

            logging.basicConfig(
                filename=os.path.join(
                    self.user_data_dir,
                    "blockfall_startup.log"
                ),
                level=logging.DEBUG
            )

            if platform == "android":
                Window.softinput_mode = "below_target"

            Window.bind(on_keyboard=self.keyboard)

            return Blockfall()

        except Exception:
            error = traceback.format_exc()
            logging.exception("BLOCKFALL startup failed")
            from kivy.uix.label import Label

            return Label(
                text="BLOCKFALL STARTUP ERROR\n\n" + error,
                color=(1, 1, 1, 1),
                font_size="12sp"
            )

    def keyboard(self, window, key, *args):
        if self.root:
            return self.root.on_key_down(window, key, *args)
        return False

    def on_pause(self):
        if self.root:
            if self.root.state == "playing":
                self.root.saved_game = self.root.game
                self.root.state = "paused"

            self.root.save_progress()

        return True

    def on_stop(self):
        if self.root:
            self.root.save_progress()


if __name__ == "__main__":
    BlockfallApp().run()
