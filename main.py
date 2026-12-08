import json
import os
import random
import math
import wave
import struct

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line, Polygon
from kivy.uix.widget import Widget
from kivy.utils import platform

# ============================================================
# VIOLET GAMES STUDIO
# BLOCKFALL - Android/Kivy edition
# ============================================================

WIDTH, HEIGHT = 400, 740
COLS, ROWS = 10, 20
CELL = 25

BG = (12/255, 8/255, 25/255, 1)
PANEL = (25/255, 17/255, 43/255, 1)
PANEL_LIGHT = (39/255, 27/255, 65/255, 1)
WHITE = (247/255, 241/255, 255/255, 1)
GREY = (160/255, 148/255, 180/255, 1)
VIOLET = (153/255, 75/255, 245/255, 1)
LIGHT_PURPLE = (211/255, 174/255, 255/255, 1)
CYAN = (75/255, 220/255, 245/255, 1)
GREEN = (90/255, 225/255, 155/255, 1)
YELLOW = (255/255, 215/255, 95/255, 1)
PINK = (255/255, 80/255, 180/255, 1)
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

def fresh_board():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]

def make_piece():
    shape, color = random.choice(SHAPES)
    return {
        "shape": [row[:] for row in shape],
        "color": list(color),
        "x": COLS // 2 - len(shape[0]) // 2,
        "y": 0,
    }

def rotate_shape(shape):
    return [list(row) for row in zip(*shape[::-1])]

def fresh_game():
    return {
        "board": fresh_board(),
        "piece": make_piece(),
        "next_piece": make_piece(),
        "score": 0,
        "lines": 0,
        "level": 1,
        "fall_timer": 0.0,
        "fall_speed": 0.55,
    }

class BlockfallWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.progress = {
            "best_score": 0, "total_lines": 0,
            "games_played": 0, "best_level": 1
        }
        self.game = fresh_game()
        self.state = "splash"
        self.splash_time = 0.0
        self.sound_enabled = True
        self.sounds = {}
        self.hitboxes = {}
        self._scale = 1.0
        self._ox = 0
        self._oy = 0
        self.load_data()
        self.make_sounds()
        self.keyboard = Window.request_keyboard(self._keyboard_closed, self)
        if self.keyboard:
            self.keyboard.bind(on_key_down=self.on_key_down)
        Clock.schedule_interval(self.update, 1 / 60)
        self.bind(size=self.redraw, pos=self.redraw)
        self.redraw()

    def _keyboard_closed(self):
        if self.keyboard:
            self.keyboard.unbind(on_key_down=self.on_key_down)
        self.keyboard = None

    def data_path(self):
        app = App.get_running_app()
        return os.path.join(app.user_data_dir, "blockfall_progress.json")

    def load_data(self):
        try:
            with open(self.data_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
            self.progress.update(data.get("progress", {}))
            self.sound_enabled = data.get("sound_enabled", True)
            saved = data.get("current_game")
            if saved and isinstance(saved, dict):
                self.saved_game = saved
            else:
                self.saved_game = None
        except (OSError, ValueError, TypeError):
            self.saved_game = None

    def save_data(self):
        data = {
            "progress": self.progress,
            "sound_enabled": self.sound_enabled,
            "current_game": self.game if self.state in ("playing", "paused") else self.saved_game,
        }
        try:
            with open(self.data_path(), "w", encoding="utf-8") as f:
                json.dump(data, f)
        except (OSError, TypeError):
            pass

    def make_sounds(self):
        # Small original tones are generated locally; no downloaded assets needed.
        try:
            folder = App.get_running_app().user_data_dir
            os.makedirs(folder, exist_ok=True)
            tones = {
                "move": (440, 0.055), "rotate": (620, 0.075),
                "drop": (220, 0.11), "clear": (780, 0.16),
                "gameover": (150, 0.22), "start": (520, 0.12)
            }
            for name, (frequency, duration) in tones.items():
                path = os.path.join(folder, name + ".wav")
                if not os.path.exists(path):
                    rate = 22050
                    count = int(rate * duration)
                    with wave.open(path, "wb") as wav:
                        wav.setparams((1, 2, rate, count, "NONE", "not compressed"))
                        frames = bytearray()
                        for i in range(count):
                            envelope = 1.0 - i / max(1, count)
                            sample = int(5000 * envelope * math.sin(2 * math.pi * frequency * i / rate))
                            frames.extend(struct.pack("<h", sample))
                        wav.writeframes(frames)
                self.sounds[name] = SoundLoader.load(path)
        except Exception:
            self.sounds = {}

    def play_sound(self, name):
        if self.sound_enabled:
            sound = self.sounds.get(name)
            if sound:
                try:
                    sound.stop()
                    sound.play()
                except Exception:
                    pass

    def update(self, dt):
        if self.state == "splash":
            self.splash_time += dt
            if self.splash_time >= 3.5:
                self.state = "menu"
        elif self.state == "playing":
            self.game["fall_timer"] += dt
            if self.game["fall_timer"] >= self.game["fall_speed"]:
                self.game["fall_timer"] = 0
                if not self.move_piece(0, 1):
                    self.lock_current()
        self.redraw()

    def valid_position(self, dx=0, dy=0, shape=None):
        piece = self.game["piece"]
        shape = shape if shape is not None else piece["shape"]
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

    def move_piece(self, dx, dy):
        if self.valid_position(dx, dy):
            self.game["piece"]["x"] += dx
            self.game["piece"]["y"] += dy
            if dx:
                self.play_sound("move")
            return True
        return False

    def rotate_piece(self):
        rotated = rotate_shape(self.game["piece"]["shape"])
        if self.valid_position(shape=rotated):
            self.game["piece"]["shape"] = rotated
            self.play_sound("rotate")

    def clear_full_rows(self):
        board = self.game["board"]
        kept = [row for row in board if any(cell is None for cell in row)]
        cleared = ROWS - len(kept)
        self.game["board"] = [[None for _ in range(COLS)] for _ in range(cleared)] + kept
        if cleared:
            self.game["lines"] += cleared
            points = [0, 100, 300, 500, 800][min(cleared, 4)]
            self.game["score"] += points * self.game["level"]
            self.game["level"] = 1 + self.game["lines"] // 10
            self.game["fall_speed"] = max(0.09, 0.55 - (self.game["level"] - 1) * 0.042)
            self.play_sound("clear")

    def spawn_next(self):
        self.game["piece"] = self.game["next_piece"]
        self.game["next_piece"] = make_piece()
        if not self.valid_position():
            self.finish_game()

    def lock_current(self):
        piece = self.game["piece"]
        for r, row in enumerate(piece["shape"]):
            for c, value in enumerate(row):
                if value:
                    x, y = piece["x"] + c, piece["y"] + r
                    if 0 <= y < ROWS and 0 <= x < COLS:
                        self.game["board"][y][x] = piece["color"]
        self.clear_full_rows()
        self.play_sound("drop")
        self.spawn_next()
        self.save_data()

    def hard_drop(self):
        while self.move_piece(0, 1):
            self.game["score"] += 2
        self.lock_current()

    def soft_drop(self):
        if self.move_piece(0, 1):
            self.game["score"] += 1
        else:
            self.lock_current()

    def start_new_game(self):
        self.game = fresh_game()
        self.progress["games_played"] += 1
        self.saved_game = self.game
        self.state = "playing"
        self.play_sound("start")
        self.save_data()

    def continue_game(self):
        if self.saved_game:
            try:
                self.game = self.saved_game
                self.state = "playing"
            except Exception:
                self.start_new_game()
        else:
            self.start_new_game()

    def finish_game(self):
        self.progress["best_score"] = max(self.progress["best_score"], self.game["score"])
        self.progress["total_lines"] += self.game["lines"]
        self.progress["best_level"] = max(self.progress["best_level"], self.game["level"])
        self.saved_game = None
        self.state = "gameover"
        self.play_sound("gameover")
        self.save_data()

    def _layout(self):
        self._scale = min(self.width / WIDTH, self.height / HEIGHT) if self.width and self.height else 1
        self._ox = self.x + (self.width - WIDTH * self._scale) / 2
        self._oy = self.y + (self.height - HEIGHT * self._scale) / 2

    def rect(self, x, y, w, h, color, radius=0):
        Color(*color)
        if radius:
            RoundedRectangle(pos=(self._ox + x*self._scale,
                                  self._oy + (HEIGHT-y-h)*self._scale),
                             size=(w*self._scale, h*self._scale),
                             radius=[radius*self._scale])
        else:
            Rectangle(pos=(self._ox + x*self._scale,
                           self._oy + (HEIGHT-y-h)*self._scale),
                      size=(w*self._scale, h*self._scale))

    def line(self, points, color, width=1):
        Color(*color)
        converted = []
        for i in range(0, len(points), 2):
            converted.extend([
                self._ox + points[i]*self._scale,
                self._oy + (HEIGHT-points[i+1])*self._scale
            ])
        Line(points=converted, width=max(1, width*self._scale))

    def text(self, value, x, y, size=18, color=WHITE, bold=False):
        from kivy.core.text import Label as CoreLabel
        label = CoreLabel(text=str(value), font_size=size*self._scale, bold=bold)
        label.refresh()
        texture = label.texture
        Color(*color)
        Rectangle(texture=texture,
                  pos=(self._ox + x*self._scale - texture.width/2,
                       self._oy + (HEIGHT-y)*self._scale - texture.height/2),
                  size=texture.size)

    def button(self, label, x, y, w, h, sub=None, accent=False):
        self.rect(x, y, w, h, PANEL_LIGHT if accent else PANEL, 12)
        self.rect(x, y, w, 2, VIOLET if accent else (76/255,54/255,105/255,1))
        if sub:
            self.text(label, x+w/2, y+h/2-8, 19, WHITE, True)
            self.text(sub, x+w/2, y+h/2+14, 11, GREY)
        else:
            self.text(label, x+w/2, y+h/2, 17, WHITE, True)
        self.hitboxes[label] = (x, y, w, h)

    def draw_background(self):
        self.rect(0, 0, WIDTH, HEIGHT, BG)
        for i in range(34):
            x = (i*67+19) % WIDTH
            y = (i*113+31) % HEIGHT
            self.rect(x, y, 2, 2, (48/255,34/255,72/255,1))
        Color(24/255,14/255,43/255,1)
        Line(ellipse=(self._ox+(WIDTH/2-180)*self._scale,
                      self._oy+(HEIGHT-220-180)*self._scale,
                      360*self._scale,360*self._scale), width=1)

    def draw_logo(self, y=190):
        cx = WIDTH/2
        Color(65/255,25/255,115/255,1)
        Line(ellipse=(self._ox+(cx-125)*self._scale,
                      self._oy+(HEIGHT-(y+72))*self._scale,
                      250*self._scale,144*self._scale), width=5*self._scale)
        Color(*VIOLET)
        Polygon(points=[
            self._ox+(cx-75)*self._scale, self._oy+(HEIGHT-(y-75))*self._scale,
            self._ox+(cx-43)*self._scale, self._oy+(HEIGHT-(y-75))*self._scale,
            self._ox+cx*self._scale, self._oy+(HEIGHT-(y+35))*self._scale,
            self._ox+(cx+43)*self._scale, self._oy+(HEIGHT-(y-75))*self._scale,
            self._ox+(cx+75)*self._scale, self._oy+(HEIGHT-(y-75))*self._scale,
            self._ox+(cx+12)*self._scale, self._oy+(HEIGHT-(y+80))*self._scale,
            self._ox+(cx-12)*self._scale, self._oy+(HEIGHT-(y+80))*self._scale,
        ])
        self.text("VIOLET", cx, y+105, 25, WHITE, True)
        self.text("GAMES STUDIO", cx, y+132, 13, LIGHT_PURPLE, True)

    def draw_cell(self, x, y, color, size=CELL):
        self.rect(x+1, y+1, size-2, size-2, color, 4)
        shine = tuple(min(1, c+0.14) for c in color[:3]) + (1,)
        self.rect(x+4, y+4, size-8, 2, shine)

    def draw_board(self):
        self.rect(26, 106, 258, 508, (7/255,5/255,14/255,1), 8)
        for r in range(ROWS):
            for c in range(COLS):
                x, y = 30+c*CELL, 110+r*CELL
                self.rect(x, y, CELL, CELL, (22/255,16/255,35/255,1))
                Color(76/255,52/255,106/255,0.5)
                Line(rectangle=(self._ox+x*self._scale,
                                self._oy+(HEIGHT-y-CELL)*self._scale,
                                CELL*self._scale,CELL*self._scale), width=0.5)
                color = self.game["board"][r][c]
                if color:
                    self.draw_cell(x, y, tuple(color))
        piece = self.game["piece"]
        for r, row in enumerate(piece["shape"]):
            for c, value in enumerate(row):
                if value:
                    x = 30+(piece["x"]+c)*CELL
                    y = 110+(piece["y"]+r)*CELL
                    if y >= 110:
                        self.draw_cell(x, y, tuple(piece["color"]))

    def draw_game(self):
        self.text("BLOCKFALL", 30, 28, 22, WHITE, True)
        self.text("SCORE  " + str(self.game["score"]), 30, 62, 15, LIGHT_PURPLE)
        self.text("LEVEL  " + str(self.game["level"]), 30, 84, 14, CYAN)
        self.text("LINES  " + str(self.game["lines"]), 215, 84, 14, GREY)
        self.text("NEXT", 326, 122, 14, GREY)
        nxt = self.game["next_piece"]
        for r, row in enumerate(nxt["shape"]):
            for c, value in enumerate(row):
                if value:
                    self.draw_cell(326-len(nxt["shape"][0])*8+c*16,
                                   155+r*16, tuple(nxt["color"]), 16)
        self.draw_board()
        self.button("PAUSE", 270, 20, 56, 38, accent=True)
        self.button("HOME", 334, 20, 56, 38)
        for label, x, w in [
            ("LEFT",12,68),("RIGHT",88,68),("ROTATE",164,68),
            ("DOWN",240,68),("DROP",316,72)
        ]:
            self.button(label, x, 660, w, 58, accent=label in ("ROTATE","DROP"))
        self.text("Complete rows to score points", 200, 640, 11, GREY)

    def draw_menu(self):
        self.draw_background()
        self.text("BLOCKFALL", 200, 92, 38, WHITE, True)
        self.text("VIOLET GAMES STUDIO", 200, 126, 12, LIGHT_PURPLE, True)
        labels = [
            ("NEW GAME", "Start a fresh game"),
            ("CONTINUE", "Resume your saved game"),
            ("LEVELS", "Level information"),
            ("MY PROGRESS", "Your personal records"),
            ("OPTIONS", "Game settings"),
            ("HOW TO PLAY", "Controls and rules"),
        ]
        y = 175
        for label, sub in labels:
            self.button(label, 48, y, 304, 62, sub, label == "NEW GAME")
            y += 76
        self.text("A VIOLET GAMES STUDIO ORIGINAL", 200, 650, 11, GREY)

    def draw_info(self, title, lines):
        self.draw_background()
        self.text(title, 200, 95, 32, WHITE, True)
        y = 170
        for item in lines:
            self.text(item, 200, y, 14, WHITE)
            y += 42
        self.button("BACK", 105, 630, 190, 52)

    def draw_overlay(self, title, subtitle, labels):
        self.rect(0, 0, WIDTH, HEIGHT, (0,0,0,0.72))
        self.rect(35, 235, 330, 280, PANEL, 18)
        self.text(title, 200, 290, 34, WHITE, True)
        self.text(subtitle, 200, 340, 15, GREY)
        y = 390
        for label in labels:
            self.button(label, 75, y, 250, 48, accent=(label == labels[0]))
            y += 58

    def redraw(self, *args):
        self._layout()
        self.canvas.clear()
        self.hitboxes = {}
        with self.canvas:
            if self.state == "splash":
                self.rect(0, 0, WIDTH, HEIGHT, (0,0,0,1))
                self.draw_logo(190)
                self.text("Creating games. Inspiring worlds.", 200, 430, 13, WHITE)
            elif self.state == "menu":
                self.draw_menu()
            elif self.state == "playing":
                self.draw_background()
                self.draw_game()
            elif self.state == "paused":
                self.draw_background()
                self.draw_game()
                self.draw_overlay("PAUSED", "Take your time.", ["RESUME","RESTART","HOME"])
            elif self.state == "gameover":
                self.draw_background()
                self.draw_game()
                self.draw_overlay("GAME OVER", "Final score: " + str(self.game["score"]), ["PLAY AGAIN","HOME"])
            elif self.state == "levels":
                self.draw_info("LEVELS", [
                    "Every 10 cleared lines advances a level.",
                    "Each new level makes blocks fall faster.",
                    "Level 1: Starting speed",
                    "Level 2-5: Increasing speed",
                ])
            elif self.state == "progress":
                self.draw_info("MY PROGRESS", [
                    "BEST SCORE: " + str(self.progress["best_score"]),
                    "TOTAL LINES: " + str(self.progress["total_lines"]),
                    "GAMES PLAYED: " + str(self.progress["games_played"]),
                    "BEST LEVEL: " + str(self.progress["best_level"]),
                ])
            elif self.state == "options":
                self.draw_info("OPTIONS", [
                    "SOUND: " + ("ON" if self.sound_enabled else "OFF"),
                    "Tap SOUND below to change it.",
                    "Touch controls are enabled.",
                ])
                self.button("SOUND", 105, 550, 190, 52, accent=True)
            elif self.state == "howto":
                self.draw_info("HOW TO PLAY", [
                    "Arrange falling blocks to complete rows.",
                    "Complete rows disappear and earn points.",
                    "Clear several rows at once for more points.",
                    "Every 10 lines advances your level.",
                    "LEFT / RIGHT move; ROTATE turns a block.",
                    "DOWN moves one row; DROP drops instantly.",
                    "P or ESC pauses; HOME returns to menu.",
                ])

    def inside(self, name, x, y):
        box = self.hitboxes.get(name)
        if not box:
            return False
        bx, by, bw, bh = box
        return bx <= x <= bx+bw and by <= y <= by+bh

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        sx = (touch.x - self._ox) / self._scale
        sy = (self.height - (touch.y - self._oy)) / self._scale
        if not (0 <= sx <= WIDTH and 0 <= sy <= HEIGHT):
            return True

        if self.state == "splash":
            self.state = "menu"
        elif self.state == "menu":
            if self.inside("NEW GAME", sx, sy):
                self.start_new_game()
            elif self.inside("CONTINUE", sx, sy):
                self.continue_game()
            elif self.inside("LEVELS", sx, sy):
                self.state = "levels"
            elif self.inside("MY PROGRESS", sx, sy):
                self.state = "progress"
            elif self.inside("OPTIONS", sx, sy):
                self.state = "options"
            elif self.inside("HOW TO PLAY", sx, sy):
                self.state = "howto"
        elif self.state == "playing":
            if self.inside("PAUSE", sx, sy):
                self.state = "paused"
            elif self.inside("HOME", sx, sy):
                self.saved_game = self.game
                self.state = "menu"
                self.save_data()
            elif self.inside("LEFT", sx, sy):
                self.move_piece(-1, 0)
            elif self.inside("RIGHT", sx, sy):
                self.move_piece(1, 0)
            elif self.inside("ROTATE", sx, sy):
                self.rotate_piece()
            elif self.inside("DOWN", sx, sy):
                self.soft_drop()
            elif self.inside("DROP", sx, sy):
                self.hard_drop()
        elif self.state == "paused":
            if self.inside("RESUME", sx, sy):
                self.state = "playing"
            elif self.inside("RESTART", sx, sy):
                self.start_new_game()
            elif self.inside("HOME", sx, sy):
                self.saved_game = self.game
                self.state = "menu"
                self.save_data()
        elif self.state == "gameover":
            if self.inside("PLAY AGAIN", sx, sy):
                self.start_new_game()
            elif self.inside("HOME", sx, sy):
                self.state = "menu"
        elif self.state in ("levels", "progress", "options", "howto"):
            if self.inside("BACK", sx, sy):
                self.state = "menu"
            elif self.state == "options" and self.inside("SOUND", sx, sy):
                self.sound_enabled = not self.sound_enabled
                self.save_data()
        self.redraw()
        return True

    def on_key_down(self, keyboard, keycode, text, modifiers):
        key = keycode[1]
        if key in ("escape", "p"):
            if self.state == "playing":
                self.state = "paused"
            elif self.state == "paused":
                self.state = "playing"
        elif self.state == "playing":
            if key == "left":
                self.move_piece(-1, 0)
            elif key == "right":
                self.move_piece(1, 0)
            elif key == "down":
                self.soft_drop()
            elif key == "up":
                self.rotate_piece()
            elif key == "spacebar":
                self.hard_drop()
        self.redraw()
        return True


class BlockfallApp(App):
    title = "BLOCKFALL | VIOLET Games Studio"

    def build(self):
        if platform == "android":
            Window.softinput_mode = "below_target"
        return BlockfallWidget()

    def on_pause(self):
        if self.root:
            if self.root.state == "playing":
                self.root.saved_game = self.root.game
                self.root.state = "paused"
            self.root.save_data()
        return True

    def on_stop(self):
        if self.root:
            self.root.save_data()


if __name__ == "__main__":
    BlockfallApp().run()
