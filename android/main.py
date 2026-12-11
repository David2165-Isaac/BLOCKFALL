
import os
import json
import random
import math
import struct
import wave

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.animation import Animation
from kivy.properties import NumericProperty


# ==========================================================
# VIOLET STUDIOS
# BLOCKFALL - ANDROID EDITION
# ==========================================================

Window.clearcolor = (0.035, 0.035, 0.075, 1)

COLORS = {
    "background": (0.035, 0.035, 0.075, 1),
    "panel": (0.075, 0.075, 0.14, 1),
    "purple": (0.48, 0.24, 0.95, 1),
    "light_purple": (0.68, 0.48, 1, 1),
    "cyan": (0.15, 0.85, 1, 1),
    "white": (0.95, 0.95, 1, 1),
    "grey": (0.48, 0.49, 0.60, 1),
    "red": (1, 0.25, 0.35, 1),
    "green": (0.20, 0.9, 0.55, 1),
}

SHAPES = [
    ([[1, 1, 1, 1]], (0.1, 0.85, 1, 1)),
    ([[1, 1], [1, 1]], (1, 0.85, 0.15, 1)),
    ([[0, 1, 0], [1, 1, 1]], (0.65, 0.3, 1, 1)),
    ([[1, 0, 0], [1, 1, 1]], (1, 0.45, 0.2, 1)),
    ([[0, 0, 1], [1, 1, 1]], (0.25, 0.55, 1, 1)),
    ([[0, 1, 1], [1, 1, 0]], (0.2, 0.9, 0.55, 1)),
    ([[1, 1, 0], [0, 1, 1]], (1, 0.3, 0.45, 1)),
]

BOARD_WIDTH = 10
BOARD_HEIGHT = 20


# ==========================================================
# SAVE SYSTEM
# ==========================================================

def default_progress():
    return {
        "best_score": 0,
        "total_lines": 0,
        "games_played": 0,
        "best_level": 1,
        "sound": True,
        "vibration": True,
    }


# ==========================================================
# BUTTON DESIGN
# ==========================================================

def make_button(text, callback, color=None, height=dp(52)):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=height,
        background_normal="",
        background_down="",
        background_color=color or COLORS["purple"],
        color=COLORS["white"],
        font_size=dp(16),
        bold=True,
    )
    btn.bind(on_release=callback)
    return btn


def make_label(text, size=18, color=None, height=None):
    return Label(
        text=text,
        font_size=dp(size),
        color=color or COLORS["white"],
        size_hint_y=None,
        height=height or dp(35),
        halign="center",
        valign="middle",
    )


# ==========================================================
# GAME BOARD DRAWING
# ==========================================================

class GameBoard(Widget):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.bind(pos=self.draw_board, size=self.draw_board)

    def draw_board(self, *args):
        self.canvas.clear()

        with self.canvas:
            Color(0.025, 0.025, 0.055, 1)
            Rectangle(pos=self.pos, size=self.size)

            cell = min(
                self.width / BOARD_WIDTH,
                self.height / BOARD_HEIGHT
            )

            board_w = cell * BOARD_WIDTH
            board_h = cell * BOARD_HEIGHT

            ox = self.x + (self.width - board_w) / 2
            oy = self.y + (self.height - board_h) / 2

            Color(0.055, 0.055, 0.10, 1)
            Rectangle(
                pos=(ox, oy),
                size=(board_w, board_h)
            )

            Color(0.15, 0.15, 0.23, 1)

            for x in range(BOARD_WIDTH + 1):
                Line(
                    points=[
                        ox + x * cell, oy,
                        ox + x * cell, oy + board_h
                    ],
                    width=0.6
                )

            for y in range(BOARD_HEIGHT + 1):
                Line(
                    points=[
                        ox, oy + y * cell,
                        ox + board_w, oy + y * cell
                    ],
                    width=0.6
                )

            for y in range(BOARD_HEIGHT):
                for x in range(BOARD_WIDTH):
                    block = self.app.board[y][x]

                    if block:
                        Color(*block)
                        Rectangle(
                            pos=(
                                ox + x * cell + 1,
                                oy + y * cell + 1
                            ),
                            size=(cell - 2, cell - 2)
                        )

            piece = self.app.current_piece

            if piece:
                shape = piece["shape"]
                color = piece["color"]

                for sy, row in enumerate(shape):
                    for sx, value in enumerate(row):
                        if value:
                            bx = piece["x"] + sx
                            by = piece["y"] + sy

                            if 0 <= bx < BOARD_WIDTH and 0 <= by < BOARD_HEIGHT:
                                Color(*color)
                                Rectangle(
                                    pos=(
                                        ox + bx * cell + 1,
                                        oy + by * cell + 1
                                    ),
                                    size=(cell - 2, cell - 2)
                                )


# ==========================================================
# MAIN APPLICATION
# ==========================================================

class BlockfallApp(App):

    def build(self):
        self.title = "BLOCKFALL"

        self.progress = self.load_progress()

        self.sounds = {}
        self.init_audio()

        self.board = []
        self.current_piece = None
        self.next_piece = None

        self.score = 0
        self.lines = 0
        self.level = 1

        self.running = False
        self.paused = False
        self.game_over = False

        self.drop_speed = 0.55
        self.drop_timer = 0

        self.manager = ScreenManager()

        self.create_splash()
        self.create_menu()
        self.create_game()
        self.create_progress_screen()
        self.create_levels_screen()
        self.create_options_screen()
        self.create_help_screen()
        self.create_gameover_screen()

        self.manager.current = "splash"

        Clock.schedule_once(
            self.finish_splash, 3.5
        )

        return self.manager

    # ------------------------------------------------------
    # SAVE AND LOAD
    # ------------------------------------------------------

    def save_path(self):
        return os.path.join(
            self.user_data_dir,
            "blockfall_progress.json"
        )

    def load_progress(self):
        defaults = default_progress()

        try:
            path = os.path.join(
                self.user_data_dir,
                "blockfall_progress.json"
            )

            if os.path.exists(path):
                with open(path, "r") as file:
                    data = json.load(file)

                defaults.update(data)

        except Exception as error:
            print("BLOCKFALL save loading:", error)

        return defaults

    def save_progress(self):
        try:
            with open(self.save_path(), "w") as file:
                json.dump(self.progress, file)
        except Exception as error:
            print("BLOCKFALL save error:", error)

    # ------------------------------------------------------
    # AUDIO SYSTEM
    # ------------------------------------------------------

    def init_audio(self):
        self.sounds = {}

        sound_folder = os.path.join(
            self.user_data_dir,
            "blockfall_sounds"
        )

        sound_settings = {
            "move": (420, 0.07),
            "rotate": (620, 0.09),
            "soft_drop": (300, 0.06),
            "hard_drop": (180, 0.16),
            "lock": (250, 0.10),
            "clear": (750, 0.22),
            "level": (900, 0.30),
            "gameover": (160, 0.40),
            "pause": (500, 0.12),
        }

        try:
            os.makedirs(sound_folder, exist_ok=True)
        except Exception as error:
            print("BLOCKFALL sound folder:", error)
            return

        for name, settings in sound_settings.items():
            frequency, duration = settings

            path = os.path.join(
                sound_folder,
                name + ".wav"
            )

            try:
                if not os.path.exists(path):
                    self.create_tone(
                        path,
                        frequency,
                        duration
                    )

                sound = SoundLoader.load(path)

                if sound:
                    sound.volume = 0.65
                    self.sounds[name] = sound
                else:
                    print("BLOCKFALL could not load sound:", name)

            except Exception as error:
                print("BLOCKFALL audio loading:", name, error)

    def create_tone(self, path, frequency, duration):
        sample_rate = 22050
        sample_count = int(sample_rate * duration)

        with wave.open(path, "wb") as audio_file:
            audio_file.setnchannels(1)
            audio_file.setsampwidth(2)
            audio_file.setframerate(sample_rate)

            frames = bytearray()

            for i in range(sample_count):
                t = i / sample_rate

                fade_in = min(1.0, t * 25)
                fade_out = min(1.0, (duration - t) * 12)
                envelope = fade_in * fade_out

                current_frequency = frequency * (
                    1.0 + 0.15 * (t / duration)
                )

                sample = (
                    math.sin(
                        2 * math.pi * current_frequency * t
                    )
                    * envelope
                    * 7500
                )

                frames.extend(
                    struct.pack("<h", int(sample))
                )

            audio_file.writeframes(frames)

    def play_sound(self, name):
        if not self.progress.get("sound", True):
            return

        sound = self.sounds.get(name)

        if sound:
            try:
                sound.stop()
                sound.play()
            except Exception as error:
                print("BLOCKFALL sound playback:", error)

    # ------------------------------------------------------
    # SPLASH SCREEN
    # ------------------------------------------------------

    def create_splash(self):
        screen = Screen(name="splash")

        layout = FloatLayout()

        self.logo_label = Label(
            text="V",
            font_size=dp(110),
            bold=True,
            color=COLORS["light_purple"],
            pos_hint={"center_x": 0.5, "center_y": 0.59},
        )

        self.studio_label = Label(
            text="VIOLET",
            font_size=dp(34),
            bold=True,
            color=COLORS["white"],
            pos_hint={"center_x": 0.5, "center_y": 0.37},
        )

        self.studio_subtitle = Label(
            text="G A M E S   S T U D I O",
            font_size=dp(13),
            color=COLORS["cyan"],
            pos_hint={"center_x": 0.5, "center_y": 0.31},
        )

        self.splash_tagline = Label(
            text="Creating games. Inspiring worlds.",
            font_size=dp(12),
            color=COLORS["grey"],
            pos_hint={"center_x": 0.5, "center_y": 0.22},
        )

        layout.add_widget(self.logo_label)
        layout.add_widget(self.studio_label)
        layout.add_widget(self.studio_subtitle)
        layout.add_widget(self.splash_tagline)

        screen.add_widget(layout)
        self.manager.add_widget(screen)

        Animation(
            font_size=dp(125),
            duration=1.2
        ).start(self.logo_label)

        Animation(
            opacity=1,
            duration=1.5
        ).start(self.studio_label)

    def finish_splash(self, dt):
        self.manager.current = "menu"

    # ------------------------------------------------------
    # MAIN MENU
    # ------------------------------------------------------

    def create_menu(self):
        screen = Screen(name="menu")

        layout = BoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(20)],
            spacing=dp(9),
        )

        layout.add_widget(
            make_label("VIOLET STUDIOS", 14, COLORS["cyan"])
        )

        layout.add_widget(
            make_label("BLOCKFALL", 40, COLORS["light_purple"])
        )

        layout.add_widget(
            make_label(
                "THINK. MOVE. CLEAR.",
                12,
                COLORS["grey"]
            )
        )

        layout.add_widget(Widget())

        buttons = [
            ("NEW GAME", self.start_new_game),
            ("CONTINUE", self.continue_game),
            ("LEVELS", self.open_levels),
            ("MY PROGRESS", self.open_progress),
            ("OPTIONS", self.open_options),
            ("HOW TO PLAY", self.open_help),
        ]

        for title, action in buttons:
            layout.add_widget(
                make_button(title, action)
            )

        layout.add_widget(Widget())

        layout.add_widget(
            make_label(
                "VIOLET STUDIOS  •  ANDROID EDITION",
                10,
                COLORS["grey"]
            )
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

    # ------------------------------------------------------
    # GAME SCREEN
    # ------------------------------------------------------

    def create_game(self):
        screen = Screen(name="game")

        root = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(7),
        )

        header = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(5)
        )

        self.score_label = make_label("SCORE: 0", 15)
        self.level_label = make_label("LEVEL: 1", 15)
        self.lines_label = make_label("LINES: 0", 15)

        header.add_widget(self.score_label)
        header.add_widget(self.level_label)
        header.add_widget(self.lines_label)

        root.add_widget(header)

        top_controls = BoxLayout(
            size_hint_y=None,
            height=dp(43),
            spacing=dp(8)
        )

        top_controls.add_widget(
            make_button("PAUSE", self.pause_game, height=dp(42))
        )

        top_controls.add_widget(
            make_button("HOME", self.home_from_game, height=dp(42))
        )

        root.add_widget(top_controls)

        self.game_board = GameBoard(
            self,
            size_hint=(1, 1)
        )

        root.add_widget(self.game_board)

        self.next_label = make_label(
            "NEXT PIECE",
            13,
            COLORS["cyan"]
        )

        root.add_widget(self.next_label)

        self.next_preview = make_label(
            "",
            16,
            COLORS["white"],
            dp(40)
        )

        root.add_widget(self.next_preview)

        controls = GridLayout(
            cols=4,
            spacing=dp(6),
            size_hint_y=None,
            height=dp(65)
        )

        controls.add_widget(
            make_button("LEFT", self.move_left, height=dp(60))
        )

        controls.add_widget(
            make_button("ROTATE", self.rotate_piece, height=dp(60))
        )

        controls.add_widget(
            make_button("RIGHT", self.move_right, height=dp(60))
        )

        controls.add_widget(
            make_button("DOWN", self.move_down, height=dp(60))
        )

        root.add_widget(controls)

        root.add_widget(
            make_button(
                "HARD DROP",
                self.hard_drop,
                COLORS["cyan"],
                dp(48)
            )
        )

        screen.add_widget(root)
        self.manager.add_widget(screen)

    # ------------------------------------------------------
    # GAME INITIALIZATION
    # ------------------------------------------------------

    def reset_game(self):
        self.board = [
            [None for _ in range(BOARD_WIDTH)]
            for _ in range(BOARD_HEIGHT)
        ]

        self.score = 0
        self.lines = 0
        self.level = 1

        self.drop_speed = 0.55
        self.drop_timer = 0

        self.running = True
        self.paused = False
        self.game_over = False

        self.next_piece = self.create_piece()
        self.spawn_piece()

        self.progress["games_played"] += 1
        self.save_progress()

        self.update_game_display()

        Clock.unschedule(self.game_update)
        Clock.schedule_interval(
            self.game_update, 1 / 60
        )

    def create_piece(self):
        shape, color = random.choice(SHAPES)

        return {
            "shape": [row[:] for row in shape],
            "color": color,
            "x": 3,
            "y": 0,
        }

    def spawn_piece(self):
        self.current_piece = self.next_piece
        self.current_piece["x"] = 3
        self.current_piece["y"] = 0

        self.next_piece = self.create_piece()

        self.update_next_preview()

        if self.collision(
            self.current_piece,
            0,
            0
        ):
            self.end_game()

    # ------------------------------------------------------
    # COLLISION DETECTION
    # ------------------------------------------------------

    def collision(self, piece, dx, dy, shape=None):
        shape = shape or piece["shape"]

        for sy, row in enumerate(shape):
            for sx, value in enumerate(row):

                if not value:
                    continue

                x = piece["x"] + sx + dx
                y = piece["y"] + sy + dy

                if x < 0 or x >= BOARD_WIDTH:
                    return True

                if y >= BOARD_HEIGHT:
                    return True

                if y >= 0 and self.board[y][x]:
                    return True

        return False

    # ------------------------------------------------------
    # MOVEMENT
    # ------------------------------------------------------

    def move_left(self, *args):
        if self.can_play() and not self.collision(
            self.current_piece, -1, 0
        ):
            self.current_piece["x"] -= 1
            self.play_sound("move")
            self.refresh_board()

    def move_right(self, *args):
        if self.can_play() and not self.collision(
            self.current_piece, 1, 0
        ):
            self.current_piece["x"] += 1
            self.play_sound("move")
            self.refresh_board()

    def move_down(self, *args):
        if not self.can_play():
            return

        if not self.collision(self.current_piece, 0, 1):
            self.current_piece["y"] += 1
            self.score += 1
            self.play_sound("soft_drop")
        else:
            self.lock_piece()

        self.update_game_display()
        self.refresh_board()

    def rotate_piece(self, *args):
        if not self.can_play():
            return

        shape = self.current_piece["shape"]

        rotated = [
            list(row)
            for row in zip(*shape[::-1])
        ]

        if not self.collision(
            self.current_piece, 0, 0, rotated
        ):
            self.current_piece["shape"] = rotated
            self.play_sound("rotate")

        self.refresh_board()

    def hard_drop(self, *args):
        if not self.can_play():
            return

        distance = 0

        while not self.collision(
            self.current_piece, 0, 1
        ):
            self.current_piece["y"] += 1
            distance += 1

        self.score += distance * 2
        self.play_sound("hard_drop")

        self.lock_piece()
        self.update_game_display()
        self.refresh_board()

    # ------------------------------------------------------
    # LOCKING AND LINE CLEARING
    # ------------------------------------------------------

    def lock_piece(self):
        piece = self.current_piece

        if not piece:
            return

        self.play_sound("lock")

        for sy, row in enumerate(piece["shape"]):
            for sx, value in enumerate(row):

                if value:
                    x = piece["x"] + sx
                    y = piece["y"] + sy

                    if 0 <= y < BOARD_HEIGHT:
                        self.board[y][x] = piece["color"]

        self.clear_lines()

        if not self.game_over:
            self.spawn_piece()

        self.update_game_display()

    def clear_lines(self):
        remaining = [
            row for row in self.board
            if any(cell is None for cell in row)
        ]

        cleared = BOARD_HEIGHT - len(remaining)

        if cleared:
            self.play_sound("clear")

            for _ in range(cleared):
                remaining.insert(
                    0, [None for _ in range(BOARD_WIDTH)]
                )

            self.board = remaining

            points = {
                1: 100,
                2: 300,
                3: 500,
                4: 800,
            }

            self.score += points.get(cleared, 800) * self.level
            self.lines += cleared

            new_level = (self.lines // 10) + 1

            if new_level > self.level:
                self.level = new_level
                self.play_sound("level")

                self.drop_speed = max(
                    0.08,
                    0.55 - (self.level - 1) * 0.045
                )

    # ------------------------------------------------------
    # GAME LOOP
    # ------------------------------------------------------

    def game_update(self, dt):
        if not self.can_play():
            return

        self.drop_timer += dt

        if self.drop_timer >= self.drop_speed:
            self.drop_timer = 0

            if not self.collision(
                self.current_piece, 0, 1
            ):
                self.current_piece["y"] += 1
            else:
                self.lock_piece()

            self.refresh_board()
            self.update_game_display()

    def can_play(self):
        return (
            self.running
            and not self.paused
            and not self.game_over
            and self.current_piece is not None
        )

    # ------------------------------------------------------
    # DISPLAY UPDATES
    # ------------------------------------------------------

    def update_game_display(self):
        self.score_label.text = f"SCORE: {self.score}"
        self.level_label.text = f"LEVEL: {self.level}"
        self.lines_label.text = f"LINES: {self.lines}"

    def update_next_preview(self):
        if not self.next_piece:
            return

        shape = self.next_piece["shape"]

        text = "\n".join(
            "".join("■" if cell else " " for cell in row)
            for row in shape
        )

        self.next_preview.text = text

    def refresh_board(self):
        self.game_board.draw_board()

    # ------------------------------------------------------
    # PAUSE AND HOME
    # ------------------------------------------------------

    def pause_game(self, *args):
        if not self.running or self.game_over:
            return

        self.paused = not self.paused
        self.play_sound("pause")

        if self.paused:
            self.show_message("GAME PAUSED")
        else:
            self.update_game_display()
            self.show_message("NEXT PIECE")

    def show_message(self, message):
        self.next_label.text = message

    def home_from_game(self, *args):
        self.running = False
        self.paused = False

        Clock.unschedule(self.game_update)

        self.manager.current = "menu"

    # ------------------------------------------------------
    # GAME OVER
    # ------------------------------------------------------

    def end_game(self):
        self.game_over = True
        self.running = False

        self.play_sound("gameover")

        Clock.unschedule(self.game_update)

        self.progress["best_score"] = max(
            self.progress["best_score"],
            self.score
        )

        self.progress["total_lines"] += self.lines

        self.progress["best_level"] = max(
            self.progress["best_level"],
            self.level
        )

        self.save_progress()

        self.final_score_label.text = (
            f"YOUR SCORE: {self.score}\n"
            f"LINES CLEARED: {self.lines}\n"
            f"LEVEL REACHED: {self.level}"
        )

        self.manager.current = "gameover"

    def create_gameover_screen(self):
        screen = Screen(name="gameover")

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(30),
            spacing=dp(15)
        )

        layout.add_widget(
            make_label(
                "GAME OVER",
                36,
                COLORS["red"]
            )
        )

        self.final_score_label = make_label(
            "",
            20,
            COLORS["white"],
            dp(120)
        )

        layout.add_widget(self.final_score_label)

        layout.add_widget(
            make_button("PLAY AGAIN", self.start_new_game)
        )

        layout.add_widget(
            make_button("MAIN MENU", self.home_from_game)
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

    # ------------------------------------------------------
    # START AND CONTINUE
    # ------------------------------------------------------

    def start_new_game(self, *args):
        self.reset_game()
        self.manager.current = "game"
        self.show_message("NEXT PIECE")

    def continue_game(self, *args):
        self.start_new_game()

    # ------------------------------------------------------
    # PROGRESS SCREEN
    # ------------------------------------------------------

    def create_progress_screen(self):
        screen = Screen(name="progress")

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(15)
        )

        layout.add_widget(
            make_label(
                "MY PROGRESS",
                30,
                COLORS["light_purple"]
            )
        )

        self.progress_info = make_label(
            "",
            19,
            COLORS["white"],
            dp(190)
        )

        layout.add_widget(self.progress_info)

        layout.add_widget(
            make_button("BACK TO MENU", self.back_to_menu)
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

    def open_progress(self, *args):
        self.progress_info.text = (
            f"BEST SCORE\n{self.progress['best_score']}\n\n"
            f"TOTAL LINES\n{self.progress['total_lines']}\n\n"
            f"GAMES PLAYED\n{self.progress['games_played']}\n\n"
            f"BEST LEVEL\n{self.progress['best_level']}"
        )

        self.manager.current = "progress"

    # ------------------------------------------------------
    # LEVELS
    # ------------------------------------------------------

    def create_levels_screen(self):
        screen = Screen(name="levels")

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(15)
        )

        layout.add_widget(
            make_label(
                "LEVELS",
                32,
                COLORS["light_purple"]
            )
        )

        layout.add_widget(
            make_label(
                "Complete 10 lines to advance.\n"
                "Each new level increases the speed.\n\n"
                "LEVEL 1  - BEGINNER\n"
                "LEVEL 2  - GETTING FASTER\n"
                "LEVEL 3  - CHALLENGING\n"
                "LEVEL 4+ - EXPERT",
                17,
                COLORS["white"],
                dp(220)
            )
        )

        layout.add_widget(
            make_button("BACK", self.back_to_menu)
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

    def open_levels(self, *args):
        self.manager.current = "levels"

    # ------------------------------------------------------
    # OPTIONS
    # ------------------------------------------------------

    def create_options_screen(self):
        screen = Screen(name="options")

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(15)
        )

        layout.add_widget(
            make_label(
                "OPTIONS",
                32,
                COLORS["light_purple"]
            )
        )

        self.sound_button = make_button(
            "",
            self.toggle_sound
        )

        self.vibration_button = make_button(
            "",
            self.toggle_vibration
        )

        layout.add_widget(self.sound_button)
        layout.add_widget(self.vibration_button)

        layout.add_widget(
            make_button("BACK TO MENU", self.back_to_menu)
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

        self.refresh_options()

    def refresh_options(self):
        self.sound_button.text = (
            "SOUND: ON"
            if self.progress["sound"]
            else "SOUND: OFF"
        )

        self.vibration_button.text = (
            "VIBRATION: ON"
            if self.progress["vibration"]
            else "VIBRATION: OFF"
        )

    def toggle_sound(self, *args):
        self.progress["sound"] = not self.progress["sound"]
        self.refresh_options()
        self.save_progress()

    def toggle_vibration(self, *args):
        self.progress["vibration"] = not self.progress["vibration"]
        self.refresh_options()
        self.save_progress()

    def open_options(self, *args):
        self.refresh_options()
        self.manager.current = "options"

    # ------------------------------------------------------
    # HOW TO PLAY
    # ------------------------------------------------------

    def create_help_screen(self):
        screen = Screen(name="help")

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(22),
            spacing=dp(12)
        )

        layout.add_widget(
            make_label(
                "HOW TO PLAY",
                30,
                COLORS["light_purple"]
            )
        )

        instructions = (
            "WELCOME TO BLOCKFALL!\n\n"
            "1. Move falling blocks using LEFT and RIGHT.\n\n"
            "2. Use ROTATE to change their direction.\n\n"
            "3. Use DOWN to move a block faster.\n\n"
            "4. HARD DROP sends the block down immediately.\n\n"
            "5. Complete horizontal lines to clear them.\n\n"
            "6. Earn points and advance through levels.\n\n"
            "7. Avoid filling the entire board!\n\n"
            "Good luck!"
        )

        layout.add_widget(
            make_label(
                instructions,
                15,
                COLORS["white"],
                dp(380)
            )
        )

        layout.add_widget(
            make_button("BACK TO MENU", self.back_to_menu)
        )

        screen.add_widget(layout)
        self.manager.add_widget(screen)

    def open_help(self, *args):
        self.manager.current = "help"

    # ------------------------------------------------------
    # NAVIGATION
    # ------------------------------------------------------

    def back_to_menu(self, *args):
        self.manager.current = "menu"

    def on_stop(self):
        self.save_progress()


# ==========================================================
# RUN BLOCKFALL
# ==========================================================

if __name__ == "__main__":
    BlockfallApp().run()
