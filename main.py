"""
🎰 LOTTERY — AAA / Prestige / Royal / Casino Luxury · 2026
Механика: 1000 билетов · 300 выигрышных (299 + 1 джекпот 300 000 ₽)
Обычный фонд: 1 700 000 ₽ · диапазоны настраиваются
"""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.graphics import (Color, RoundedRectangle, Line, Rectangle,
                           Ellipse, Triangle, Mesh)
from kivy.metrics import dp, sp
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.utils import platform
import json
import os
import random
import math


# ═══════════════════════════════════════════════════
#  КОНСТАНТЫ
# ═══════════════════════════════════════════════════
DATA_FILE = "players.json"

TOTAL_NUMBERS = 1000
WINNING_COUNT = 300
NORMAL_WIN_COUNT = 299
JACKPOT = 300_000
PRIZE_FUND = 2_000_000
TICKETS_BUDGET = PRIZE_FUND - JACKPOT

IS_ANDROID = platform == "android"


def e(emoji, fallback):
    return emoji if IS_ANDROID else fallback


# ═══════════════════════════════════════════════════
#  ПАЛИТРА · Obsidian + Gold Foil + Royal
# ═══════════════════════════════════════════════════
C_BG          = (0.015, 0.017, 0.025, 1)
C_BG_2        = (0.030, 0.035, 0.050, 1)
C_OBSIDIAN    = (0.045, 0.050, 0.070, 1)
C_OBSIDIAN_2  = (0.070, 0.078, 0.105, 1)
C_OBSIDIAN_3  = (0.095, 0.105, 0.140, 1)
C_BORDER      = (0.22, 0.20, 0.16, 1)          # тёплый графит
C_BORDER_COOL = (0.20, 0.22, 0.28, 1)
C_BORDER_HI   = (0.55, 0.75, 1.00, 1)
C_TEXT        = (0.97, 0.97, 0.99, 1)
C_TEXT_2      = (0.68, 0.70, 0.77, 1)
C_MUTED       = (0.42, 0.44, 0.52, 1)
C_WHITE       = (1, 1, 1, 1)
C_WHITE_DN    = (0.82, 0.82, 0.82, 1)
C_DARK_BTN    = (0.075, 0.085, 0.115, 1)
C_DARK_BTN_DN = (0.13, 0.15, 0.20, 1)
C_GOLD        = (1.00, 0.80, 0.30, 1)
C_GOLD_DN     = (0.80, 0.62, 0.18, 1)
C_GOLD_DEEP   = (0.55, 0.40, 0.10, 1)
C_GOLD_GLOW   = (1.00, 0.88, 0.45, 1)
C_GOLD_PALE   = (1.00, 0.95, 0.75, 1)
C_GREEN       = (0.36, 0.92, 0.58, 1)
C_RED         = (0.98, 0.32, 0.34, 1)
C_ORANGE      = (1.00, 0.62, 0.28, 1)
C_BLUE        = (0.40, 0.72, 1.00, 1)
C_PURPLE      = (0.62, 0.40, 1.00, 1)
C_OVERLAY     = (0.000, 0.000, 0.000, 0.97)

DEFAULT_RANGES = [
    {"from": 1,   "to": 100,  "prize": 1000},
    {"from": 101, "to": 200,  "prize": 2000},
    {"from": 201, "to": 300,  "prize": 3000},
    {"from": 301, "to": 400,  "prize": 4000},
    {"from": 401, "to": 500,  "prize": 5000},
    {"from": 501, "to": 600,  "prize": 6000},
    {"from": 601, "to": 700,  "prize": 7000},
    {"from": 701, "to": 800,  "prize": 8000},
    {"from": 801, "to": 900,  "prize": 9000},
    {"from": 901, "to": 1000, "prize": 10000},
]


# ═══════════════════════════════════════════════════
#  ФАЙЛЫ
# ═══════════════════════════════════════════════════
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as ex:
        print(f"[SAVE ERROR] {ex}")


def prize_for_number(num, ranges):
    for r in ranges:
        if r["from"] <= num <= r["to"]:
            return r["prize"]
    return 0


def spaced(text, n=1):
    """Разреженный текст (letter-spacing)."""
    return (" " * n).join(list(text))


# ═══════════════════════════════════════════════════
#  БАЗОВЫЕ UI-КОМПОНЕНТЫ
# ═══════════════════════════════════════════════════

class ObsidianPanel(BoxLayout):
    """
    Стеклянная панель в стиле Obsidian Glass:
    - тёмный фон
    - тонкая рамка (золотая/графит)
    - внутреннее свечение (inner glow)
    - верхняя подсветка
    """
    def __init__(self, bg=C_OBSIDIAN, border=C_BORDER,
                 radius=dp(18), padding=dp(18), spacing=dp(12),
                 glow=False, glow_color=C_GOLD, **kw):
        super().__init__(**kw)
        self.padding = padding
        self.spacing = spacing
        self._radius = radius
        self._glow = glow
        self._glow_color = glow_color
        with self.canvas.before:
            if glow:
                # мягкая аура снаружи
                self._gc = Color(*glow_color, 0.15)
                self._gr = RoundedRectangle(radius=[radius + dp(6)])
            # тень
            self._sc = Color(0, 0, 0, 0.55)
            self._sr = RoundedRectangle(radius=[radius + dp(3)])
            # фон
            self._c = Color(*bg)
            self._r = RoundedRectangle(radius=[radius])
            # рамка
            self._cb = Color(*border)
            self._rb = Line(width=dp(1.2),
                            rounded_rectangle=(0, 0, 0, 0, radius))
            # внутреннее свечение (сверху)
            self._ig_c = Color(1, 1, 1, 0.05)
            self._ig_r = RoundedRectangle(radius=[radius])
        self.bind(pos=self._u, size=self._u)

    def _u(self, *_):
        if self._glow:
            g = dp(7)
            self._gr.pos = (self.x - g, self.y - g)
            self._gr.size = (self.width + g * 2, self.height + g * 2)
        sh = dp(3)
        self._sr.pos = (self.x - sh, self.y - sh - dp(3))
        self._sr.size = (self.width + sh * 2, self.height + sh * 2)
        self._r.pos = self.pos
        self._r.size = self.size
        self._rb.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self._radius)
        ih = self.height * 0.45
        self._ig_r.pos = (self.x + dp(1), self.y + self.height - ih)
        self._ig_r.size = (self.width - dp(2), ih)


class GoldButton(Button):
    """Кнопка с золотым градиентом (для главных действий)."""
    def __init__(self, radius=dp(14), **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = (0.10, 0.07, 0.02, 1)
        self.font_size = sp(16)
        self.bold = True
        self._radius = radius
        self._press = 1.0
        with self.canvas.before:
            # тень
            self._sc = Color(0, 0, 0, 0.55)
            self._sr = RoundedRectangle(radius=[radius + dp(3)])
            # золотой градиент (3 полосы)
            self._g1 = Color(1.00, 0.85, 0.45, 1)
            self._r1 = RoundedRectangle(radius=[radius])
            self._g2 = Color(1.00, 0.75, 0.25, 1)
            self._r2 = RoundedRectangle(radius=[radius])
            self._g3 = Color(0.85, 0.60, 0.15, 1)
            self._r3 = RoundedRectangle(radius=[radius])
        self.bind(pos=self._u, size=self._u)
        self.bind(state=self._st)

    def _u(self, *_):
        sh = dp(2)
        self._sr.pos = (self.x - sh, self.y - sh - dp(3))
        self._sr.size = (self.width + sh * 2, self.height + sh * 2)
        # верхняя треть — светлее
        h = self.height
        self._r1.pos = self.pos
        self._r1.size = (self.width, h)
        self._r2.pos = (self.x, self.y)
        self._r2.size = (self.width, h * 0.6)
        self._r3.pos = (self.x, self.y)
        self._r3.size = (self.width, h * 0.3)

    def _st(self, inst, val):
        if val == "down":
            self._g1.rgba = (0.95, 0.78, 0.40, 1)
            self._g2.rgba = (0.85, 0.65, 0.20, 1)
            self._g3.rgba = (0.75, 0.55, 0.12, 1)
        else:
            self._g1.rgba = (1.00, 0.85, 0.45, 1)
            self._g2.rgba = (1.00, 0.75, 0.25, 1)
            self._g3.rgba = (0.85, 0.60, 0.15, 1)


class WhiteButton(Button):
    """Белая кнопка — CTA."""
    def __init__(self, radius=dp(14), **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = (0.02, 0.02, 0.03, 1)
        self.font_size = sp(16)
        self.bold = True
        self._radius = radius
        with self.canvas.before:
            self._sc = Color(0, 0, 0, 0.45)
            self._sr = RoundedRectangle(radius=[radius + dp(2)])
            self._c = Color(*C_WHITE)
            self._r = RoundedRectangle(radius=[radius])
        self.bind(pos=self._u, size=self._u)
        self.bind(state=self._st)

    def _u(self, *_):
        sh = dp(2)
        self._sr.pos = (self.x - sh, self.y - sh - dp(2))
        self._sr.size = (self.width + sh * 2, self.height + sh * 2)
        self._r.pos = self.pos
        self._r.size = self.size

    def _st(self, inst, val):
        self._c.rgba = C_WHITE_DN if val == "down" else C_WHITE


class DarkButton(Button):
    """Тёмная кнопка — вторичные действия."""
    def __init__(self, radius=dp(14), **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = C_TEXT
        self.font_size = sp(15)
        self._radius = radius
        with self.canvas.before:
            self._c = Color(*C_DARK_BTN)
            self._r = RoundedRectangle(radius=[radius])
            self._cb = Color(*C_BORDER_COOL)
            self._rb = Line(width=dp(1),
                            rounded_rectangle=(0, 0, 0, 0, radius))
        self.bind(pos=self._u, size=self._u)
        self.bind(state=self._st)

    def _u(self, *_):
        self._r.pos = self.pos
        self._r.size = self.size
        self._rb.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self._radius)

    def _st(self, inst, val):
        self._c.rgba = C_DARK_BTN_DN if val == "down" else C_DARK_BTN


class StyledInput(TextInput):
    """Поле ввода · Windows + Android."""
    def __init__(self, **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_active = ""
        self.background_color = C_OBSIDIAN_2
        self.foreground_color = C_TEXT
        self.cursor_color = C_GOLD
        self.hint_text_color = C_MUTED
        self.selection_color = C_BLUE
        self.font_size = sp(16)
        self.padding = [dp(14), dp(12), dp(14), dp(12)]
        self.focusable = True
        self.disabled = False
        self.readonly = False
        self._radius = dp(12)
        with self.canvas.after:
            self._cb = Color(*C_BORDER_COOL)
            self._rb = Line(width=dp(1.2),
                            rounded_rectangle=(0, 0, 0, 0, self._radius))
        self.bind(pos=self._u, size=self._u)
        self.bind(focus=self._focus)

    def _u(self, *_):
        self._rb.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self._radius)

    def _focus(self, inst, val):
        self._cb.rgba = C_BORDER_HI if val else C_BORDER_COOL

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.focus = True
        return super().on_touch_down(touch)


class GoldProgress(BoxLayout):
    """Полоса прогресса с золотым градиентом."""
    def __init__(self, value=0.0, **kw):
        super().__init__(**kw)
        self.value = value
        self._radius = dp(4)
        with self.canvas.before:
            self._cbg = Color(*C_OBSIDIAN_2)
            self._rbg = RoundedRectangle(radius=[self._radius])
            self._cfg = Color(*C_GOLD)
            self._rfg = RoundedRectangle(radius=[self._radius])
        self.bind(pos=self._u, size=self._u)

    def _u(self, *_):
        self._rbg.pos = self.pos
        self._rbg.size = self.size
        self._fg()

    def _fg(self):
        w = max(0.0, min(1.0, self.value)) * self.width
        self._rfg.pos = self.pos
        self._rfg.size = (w, self.height)

    def set_value(self, v):
        self.value = max(0.0, min(1.0, v))
        self._fg()


def toast(text, title="Инфо", color=None):
    if color is None:
        color = C_TEXT
    content = BoxLayout(orientation="vertical",
                        padding=dp(22), spacing=dp(18))
    content.add_widget(Label(text=text, color=color, font_size=sp(15),
                             halign="center", valign="middle"))
    btn = GoldButton(text="OK", size_hint_y=None, height=dp(48))
    content.add_widget(btn)
    popup = Popup(
        title=title,
        title_color=C_TEXT,
        title_size=sp(15),
        content=content,
        size_hint=(0.85, None),
        height=dp(220),
        background="",
        background_color=C_OBSIDIAN,
        separator_color=C_GOLD,
    )
    btn.bind(on_press=popup.dismiss)
    popup.open()
    return popup


# ═══════════════════════════════════════════════════
#  ЭФФЕКТЫ: ФЕЙЕРВЕРК, КОНФЕТТИ, ПЫЛЬ, ЗВЁЗДЫ
# ═══════════════════════════════════════════════════

class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life",
                 "color", "size", "gravity", "kind")

    def __init__(self, x, y, vx, vy, life, color, size, gravity, kind="dot"):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.gravity = gravity
        self.kind = kind


class FireworkBurst(Widget):
    """Залп фейерверка."""
    def __init__(self, cx, cy, count=60, bright=1.0,
                 colors=None, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._particles = []
        self._running = True
        self._bright = bright
        self._colors = colors or [
            (1, 0.85, 0.35, 1), (1, 1, 1, 1),
            (0.55, 0.78, 1, 1), (1, 0.45, 0.5, 1),
            (0.55, 1, 0.75, 1),
        ]
        self._cx, self._cy = cx, cy
        self._spawn(count)
        self._ev = Clock.schedule_interval(self._tick, 1 / 60)

    def _spawn(self, count):
        base_speed = max(90, min(Window.width, Window.height) * 0.36)
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            speed = random.uniform(base_speed * 0.5,
                                   base_speed * 1.25) * self._bright
            vx = math.cos(ang) * speed
            vy = math.sin(ang) * speed
            life = random.uniform(1.0, 2.2)
            col = random.choice(self._colors)
            col = (min(1.0, col[0] * self._bright),
                   min(1.0, col[1] * self._bright),
                   min(1.0, col[2] * self._bright), 1)
            size = random.uniform(3.0, 6.5) * (self._bright ** 0.5)
            self._particles.append(Particle(
                self._cx, self._cy, vx, vy, life, col, size,
                base_speed * 0.65, "fire"))
        self._redraw()

    def _tick(self, dt):
        if not self._running:
            return
        alive = 0
        for p in self._particles:
            if p.life <= 0:
                continue
            p.life -= dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy -= p.gravity * dt
            p.vx *= 0.985
            p.vy *= 0.985
            alive += 1
        if alive == 0:
            self._stop()
            return
        self._redraw()

    def _redraw(self):
        self.canvas.clear()
        drawn = 0
        with self.canvas:
            for p in self._particles:
                if p.life <= 0:
                    continue
                a = max(0.0, p.life / p.max_life)
                if a > 0.85:
                    a = 1.0
                r, g, b, _ = p.color
                Color(r, g, b, a * 0.22)
                s2 = p.size * (0.5 + 0.5 * a) * 2.8
                Ellipse(pos=(p.x - s2 / 2, p.y - s2 / 2), size=(s2, s2))
                Color(r, g, b, a)
                sz = p.size * (0.5 + 0.5 * a)
                Ellipse(pos=(p.x - sz / 2, p.y - sz / 2), size=(sz, sz))
                drawn += 1
        if drawn == 0:
            self._stop()

    def _stop(self):
        self._running = False
        if getattr(self, "_ev", None):
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class Confetti(Widget):
    """Взрыв конфетти — падающие вращающиеся прямоугольники."""
    def __init__(self, cx, cy, count=60, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._items = []
        palette = [
            (1.00, 0.85, 0.35, 1), (1.00, 0.75, 0.25, 1),
            (1.00, 0.95, 0.70, 1), (1.00, 1.00, 1.00, 1),
            (0.90, 0.70, 0.30, 1), (1.00, 0.55, 0.35, 1),
            (0.65, 0.55, 1.00, 1), (0.45, 0.85, 1.00, 1),
        ]
        for _ in range(count):
            self._items.append({
                "x": cx + random.uniform(-dp(30), dp(30)),
                "y": cy + random.uniform(-dp(30), dp(30)),
                "vx": random.uniform(-180, 180),
                "vy": random.uniform(140, 400),
                "w": random.uniform(dp(6), dp(14)),
                "h": random.uniform(dp(4), dp(8)),
                "rot": random.uniform(0, math.tau),
                "rot_v": random.uniform(-6, 6),
                "color": random.choice(palette),
                "life": random.uniform(1.8, 3.2),
                "max_life": 3.2,
            })
        self._ev = Clock.schedule_interval(self._tick, 1 / 60)
        self._draw()

    def _tick(self, dt):
        alive = 0
        for it in self._items:
            it["life"] -= dt
            it["x"] += it["vx"] * dt
            it["y"] += it["vy"] * dt
            it["vy"] -= 220 * dt      # замедление вверх
            it["vx"] *= 0.985
            it["vy"] *= 0.985
            it["rot"] += it["rot_v"] * dt
            if it["life"] > 0:
                alive += 1
        self._draw()
        if alive == 0:
            self._remove_me()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            for it in self._items:
                if it["life"] <= 0:
                    continue
                a = min(1.0, it["life"] / 1.0)
                r, g, b, _ = it["color"]
                Color(r, g, b, a)
                # прямоугольник, повёрнутый вокруг центра
                cx, cy = it["x"], it["y"]
                w, h = it["w"], it["h"]
                ang = it["rot"]
                c, s = math.cos(ang), math.sin(ang)
                pts = [
                    (cx + (-w / 2) * c - (-h / 2) * s,
                     cy + (-w / 2) * s + (-h / 2) * c),
                    (cx + (w / 2) * c - (-h / 2) * s,
                     cy + (w / 2) * s + (-h / 2) * c),
                    (cx + (w / 2) * c - (h / 2) * s,
                     cy + (w / 2) * s + (h / 2) * c),
                    (cx + (-w / 2) * c - (h / 2) * s,
                     cy + (-w / 2) * s + (h / 2) * c),
                ]
                Line(points=pts, width=dp(4), close=True)
                # сплошная заливка через треугольники
                Triangle(points=[pts[0][0], pts[0][1],
                                 pts[1][0], pts[1][1],
                                 pts[2][0], pts[2][1]])
                Triangle(points=[pts[0][0], pts[0][1],
                                 pts[2][0], pts[2][1],
                                 pts[3][0], pts[3][1]])

    def _remove_me(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class GoldDust(Widget):
    """Парящие золотые пылинки."""
    def __init__(self, cx, cy, spread=dp(240), count=40, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._cx, self._cy = cx, cy
        self._spread = spread
        self._particles = []
        for _ in range(count):
            self._particles.append({
                "x": cx + random.uniform(-spread, spread),
                "y": cy + random.uniform(-spread, spread),
                "vx": random.uniform(-15, 15),
                "vy": random.uniform(10, 40),
                "size": random.uniform(1.5, 3.5),
                "phase": random.uniform(0, math.tau),
                "life": random.uniform(2.5, 4.5),
                "max_life": 4.5,
            })
        self._ev = Clock.schedule_interval(self._tick, 1 / 30)
        self._draw()

    def _tick(self, dt):
        alive = 0
        for p in self._particles:
            p["life"] -= dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] -= 8 * dt
            p["phase"] += dt * 3
            if p["life"] > 0:
                alive += 1
        self._draw()
        if alive == 0:
            self._remove_me()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            for p in self._particles:
                if p["life"] <= 0:
                    continue
                blink = 0.5 + 0.5 * math.sin(p["phase"])
                a = min(1.0, p["life"] / 1.5) * (0.35 + 0.65 * blink)
                # аура пылинки
                Color(1.0, 0.85, 0.4, a * 0.25)
                sz2 = p["size"] * 4
                Ellipse(pos=(p["x"] - sz2 / 2, p["y"] - sz2 / 2),
                        size=(sz2, sz2))
                # ядро
                Color(1.0, 0.92, 0.55, a)
                sz = p["size"] * (0.7 + 0.3 * blink)
                Ellipse(pos=(p["x"] - sz / 2, p["y"] - sz / 2),
                        size=(sz, sz))

    def _remove_me(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class SparklingStars(Widget):
    """Мерцающие звёзды — крестики-блики."""
    def __init__(self, cx, cy, spread=dp(260), count=18, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._stars = []
        for _ in range(count):
            self._stars.append({
                "x": cx + random.uniform(-spread, spread),
                "y": cy + random.uniform(-spread, spread),
                "size": random.uniform(3, 7),
                "phase": random.uniform(0, math.tau),
                "speed": random.uniform(1.5, 3.0),
                "life": random.uniform(2.0, 4.0),
            })
        self._ev = Clock.schedule_interval(self._tick, 1 / 30)
        self._draw()

    def _tick(self, dt):
        alive = 0
        for s in self._stars:
            s["life"] -= dt
            s["phase"] += dt * s["speed"]
            if s["life"] > 0:
                alive += 1
        self._draw()
        if alive == 0:
            self._remove_me()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            for s in self._stars:
                if s["life"] <= 0:
                    continue
                pulse = 0.5 + 0.5 * math.sin(s["phase"])
                a = min(1.0, s["life"] / 1.5) * (0.4 + 0.6 * pulse)
                sz = s["size"] * (0.5 + 0.5 * pulse)
                x, y = s["x"], s["y"]
                # горизонтальный и вертикальный лучи
                Color(1.0, 0.95, 0.7, a)
                Line(points=[x - sz * 1.5, y, x + sz * 1.5, y],
                     width=dp(1.5))
                Line(points=[x, y - sz * 1.5, x, y + sz * 1.5],
                     width=dp(1.5))
                # ядро
                Color(1, 1, 1, a)
                Ellipse(pos=(x - sz * 0.4, y - sz * 0.4),
                        size=(sz * 0.8, sz * 0.8))

    def _remove_me(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class ShockwaveRing(Widget):
    """Расходящееся кольцо-ударная волна."""
    def __init__(self, cx, cy, max_radius=dp(420), **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._cx, self._cy = cx, cy
        self._r = dp(10)
        self._alpha = 1.0
        self._draw()
        anim = Animation(_r=max_radius, _alpha=0.0, d=1.4, t="out_cubic")
        anim.bind(on_complete=lambda *_: self._remove_me())
        anim.start(self)
        self._ev = Clock.schedule_interval(self._tick, 1 / 60)

    def _tick(self, dt):
        self._draw()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            Color(1.0, 0.85, 0.40, self._alpha)
            Line(circle=(self._cx, self._cy, self._r), width=dp(5))
            Color(1.0, 0.95, 0.65, self._alpha * 0.5)
            Line(circle=(self._cx, self._cy, self._r * 1.15),
                 width=dp(3))
            Color(1.0, 1.0, 0.85, self._alpha * 0.3)
            Line(circle=(self._cx, self._cy, self._r * 0.82),
                 width=dp(2))

    def _remove_me(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class LightRays(Widget):
    """Volumetric god rays — вращающиеся радиальные лучи."""
    def __init__(self, cx, cy, radius=dp(400), count=14, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._cx, self._cy = cx, cy
        self._radius = radius
        self._count = count
        self._angle = 0.0
        self._fade = 1.0
        self._ev = None
        self._ev = Clock.schedule_interval(self._tick, 1 / 30)
        self._draw()

    def _tick(self, dt):
        self._angle += dt * 0.9
        self._fade = max(0.0, self._fade - dt * 0.35)
        self._draw()

    def _draw(self):
        self.canvas.clear()
        if self._fade <= 0.01:
            return
        with self.canvas:
            for i in range(self._count):
                a = self._angle + i * (math.tau / self._count)
                half = math.tau / self._count / 6
                # основной луч — узкий
                p1 = (self._cx + math.cos(a - half) * self._radius,
                      self._cy + math.sin(a - half) * self._radius)
                p2 = (self._cx + math.cos(a + half) * self._radius,
                      self._cy + math.sin(a + half) * self._radius)
                pulse = 0.5 + 0.5 * math.sin(a * 2 + self._angle * 3)
                alpha = (0.06 + 0.05 * pulse) * self._fade
                Color(1.0, 0.85, 0.45, alpha)
                Line(points=[self._cx, self._cy, p1[0], p1[1]],
                     width=dp(22), close=False)
                Color(1.0, 0.90, 0.55, alpha * 0.6)
                Line(points=[p1[0], p1[1], p2[0], p2[1]],
                     width=dp(18), close=True)
                Color(1.0, 0.95, 0.70, alpha * 0.4)
                Line(points=[p2[0], p2[1], self._cx, self._cy],
                     width=dp(22), close=False)
            # центральное ядро свечения
            Color(1.0, 0.90, 0.55, 0.25 * self._fade)
            Ellipse(pos=(self._cx - dp(40), self._cy - dp(40)),
                    size=(dp(80), dp(80)))
            Color(1.0, 0.95, 0.75, 0.4 * self._fade)
            Ellipse(pos=(self._cx - dp(22), self._cy - dp(22)),
                    size=(dp(44), dp(44)))

    def stop(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)

    def on_parent(self, inst, parent):
        if parent is None:
            self.stop()


class AnamorphicFlare(Widget):
    """Горизонтальный анаморфный блик (синий+золото)."""
    def __init__(self, cx, cy, width=dp(600), **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._cx, self._cy = cx, cy
        self._w = width
        self._alpha = 1.0
        self._draw()
        anim = Animation(_alpha=0.0, d=1.0, t="out_quad")
        anim.bind(on_complete=lambda *_: self._remove_me())
        anim.start(self)
        self._ev = Clock.schedule_interval(self._tick, 1 / 60)

    def _tick(self, dt):
        self._draw()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            # широкий синий блик
            Color(0.4, 0.6, 1.0, self._alpha * 0.25)
            Line(points=[self._cx - self._w / 2, self._cy,
                         self._cx + self._w / 2, self._cy],
                 width=dp(10))
            # узкий яркий
            Color(1.0, 0.95, 0.7, self._alpha * 0.8)
            Line(points=[self._cx - self._w / 2, self._cy,
                         self._cx + self._w / 2, self._cy],
                 width=dp(3))
            # горизонтальный «меч» — центр
            Color(1, 1, 1, self._alpha)
            Line(points=[self._cx - self._w * 0.35, self._cy,
                         self._cx + self._w * 0.35, self._cy],
                 width=dp(1.5))
            # центральное свечение
            Color(1.0, 0.95, 0.7, self._alpha * 0.5)
            Ellipse(pos=(self._cx - dp(28), self._cy - dp(28)),
                    size=(dp(56), dp(56)))

    def _remove_me(self):
        if self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None
        if self.parent:
            self.parent.remove_widget(self)


class ScreenFlash(Widget):
    """Вспышка экрана."""
    def __init__(self, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._alpha = 1.0
        self._draw()
        anim = Animation(_alpha=0.0, d=0.6, t="out_quad")
        anim.bind(on_complete=lambda *_: self._remove_me())
        anim.start(self)

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            Color(1.0, 0.92, 0.6, self._alpha * 0.55)
            Rectangle(pos=(0, 0), size=self.size)

    def _remove_me(self):
        if self.parent:
            self.parent.remove_widget(self)


# ═══════════════════════════════════════════════════
#  КОРОНА — 3D-подобная с орнаментом
# ═══════════════════════════════════════════════════

class Crown(Widget):
    """
    3D-подобная корона:
    - золотые градиенты
    - филигрань (декоративные завитушки)
    - камни с бликами (рубин, сапфир, изумруд)
    - многослойная аура
    - левитация (bobbing)
    - медленное вращение (tilt)
    """
    def __init__(self, size=dp(140), **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.size = (size * 1.5, size * 1.35)
        self._scale = 0.0
        self._glow = 0.0
        self._phase = 0.0
        self._tilt = 0.0
        self._bob_y = 0.0
        self._base_y = 0.0
        self._ev = None
        self.bind(pos=self._draw, size=self._draw)
        self._ev = Clock.schedule_interval(self._pulse, 1 / 30)

    def pop_in(self):
        # появление: масштаб с отскоком + свечение + левитация
        Animation(_scale=1.0, d=0.7, t="out_back").start(self)
        Animation(_glow=1.0, d=1.0).start(self)
        # левитация: бесконечное покачивание
        self._base_y = self.center_y
        anim = Animation(_bob_y=dp(8), d=1.4, t="in_out_sine")
        anim += Animation(_bob_y=-dp(8), d=1.4, t="in_out_sine")
        anim.repeat = True
        anim.start(self)

    def _pulse(self, dt):
        if self._scale > 0.3:
            self._phase += dt * 2.8
            self._tilt += dt * 0.15
            self._draw()

    def on_parent(self, inst, parent):
        if parent is None and self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None

    def _draw(self, *_):
        self.canvas.clear()
        if self._scale <= 0.01:
            return

        w = self.width * self._scale
        h = self.height * self._scale
        # левитация
        cx = self.center_x
        cy = self.center_y + self._bob_y * self._scale

        pulse = 0.55 + 0.45 * math.sin(self._phase)
        glow_strength = self._glow * pulse

        with self.canvas:
            # ─── 1. АУРА (4 слоя золотого ореола) ───
            for i, (sf, af) in enumerate([
                (1.55, 0.10), (1.35, 0.18),
                (1.18, 0.28), (1.05, 0.40),
            ]):
                aw, ah = w * sf, h * sf
                Color(1.0, 0.78 + 0.18 * (1 - i / 3), 0.35,
                      af * (0.4 + 0.6 * glow_strength))
                Ellipse(pos=(cx - aw / 2, cy - ah / 2), size=(aw, ah))

            # ─── 2. ВНЕШНЕЕ СВЕЧЕНИЕ КОРОНЫ ───
            cw = w * 0.62
            ch = h * 0.62
            ox = cx - cw / 2
            oy = cy - ch / 2

            for i, (sf, af) in enumerate([
                (1.10, 0.25), (1.05, 0.45),
            ]):
                Color(1.0, 0.85, 0.40, af * glow_strength)
                Ellipse(pos=(ox - cw * (sf - 1) / 2,
                             oy - ch * (sf - 1) / 2),
                        size=(cw * sf, ch * sf))

            # ─── 3. ОСНОВАНИЕ (градиент: 3 полосы) ───
            base_h = ch * 0.34
            bx = ox
            by = oy
            # нижняя — тёмно-золотая
            Color(0.70, 0.50, 0.10, 1)
            RoundedRectangle(pos=(bx, by), size=(cw, base_h),
                             radius=[ch * 0.06])
            # средняя — золото
            Color(1.00, 0.75, 0.25, 1)
            RoundedRectangle(pos=(bx, by + base_h * 0.30),
                             size=(cw, base_h * 0.55),
                             radius=[ch * 0.06])
            # верхняя — светлое золото
            Color(1.00, 0.92, 0.55, 1)
            RoundedRectangle(pos=(bx, by + base_h * 0.55),
                             size=(cw, base_h * 0.30),
                             radius=[ch * 0.06])
            # тонкая тёмная линия снизу
            Color(0.40, 0.25, 0.05, 1)
            Line(points=[bx, by, bx + cw, by], width=dp(1.2))

            # ─── 4. ЗУБЦЫ КОРОНЫ (5 пиков) ───
            p0 = (ox, oy + base_h)
            p1 = (ox + cw * 0.20, oy + ch * 0.72)
            p2 = (ox + cw * 0.50, oy + ch * 0.42)
            p3 = (ox + cw * 0.80, oy + ch * 0.72)
            p4 = (ox + cw, oy + base_h)
            # заливка зубцов градиентом
            Color(1.00, 0.78, 0.30, 1)
            Line(points=[p0[0], p0[1], p1[0], p1[1],
                         p2[0], p2[1], p3[0], p3[1],
                         p4[0], p4[1]], width=dp(2.5), close=False)
            # внутренние пики (филигрань)
            Color(1.00, 0.92, 0.55, 0.9)
            Line(points=[ox + cw * 0.08, oy + base_h,
                         ox + cw * 0.25, oy + ch * 0.60,
                         ox + cw * 0.42, oy + ch * 0.38,
                         ox + cw * 0.58, oy + ch * 0.38,
                         ox + cw * 0.75, oy + ch * 0.60,
                         ox + cw * 0.92, oy + base_h],
                 width=dp(2), close=False)

            # ─── 5. ФИЛИГРАНЬ (завитушки на основании) ───
            Color(1.00, 0.92, 0.55, 0.7)
            for j in range(5):
                fx = ox + cw * (0.10 + j * 0.20)
                fy = oy + base_h * 0.55
                Line(circle=(fx, fy, cw * 0.035), width=dp(1.2))

            # ─── 6. БЛИК НА ВЕРШИНЕ ЦЕНТРАЛЬНОГО ЗУБЦА ───
            Color(1, 1, 1, 0.9 * glow_strength)
            Ellipse(pos=(p2[0] - cw * 0.04, p2[1] - cw * 0.04),
                    size=(cw * 0.08, cw * 0.08))
            Color(1, 1, 1, 0.5 * glow_strength)
            Ellipse(pos=(p2[0] - cw * 0.06, p2[1] - cw * 0.06),
                    size=(cw * 0.12, cw * 0.12))

            # ─── 7. КАМНИ (бриллианты) ───
            # рубин на центральном зубце
            Color(1.0, 0.20, 0.35, 1)
            Ellipse(pos=(p2[0] - cw * 0.055, p2[1] + cw * 0.02),
                    size=(cw * 0.11, cw * 0.11))
            Color(1.0, 0.55, 0.65, 1)   # блик
            Ellipse(pos=(p2[0] - cw * 0.03, p2[1] + cw * 0.05),
                    size=(cw * 0.04, cw * 0.04))
            # сапфиры на боковых пиках
            for (px, py) in [p1, p3]:
                Color(0.30, 0.60, 1.0, 1)
                Ellipse(pos=(px - cw * 0.045, py + cw * 0.02),
                        size=(cw * 0.09, cw * 0.09))
                Color(0.75, 0.88, 1.0, 1)
                Ellipse(pos=(px - cw * 0.025, py + cw * 0.045),
                        size=(cw * 0.03, cw * 0.03))
            # изумруды между зубцами
            for j in range(4):
                ex = ox + cw * (0.15 + j * 0.233)
                ey = oy + base_h * 0.72
                Color(0.25, 0.95, 0.55, 1)
                Ellipse(pos=(ex - cw * 0.035, ey),
                        size=(cw * 0.07, cw * 0.07))
                Color(0.80, 1.0, 0.88, 1)
                Ellipse(pos=(ex - cw * 0.018, ey + cw * 0.02),
                        size=(cw * 0.025, cw * 0.025))
            # маленькие рубины по основанию
            for j in range(5):
                rx = ox + cw * (0.08 + j * 0.21)
                ry = oy + base_h * 0.18
                Color(1.0, 0.25, 0.35, 1)
                Ellipse(pos=(rx, ry), size=(cw * 0.05, cw * 0.05))

            # ─── 8. НЕОНОВЫЕ КОЛЬЦА ВОКРУГ КОРОНЫ ───
            ring1 = cw * 1.25
            Color(1.0, 0.85, 0.40, 0.30 * glow_strength)
            Line(circle=(cx, cy, ring1 / 2), width=dp(2.5))
            Color(1.0, 0.95, 0.65, 0.45 * glow_strength)
            Line(circle=(cx, cy, ring1 / 2.6), width=dp(1.5))
            Color(1.0, 0.75, 0.30, 0.22 * glow_strength)
            Line(circle=(cx, cy, ring1 / 3.4), width=dp(1))


# ═══════════════════════════════════════════════════
#  ДЖЕКПОТ-КАРТОЧКА · Ornate filigree frame
# ═══════════════════════════════════════════════════

class RoyalCard(BoxLayout):
    """
    Карточка для джекпота:
    - obsidian background
    - gold foil edges
    - ornate filigree frame (декоративные углы)
    - dynamic gradient border (пульсация)
    - inner glow
    - shimmer effect (бегущий блик)
    """
    def __init__(self, radius=dp(22), padding=dp(28), spacing=dp(12), **kw):
        super().__init__(**kw)
        self.padding = padding
        self.spacing = spacing
        self._radius = radius
        self._phase = 0.0
        self._shimmer_x = 0.0
        self._ev = None

        with self.canvas.before:
            # внешняя аура
            self._aura_c = Color(1.0, 0.80, 0.30, 0.10)
            self._aura_r = RoundedRectangle(radius=[radius + dp(12)])
            # тень
            self._sh_c = Color(0, 0, 0, 0.7)
            self._sh_r = RoundedRectangle(radius=[radius + dp(4)])
            # фон obsidian
            self._bg_c = Color(0.030, 0.032, 0.045, 1)
            self._bg_r = RoundedRectangle(radius=[radius])
            # внутреннее свечение
            self._ig_c = Color(1.0, 0.85, 0.4, 0.06)
            self._ig_r = RoundedRectangle(radius=[radius])
            # золотая рамка-фольга (двойная)
            self._foil_c = Color(*C_GOLD)
            self._foil_r = Line(width=dp(2.5),
                                rounded_rectangle=(0, 0, 0, 0, radius))
            self._foil_in_c = Color(*C_GOLD_GLOW)
            self._foil_in_r = Line(width=dp(1.0),
                                   rounded_rectangle=(0, 0, 0, 0,
                                                      radius - dp(4)))

        self.bind(pos=self._u, size=self._u)
        self._ev = Clock.schedule_interval(self._pulse, 1 / 30)

    def _u(self, *_):
        pad_aura = dp(14)
        self._aura_r.pos = (self.x - pad_aura, self.y - pad_aura)
        self._aura_r.size = (self.width + pad_aura * 2,
                             self.height + pad_aura * 2)
        sh = dp(5)
        self._sh_r.pos = (self.x - sh, self.y - sh - dp(4))
        self._sh_r.size = (self.width + sh * 2, self.height + sh * 2)
        self._bg_r.pos = self.pos
        self._bg_r.size = self.size
        self._ig_r.pos = (self.x + dp(3), self.y + dp(3))
        self._ig_r.size = (self.width - dp(6), self.height - dp(6))
        self._foil_r.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self._radius)
        self._foil_in_r.rounded_rectangle = (
            self.x + dp(5), self.y + dp(5),
            self.width - dp(10), self.height - dp(10),
            self._radius - dp(4))

    def _pulse(self, dt):
        self._phase += dt * 2.5
        # пульсация ауры
        a = 0.08 + 0.12 * math.sin(self._phase)
        self._aura_c.rgba = (1.0, 0.80, 0.30, a)
        # пульсация рамки
        f = 0.55 + 0.45 * math.sin(self._phase * 1.3)
        self._foil_c.rgba = (0.85 + 0.15 * f, 0.70 + 0.15 * f,
                             0.25 + 0.15 * f, 1.0)
        # блик фольги
        self._foil_in_c.rgba = (1.0, 0.92 + 0.06 * f,
                                0.55 + 0.15 * f, f * 0.8)

    def on_parent(self, inst, parent):
        if parent is None and self._ev:
            try:
                self._ev.cancel()
            except Exception:
                pass
            self._ev = None


class OrnateFrame(Widget):
    """Декоративная филигрань по углам карточки."""
    def __init__(self, target=None, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.pos = (0, 0)
        self.size = (Window.width, Window.height)
        self._target = target
        if target:
            target.bind(pos=self._sync, size=self._sync)
        self._sync()

    def _sync(self, *_):
        self._draw()

    def _draw(self):
        self.canvas.clear()
        if not self._target:
            return
        x = self._target.x
        y = self._target.y
        w = self._target.width
        h = self._target.height
        L = dp(26)
        off = dp(3)

        with self.canvas:
            Color(1.0, 0.85, 0.40, 0.85)
            # верхний левый угол
            Line(points=[x + off, y + h - off - L,
                         x + off, y + h - off,
                         x + off + L, y + h - off],
                 width=dp(2.5))
            # верхний правый
            Line(points=[x + w - off - L, y + h - off,
                         x + w - off, y + h - off,
                         x + w - off, y + h - off - L],
                 width=dp(2.5))
            # нижний левый
            Line(points=[x + off + L, y + off,
                         x + off, y + off,
                         x + off, y + off + L],
                 width=dp(2.5))
            # нижний правый
            Line(points=[x + w - off, y + off + L,
                         x + w - off, y + off,
                         x + w - off - L, y + off],
                 width=dp(2.5))
            # маленькие «ромбы» в углах
            for (cx, cy) in [(x + off + L * 0.5, y + h - off - L * 0.5),
                             (x + w - off - L * 0.5, y + h - off - L * 0.5),
                             (x + off + L * 0.5, y + off + L * 0.5),
                             (x + w - off - L * 0.5, y + off + L * 0.5)]:
                Color(1.0, 0.75, 0.30, 0.9)
                Line(points=[cx, cy - dp(4), cx + dp(4), cy,
                             cx, cy + dp(4), cx - dp(4), cy],
                     width=dp(1.5), close=True)


# ═══════════════════════════════════════════════════
#  ОВЕРЛЕЙ РОЗЫГРЫША
# ═══════════════════════════════════════════════════

class RevealOverlay(FloatLayout):
    """Полноэкранный оверлей с AAA-анимацией."""
    def __init__(self, results, jackpot_number, jackpot_winner,
                 total_paid_normal, on_finish=None, **kw):
        super().__init__(**kw)
        self.results = results
        self.jackpot_number = jackpot_number
        self.jackpot_winner = jackpot_winner
        self.total_paid_normal = total_paid_normal
        self.on_finish = on_finish

        self.opacity = 0
        self._tick_ev = None
        self._count_ev = None
        self._safety_ev = None
        self._auto_next_ev = None
        self._player_list = []
        self._player_idx = 0
        self._finished_player = False
        self._wins_val = 0
        self._sum_val = 0
        self._fx_events = []

        with self.canvas.before:
            self._bgc = Color(*C_OVERLAY)
            self._bgr = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._u, size=self._u)

        # 1. карточки (центр)
        self.center_box = BoxLayout(
            orientation="vertical",
            size_hint=(1, 1),
            padding=dp(22), spacing=dp(12))
        self.add_widget(self.center_box)

        # 2. эффекты
        self.fx_layer = FloatLayout(size_hint=(1, 1))
        self.fx_layer.pos = (0, 0)
        self.add_widget(self.fx_layer)

        # 3. кнопки
        self.ctrl_box = BoxLayout(
            orientation="horizontal",
            size_hint=(None, None),
            size=(dp(340), dp(58)),
            spacing=dp(10), opacity=0, disabled=True)
        self.btn_next = GoldButton(
            text="ДАЛЬШЕ  →", size_hint=(1, 1), font_size=sp(15))
        self.btn_next.bind(on_press=self._on_next_pressed)
        self.btn_skip = DarkButton(
            text="Пропустить", size_hint=(1, 1), font_size=sp(14))
        self.btn_skip.bind(on_press=self._on_skip_pressed)
        self.ctrl_box.add_widget(self.btn_skip)
        self.ctrl_box.add_widget(self.btn_next)
        self.add_widget(self.ctrl_box)

        self.bind(size=self._layout_controls)
        self._layout_controls()
        self.crown = None
        self.royal_card = None
        self.ornate = None

    def _u(self, *_):
        self._bgr.pos = self.pos
        self._bgr.size = self.size
        self._layout_controls()

    def _layout_controls(self, *_):
        if self.width <= 1 or self.height <= 1:
            return
        bw = self.ctrl_box.width or dp(340)
        self.ctrl_box.pos = ((self.width - bw) / 2, dp(24))

    # ─── кнопки ─────────────────────────────────────
    def _show_controls(self, label="ДАЛЬШЕ  →"):
        self._layout_controls()
        self.btn_next.text = label
        self.ctrl_box.disabled = False
        self.ctrl_box.opacity = 1

    def _hide_controls(self):
        self.ctrl_box.disabled = True
        self.ctrl_box.opacity = 0

    def _on_next_pressed(self, *_):
        self._cancel_auto()
        self._cancel_tick()
        self._hide_controls()
        self._player_idx += 1
        self._show_next_player()

    def _on_skip_pressed(self, *_):
        self._cancel_auto()
        self._cancel_tick()
        self._hide_controls()
        self._player_idx = len(self._player_list)
        self._phase_jackpot()

    def _cancel_auto(self):
        if self._auto_next_ev:
            try:
                self._auto_next_ev.cancel()
            except Exception:
                pass
            self._auto_next_ev = None

    def _cancel_tick(self):
        if self._tick_ev:
            try:
                self._tick_ev.cancel()
            except Exception:
                pass
            self._tick_ev = None

    # ─── запуск ─────────────────────────────────────
    def start(self):
        self._safety_ev = Clock.schedule_once(
            lambda *_: self._force_close(), 120)
        anim = Animation(opacity=1, d=0.35)
        anim.bind(on_complete=lambda *_: self._phase_counter())
        anim.start(self)

    # ─── фаза 1: счётчик ────────────────────────────
    def _phase_counter(self):
        self.center_box.clear_widgets()
        self.center_box.add_widget(BoxLayout())

        title = Label(
            text=spaced("ВЫБИРАЕМ 300 ЧИСЕЛ", 1),
            font_size=sp(20), bold=True, color=C_GOLD,
            size_hint_y=None, height=dp(60),
            halign="center", valign="middle")
        title.bind(size=lambda *_: setattr(title, "text_size", title.size))
        self.center_box.add_widget(title)

        self.counter_num = Label(
            text="0", font_size=sp(80), bold=True, color=C_TEXT,
            size_hint_y=None, height=dp(130),
            halign="center", valign="middle")
        self.counter_num.bind(size=lambda *_: setattr(
            self.counter_num, "text_size", self.counter_num.size))
        self.center_box.add_widget(self.counter_num)
        self.center_box.add_widget(BoxLayout())

        self._count_val = 0
        self._count_target = WINNING_COUNT
        self._count_ev = Clock.schedule_interval(self._tick_counter, 0.008)

    def _tick_counter(self, dt):
        step = max(1, (self._count_target - self._count_val) // 12)
        self._count_val = min(self._count_target,
                              self._count_val + step)
        self.counter_num.text = str(self._count_val)
        self.counter_num.font_size = sp(82)
        Animation(font_size=sp(80), d=0.08).start(self.counter_num)
        if self._count_val >= self._count_target:
            if self._count_ev:
                self._count_ev.cancel()
                self._count_ev = None
            Clock.schedule_once(
                lambda *_: self._phase_players(), 0.4)

    # ─── фаза 2: игроки ─────────────────────────────
    def _phase_players(self):
        self.center_box.clear_widgets()
        self.center_box.add_widget(BoxLayout())
        self.player_holder = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=min(dp(430), self.height * 0.55
                       if self.height > 1 else dp(430)),
            padding=dp(10), spacing=dp(10))
        self.center_box.add_widget(self.player_holder)
        self.center_box.add_widget(BoxLayout())

        self._player_list = list(self.results.items())
        self._player_idx = 0
        self._show_next_player()

    def _show_next_player(self):
        if self._player_idx >= len(self._player_list):
            Clock.schedule_once(lambda *_: self._phase_jackpot(), 0.3)
            return

        player, res = self._player_list[self._player_idx]
        self._finished_player = False
        self.player_holder.clear_widgets()
        self._hide_controls()

        is_jackpot = res["has_jackpot"]
        is_big_win = res["amount_normal"] > 300_000

        if is_jackpot:
            card = RoyalCard(size_hint_y=None,
                             height=min(dp(420), self.height * 0.52
                                        if self.height > 1 else dp(420)),
                             orientation="vertical")
        else:
            card = ObsidianPanel(
                size_hint_y=None,
                height=min(dp(380), self.height * 0.5
                           if self.height > 1 else dp(380)),
                bg=C_OBSIDIAN, border=C_BORDER_COOL,
                padding=dp(20), spacing=dp(10),
                orientation="vertical")
        card.opacity = 0
        card.scale = 0.88

        # корона — для джекпота
        crown_wrapper = None
        if is_jackpot:
            crown_wrapper = BoxLayout(
                orientation="horizontal",
                size_hint_y=None, height=dp(120))
            crown_wrapper.add_widget(BoxLayout())
            self.crown = Crown(size=dp(140))
            self.crown.center_y = dp(65)
            crown_wrapper.add_widget(self.crown)
            crown_wrapper.add_widget(BoxLayout())
            card.add_widget(crown_wrapper)

        # JACKPOT-баннер
        jp_banner = None
        if is_jackpot:
            jp_banner = Label(
                text=spaced("JACKPOT", 2),
                font_size=sp(34), bold=True, color=C_GOLD,
                size_hint_y=None, height=dp(50),
                halign="center", valign="middle", opacity=0)
            jp_banner.bind(size=lambda *_: setattr(
                jp_banner, "text_size", jp_banner.size))
            card.add_widget(jp_banner)

        # Имя
        name_lbl = Label(
            text=f"{player}", font_size=sp(24), bold=True,
            color=C_TEXT, size_hint_y=None, height=dp(54),
            halign="center", valign="middle")
        name_lbl.bind(size=lambda *_: setattr(
            name_lbl, "text_size", name_lbl.size))
        card.add_widget(name_lbl)

        # Обычные выигрыши
        wins_lbl = Label(
            text="Обычных выигрышей: 0",
            font_size=sp(14), color=C_TEXT_2,
            size_hint_y=None, height=dp(28),
            halign="center", valign="middle")
        wins_lbl.bind(size=lambda *_: setattr(
            wins_lbl, "text_size", wins_lbl.size))
        card.add_widget(wins_lbl)

        # Сумма
        sum_lbl = Label(
            text="0 ₽", font_size=sp(44), bold=True,
            color=C_TEXT, size_hint_y=None, height=dp(90),
            halign="center", valign="middle")
        sum_lbl.bind(size=lambda *_: setattr(
            sum_lbl, "text_size", sum_lbl.size))
        card.add_widget(sum_lbl)

        # ИТОГО
        total_lbl = Label(
            text="ИТОГО: 0 ₽",
            font_size=sp(18), bold=True, color=C_GREEN,
            size_hint_y=None, height=dp(40),
            halign="center", valign="middle", opacity=0)
        total_lbl.bind(size=lambda *_: setattr(
            total_lbl, "text_size", total_lbl.size))
        card.add_widget(total_lbl)

        self.player_holder.add_widget(card)

        # ornate frame поверх джекпот-карточки
        if is_jackpot:
            self.royal_card = card
            Clock.schedule_once(
                lambda *_: self._attach_ornate(card), 0.5)

        Anim = Animation(opacity=1, d=0.3) & Animation(scale=1.0, d=0.35)
        Anim.bind(on_complete=lambda *_: self._after_card_appear(
            card, wins_lbl, sum_lbl, jp_banner, total_lbl,
            res, is_jackpot, is_big_win))
        Anim.start(card)

    def _attach_ornate(self, card):
        self.ornate = OrnateFrame(target=card)
        self.fx_layer.add_widget(self.ornate)

    def _after_card_appear(self, card, wins_lbl, sum_lbl,
                            jp_banner, total_lbl, res,
                            is_jackpot, is_big_win):
        has_next = self._player_idx + 1 < len(self._player_list)
        self._show_controls("ДАЛЬШЕ  →" if has_next
                            else "К ДЖЕКПОТУ  →")

        if is_jackpot:
            # каскад эффектов
            Clock.schedule_once(
                lambda *_: self._show_crown(), 0.2)
            if jp_banner:
                Clock.schedule_once(
                    lambda *_: self._show_jackpot_banner(jp_banner), 0.5)
            Clock.schedule_once(
                lambda *_: self._launch_jackpot_spectacle(), 0.3)
        elif is_big_win:
            Clock.schedule_once(
                lambda *_: self._launch_fireworks_simple(), 0.5)

        Clock.schedule_once(
            lambda *_: self._animate_stats(
                wins_lbl, sum_lbl, total_lbl, res), 0.3)

    def _show_crown(self):
        if self.crown:
            self.crown.pop_in()

    def _show_jackpot_banner(self, lbl):
        Animation(opacity=1, d=0.25).start(lbl)
        a = Animation(font_size=sp(40), d=0.15)
        a += Animation(font_size=sp(34), d=0.15)
        a += Animation(font_size=sp(38), d=0.12)
        a += Animation(font_size=sp(34), d=0.12)
        a.start(lbl)

    # ─── AAA-эффекты джекпота ────────────────────────
    def _launch_jackpot_spectacle(self):
        """
        Полный каскад AAA-эффектов:
        - god rays (вращающиеся лучи)
        - anamorphic flare (горизонтальный блик)
        - shockwave rings (3 ударных кольца)
        - fireworks bursts (6 залпов)
        - confetti explosion (60 конфетти)
        - golden dust (40 пылинок)
        - sparkling stars (18 звёзд)
        - screen flash (вспышка)
        - camera shake (тряска)
        """
        cx, cy = self.width / 2, self.height / 2

        # вспышка экрана
        self.fx_layer.add_widget(ScreenFlash())

        # анаморфный блик
        self.fx_layer.add_widget(
            AnamorphicFlare(cx, cy, width=self.width * 0.85))

        # god rays — 3 слоя
        for delay, radius_f in [(0.0, 0.62), (0.4, 0.52), (0.9, 0.45)]:
            def _rays(*_, rf=radius_f):
                rays = LightRays(cx, cy,
                                 radius=max(self.width,
                                            self.height) * rf,
                                 count=14)
                self.fx_layer.add_widget(rays)
                # исчезнут через 3.5с
                ev = Clock.schedule_once(
                    lambda *_: rays.stop(), 3.5)
                self._fx_events.append(ev)
            ev = Clock.schedule_once(_rays, delay)
            self._fx_events.append(ev)

        # ударные волны — 3 кольца
        for delay, rf in [(0.0, 0.55), (0.25, 0.48), (0.5, 0.42)]:
            def _ring(*_, rf=rf):
                self.fx_layer.add_widget(ShockwaveRing(
                    cx, cy, max_radius=max(self.width,
                                           self.height) * rf))
            ev = Clock.schedule_once(_ring, delay)
            self._fx_events.append(ev)

        # парящие золотые пылинки
        dust = GoldDust(cx, cy,
                        spread=min(self.width, self.height) * 0.42,
                        count=40)
        self.fx_layer.add_widget(dust)

        # мерцающие звёзды
        stars = SparklingStars(cx, cy,
                                spread=min(self.width, self.height) * 0.45,
                                count=18)
        self.fx_layer.add_widget(stars)

        # конфетти
        self.fx_layer.add_widget(
            Confetti(cx, cy, count=60))

        # фейерверки — 6 залпов
        positions = [
            (0.25, 0.55), (0.75, 0.55), (0.50, 0.72),
            (0.30, 0.70), (0.70, 0.70), (0.50, 0.45),
        ]
        for i, (fx, fy) in enumerate(positions):
            def _fw(*_, fx=fx, fy=fy, idx=i):
                self.fx_layer.add_widget(FireworkBurst(
                    self.width * fx, self.height * fy,
                    count=140 if idx == 2 else 90,
                    bright=2.0 if idx == 2 else 1.6,
                    colors=[(1.0, 0.90, 0.45, 1), (1, 1, 1, 1),
                            (1.0, 0.80, 0.30, 1),
                            (1.0, 0.98, 0.75, 1)]))
            ev = Clock.schedule_once(_fw, 0.4 + i * 0.22)
            self._fx_events.append(ev)

        # тряска карточки
        if self.royal_card:
            Clock.schedule_once(
                lambda *_: self._shake(self.royal_card), 0.15)

    def _launch_fireworks_simple(self):
        cx = self.width * random.uniform(0.3, 0.7)
        cy = self.height * random.uniform(0.55, 0.8)
        self.fx_layer.add_widget(FireworkBurst(
            cx, cy, count=60, bright=1.2))
        Clock.schedule_once(
            lambda *_: self.fx_layer.add_widget(FireworkBurst(
                self.width * random.uniform(0.2, 0.8),
                self.height * random.uniform(0.55, 0.85),
                count=50, bright=1.0)), 0.35)

    def _shake(self, widget):
        ox, oy = widget.x, widget.y
        anim = Animation(x=ox + dp(4), d=0.05)
        anim += Animation(x=ox - dp(4), d=0.05)
        anim += Animation(x=ox + dp(3), d=0.04)
        anim += Animation(x=ox - dp(3), d=0.04)
        anim += Animation(x=ox + dp(2), d=0.04)
        anim += Animation(x=ox - dp(2), d=0.04)
        anim += Animation(x=ox, y=oy, d=0.05)
        anim.start(widget)

    # ─── счётчики ───────────────────────────────────
    def _animate_stats(self, wins_lbl, sum_lbl, total_lbl, res):
        target_sum = res["amount_normal"]
        target_wins = len(res["won"])
        jackpot_bonus = JACKPOT if res["has_jackpot"] else 0
        final_sum = target_sum + jackpot_bonus

        if final_sum == 0 and target_wins == 0:
            wins_lbl.text = "Обычных выигрышей: 0"
            sum_lbl.text = "0 ₽"
            Clock.schedule_once(
                lambda *_: self._finish_player(total_lbl, res), 0.15)
            return

        self._wins_val = 0
        self._sum_val = 0

        def tick_normal(*_):
            if self._finished_player:
                return
            self._wins_val = min(target_wins,
                                 self._wins_val + max(1, target_wins // 15))
            wins_lbl.text = f"Обычных выигрышей: {self._wins_val}"
            self._sum_val = int(
                self._sum_val + (target_sum - self._sum_val) * 0.18)
            if target_sum > 0 and self._sum_val >= target_sum - 1:
                self._sum_val = target_sum
            sum_lbl.text = f"{self._sum_val:,} ₽"
            if self._wins_val >= target_wins and \
                    self._sum_val >= target_sum:
                if self._tick_ev:
                    self._tick_ev.cancel()
                    self._tick_ev = None
                if jackpot_bonus > 0:
                    Clock.schedule_once(
                        lambda *_: self._animate_jackpot(
                            sum_lbl, total_lbl, res,
                            target_sum, jackpot_bonus), 0.3)
                else:
                    Clock.schedule_once(
                        lambda *_: self._finish_player(
                            total_lbl, res), 0.2)

        self._tick_ev = Clock.schedule_interval(tick_normal, 0.02)

    def _animate_jackpot(self, sum_lbl, total_lbl, res,
                          base_sum, jackpot_bonus):
        self._sum_val = base_sum
        elapsed = [0.0]
        duration = 1.1

        def tick_jp(dt):
            if self._finished_player:
                return
            elapsed[0] += dt
            t = min(1.0, elapsed[0] / duration)
            eased = 1 - (1 - t) ** 3
            self._sum_val = int(base_sum + jackpot_bonus * eased)
            sum_lbl.text = f"{self._sum_val:,} ₽"
            sum_lbl.font_size = sp(44 + 8 * (1 - abs(t - 0.5) * 2))
            if t >= 1.0:
                self._sum_val = base_sum + jackpot_bonus
                sum_lbl.text = f"{self._sum_val:,} ₽"
                sum_lbl.font_size = sp(44)
                if self._tick_ev:
                    self._tick_ev.cancel()
                    self._tick_ev = None
                Clock.schedule_once(
                    lambda *_: self._finish_player(total_lbl, res), 0.3)

        self._tick_ev = Clock.schedule_interval(tick_jp, 1 / 60)

    def _finish_player(self, total_lbl, res):
        if self._finished_player:
            return
        self._finished_player = True
        Animation(opacity=1, d=0.25).start(total_lbl)
        a = Animation(font_size=sp(22), d=0.12)
        a += Animation(font_size=sp(18), d=0.12)
        a.start(total_lbl)

        has_next = self._player_idx + 1 < len(self._player_list)
        self._show_controls("ДАЛЬШЕ  →" if has_next
                            else "К ДЖЕКПОТУ  →")
        delay = 7.5 if res["has_jackpot"] else 5.0
        self._auto_next_ev = Clock.schedule_once(
            lambda *_: self._auto_advance(), delay)

    def _auto_advance(self):
        self._auto_next_ev = None
        if self._player_idx < len(self._player_list):
            self._on_next_pressed()

    # ─── фаза 3: джекпот-финал ──────────────────────
    def _phase_jackpot(self):
        self._hide_controls()
        self.center_box.clear_widgets()
        self.center_box.add_widget(BoxLayout())

        has_winner = self.jackpot_winner is not None

        # убираем старый ornate
        if self.ornate and self.ornate.parent:
            self.ornate.parent.remove_widget(self.ornate)
            self.ornate = None

        if has_winner:
            jp = RoyalCard(
                size_hint_y=None,
                height=min(dp(300), self.height * 0.46
                           if self.height > 1 else dp(300)),
                orientation="vertical")
        else:
            jp = ObsidianPanel(
                size_hint_y=None,
                height=min(dp(300), self.height * 0.46
                           if self.height > 1 else dp(300)),
                bg=(0.06, 0.06, 0.08, 1),
                border=(0.35, 0.30, 0.20, 1),
                padding=dp(24), spacing=dp(10),
                orientation="vertical")
        jp.opacity = 0
        jp.scale = 0.9

        if has_winner:
            jp.add_widget(Label(
                text=spaced("ДЖЕКПОТ", 1),
                font_size=sp(20), bold=True, color=C_GOLD,
                size_hint_y=None, height=dp(40),
                halign="center", valign="middle"))
            jp.add_widget(Label(
                text=f"{JACKPOT:,} ₽",
                font_size=sp(48), bold=True, color=C_GOLD,
                size_hint_y=None, height=dp(90),
                halign="center", valign="middle"))
            jp.add_widget(Label(
                text=f"{self.jackpot_winner[0]}\n"
                     f"билет №{self.jackpot_winner[1]}",
                font_size=sp(16), color=C_TEXT,
                size_hint_y=None, height=dp(70),
                halign="center", valign="middle"))
        else:
            jp.add_widget(Label(
                text=spaced("ДЖЕКПОТ", 1),
                font_size=sp(18), bold=True,
                color=(0.55, 0.45, 0.30, 1),
                size_hint_y=None, height=dp(40),
                halign="center", valign="middle"))
            jp.add_widget(Label(
                text=f"{JACKPOT:,} ₽",
                font_size=sp(40), bold=True,
                color=(0.55, 0.50, 0.40, 1),
                size_hint_y=None, height=dp(80),
                halign="center", valign="middle"))
            jp.add_widget(Label(
                text=f"Билет №{self.jackpot_number}\n"
                     f"никому не достался",
                font_size=sp(15),
                color=(0.45, 0.45, 0.5, 1),
                size_hint_y=None, height=dp(80),
                halign="center", valign="middle"))

        self.center_box.add_widget(jp)
        self.center_box.add_widget(BoxLayout())

        Anim = Animation(opacity=1, d=0.35) & Animation(scale=1.0, d=0.45)
        Anim.bind(on_complete=lambda *_: self._phase_summary(jp))
        Anim.start(jp)

        if has_winner:
            Clock.schedule_once(
                lambda *_: self._attach_ornate(jp), 0.4)
            Clock.schedule_once(
                lambda *_: self._launch_jackpot_spectacle(), 0.4)
        else:
            Clock.schedule_once(
                lambda *_: self.fx_layer.add_widget(
                    GoldDust(self.width / 2, self.height / 2,
                             spread=dp(260), count=14)), 0.5)
            Clock.schedule_once(
                lambda *_: self._pulse_dim(jp), 0.3)

    def _pulse_dim(self, widget):
        orig = widget.scale
        anim = Animation(scale=orig * 1.02, d=0.8)
        anim += Animation(scale=orig, d=0.8)
        anim.repeat = True
        anim.start(widget)

    def _phase_summary(self, jp_card):
        has_winner = self.jackpot_winner is not None
        if has_winner:
            # пульсация суммы
            for ch in jp_card.children:
                if isinstance(ch, Label) and "₽" in ch.text:
                    a = Animation(font_size=sp(56), d=0.18)
                    a += Animation(font_size=sp(48), d=0.18)
                    a += Animation(font_size=sp(54), d=0.14)
                    a += Animation(font_size=sp(48), d=0.14)
                    a.start(ch)
                    break
            # повторный каскад (лёгкий)
            Clock.schedule_once(
                lambda *_: self.fx_layer.add_widget(
                    Confetti(self.width / 2, self.height * 0.7,
                             count=40)), 0.1)
            Clock.schedule_once(
                lambda *_: self.fx_layer.add_widget(FireworkBurst(
                    self.width * 0.5, self.height * 0.7,
                    count=100, bright=1.8,
                    colors=[(1, 0.9, 0.45, 1), (1, 1, 1, 1),
                            (1, 0.8, 0.3, 1)])), 0.3)
            Clock.schedule_once(
                lambda *_: self._shake(jp_card), 0.5)
        else:
            Clock.schedule_once(
                lambda *_: self.fx_layer.add_widget(
                    GoldDust(self.width / 2, self.height / 2,
                             spread=dp(260), count=10)), 0.2)

        self._show_controls("ГОТОВО  ✓")
        self._auto_next_ev = Clock.schedule_once(
            lambda *_: self._finish(), 6.0)

    # ─── завершение ────────────────────────────────
    def _force_close(self):
        self._cancel_all_events()
        self._clear_fx()
        if self.parent:
            self.parent.remove_widget(self)
        if self.on_finish:
            try:
                self.on_finish()
            except Exception as ex:
                print(f"[OVERLAY] on_finish error: {ex}")

    def _cancel_all_events(self):
        for attr in ("_tick_ev", "_count_ev", "_safety_ev", "_auto_next_ev"):
            ev = getattr(self, attr, None)
            if ev:
                try:
                    ev.cancel()
                except Exception:
                    pass
                setattr(self, attr, None)
        for ev in self._fx_events:
            try:
                ev.cancel()
            except Exception:
                pass
        self._fx_events = []

    def _clear_fx(self):
        # удаляем все дочерние эффекты
        try:
            for child in list(self.fx_layer.children):
                try:
                    self.fx_layer.remove_widget(child)
                except Exception:
                    pass
        except Exception:
            pass

    def _finish(self):
        self._cancel_all_events()
        if self.on_finish:
            self.on_finish()
        anim = Animation(opacity=0, d=0.4)
        anim.bind(on_complete=lambda *_: self._remove_me())
        anim.start(self)

    def _remove_me(self):
        self._clear_fx()
        if self.parent:
            self.parent.remove_widget(self)


# ═══════════════════════════════════════════════════
#  ЭКРАНЫ
# ═══════════════════════════════════════════════════

class NamesScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical",
                         padding=dp(18), spacing=dp(14))

        # заголовок
        head = BoxLayout(orientation="vertical",
                         size_hint_y=None, height=dp(96))
        head.add_widget(Label(
            text=spaced("LOTTERY", 2),
            font_size=sp(30), bold=True, color=C_GOLD,
            size_hint_y=None, height=dp(52)))
        head.add_widget(Label(
            text=spaced("PREMIUM EDITION", 2),
            font_size=sp(11), color=C_TEXT_2,
            size_hint_y=None, height=dp(30)))
        root.add_widget(head)

        # список
        list_card = ObsidianPanel(size_hint_y=1, padding=dp(12),
                                   spacing=dp(8))
        self.players_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(8))
        self.players_box.bind(minimum_height=self.players_box.setter("height"))
        scroll = ScrollView(bar_color=C_GOLD)
        scroll.add_widget(self.players_box)
        list_card.add_widget(scroll)
        root.add_widget(list_card)

        # ввод
        input_card = ObsidianPanel(size_hint_y=None, height=dp(136),
                                   spacing=dp(10))
        self.input = StyledInput(hint_text="Имя игрока",
                                 size_hint_y=None, height=dp(52))
        input_card.add_widget(self.input)
        btn_add = GoldButton(text="◆  ДОБАВИТЬ",
                             size_hint_y=None, height=dp(52))
        btn_add.bind(on_press=self.add_player)
        input_card.add_widget(btn_add)
        root.add_widget(input_card)

        # кнопка
        btn_next = GoldButton(text="ПРОДОЛЖИТЬ  →",
                              size_hint_y=None, height=dp(60),
                              font_size=sp(17))
        btn_next.bind(on_press=self.go_next)
        root.add_widget(btn_next)

        self.players = []
        self.add_widget(root)

    def on_pre_enter(self):
        app = App.get_running_app()
        if app.data and app.data.get("players"):
            self.players = list(app.data["players"].keys())
        else:
            self.players = []
        self.refresh_list()
        self.input.text = ""

    def add_player(self, *_):
        name = self.input.text.strip()
        if not name:
            return
        if name in self.players:
            toast("Такой игрок уже есть", "Ошибка", C_RED)
            return
        self.players.append(name)
        self.input.text = ""
        self.refresh_list()

    def remove_player(self, idx):
        if 0 <= idx < len(self.players):
            self.players.pop(idx)
            self.refresh_list()

    def refresh_list(self):
        self.players_box.clear_widgets()
        if not self.players:
            self.players_box.add_widget(
                Label(text="Пока никого...", color=C_MUTED,
                      font_size=sp(14), size_hint_y=None, height=dp(64)))
            return
        for i, p in enumerate(self.players):
            row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
            row.add_widget(Label(text=f"  ◆  {p}", color=C_TEXT,
                                 font_size=sp(16), halign="left",
                                 valign="middle"))
            btn_x = DarkButton(text="×", size_hint_x=None, width=dp(46))
            btn_x.bind(on_press=lambda *_, idx=i: self.remove_player(idx))
            row.add_widget(btn_x)
            card = ObsidianPanel(size_hint_y=None, height=dp(54),
                                 padding=dp(4), spacing=0,
                                 bg=C_OBSIDIAN_2,
                                 border=C_BORDER_COOL)
            card.add_widget(row)
            self.players_box.add_widget(card)

    def go_next(self, *_):
        if not self.players:
            toast("Добавьте хотя бы одного игрока", "Ошибка", C_RED)
            return
        app = App.get_running_app()
        existing = app.data.get("players", {}) if app.data else {}
        new_players = {p: existing.get(p, []) for p in self.players}
        ranges = (app.data.get("ranges") if app.data
                  else [dict(r) for r in DEFAULT_RANGES])
        app.data = {"players": new_players, "ranges": ranges}
        save_data(app.data)
        self.manager.current = "tickets"


class TicketsScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical",
                         padding=dp(18), spacing=dp(12))

        # верхняя строка
        top = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        btn_back = DarkButton(text="←", size_hint_x=None, width=dp(52))
        btn_back.bind(on_press=self.go_back)
        top.add_widget(btn_back)

        title_box = BoxLayout(orientation="vertical")
        self.title_label = Label(text="", font_size=sp(18), bold=True,
                                 color=C_TEXT, halign="left",
                                 valign="middle")
        self.subtitle = Label(text="", font_size=sp(12),
                              color=C_TEXT_2, halign="left",
                              valign="middle")
        title_box.add_widget(self.title_label)
        title_box.add_widget(self.subtitle)
        top.add_widget(title_box)

        btn_set = DarkButton(text="⚙", size_hint_x=None, width=dp(52))
        btn_set.bind(on_press=self.go_settings)
        top.add_widget(btn_set)
        root.add_widget(top)

        # прогресс
        self.progress = GoldProgress(size_hint_y=None, height=dp(8))
        root.add_widget(self.progress)

        # навигация
        nav = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.btn_prev = DarkButton(text="←  ПРЕДЫДУЩИЙ")
        self.btn_prev.bind(on_press=self.go_prev_player)
        self.btn_next = DarkButton(text="СЛЕДУЮЩИЙ  →")
        self.btn_next.bind(on_press=self.go_next_player)
        nav.add_widget(self.btn_prev)
        nav.add_widget(self.btn_next)
        root.add_widget(nav)

        # ввод
        input_card = ObsidianPanel(size_hint_y=None, height=dp(160),
                                   spacing=dp(10))
        self.input = StyledInput(
            hint_text="100 чисел через пробел (1 2 5 100 ...)",
            multiline=False, size_hint_y=None, height=dp(54))
        input_card.add_widget(self.input)

        row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
        btn_save = GoldButton(text="◆  СОХРАНИТЬ")
        btn_save.bind(on_press=self.save_tickets)
        btn_random = DarkButton(text="⚄  СЛУЧАЙНО 100")
        btn_random.bind(on_press=self.random_tickets)
        row.add_widget(btn_save)
        row.add_widget(btn_random)
        input_card.add_widget(row)
        root.add_widget(input_card)

        root.add_widget(BoxLayout())

        # кнопка
        btn_lottery = GoldButton(text="К ЛОТЕРЕЕ  →",
                                  size_hint_y=None, height=dp(60),
                                  font_size=sp(17))
        btn_lottery.bind(on_press=self.go_lottery)
        root.add_widget(btn_lottery)

        self.current_index = 0
        self.add_widget(root)

    def on_pre_enter(self):
        app = App.get_running_app()
        if not app.data:
            app.data = load_data() or {}
        if not app.data.get("players"):
            app.data["players"] = {}
        if not app.data.get("ranges"):
            app.data["ranges"] = [dict(r) for r in DEFAULT_RANGES]
        players = list(app.data["players"].keys())
        self.current_index = len(players)
        for i, p in enumerate(players):
            if len(app.data["players"][p]) < 100:
                self.current_index = i
                break
        self.input.disabled = False
        self.refresh()

    def refresh(self):
        app = App.get_running_app()
        players = list(app.data["players"].keys())
        total = len(players)

        if total == 0:
            self.title_label.text = "Нет игроков"
            self.subtitle.text = "Вернитесь на предыдущий экран"
            self.input.disabled = True
            self.progress.set_value(0)
            return

        if self.current_index >= total:
            done = sum(1 for t in app.data["players"].values()
                       if len(t) == 100)
            if done == total:
                self.title_label.text = "✓  ВСЕ ГОТОВЫ"
                self.subtitle.text = f"{total} из {total} заполнено"
            else:
                self.title_label.text = "ГОТОВО"
                self.subtitle.text = "Нажмите «К лотерее»"
            self.progress.set_value(1.0)
            self.input.disabled = True
            return

        name = players[self.current_index]
        cnt = len(app.data["players"][name])
        self.title_label.text = f"◆  {name}"
        self.subtitle.text = (f"{cnt} / 100 билетов   ·   "
                              f"игрок {self.current_index+1} из {total}")
        self.input.disabled = False
        self.progress.set_value(cnt / 100.0)

    def go_prev_player(self, *_):
        players = list(App.get_running_app().data["players"].keys())
        if self.current_index == len(players) and players:
            self.current_index = len(players) - 1
            self.refresh()
        elif self.current_index > 0:
            self.current_index -= 1
            self.refresh()

    def go_next_player(self, *_):
        players = list(App.get_running_app().data["players"].keys())
        if self.current_index < len(players) - 1:
            self.current_index += 1
            self.refresh()

    def save_tickets(self, *_):
        app = App.get_running_app()
        players = list(app.data["players"].keys())
        if self.current_index >= len(players):
            return
        name = players[self.current_index]

        try:
            nums = [int(x) for x in self.input.text.split()]
        except ValueError:
            toast("Введите числа через пробел", "Ошибка", C_RED)
            return
        if len(set(nums)) != len(nums):
            toast("Есть дубликаты", "Ошибка", C_RED)
            return
        if any(n < 1 or n > TOTAL_NUMBERS for n in nums):
            toast("Числа должны быть от 1 до 1000", "Ошибка", C_RED)
            return
        if len(nums) != 100:
            toast(f"Нужно ровно 100 чисел (сейчас {len(nums)})",
                  "Ошибка", C_RED)
            return
        for p, tickets in app.data["players"].items():
            if p != name and set(nums) & set(tickets):
                toast(f"Числа уже заняты игроком {p}", "Ошибка", C_RED)
                return

        app.data["players"][name] = sorted(nums)
        save_data(app.data)
        self.input.text = ""

        for i in range(self.current_index + 1, len(players)):
            if len(app.data["players"][players[i]]) < 100:
                self.current_index = i
                self.refresh()
                return
        self.current_index = len(players)
        self.refresh()

    def random_tickets(self, *_):
        app = App.get_running_app()
        players = list(app.data["players"].keys())
        if self.current_index >= len(players):
            return
        name = players[self.current_index]
        used = set()
        for p, t in app.data["players"].items():
            if p != name:
                used.update(t)
        free = [n for n in range(1, TOTAL_NUMBERS + 1) if n not in used]
        if len(free) < 100:
            toast("Недостаточно свободных билетов", "Ошибка", C_RED)
            return
        chosen = sorted(random.sample(free, 100))
        self.input.text = " ".join(map(str, chosen))

    def go_back(self, *_):
        self.manager.current = "names"

    def go_settings(self, *_):
        App.get_running_app().return_to_screen = "tickets"
        self.manager.current = "settings"

    def go_lottery(self, *_):
        app = App.get_running_app()
        for p, t in app.data["players"].items():
            if len(t) != 100:
                toast(f"У игрока {p} не 100 билетов ({len(t)})",
                      "Ошибка", C_RED)
                self.current_index = list(
                    app.data["players"].keys()).index(p)
                self.refresh()
                return
        self.manager.current = "lottery"


class SettingsScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical",
                         padding=dp(18), spacing=dp(12))

        top = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        btn_back = DarkButton(text="←", size_hint_x=None, width=dp(52))
        btn_back.bind(on_press=self.go_back)
        top.add_widget(btn_back)

        title_box = BoxLayout(orientation="vertical")
        title_box.add_widget(Label(text="⚙  ДИАПАЗОНЫ",
                                   font_size=sp(18), bold=True,
                                   color=C_TEXT, halign="left",
                                   valign="middle"))
        title_box.add_widget(Label(text="Приз за выигрышный билет",
                                   font_size=sp(12), color=C_TEXT_2,
                                   halign="left", valign="middle"))
        top.add_widget(title_box)
        root.add_widget(top)

        # бюджет
        self.budget_card = ObsidianPanel(
            size_hint_y=None, height=dp(96),
            padding=dp(14), spacing=dp(4), glow=True)
        self.sum_label = Label(text="", font_size=sp(14), bold=True,
                               color=C_TEXT, size_hint_y=None,
                               height=dp(26))
        self.diff_label = Label(text="", font_size=sp(12),
                                color=C_TEXT_2, size_hint_y=None,
                                height=dp(22))
        self.budget_card.add_widget(self.sum_label)
        self.budget_card.add_widget(self.diff_label)
        root.add_widget(self.budget_card)

        # таблица
        table_card = ObsidianPanel(padding=dp(10), spacing=dp(8))
        self.grid = GridLayout(cols=3, size_hint_y=None,
                               spacing=dp(8),
                               row_default_height=dp(50),
                               row_force_default=True)
        self.grid.bind(minimum_height=self.grid.setter("height"))

        for h in ["ОТ", "ДО", "ПРИЗ ₽"]:
            self.grid.add_widget(Label(
                text=spaced(h, 1), size_hint_y=None, height=dp(34),
                color=C_GOLD, font_size=sp(12), bold=True))

        self.inputs = []
        scroll = ScrollView(bar_color=C_GOLD)
        scroll.add_widget(self.grid)
        table_card.add_widget(scroll)
        root.add_widget(table_card)

        # кнопки
        bottom = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        btn_reset = DarkButton(text="↺  СБРОС")
        btn_reset.bind(on_press=self.reset_ranges)
        btn_save = GoldButton(text="◆  СОХРАНИТЬ")
        btn_save.bind(on_press=self.save_ranges)
        bottom.add_widget(btn_reset)
        bottom.add_widget(btn_save)
        root.add_widget(bottom)

        self.add_widget(root)

    def on_pre_enter(self):
        app = App.get_running_app()
        if not app.data:
            app.data = load_data() or {}
        if not app.data.get("ranges"):
            app.data["ranges"] = [dict(r) for r in DEFAULT_RANGES]
        self.build_rows()
        self.update_sum()

    def build_rows(self):
        while len(self.grid.children) > 3:
            self.grid.remove_widget(self.grid.children[0])
        self.inputs = []
        app = App.get_running_app()
        ranges = (app.data.get("ranges") if app.data
                  else [dict(r) for r in DEFAULT_RANGES])
        for r in ranges:
            tf = StyledInput(text=str(r["from"]), multiline=False,
                             size_hint_y=None, height=dp(46))
            tt = StyledInput(text=str(r["to"]), multiline=False,
                             size_hint_y=None, height=dp(46))
            tp = StyledInput(text=str(r["prize"]), multiline=False,
                             size_hint_y=None, height=dp(46))
            tp.bind(text=self.on_change)
            self.grid.add_widget(tf)
            self.grid.add_widget(tt)
            self.grid.add_widget(tp)
            self.inputs.append((tf, tt, tp))

    def on_change(self, *_):
        self.update_sum()

    def collect_ranges(self):
        ranges = []
        for tf, tt, tp in self.inputs:
            try:
                f = int(tf.text) if tf.text.strip() else 0
                t = int(tt.text) if tt.text.strip() else 0
                p = int(tp.text) if tp.text.strip() else 0
            except ValueError:
                continue
            if f > 0 and t >= f:
                ranges.append({"from": f, "to": t, "prize": p})
        return ranges

    def update_sum(self):
        ranges = self.collect_ranges()
        if not ranges:
            self.sum_label.text = "Введите корректные диапазоны"
            self.sum_label.color = C_MUTED
            self.diff_label.text = ""
            return

        expected = 0
        for r in ranges:
            size = max(0, r["to"] - r["from"] + 1)
            share = size / TOTAL_NUMBERS
            expected += share * NORMAL_WIN_COUNT * r["prize"]

        diff = expected - TICKETS_BUDGET
        self.sum_label.text = (f"Ожидание: {int(expected):,} ₽   ·   "
                               f"План: {TICKETS_BUDGET:,} ₽")
        if abs(diff) < 1000:
            self.diff_label.text = "✓  Совпадает с бюджетом"
            self.diff_label.color = C_GREEN
        elif diff > 0:
            self.diff_label.text = f"!  Перебор на {int(diff):,} ₽"
            self.diff_label.color = C_ORANGE
        else:
            self.diff_label.text = f"!  Недобор {int(-diff):,} ₽"
            self.diff_label.color = C_ORANGE
        self.sum_label.color = C_TEXT

    def save_ranges(self, *_):
        app = App.get_running_app()
        ranges = self.collect_ranges()
        if not ranges:
            toast("Нет корректных диапазонов", "Ошибка", C_RED)
            return
        app.data["ranges"] = ranges
        save_data(app.data)
        toast("Диапазоны сохранены", "Готово", C_GREEN)

    def reset_ranges(self, *_):
        app = App.get_running_app()
        app.data["ranges"] = [dict(r) for r in DEFAULT_RANGES]
        save_data(app.data)
        self.build_rows()
        self.update_sum()

    def go_back(self, *_):
        app = App.get_running_app()
        self.manager.current = getattr(app, "return_to_screen", "tickets")


class LotteryScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._overlay = None
        self._float = FloatLayout()
        root = BoxLayout(orientation="vertical",
                         padding=dp(18), spacing=dp(14))
        self._root = root
        self._float.add_widget(root)
        self.add_widget(self._float)

        top = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        btn_back = DarkButton(text="←", size_hint_x=None, width=dp(52))
        btn_back.bind(on_press=self.go_back)
        top.add_widget(btn_back)

        top.add_widget(Label(text=spaced("РОЗЫГРЫШ", 1),
                             font_size=sp(18), bold=True, color=C_TEXT,
                             halign="left", valign="middle"))

        btn_set = DarkButton(text="⚙", size_hint_x=None, width=dp(52))
        btn_set.bind(on_press=self.go_settings)
        top.add_widget(btn_set)
        root.add_widget(top)

        # главная кнопка
        self.draw_btn = GoldButton(
            text="▶  РАЗЫГРАТЬ ЛОТЕРЕЮ",
            size_hint_y=None, height=dp(88),
            font_size=sp(20), radius=dp(22))
        self.draw_btn.bind(on_press=self.run_lottery)
        root.add_widget(self.draw_btn)

        # результаты
        self.result_box = BoxLayout(orientation="vertical",
                                    size_hint_y=None, spacing=dp(12))
        self.result_box.bind(minimum_height=self.result_box.setter("height"))
        scroll = ScrollView(bar_color=C_GOLD)
        scroll.add_widget(self.result_box)
        root.add_widget(scroll)

        self.empty = ObsidianPanel(
            size_hint_y=None, height=dp(150),
            padding=dp(20), spacing=dp(10), glow=True)
        self.empty.add_widget(Label(
            text=spaced("ЖДЁМ РОЗЫГРЫША", 1),
            color=C_GOLD, font_size=sp(14), bold=True,
            halign="center", valign="middle"))
        self.empty.add_widget(Label(
            text="Нажмите кнопку выше",
            color=C_TEXT_2, font_size=sp(13),
            halign="center", valign="middle"))
        self.result_box.add_widget(self.empty)

    def on_pre_enter(self):
        app = App.get_running_app()
        if not app.data:
            app.data = load_data() or {}
        if not app.data.get("players"):
            app.data["players"] = {}
        if not app.data.get("ranges"):
            app.data["ranges"] = [dict(r) for r in DEFAULT_RANGES]

    def go_back(self, *_):
        self.manager.current = "tickets"

    def go_settings(self, *_):
        App.get_running_app().return_to_screen = "lottery"
        self.manager.current = "settings"

    def run_lottery(self, *_):
        if self._overlay is not None:
            return
        app = App.get_running_app()
        data = app.data

        if not data.get("players"):
            toast("Нет игроков", "Ошибка", C_RED)
            return
        for p, t in data["players"].items():
            if len(t) != 100:
                toast(f"У игрока {p} не 100 билетов", "Ошибка", C_RED)
                return
        if not data.get("ranges"):
            toast("Не заданы диапазоны", "Ошибка", C_RED)
            return

        ranges = data["ranges"]
        winning_all = set(random.sample(
            range(1, TOTAL_NUMBERS + 1), WINNING_COUNT))
        jackpot_number = random.choice(list(winning_all))
        normal_winning = winning_all - {jackpot_number}

        results = {}
        total_paid_normal = 0
        jackpot_winner = None

        for player, tickets in data["players"].items():
            won_normal = [t for t in tickets if t in normal_winning]
            amount_normal = sum(prize_for_number(t, ranges)
                                for t in won_normal)
            total_paid_normal += amount_normal
            has_jp = jackpot_number in tickets
            amount = amount_normal + (JACKPOT if has_jp else 0)
            if has_jp:
                jackpot_winner = (player, jackpot_number)
            results[player] = {
                "won": sorted(won_normal),
                "amount_normal": amount_normal,
                "amount": amount,
                "has_jackpot": has_jp,
            }

        data["last_result"] = {
            "winning_all": sorted(winning_all),
            "jackpot_number": jackpot_number,
            "normal_winning": sorted(normal_winning),
            "results": {k: v for k, v in results.items()},
            "total_paid_normal": total_paid_normal,
            "balance_ok": total_paid_normal == TICKETS_BUDGET,
            "jackpot_winner": jackpot_winner,
        }
        save_data(data)

        overlay = RevealOverlay(
            results=results,
            jackpot_number=jackpot_number,
            jackpot_winner=jackpot_winner,
            total_paid_normal=total_paid_normal,
            on_finish=self._show_final_report,
        )
        overlay.size_hint = (1, 1)
        overlay.pos = (0, 0)
        overlay.size = (Window.width, Window.height)
        self._overlay = overlay
        self._float.add_widget(overlay)
        overlay.start()

    def _show_final_report(self):
        self._overlay = None
        app = App.get_running_app()
        data = app.data
        lr = data.get("last_result")
        if not lr:
            return

        results = lr["results"]
        jackpot_winner = lr["jackpot_winner"]
        jackpot_number = lr["jackpot_number"]
        total_paid_normal = lr["total_paid_normal"]
        diff = total_paid_normal - TICKETS_BUDGET

        if diff == 0:
            balance_text = f"✓  Баланс: {total_paid_normal:,} ₽"
            balance_color = C_GREEN
        else:
            balance_text = (f"!  Обычные: {total_paid_normal:,} ₽  "
                            f"(план {TICKETS_BUDGET:,}, разница {diff:+,})")
            balance_color = C_ORANGE

        self.result_box.clear_widgets()

        # сводка
        summary = ObsidianPanel(
            size_hint_y=None, height=dp(130),
            padding=dp(14), spacing=dp(6), glow=True)
        summary.add_widget(Label(
            text=spaced("РЕЗУЛЬТАТЫ РОЗЫГРЫША", 1),
            color=C_GOLD, font_size=sp(11), bold=True,
            size_hint_y=None, height=dp(22)))
        summary.add_widget(Label(
            text=f"300 выигрышных   ·   джекпот №{jackpot_number}",
            color=C_TEXT, font_size=sp(14),
            size_hint_y=None, height=dp(26)))
        summary.add_widget(Label(
            text=balance_text, color=balance_color,
            font_size=sp(12), size_hint_y=None, height=dp(24)))
        self.result_box.add_widget(summary)

        # джекпот
        jp_card = ObsidianPanel(
            size_hint_y=None, height=dp(106),
            bg=(0.05, 0.04, 0.02, 1),
            border=C_GOLD, padding=dp(14),
            spacing=dp(4), glow=True)
        if jackpot_winner:
            jp_card.add_widget(Label(
                text=spaced(f"ДЖЕКПОТ  {JACKPOT:,} ₽", 1),
                color=C_GOLD, font_size=sp(16), bold=True,
                size_hint_y=None, height=dp(36)))
            jp_card.add_widget(Label(
                text=f"◆  {jackpot_winner[0]}   ·   "
                     f"билет №{jackpot_winner[1]}",
                color=C_TEXT, font_size=sp(14),
                size_hint_y=None, height=dp(28)))
        else:
            jp_card.add_widget(Label(
                text=spaced(f"ДЖЕКПОТ  {JACKPOT:,} ₽", 1),
                color=C_GOLD, font_size=sp(15), bold=True,
                size_hint_y=None, height=dp(36)))
            jp_card.add_widget(Label(
                text=f"Билет №{jackpot_number} никому не достался",
                color=C_TEXT_2, font_size=sp(13),
                size_hint_y=None, height=dp(28)))
        self.result_box.add_widget(jp_card)

        # игроки
        for player, res in results.items():
            h = dp(196) if res["has_jackpot"] else dp(160)
            border = C_GOLD if res["has_jackpot"] else C_BORDER_COOL
            c = ObsidianPanel(size_hint_y=None, height=h,
                              border=border, padding=dp(14),
                              spacing=dp(4),
                              glow=res["has_jackpot"])
            c.add_widget(Label(
                text=f"◆  {player}", color=C_TEXT,
                font_size=sp(16), bold=True, halign="left",
                size_hint_y=None, height=dp(32)))
            c.add_widget(Label(
                text=f"Обычных выигрышей: {len(res['won'])}",
                color=C_TEXT_2, font_size=sp(13), halign="left",
                size_hint_y=None, height=dp(22)))
            c.add_widget(Label(
                text=f"Сумма обычных: {res['amount_normal']:,} ₽",
                color=C_TEXT_2, font_size=sp(13), halign="left",
                size_hint_y=None, height=dp(22)))
            if res["has_jackpot"]:
                c.add_widget(Label(
                    text=f"♛ + ДЖЕКПОТ  {JACKPOT:,} ₽",
                    color=C_GOLD, font_size=sp(13), bold=True,
                    halign="left", size_hint_y=None, height=dp(24)))
            c.add_widget(Label(
                text=f"ИТОГО: {res['amount']:,} ₽",
                color=C_WHITE, font_size=sp(15), bold=True,
                halign="left", size_hint_y=None, height=dp(28)))
            self.result_box.add_widget(c)

        # футер
        footer = ObsidianPanel(
            size_hint_y=None, height=dp(70),
            bg=C_OBSIDIAN_2, padding=dp(12))
        footer.add_widget(Label(
            text=f"♛ Фонд {PRIZE_FUND:,} ₽  ·  "
                 f"билеты {TICKETS_BUDGET:,} + джекпот {JACKPOT:,}",
            color=C_MUTED, font_size=sp(12)))
        self.result_box.add_widget(footer)


# ═══════════════════════════════════════════════════
#  ПРИЛОЖЕНИЕ
# ═══════════════════════════════════════════════════

class LotteryApp(App):
    def build(self):
        Window.clearcolor = C_BG
        Window.softinput_mode = "below_target"

        self.data = None
        self.return_to_screen = "tickets"

        sm = ScreenManager(transition=SlideTransition(duration=0.18))
        sm.add_widget(NamesScreen(name="names"))
        sm.add_widget(TicketsScreen(name="tickets"))
        sm.add_widget(SettingsScreen(name="settings"))
        sm.add_widget(LotteryScreen(name="lottery"))

        existing = load_data()
        if (existing and isinstance(existing, dict)
                and existing.get("players")
                and isinstance(existing["players"], dict)
                and len(existing["players"]) > 0):
            self.data = existing
            self.data.setdefault(
                "ranges", [dict(r) for r in DEFAULT_RANGES])
            if all(len(t) == 100
                   for t in self.data["players"].values()):
                sm.current = "lottery"
            else:
                sm.current = "tickets"
        else:
            sm.current = "names"
        return sm


if __name__ == "__main__":
    LotteryApp().run()