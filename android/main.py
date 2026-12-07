
import os
import json
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button


# ==========================================================
# VIOLET STUDIOS
# BLOCKFALL - ANDROID EDITION
# ==========================================================

COLS = 10
ROWS = 20

BACKGROUND = (12/255, 8/255, 25/255, 1)
PANEL = (25/255, 17/255, 43/255, 1)
VIOLET = (153/255, 75/255, 245/255, 1)
LIGHT_PURPLE = (211/255, 174/255, 255/255, 1)
WHITE = (247/255, 241/255, 255/255, 1)
GREY = (160/255, 148/255, 180/255, 1)
CYAN = (75/255, 220/255, 245/255, 1)
GREEN = (90/255, 225/255, 155/255, 1)
YELLOW = (255/255, 215/255, 95/255, 1)
RED = (245/255, 90/255, 110/255, 1)

SHAPES = [
    ([[1, 1, 1, 1]], CYAN),
    ([[1, 0, 0], [1, 1, 1]], (75/255, 115/255, 245/255, 1)),
    ([[0, 0, 1], [1, 1, 1]], (245/255, 155/255, 65/255, 1)),
    ([[1, 1], [1, 1]], YELLOW),
    ([[0, 1, 1], [1, 1, 0]], GREEN),
    ([[0, 1, 0], [1, 1, 1]], (180/255, 100/255, 245/255, 1)),
    ([[1, 1, 0], [0, 1, 1]], RED),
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
                x = piece["x"] + c
                y = piece["y"] + r

                if 0 <= y < ROWS and 0 <= x < COLS:
                    board[y][x] = piece["color"]


def clear_lines(board):
    kept = [row for row in board if any(cell is None for cell in row)]
    cleared = ROWS - len(kept)

    return (
        [[None for _ in range(COLS)] for _ in range(cleared)] + kept,
        cleared
    )


class BoardView(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.board = new_board()
        self.piece = new_piece()
        self.bind(pos=self.draw, size=self.draw)

    def set_state(self, board, piece):
        self.board = board
        self.piece = piece
        self.draw()

    def draw(self, *args):
        self.canvas.clear()

        with self.canvas:
            Color(*BACKGROUND)
            Rectangle(pos=self.pos, size=self.size)

            cell = min(
                (self.width - dp(12)) / COLS,
                (self.height - dp(12)) / ROWS
            )

            if cell <= 0:
                return

            board_w = cell * COLS
            board_h = cell * ROWS

            x0 = self.x + (self.width - board_w) / 2
            top = self.y + (self.height + board_h) / 2

            Color(76/255, 52/255, 106/255, 1)
            RoundedRectangle(
                pos=(x0-dp(3), top-board_h-dp(3)),
                size=(board_w+dp(6), board_h+dp(6)),
                radius=[dp(7)]
            )

            for r in range(ROWS):
                for c in range(COLS):

                    x = x0 + c * cell
                    y = top - (r + 1) * cell

                    Color(22/255, 16/255, 35/255, 1)
                    Line(rectangle=(x, y, cell, cell), width=1)

                    color = self.board[r][c]

                    if color is not None:
                        Color(*color)
                        RoundedRectangle(
                            pos=(x+dp(2), y+dp(2)),
                            size=(cell-dp(4), cell-dp(4)),
                            radius=[dp(3)]
                        )

            if self.piece:
                for r, row in enumerate(self.piece["shape"]):
                    for c, value in enumerate(row):
                        if value:
                            x = x0 + (self.piece["x"] + c) * cell
                            y = top - (self.piece["y"] + r + 1) * cell

                            if self.piece["y"] + r >= 0:
                                Color(*self.piece["color"])
                                RoundedRectangle(
                                    pos=(x+dp(2), y+dp(2)),
                                    size=(cell-dp(4), cell-dp(4)),
                                    radius=[dp(3)]
                                )


class PreviewView(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.piece = None
        self.bind(pos=self.draw, size=self.draw)

    def set_piece(self, piece):
        self.piece = piece
        self.draw()

    def draw(self, *args):
        self.canvas.clear()

        with self.canvas:
            Color(*PANEL)
            Rectangle(pos=self.pos, size=self.size)

            if not self.piece:
                return

            shape = self.piece["shape"]
            color = self.piece["color"]

            cell = min(
                self.width / (len(shape[0]) + 1),
                self.height / (len(shape) + 1)
            )

            width = len(shape[0]) * cell
            height = len(shape) * cell

            x0 = self.center_x - width / 2
            y0 = self.center_y - height / 2

            for r, row in enumerate(shape):
                for c, value in enumerate(row):
                    if value:
                        Color(*color)
                        RoundedRectangle(
                            pos=(x0+c*cell, y0+(len(shape)-r-1)*cell),
                            size=(cell-dp(3), cell-dp(3)),
                            radius=[dp(3)]
                        )


class BlockfallApp(App):

    def build(self):

        self.title = "BLOCKFALL | VIOLET STUDIOS"

        Window.clearcolor = BACKGROUND

        self.progress = self.load_progress()
        self.game = None

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        Clock.schedule_interval(self.update_game, 1/60)

        self.show_splash()

        return self.root_layout

    # ------------------------------------------------------
    # STORAGE
    # ------------------------------------------------------

    def load_progress(self):

        default = {
            "best_score": 0,
            "total_lines": 0,
            "games_played": 0,
            "best_level": 1
        }

        path = os.path.join(
            self.user_data_dir,
            "blockfall_progress.json"
        )

        try:
            if os.path.exists(path):
                with open(path, "r") as file:
                    data = json.load(file)

                default.update(data)

        except (OSError, ValueError, TypeError):
            pass

        return default

    def save_progress(self):

        path = os.path.join(
            self.user_data_dir,
            "blockfall_progress.json"
        )

        try:
            with open(path, "w") as file:
                json.dump(self.progress, file, indent=4)

        except OSError:
            pass

    # ------------------------------------------------------
    # UI HELPERS
    # ------------------------------------------------------

    def clear_screen(self):
        self.root_layout.clear_widgets()

    def make_label(self, text, size=18, color=WHITE):
        return Label(
            text=str(text),
            font_size=sp(size),
            color=color,
            halign="center",
            valign="middle"
        )

    def make_button(self, text, callback, height=48):

        button = Button(
            text=text,
            size_hint_y=None,
            height=dp(height),
            font_size=sp(15),
            bold=True,
            color=WHITE,
            background_normal="",
            background_down="",
            background_color=PANEL
        )

        button.bind(on_release=callback)

        return button

    def heading(self, title):

        label = self.make_label(title, 30, LIGHT_PURPLE)
        label.size_hint_y = None
        label.height = dp(65)

        return label

    def show_splash(self):

        self.clear_screen()

        self.root_layout.add_widget(Widget())

        self.root_layout.add_widget(
            self.make_label("V", 90, VIOLET)
        )

        self.root_layout.add_widget(
            self.make_label("VIOLET STUDIOS", 24)
        )

        self.root_layout.add_widget(
            self.make_label("BLOCKFALL", 34, LIGHT_PURPLE)
        )

        self.root_layout.add_widget(
            self.make_label("Creating games. Inspiring worlds.", 13, GREY)
        )

        self.root_layout.add_widget(Widget())

        Clock.schedule_once(lambda dt: self.show_menu(), 2.5)

    # ------------------------------------------------------
    # MAIN MENU
    # ------------------------------------------------------

    def show_menu(self):

        self.clear_screen()

        self.root_layout.add_widget(
            self.heading("BLOCKFALL")
        )

        self.root_layout.add_widget(
            self.make_label("VIOLET GAME STUDIOS", 13, LIGHT_PURPLE)
        )

        scroll = ScrollView()

        menu = GridLayout(
            cols=1,
            spacing=dp(9),
            padding=dp(8),
            size_hint_y=None
        )

        menu.bind(minimum_height=menu.setter("height"))

        menu.add_widget(
            self.make_button("NEW GAME", lambda b: self.start_new_game())
        )

        continue_button = self.make_button(
            "CONTINUE",
            lambda b: self.show_game()
        )

        continue_button.disabled = self.game is None
        menu.add_widget(continue_button)

        menu.add_widget(
            self.make_button("LEVELS", lambda b: self.show_levels())
        )

        menu.add_widget(
            self.make_button("MY PROGRESS", lambda b: self.show_progress())
        )

        menu.add_widget(
            self.make_button("OPTIONS", lambda b: self.show_options())
        )

        menu.add_widget(
            self.make_button("HOW TO PLAY", lambda b: self.show_howto())
        )

        scroll.add_widget(menu)
        self.root_layout.add_widget(scroll)

        self.root_layout.add_widget(
            self.make_label("A VIOLET STUDIOS ORIGINAL", 11, GREY)
        )

    # ------------------------------------------------------
    # GAME LOGIC
    # ------------------------------------------------------

    def reset_game(self):

        return {
            "board": new_board(),
            "piece": new_piece(),
            "next_piece": new_piece(),
            "score": 0,
            "lines": 0,
            "level": 1,
            "fall_timer": 0,
            "fall_speed": 0.55
        }

    def start_new_game(self):

        self.game = self.reset_game()

        self.progress["games_played"] += 1
        self.save_progress()

        self.show_game()

    def move_piece(self, dx, dy):

        if not self.game:
            return False

        piece = self.game["piece"]

        if valid_position(self.game["board"], piece, dx, dy):

            piece["x"] += dx
            piece["y"] += dy

            return True

        return False

    def rotate_piece(self):

        piece = self.game["piece"]

        rotated = rotate_shape(piece["shape"])

        if valid_position(
            self.game["board"],
            piece,
            shape=rotated
        ):
            piece["shape"] = rotated

    def place_next_piece(self):

        self.game["piece"] = self.game["next_piece"]
        self.game["next_piece"] = new_piece()

        if not valid_position(
            self.game["board"],
            self.game["piece"]
        ):
            self.finish_game()

    def lock_current(self):

        lock_piece(
            self.game["board"],
            self.game["piece"]
        )

        self.game["board"], cleared = clear_lines(
            self.game["board"]
        )

        if cleared:

            self.game["lines"] += cleared

            points = [0, 100, 300, 500, 800]

            self.game["score"] += (
                points[min(cleared, 4)] * self.game["level"]
            )

            self.game["level"] = (
                1 + self.game["lines"] // 10
            )

            self.game["fall_speed"] = max(
                0.09,
                0.55 - (self.game["level"] - 1) * 0.042
            )

        self.place_next_piece()

    def soft_drop(self):

        if self.move_piece(0, 1):
            self.game["score"] += 1
        else:
            self.lock_current()

        self.refresh_game()

    def hard_drop(self):

        while self.move_piece(0, 1):
            self.game["score"] += 2

        self.lock_current()
        self.refresh_game()

    def finish_game(self):

        self.progress["best_score"] = max(
            self.progress["best_score"],
            self.game["score"]
        )

        self.progress["total_lines"] += self.game["lines"]

        self.progress["best_level"] = max(
            self.progress["best_level"],
            self.game["level"]
        )

        self.save_progress()
        self.show_gameover()

    # ------------------------------------------------------
    # GAME SCREEN
    # ------------------------------------------------------

    def show_game(self):

        if not self.game:
            self.start_new_game()
            return

        self.clear_screen()

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(48),
            spacing=dp(5)
        )

        self.score_label = self.make_label("SCORE 0", 14, LIGHT_PURPLE)
        self.level_label = self.make_label("LEVEL 1", 14, CYAN)
        self.lines_label = self.make_label("LINES 0", 14, GREY)

        header.add_widget(self.score_label)
        header.add_widget(self.level_label)
        header.add_widget(self.lines_label)

        self.root_layout.add_widget(header)

        top_controls = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8)
        )

        top_controls.add_widget(
            self.make_button("PAUSE", lambda b: self.show_paused(), 40)
        )

        top_controls.add_widget(
            self.make_button("HOME", lambda b: self.show_menu(), 40)
        )

        self.root_layout.add_widget(top_controls)

        play_area = BoxLayout(
            orientation="horizontal",
            spacing=dp(5)
        )

        self.board_view = BoardView(size_hint=(0.78, 1))

        side = BoxLayout(
            orientation="vertical",
            size_hint=(0.22, 1),
            spacing=dp(5)
        )

        side.add_widget(
            self.make_label("NEXT", 14, LIGHT_PURPLE)
        )

        self.preview = PreviewView(size_hint_y=None, height=dp(105))
        side.add_widget(self.preview)

        side.add_widget(
            self.make_label(
                "Complete rows to score points",
                11,
                GREY
            )
        )

        play_area.add_widget(self.board_view)
        play_area.add_widget(side)

        self.root_layout.add_widget(play_area)

        controls = GridLayout(
            cols=3,
            spacing=dp(6),
            size_hint_y=None,
            height=dp(112)
        )

        actions = [
            ("LEFT", lambda b: self.perform_move(-1, 0)),
            ("RIGHT", lambda b: self.perform_move(1, 0)),
            ("ROTATE", lambda b: self.perform_rotate()),
            ("DOWN", lambda b: self.soft_drop()),
            ("DROP", lambda b: self.hard_drop()),
            ("MENU", lambda b: self.show_menu())
        ]

        for label, callback in actions:
            controls.add_widget(
                self.make_button(label, callback, 50)
            )

        self.root_layout.add_widget(controls)

        self.refresh_game()

    def refresh_game(self):

        if not self.game or not hasattr(self, "board_view"):
            return

        self.score_label.text = f"SCORE {self.game['score']}"
        self.level_label.text = f"LEVEL {self.game['level']}"
        self.lines_label.text = f"LINES {self.game['lines']}"

        self.board_view.set_state(
            self.game["board"],
            self.game["piece"]
        )

        self.preview.set_piece(
            self.game["next_piece"]
        )

    def perform_move(self, dx, dy):
        self.move_piece(dx, dy)
        self.refresh_game()

    def perform_rotate(self):
        self.rotate_piece()
        self.refresh_game()

    def update_game(self, dt):

        if not self.game:
            return

        if not self.root_layout.children:
            return

        if self.game.get("paused", False):
            return

        if self.game.get("active", False):

            self.game["fall_timer"] += dt

            if self.game["fall_timer"] >= self.game["fall_speed"]:

                self.game["fall_timer"] = 0

                if not self.move_piece(0, 1):
                    self.lock_current()

                self.refresh_game()

    # ------------------------------------------------------
    # PAUSE AND GAME OVER
    # ------------------------------------------------------

    def show_paused(self):

        if not self.game:
            return

        self.game["paused"] = True

        self.clear_screen()

        self.root_layout.add_widget(Widget())
        self.root_layout.add_widget(self.heading("PAUSED"))

        self.root_layout.add_widget(
            self.make_label("Take your time.", 16, GREY)
        )

        self.root_layout.add_widget(
            self.make_button("RESUME", lambda b: self.resume_game())
        )

        self.root_layout.add_widget(
            self.make_button("RESTART", lambda b: self.start_new_game())
        )

        self.root_layout.add_widget(
            self.make_button("HOME", lambda b: self.show_menu())
        )

        self.root_layout.add_widget(Widget())

    def resume_game(self):

        self.game["paused"] = False
        self.show_game()

    def show_gameover(self):

        if self.game:
            self.game["active"] = False

        self.clear_screen()

        self.root_layout.add_widget(Widget())
        self.root_layout.add_widget(self.heading("GAME OVER"))

        self.root_layout.add_widget(
            self.make_label(
                f"Final score: {self.game['score']}",
                22,
                LIGHT_PURPLE
            )
        )

        self.root_layout.add_widget(
            self.make_button("PLAY AGAIN", lambda b: self.start_new_game())
        )

        self.root_layout.add_widget(
            self.make_button("HOME", lambda b: self.show_menu())
        )

        self.root_layout.add_widget(Widget())

    # ------------------------------------------------------
    # OTHER MENU PAGES
    # ------------------------------------------------------

    def show_page(self, title, message):

        self.clear_screen()

        self.root_layout.add_widget(self.heading(title))

        scroll = ScrollView()

        content = self.make_label(message, 16, WHITE)
        content.size_hint_y = None
        content.bind(texture_size=content.setter("size"))
        content.text_size = (Window.width - dp(40), None)

        scroll.add_widget(content)

        self.root_layout.add_widget(scroll)

        self.root_layout.add_widget(
            self.make_button("BACK", lambda b: self.show_menu())
        )

    def show_levels(self):

        self.show_page(
            "LEVELS",
            "Every 10 cleared lines advances a level.\n\n"
            "LEVEL 1 - Starting speed\n\n"
            "LEVEL 2 - Faster falling\n\n"
            "LEVEL 3 - Greater challenge\n\n"
            "LEVEL 4 - Advanced challenge\n\n"
            "LEVEL 5 - Expert challenge\n\n"
            "The game continues increasing in difficulty."
        )

    def show_progress(self):

        self.show_page(
            "MY PROGRESS",
            f"BEST SCORE\n{self.progress['best_score']}\n\n"
            f"TOTAL LINES\n{self.progress['total_lines']}\n\n"
            f"GAMES PLAYED\n{self.progress['games_played']}\n\n"
            f"BEST LEVEL\n{self.progress['best_level']}"
        )

    def show_options(self):

        self.show_page(
            "OPTIONS",
            "BLOCKFALL AND VIOLET STUDIOS\n\n"
            "The Android edition uses touchscreen controls.\n\n"
            "Player progress is stored locally on the device.\n\n"
            "More settings may be introduced in future updates."
        )

    def show_howto(self):

        self.show_page(
            "HOW TO PLAY",
            "Arrange falling blocks to complete horizontal rows.\n\n"
            "LEFT - Move left\n\n"
            "RIGHT - Move right\n\n"
            "ROTATE - Turn the current block\n\n"
            "DOWN - Move down faster\n\n"
            "DROP - Drop the block immediately\n\n"
            "Complete rows to earn points.\n\n"
            "Every 10 cleared lines advances your level."
        )


if __name__ == "__main__":
    BlockfallApp().run()
