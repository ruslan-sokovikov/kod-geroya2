import tkinter as tk
import random
import math
import json
import os
from dataclasses import dataclass

WIDTH, HEIGHT = 850, 520
FPS_MS = 16
GRAVITY = 0.8
MAX_FALL_SPEED = 15.0
MOVE_ACCEL = 1.25
FRICTION = 0.82
MAX_SPEED = 6.8
JUMP_FORCE = -14.8

PLAYER_W, PLAYER_H = 34, 48
ENEMY_W, ENEMY_H = 36, 36
BOSS_W, BOSS_H = 78, 88
COIN_SIZE = 20
FIREBALL_SIZE = 16
TOTAL_LEVELS = 10
SAVE_FILE = "kod_geroya_save_10.json"

LOCATIONS = [
    {
        "name": "1. Солнечная речка",
        "sky": "#5C94FC", "top": "#00A800", "body": "#C84C0C", "cloud": "#FFFFFF",
        "liquid": "#1E90FF", "liquid_top": "#87CEFA",
        "hazard_kind": "shark", "hazard_name": "Акула", "wind": 0.0, "ice": False
    },
    {
        "name": "2. Тропический пляж",
        "sky": "#48C9B0", "top": "#F4D03F", "body": "#D4AC0D", "cloud": "#FFFFFF",
        "liquid": "#00CED1", "liquid_top": "#E0FFFF",
        "hazard_kind": "crab_jump", "hazard_name": "Летучий скат", "wind": 0.0, "ice": False
    },
    {
        "name": "3. Знойная пустыня",
        "sky": "#F5B041", "top": "#E67E22", "body": "#A04000", "cloud": "#FDF2E9",
        "liquid": "#D35400", "liquid_top": "#F39C12",
        "hazard_kind": "sand_worm", "hazard_name": "Песчаный червь", "wind": -0.18, "ice": False
    },
    {
        "name": "4. Древние джунгли",
        "sky": "#1E8449", "top": "#2ECC71", "body": "#5D4037", "cloud": "#A9DFBF",
        "liquid": "#117A65", "liquid_top": "#48C9B0",
        "hazard_kind": "piranha", "hazard_name": "Пиранья", "wind": 0.0, "ice": False
    },
    {
        "name": "5. Замок Боузера (Босс)",
        "sky": "#2C0404", "top": "#7F8C8D", "body": "#2C3E50", "cloud": "#566573",
        "liquid": "#FF4500", "liquid_top": "#FFD700",
        "hazard_kind": "lava_pod", "hazard_name": "Огненный шар", "wind": 0.0, "ice": False
    },
    {
        "name": "6. Ядовитое болото",
        "sky": "#2E4053", "top": "#58D68D", "body": "#1B2631", "cloud": "#5D6D7E",
        "liquid": "#8E44AD", "liquid_top": "#D2B4DE",
        "hazard_kind": "slime", "hazard_name": "Болотный слизень", "wind": 0.0, "ice": False
    },
    {
        "name": "7. Ледяной каньон",
        "sky": "#AED6F1", "top": "#FFFFFF", "body": "#5DADE2", "cloud": "#EBF5FB",
        "liquid": "#2874A6", "liquid_top": "#AED6F1",
        "hazard_kind": "ice_fish", "hazard_name": "Ледяной нарвал", "wind": 0.0, "ice": True
    },
    {
        "name": "8. Небесные острова",
        "sky": "#85C1E9", "top": "#F7DC6F", "body": "#AF7AC5", "cloud": "#FFFFFF",
        "liquid": "#5DADE2", "liquid_top": "#FFFFFF",
        "hazard_kind": "sky_bird", "hazard_name": "Грозовой орёл", "wind": 0.22, "ice": False
    },
    {
        "name": "9. Жерло вулкана",
        "sky": "#4A0E0E", "top": "#C0392B", "body": "#1C2833", "cloud": "#78281F",
        "liquid": "#E74C3C", "liquid_top": "#F1C40F",
        "hazard_kind": "lava_pod", "hazard_name": "Лавовый дракончик", "wind": 0.0, "ice": False
    },
    {
        "name": "10. Тронный зал Императора",
        "sky": "#120303", "top": "#BDC3C7", "body": "#17202A", "cloud": "#424949",
        "liquid": "#FF2400", "liquid_top": "#FFFF00",
        "hazard_kind": "shark_fire", "hazard_name": "Огненная акула", "wind": 0.0, "ice": False
    },
]


@dataclass
class Enemy:
    x: float
    y: float
    start_x: float
    dist: float
    speed: float
    kind: str = "goomba"

    @property
    def rect(self):
        return (self.x, self.y, self.x + ENEMY_W, self.y + ENEMY_H)


@dataclass
class RiverHazard:
    x: float
    y: float
    base_y: float
    vy: float
    jump_force: float
    timer: int
    kind: str
    active: bool = False
    w: int = 38
    h: int = 44

    @property
    def rect(self):
        return (self.x + 4, self.y + 4, self.x + self.w - 4, self.y + self.h - 4)


@dataclass
class Boss:
    x: float
    y: float
    start_x: float
    dist: float
    vx: float
    vy: float = 0.0
    hp: int = 6
    max_hp: int = 6
    hurt_timer: int = 0
    attack_timer: int = 75
    is_final: bool = False

    @property
    def rect(self):
        return (self.x, self.y, self.x + BOSS_W, self.y + BOSS_H)


@dataclass
class Fireball:
    x: float
    y: float
    vx: float
    vy: float = 0.0
    from_player: bool = False

    @property
    def rect(self):
        return (self.x, self.y, self.x + FIREBALL_SIZE, self.y + FIREBALL_SIZE)


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: str
    life: int


class KodGeroya10:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("КОД ГЕРОЯ — Платформер на Python")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.canvas.pack()

        self.keys = set()
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)

        self.state = "MENU"
        self.status_message = ""
        self.status_timer = 0

        self.show_main_menu()
        self.game_loop()

    # --- СОХРАНЕНИЯ ---
    def read_save(self):
        if not os.path.exists(SAVE_FILE):
            return None
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def save_game(self, silent=False):
        data = {
            "level": self.level,
            "score": self.score,
            "lives": self.lives,
            "fire_power": self.fire_power
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            if not silent:
                self.notify("Игра сохранена!")
        except Exception:
            if not silent:
                self.notify("Ошибка сохранения!")

    def load_saved_game(self):
        data = self.read_save()
        if not data:
            return
        self.clear_ui_widgets()
        self.level = max(1, min(TOTAL_LEVELS, data.get("level", 1)))
        self.score = data.get("score", 0)
        self.lives = max(1, data.get("lives", 5))
        self.fire_power = bool(data.get("fire_power", False))
        self.load_level(self.level)
        self.state = "PLAYING"
        self.notify(f"Загружен уровень {self.level}")

    def notify(self, text: str):
        self.status_message = text
        self.status_timer = 110

    # --- МЕНЮ И ПАУЗА ---
    def clear_ui_widgets(self):
        self.canvas.delete("ui_widget")

    def show_main_menu(self):
        self.state = "MENU"
        self.keys.clear()
        self.clear_ui_widgets()
        self.canvas.delete("all")
        self.canvas.config(bg="#5C94FC")

        self.canvas.create_oval(90, 55, 210, 100, fill="white", outline="")
        self.canvas.create_oval(590, 80, 720, 130, fill="white", outline="")
        self.canvas.create_rectangle(0, 445, WIDTH, 460, fill="#00A800", outline="")
        self.canvas.create_rectangle(0, 460, WIDTH, HEIGHT, fill="#C84C0C", outline="")
        self.canvas.create_rectangle(250, 455, 600, HEIGHT, fill="#1E90FF", outline="")

        self.canvas.create_rectangle(135, 65, WIDTH - 135, 185, fill="#C84C0C", outline="#FFD700", width=4)
        self.canvas.create_text(WIDTH // 2, 108, text="КОД ГЕРОЯ", font=("Arial", 32, "bold"), fill="#FFD700")
        self.canvas.create_text(WIDTH // 2, 152, text="Платформер на Python", font=("Arial", 14, "bold"), fill="white")

        btn_new = tk.Button(
            self.root, text="▶  НОВАЯ ИГРА", font=("Arial", 14, "bold"),
            bg="#27AE60", fg="white", width=22, pady=8, relief="raised", bd=3, cursor="hand2",
            command=self.start_new_game
        )
        self.canvas.create_window(WIDTH // 2, 235, window=btn_new, tags="ui_widget")

        save_data = self.read_save()
        if save_data:
            lvl = save_data.get("level", 1)
            scr = save_data.get("score", 0)
            btn_cont = tk.Button(
                self.root, text=f"💾  ПРОДОЛЖИТЬ (Ур. {lvl}/10 | {scr} очк.)", font=("Arial", 13, "bold"),
                bg="#E67E22", fg="white", width=28, pady=8, relief="raised", bd=3, cursor="hand2",
                command=self.load_saved_game
            )
            self.canvas.create_window(WIDTH // 2, 295, window=btn_cont, tags="ui_widget")
        else:
            self.canvas.create_text(WIDTH // 2, 295, text="Нет сохранённой игры", font=("Arial", 12, "italic"), fill="#EBF5FB")

        btn_exit = tk.Button(
            self.root, text="✖  ВЫХОД", font=("Arial", 12, "bold"),
            bg="#C0392B", fg="white", width=18, pady=6, relief="raised", bd=3, cursor="hand2",
            command=self.root.destroy
        )
        self.canvas.create_window(WIDTH // 2, 355, window=btn_exit, tags="ui_widget")

        self.canvas.create_text(
            WIDTH // 2, 415,
            text="A/D или Стрелки — бег | Пробел/W — прыжок | F — огонь | ESC/P — пауза",
            font=("Arial", 11, "bold"), fill="white"
        )

    def toggle_pause(self):
        if self.game_over or self.win:
            return
        if self.state == "PLAYING":
            self.state = "PAUSED"
            self.keys.clear()
            self.show_pause_menu()
        elif self.state == "PAUSED":
            self.resume_game()

    def show_pause_menu(self):
        self.clear_ui_widgets()
        self.draw()

        self.canvas.create_rectangle(220, 115, WIDTH - 220, 405, fill="#1A1A2E", outline="#FFD700", width=3, tags="ui_widget")
        self.canvas.create_text(WIDTH // 2, 150, text="ПАУЗА", font=("Arial", 22, "bold"), fill="#FFD700", tags="ui_widget")

        btn_resume = tk.Button(
            self.root, text="▶  ПРОДОЛЖИТЬ", font=("Arial", 12, "bold"),
            bg="#27AE60", fg="white", width=22, pady=6, cursor="hand2",
            command=self.resume_game
        )
        self.canvas.create_window(WIDTH // 2, 205, window=btn_resume, tags="ui_widget")

        btn_save = tk.Button(
            self.root, text="💾  СОХРАНИТЬ ИГРУ", font=("Arial", 12, "bold"),
            bg="#2980B9", fg="white", width=22, pady=6, cursor="hand2",
            command=lambda: (self.save_game(), self.resume_game())
        )
        self.canvas.create_window(WIDTH // 2, 255, window=btn_save, tags="ui_widget")

        btn_restart = tk.Button(
            self.root, text="🔄  ЗАНОВО УРОВЕНЬ", font=("Arial", 12, "bold"),
            bg="#D35400", fg="white", width=22, pady=6, cursor="hand2",
            command=self.restart_current_level
        )
        self.canvas.create_window(WIDTH // 2, 305, window=btn_restart, tags="ui_widget")

        btn_menu = tk.Button(
            self.root, text="🏠  В ГЛАВНОЕ МЕНЮ", font=("Arial", 12, "bold"),
            bg="#C0392B", fg="white", width=22, pady=6, cursor="hand2",
            command=self.show_main_menu
        )
        self.canvas.create_window(WIDTH // 2, 355, window=btn_menu, tags="ui_widget")

    def resume_game(self):
        self.clear_ui_widgets()
        self.state = "PLAYING"

    def restart_current_level(self):
        self.clear_ui_widgets()
        self.load_level(self.level)
        self.state = "PLAYING"

    # --- ЗАГРУЗКА УРОВНЕЙ И ЛОКАЦИЙ ---
    def start_new_game(self):
        self.clear_ui_widgets()
        self.level = 1
        self.score = 0
        self.lives = 5
        self.fire_power = False
        self.load_level(self.level)
        self.save_game(silent=True)
        self.state = "PLAYING"

    def spawn_particles(self, x: float, y: float, color: str, count: int = 10):
        for _ in range(count):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-4.5, 4.5),
                vy=random.uniform(-6.0, -1.0),
                color=color,
                life=random.randint(15, 28)
            ))

    def load_level(self, level_num: int):
        rng = random.Random(level_num * 2026)

        # Каждый из 10 уровней имеет свою уникальную локацию
        self.loc = LOCATIONS[min(level_num - 1, len(LOCATIONS) - 1)]
        self.canvas.config(bg=self.loc["sky"])

        self.px, self.py = 80.0, 300.0
        self.vx, self.vy = 0.0, 0.0
        self.facing_right = True
        self.on_ground = False
        self.walk_frame = 0
        self.invuln_timer = 0
        self.shoot_cooldown = 0
        self.tick = 0
        self.coyote_timer = 0
        self.jump_buffer = 0

        self.game_over = False
        self.win = False
        self.fireballs = []
        self.particles = []
        self.platforms = []
        self.rivers = []        # Участки рек / лавы / болота
        self.river_hazards = [] # Выпрыгивающие акулы, пираньи, огненные шары
        self.coins = []
        self.enemies = []
        self.powerups = []
        self.boss = None

        is_boss_level = (level_num % 5 == 0)
        difficulty = 1.0 + (level_num / TOTAL_LEVELS) * 0.9

        # Стартовый берег
        self.platforms.append((0, 460, 440, HEIGHT))
        cur_x = 440

        segments = 9 + level_num // 2
        for i in range(segments):
            # Широкая река/опасная зона (в ней появляются акулы/рыбы, а над ней висят монетки!)
            river_w = rng.randint(135, min(210, 145 + level_num * 5))
            river_x1 = cur_x
            river_x2 = cur_x + river_w
            river_y = 472
            self.rivers.append((river_x1, river_y, river_x2, HEIGHT))

            # Монетки над рекой (именно до их высоты допрыгивает акула!)
            coin_arc_y = rng.randint(290, 340)
            mid_river = (river_x1 + river_x2) // 2
            self.coins.append((mid_river - 45, coin_arc_y + 20))
            self.coins.append((mid_river - 10, coin_arc_y))
            self.coins.append((mid_river + 25, coin_arc_y + 20))

            # Добавляем выпрыгивающего хищника только начиная со 2-го уровня
            if level_num > 1:
                jump_v = rng.uniform(-16.5, -19.5)  # Выпрыгивает ровно до уровня монеток!
                self.river_hazards.append(RiverHazard(
                    x=mid_river - 19,
                    y=HEIGHT + 20,
                    base_y=HEIGHT + 20,
                    vy=0.0,
                    jump_force=jump_v,
                    timer=rng.randint(35, 130),
                    kind=self.loc["hazard_kind"]
                ))

            # Если река очень широкая, ставим маленький островок-мостик посередине
            if river_w > 180:
                self.platforms.append((mid_river - 30, 415, mid_river + 30, 433))

            cur_x = river_x2

            # Следующий берег / платформа
            plat_w = rng.randint(180, 340)
            plat_y = rng.randint(350, 460) if i % 2 == 1 else 460
            self.platforms.append((cur_x, plat_y, cur_x + plat_w, HEIGHT if plat_y == 460 else plat_y + 26))

            # Верхняя платформа с бонусом или монетами
            if rng.random() < 0.55:
                high_w = rng.randint(110, 165)
                high_x = cur_x + (plat_w - high_w) // 2
                high_y = plat_y - rng.randint(105, 125)
                self.platforms.append((high_x, high_y, high_x + high_w, high_y + 24))

                if rng.random() < 0.28 and not self.fire_power:
                    self.powerups.append((high_x + high_w // 2 - 12, high_y - 26))
                else:
                    for c_off in range(25, high_w - 25, 35):
                        self.coins.append((high_x + c_off, high_y - 35))

            # Враги на берегу
            if plat_w >= 200:
                e_roll = rng.random()
                if e_roll < 0.45:
                    kind = "goomba"
                elif e_roll < 0.80 or level_num < 3:
                    kind = "koopa"
                else:
                    kind = "spiky"

                speed = rng.uniform(1.8, 2.8) * difficulty
                dist = plat_w - ENEMY_W - 20
                self.enemies.append(Enemy(cur_x + 10, plat_y - ENEMY_H, cur_x + 10, dist, speed, kind))

            cur_x += plat_w

        # Финишная зона или арена босса
        cur_x += 90
        self.rivers.append((cur_x - 90, 472, cur_x, HEIGHT))

        if is_boss_level:
            arena_w = 820
            self.platforms.append((cur_x, 460, cur_x + arena_w, HEIGHT))
            self.platforms.append((cur_x + 110, 330, cur_x + 280, 354))
            self.platforms.append((cur_x + 500, 330, cur_x + 670, 354))

            is_final = (level_num == TOTAL_LEVELS)
            boss_hp = 6 if not is_final else 10
            boss_speed = 2.8 if not is_final else 3.8
            self.boss = Boss(
                x=cur_x + 560,
                y=460 - BOSS_H,
                start_x=cur_x + 60,
                dist=arena_w - BOSS_W - 140,
                vx=-boss_speed,
                hp=boss_hp,
                max_hp=boss_hp,
                is_final=is_final
            )
            self.goal_x = cur_x + arena_w - 70
        else:
            self.platforms.append((cur_x, 460, cur_x + 360, HEIGHT))
            self.goal_x = cur_x + 250

        self.clouds = [(x, rng.randint(45, 135), rng.uniform(0.8, 1.3)) for x in range(120, self.goal_x + 400, 330)]

    def key_down(self, event):
        key = event.keysym.lower()

        if key in ("escape", "p") and self.state in ("PLAYING", "PAUSED"):
            self.toggle_pause()
            return

        if self.state != "PLAYING":
            return

        self.keys.add(key)

        if key in ("space", "up", "w"):
            self.jump_buffer = 6

        if key in ("f", "shift_l", "control_l") and self.fire_power and self.shoot_cooldown == 0:
            if not self.game_over and not self.win:
                self.shoot_cooldown = 22
                fb_vx = 9.5 if self.facing_right else -9.5
                fb_x = self.px + PLAYER_W if self.facing_right else self.px - FIREBALL_SIZE
                self.fireballs.append(Fireball(fb_x, self.py + 18, fb_vx, vy=2.0, from_player=True))

        if key == "n" and not self.game_over and not self.win:
            if self.level < TOTAL_LEVELS:
                self.level += 1
                self.load_level(self.level)
                self.save_game(silent=True)

        if key == "r" and (self.game_over or self.win):
            self.start_new_game()

        if key == "m" and (self.game_over or self.win):
            self.show_main_menu()

    def key_up(self, event):
        key = event.keysym.lower()
        self.keys.discard(key)

        if self.state == "PLAYING" and key in ("space", "up", "w") and self.vy < -4.0:
            self.vy *= 0.55

    @staticmethod
    def overlap(a, b) -> bool:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1

    def get_player_rect(self):
        return (self.px, self.py, self.px + PLAYER_W, self.py + PLAYER_H)

    def hurt_player(self):
        if self.invuln_timer > 0:
            return
        self.spawn_particles(self.px + PLAYER_W / 2, self.py + PLAYER_H / 2, "#FF5555", 14)
        if self.fire_power:
            self.fire_power = False
            self.invuln_timer = 75
            self.vy = -9.0
            return

        self.lives -= 1
        self.invuln_timer = 80
        self.vy = -10.0
        if self.lives <= 0:
            self.game_over = True

    def update(self):
        if self.status_timer > 0:
            self.status_timer -= 1

        if self.state != "PLAYING" or self.game_over or self.win:
            return

        self.tick += 1
        if self.invuln_timer > 0:
            self.invuln_timer -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Движение игрока + особенности локации (ветер или лёд)
        move_dir = 0
        if "left" in self.keys or "a" in self.keys:
            move_dir -= 1
            self.facing_right = False
        if "right" in self.keys or "d" in self.keys:
            move_dir += 1
            self.facing_right = True

        accel = MOVE_ACCEL * (0.55 if self.loc["ice"] else 1.0)
        friction = 0.95 if self.loc["ice"] else FRICTION

        if move_dir != 0:
            self.vx += move_dir * accel
            self.vx = max(-MAX_SPEED, min(MAX_SPEED, self.vx))
            self.walk_frame += 1
        else:
            self.vx *= friction
            if abs(self.vx) < 0.15:
                self.vx = 0.0
                self.walk_frame = 0

        # Ветер в пустыне или на небесных островах
        if self.loc["wind"] != 0.0:
            self.vx += self.loc["wind"]
            self.vx = max(-MAX_SPEED, min(MAX_SPEED, self.vx))

        if self.on_ground:
            self.coyote_timer = 6
        else:
            self.coyote_timer = max(0, self.coyote_timer - 1)

        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        if self.jump_buffer > 0 and self.coyote_timer > 0:
            self.vy = JUMP_FORCE
            self.on_ground = False
            self.coyote_timer = 0
            self.jump_buffer = 0

        self.px += self.vx
        if self.px < 0:
            self.px = 0.0
            self.vx = 0.0

        p_box = self.get_player_rect()
        for plat in self.platforms:
            if self.overlap(p_box, plat):
                px1, py1, px2, py2 = plat
                if self.vx > 0:
                    self.px = px1 - PLAYER_W
                elif self.vx < 0:
                    self.px = px2
                self.vx = 0.0

        self.vy = min(MAX_FALL_SPEED, self.vy + GRAVITY)
        self.py += self.vy
        self.on_ground = False

        p_box = self.get_player_rect()
        for plat in self.platforms:
            if self.overlap(p_box, plat):
                px1, py1, px2, py2 = plat
                if self.vy > 0:
                    self.py = py1 - PLAYER_H
                    self.vy = 0.0
                    self.on_ground = True
                elif self.vy < 0:
                    self.py = py2
                    self.vy = 0.0

        # Обновление выпрыгивающих из реки акул и монстров
        p_box = self.get_player_rect()
        for hz in self.river_hazards:
            if not hz.active:
                # Активируем таймер, когда игрок находится недалеко от реки
                if abs(self.px - hz.x) < 550:
                    hz.timer -= 1
                    if hz.timer <= 0:
                        hz.active = True
                        hz.y = 475
                        hz.vy = hz.jump_force
                        # Брызги воды при выпрыгивании акулы!
                        self.spawn_particles(hz.x + hz.w // 2, 472, self.loc["liquid_top"], 10)
            else:
                hz.y += hz.vy
                hz.vy += GRAVITY * 0.72  # Плавная дуга прыжка до уровня монет и обратно
                if hz.y > hz.base_y:
                    hz.active = False
                    hz.y = hz.base_y
                    hz.vy = 0.0
                    hz.timer = random.randint(65, 145)
                    self.spawn_particles(hz.x + hz.w // 2, 472, self.loc["liquid_top"], 8)

                if self.overlap(p_box, hz.rect):
                    self.hurt_player()

        # Монеты и бонусы
        for coin in self.coins[:]:
            cx, cy = coin
            c_box = (cx, cy, cx + COIN_SIZE, cy + COIN_SIZE)
            if self.overlap(p_box, c_box):
                self.coins.remove(coin)
                self.score += 10
                self.spawn_particles(cx + 10, cy + 10, "#FFD700", 6)

        for pu in self.powerups[:]:
            pux, puy = pu
            pu_box = (pux, puy, pux + 24, puy + 24)
            if self.overlap(p_box, pu_box):
                self.powerups.remove(pu)
                self.fire_power = True
                self.score += 100
                self.spawn_particles(pux + 12, puy + 12, "#FF6600", 14)

        # Обычные враги
        for enemy in self.enemies[:]:
            enemy.x += enemy.speed
            if enemy.x > enemy.start_x + enemy.dist or enemy.x < enemy.start_x:
                enemy.speed *= -1

            if self.overlap(p_box, enemy.rect):
                stomped = self.vy > 0 and (self.py + PLAYER_H - self.vy) <= enemy.y + 15
                if stomped and enemy.kind != "spiky":
                    self.enemies.remove(enemy)
                    self.vy = -10.5
                    self.score += 50
                    self.spawn_particles(enemy.x + 18, enemy.y + 18, "#FFFFFF", 10)
                else:
                    self.hurt_player()

        # Босс
        if self.boss and self.boss.hp > 0:
            b = self.boss
            if b.hurt_timer > 0:
                b.hurt_timer -= 1

            b.x += b.vx
            if b.x > b.start_x + b.dist or b.x < b.start_x:
                b.vx *= -1

            b.vy += GRAVITY
            b.y += b.vy
            if b.y >= 460 - BOSS_H:
                b.y = 460 - BOSS_H
                b.vy = 0.0

            if abs(self.px - b.x) < 750:
                b.attack_timer -= 1
                if b.attack_timer <= 0:
                    b.attack_timer = max(55, 95 - self.level * 2)
                    b.vy = -13.5
                    fb_dir = -6.5 if self.px < b.x else 6.5
                    self.fireballs.append(Fireball(b.x + BOSS_W / 2, b.y + 28, fb_dir, 0.0, False))
                    if b.is_final:
                        self.fireballs.append(Fireball(b.x + BOSS_W / 2, b.y + 15, fb_dir * 0.9, -3.5, False))

            if self.overlap(p_box, b.rect):
                stomped = self.vy > 0 and (self.py + PLAYER_H - self.vy) <= b.y + 24
                if stomped and b.hurt_timer == 0:
                    b.hp -= 1
                    b.hurt_timer = 32
                    self.vy = -13.0
                    self.score += 150
                    self.spawn_particles(b.x + BOSS_W / 2, b.y + 10, "#FFAA00", 16)
                    if b.hp <= 0:
                        self.score += 1000
                        self.spawn_particles(b.x + BOSS_W / 2, b.y + BOSS_H / 2, "#FF4500", 35)
                elif b.hurt_timer == 0:
                    self.hurt_player()

        # Огненные шары
        for fb in self.fireballs[:]:
            fb.x += fb.vx
            fb.y += fb.vy
            if fb.from_player:
                fb.vy += 0.35
                for plat in self.platforms:
                    if self.overlap(fb.rect, plat):
                        fb.vy = -5.5

            if fb.x < 0 or fb.x > self.goal_x + 500 or fb.y > HEIGHT:
                self.fireballs.remove(fb)
                continue

            if fb.from_player:
                hit = False
                for enemy in self.enemies[:]:
                    if self.overlap(fb.rect, enemy.rect):
                        self.enemies.remove(enemy)
                        self.score += 50
                        self.spawn_particles(enemy.x + 18, enemy.y + 18, "#FF6600", 10)
                        hit = True
                        break
                if not hit and self.boss and self.boss.hp > 0 and self.overlap(fb.rect, self.boss.rect):
                    if self.boss.hurt_timer == 0:
                        self.boss.hp -= 1
                        self.boss.hurt_timer = 20
                        self.score += 100
                        self.spawn_particles(fb.x, fb.y, "#FF6600", 12)
                        if self.boss.hp <= 0:
                            self.score += 1000
                    hit = True
                if hit and fb in self.fireballs:
                    self.fireballs.remove(fb)
            else:
                if self.overlap(p_box, fb.rect):
                    self.fireballs.remove(fb)
                    self.hurt_player()

        # Частицы
        for pt in self.particles[:]:
            pt.x += pt.vx
            pt.y += pt.vy
            pt.vy += 0.25
            pt.life -= 1
            if pt.life <= 0:
                self.particles.remove(pt)

        # Падение в реку/пропасть
        if self.py > HEIGHT - 28:
            self.spawn_particles(self.px + PLAYER_W / 2, 472, self.loc["liquid_top"], 16)
            self.lives -= 1
            self.fire_power = False
            if self.lives <= 0:
                self.game_over = True
            else:
                self.load_level(self.level)

        # Переход на следующий уровень
        boss_alive = self.boss is not None and self.boss.hp > 0
        if not boss_alive and self.px + PLAYER_W >= self.goal_x:
            if self.level < TOTAL_LEVELS:
                self.level += 1
                self.score += 250
                if self.level == 6:
                    self.lives = min(7, self.lives + 1)
                self.load_level(self.level)
                self.save_game(silent=True)
                self.notify(f"Локация: {self.loc['name']} (Сохранено)")
            else:
                self.win = True

    # --- ОТРИСОВКА ---
    def draw_clouds(self, cam: float):
        parallax_cam = cam * 0.45
        for cx, cy, scale in self.clouds:
            x = cx - parallax_cam
            if x < -150 or x > WIDTH + 150:
                continue
            w, h = 84 * scale, 32 * scale
            c = self.loc["cloud"]
            self.canvas.create_oval(x, cy, x + w, cy + h, fill=c, outline="")
            self.canvas.create_oval(x + w * 0.2, cy - h * 0.4, x + w * 0.8, cy + h * 0.6, fill=c, outline="")

    def draw_river_hazard(self, hz: RiverHazard, cam: float):
        if not hz.active:
            # Лёгкая рябь / плавник на воде перед прыжком
            if hz.timer < 35 and abs(self.px - hz.x) < 550:
                rx = hz.x - cam + hz.w // 2
                self.canvas.create_polygon(rx - 8, 472, rx, 458, rx + 8, 472, fill="#34495E", outline="white")
            return

        x1, y1 = hz.x - cam, hz.y
        x2, y2 = x1 + hz.w, y1 + hz.h
        cx = (x1 + x2) / 2
        going_up = hz.vy < 0

        if hz.kind in ("shark", "shark_fire", "ice_fish"):
            body_col = "#FF4500" if hz.kind == "shark_fire" else ("#5DADE2" if hz.kind == "ice_fish" else "#5D6D7E")
            belly_col = "#FFD700" if hz.kind == "shark_fire" else "#ECF0F1"
            if going_up:
                # Акула летит вверх пастью к монеткам!
                self.canvas.create_polygon(cx, y1, x1 + 2, y2 - 8, x2 - 2, y2 - 8, fill=body_col, outline="#1C2833", width=2)
                self.canvas.create_polygon(cx, y1 + 8, x1 + 9, y2 - 8, x2 - 9, y2 - 8, fill=belly_col, outline="")
                # Зубы
                self.canvas.create_polygon(x1 + 10, y1 + 16, x1 + 14, y1 + 23, x1 + 18, y1 + 16, fill="white")
                self.canvas.create_polygon(x2 - 18, y1 + 16, x2 - 14, y1 + 23, x2 - 10, y1 + 16, fill="white")
                # Глаза
                self.canvas.create_oval(x1 + 9, y1 + 12, x1 + 14, y1 + 17, fill="black")
                self.canvas.create_oval(x2 - 14, y1 + 12, x2 - 9, y1 + 17, fill="black")
            else:
                # Акула ныряет вниз
                self.canvas.create_polygon(cx, y2, x1 + 2, y1 + 8, x2 - 2, y1 + 8, fill=body_col, outline="#1C2833", width=2)
                self.canvas.create_polygon(x1 + 8, y1 + 8, cx, y1, x2 - 8, y1 + 8, fill=body_col)
        elif hz.kind in ("lava_pod", "slime"):
            col = "#FF4500" if hz.kind == "lava_pod" else "#9B59B6"
            core = "#FFFF00" if hz.kind == "lava_pod" else "#58D68D"
            self.canvas.create_oval(x1 + 2, y1 + 2, x2 - 2, y2 - 2, fill=col, outline=core, width=2)
            self.canvas.create_oval(x1 + 10, y1 + 10, x2 - 10, y2 - 10, fill=core, outline="")
        else:
            # Пиранья / летучий скат / червь
            self.canvas.create_oval(x1 + 2, y1 + 4, x2 - 2, y2 - 4, fill="#E74C3C", outline="#78281F", width=2)
            self.canvas.create_oval(x1 + 9, y1 + 10, x1 + 16, y1 + 17, fill="white")
            self.canvas.create_oval(x2 - 16, y1 + 10, x2 - 9, y1 + 17, fill="white")
            self.canvas.create_oval(x1 + 11, y1 + 12, x1 + 14, y1 + 15, fill="black")
            self.canvas.create_oval(x2 - 14, y1 + 12, x2 - 11, y1 + 15, fill="black")

    def draw_player(self, cam: float):
        if self.invuln_timer > 0 and (self.invuln_timer // 4) % 2 == 0:
            return

        x1, y1 = self.px - cam, self.py
        x2, y2 = x1 + PLAYER_W, y1 + PLAYER_H
        d = 1 if self.facing_right else -1

        hat_shirt = "#FFFFFF" if self.fire_power else "#E52521"
        overalls = "#E52521" if self.fire_power else "#0044CC"

        step = 4 if (self.walk_frame // 4) % 2 == 1 and self.on_ground else 0
        self.canvas.create_rectangle(x1 + 3 - step, y2 - 8, x1 + 15 - step, y2, fill="#5C2C06", outline="")
        self.canvas.create_rectangle(x2 - 15 + step, y2 - 8, x2 - 3 + step, y2, fill="#5C2C06", outline="")

        self.canvas.create_rectangle(x1 + 4, y1 + 18, x2 - 4, y2 - 6, fill=overalls, outline="")
        self.canvas.create_rectangle(x1 + 2, y1 + 18, x2 - 2, y1 + 28, fill=hat_shirt, outline="")
        self.canvas.create_oval(x1 + 9, y1 + 28, x1 + 13, y1 + 32, fill="#FFD700", outline="")
        self.canvas.create_oval(x2 - 13, y1 + 28, x2 - 9, y1 + 32, fill="#FFD700", outline="")

        self.canvas.create_oval(x1 + 4, y1 + 4, x2 - 4, y1 + 20, fill="#FFCC99", outline="")
        self.canvas.create_rectangle(x1 + 4, y1, x2 - 4, y1 + 7, fill=hat_shirt, outline="")
        visor_x1 = x1 + 12 if d == 1 else x1 - 2
        visor_x2 = x2 + 2 if d == 1 else x2 - 12
        self.canvas.create_rectangle(visor_x1, y1 + 5, visor_x2, y1 + 8, fill="#B21814", outline="")

        eye_x = x2 - 11 if d == 1 else x1 + 8
        self.canvas.create_oval(eye_x, y1 + 8, eye_x + 3, y1 + 12, fill="black", outline="")
        nose_x = x2 - 5 if d == 1 else x1 - 1
        self.canvas.create_oval(nose_x, y1 + 11, nose_x + 6, y1 + 15, fill="#FFB07C", outline="")
        stache_x = x2 - 12 if d == 1 else x1 + 2
        self.canvas.create_rectangle(stache_x, y1 + 15, stache_x + 10, y1 + 18, fill="#3B1E08", outline="")

    def draw_enemy(self, enemy: Enemy, cam: float):
        x1, y1 = enemy.x - cam, enemy.y
        if x1 < -50 or x1 > WIDTH + 50:
            return
        x2, y2 = x1 + ENEMY_W, y1 + ENEMY_H

        if enemy.kind == "goomba":
            self.canvas.create_rectangle(x1 + 10, y1 + 20, x2 - 10, y2 - 4, fill="#F5CBA7", outline="")
            self.canvas.create_oval(x1 + 2, y1 + 4, x2 - 2, y1 + 24, fill="#8B4513", outline="#4A2300", width=2)
            self.canvas.create_oval(x1 + 4, y2 - 8, x1 + 16, y2, fill="black", outline="")
            self.canvas.create_oval(x2 - 16, y2 - 8, x2 - 4, y2, fill="black", outline="")
        elif enemy.kind == "koopa":
            self.canvas.create_oval(x1 + 2, y1 + 8, x2 - 2, y2 - 4, fill="#27AE60", outline="#145A32", width=2)
            self.canvas.create_oval(x1 + 6, y2 - 8, x1 + 16, y2, fill="#F39C12", outline="")
            self.canvas.create_oval(x2 - 16, y2 - 8, x2 - 6, y2, fill="#F39C12", outline="")
        else:
            self.canvas.create_oval(x1 + 2, y1 + 10, x2 - 2, y2 - 2, fill="#C0392B", outline="#641E16", width=2)
            for sx in (x1 + 6, x1 + 15, x1 + 24):
                self.canvas.create_polygon(sx, y1 + 12, sx + 4, y1 + 1, sx + 8, y1 + 12, fill="white", outline="gray")

        self.canvas.create_oval(x1 + 8, y1 + 13, x1 + 15, y1 + 20, fill="white", outline="")
        self.canvas.create_oval(x2 - 15, y1 + 13, x2 - 8, y1 + 20, fill="white", outline="")
        self.canvas.create_oval(x1 + 10, y1 + 15, x1 + 13, y1 + 18, fill="black", outline="")
        self.canvas.create_oval(x2 - 13, y1 + 15, x2 - 10, y1 + 18, fill="black", outline="")

    def draw_boss(self, cam: float):
        if not self.boss or self.boss.hp <= 0:
            return
        b = self.boss
        if b.hurt_timer > 0 and (b.hurt_timer // 3) % 2 == 0:
            return

        x1, y1 = b.x - cam, b.y
        x2, y2 = x1 + BOSS_W, y1 + BOSS_H

        shell_color = "#1C2833" if b.is_final else "#1E8449"
        body_color = "#E74C3C" if b.is_final else "#F39C12"

        self.canvas.create_oval(x1 + 15, y1 + 12, x2 + 4, y2 - 8, fill=shell_color, outline="#FFD700", width=3)
        for sy in (y1 + 20, y1 + 42, y1 + 64):
            self.canvas.create_polygon(x2, sy, x2 + 13, sy + 6, x2, sy + 12, fill="white", outline="gray")

        self.canvas.create_oval(x1 + 4, y1 + 18, x2 - 10, y2 - 4, fill=body_color, outline="#78281F", width=2)
        self.canvas.create_rectangle(x1 + 8, y1 + 34, x1 + 28, y2 - 10, fill="#F9E79F", outline="")

        self.canvas.create_oval(x1, y1 + 4, x1 + 38, y1 + 38, fill="#27AE60", outline="#145A32", width=2)
        self.canvas.create_polygon(x1 + 16, y1 + 6, x1 + 25, y1 - 10, x1 + 32, y1 + 8, fill="#E74C3C", outline="")
        self.canvas.create_polygon(x1 + 8, y1 + 8, x1 + 1, y1 - 8, x1 + 15, y1 + 6, fill="white", outline="gray")

        self.canvas.create_oval(x1 + 6, y1 + 14, x1 + 15, y1 + 23, fill="#FF0000", outline="black")
        self.canvas.create_polygon(x1 + 4, y1 + 27, x1 + 8, y1 + 35, x1 + 12, y1 + 27, fill="white")

        bar_w = 90
        hp_ratio = max(0.0, b.hp / b.max_hp)
        self.canvas.create_rectangle(x1 - 6, y1 - 24, x1 - 6 + bar_w, y1 - 13, fill="#222222", outline="white")
        self.canvas.create_rectangle(x1 - 6, y1 - 24, x1 - 6 + bar_w * hp_ratio, y1 - 13, fill="#E74C3C", outline="")

    def draw(self):
        self.canvas.delete("all")
        cam = max(0.0, self.px - WIDTH // 3)

        self.draw_clouds(cam)

        # Выпрыгивающие акулы / хищники (рисуем до воды, чтобы красиво выныривали)
        for hz in self.river_hazards:
            if hz.x + hz.w >= cam and hz.x <= cam + WIDTH:
                self.draw_river_hazard(hz, cam)

        # Реки / лава / болото с анимацией волн
        wave_shift = math.sin(self.tick * 0.12) * 3
        for rx1, ry1, rx2, ry2 in self.rivers:
            if rx2 < cam or rx1 > cam + WIDTH:
                continue
            self.canvas.create_rectangle(rx1 - cam, ry1 + wave_shift, rx2 - cam, ry2, fill=self.loc["liquid"], outline="")
            self.canvas.create_rectangle(rx1 - cam, ry1 + wave_shift, rx2 - cam, ry1 + wave_shift + 6, fill=self.loc["liquid_top"], outline="")

        # Платформы и берега
        for x1, y1, x2, y2 in self.platforms:
            if x2 < cam or x1 > cam + WIDTH:
                continue
            self.canvas.create_rectangle(x1 - cam, y1, x2 - cam, y1 + 12, fill=self.loc["top"], outline="")
            self.canvas.create_rectangle(x1 - cam, y1 + 12, x2 - cam, y2, fill=self.loc["body"], outline="")

        # Монеты
        pulse = math.sin(self.tick * 0.15) * 2
        for cx, cy in self.coins:
            if cx < cam - 30 or cx > cam + WIDTH + 30:
                continue
            self.canvas.create_oval(
                cx - cam + pulse, cy, cx + COIN_SIZE - cam - pulse, cy + COIN_SIZE,
                fill="#FFD700", outline="#B8860B", width=2
            )

        # Огненные цветки
        for px, py in self.powerups:
            self.canvas.create_rectangle(px + 10 - cam, py + 12, px + 14 - cam, py + 24, fill="#2ECC71", outline="")
            self.canvas.create_oval(px + 2 - cam, py, px + 22 - cam, py + 15, fill="#FF4500", outline="#FFD700", width=2)

        for enemy in self.enemies:
            self.draw_enemy(enemy, cam)
        self.draw_boss(cam)

        for fb in self.fireballs:
            color = "#00FFFF" if fb.from_player else "#FF4500"
            self.canvas.create_oval(
                fb.x - cam, fb.y, fb.x + FIREBALL_SIZE - cam, fb.y + FIREBALL_SIZE,
                fill=color, outline="#FFD700", width=2
            )

        for pt in self.particles:
            self.canvas.create_oval(pt.x - cam - 3, pt.y - 3, pt.x - cam + 3, pt.y + 3, fill=pt.color, outline="")

        # Финишный флаг
        boss_alive = self.boss is not None and self.boss.hp > 0
        flag_color = "#555555" if boss_alive else "#E52521"
        self.canvas.create_rectangle(self.goal_x - cam, 320, self.goal_x + 10 - cam, 460, fill="white", outline="gray")
        self.canvas.create_oval(self.goal_x - 3 - cam, 310, self.goal_x + 13 - cam, 325, fill="#FFD700", outline="")
        self.canvas.create_polygon(
            self.goal_x + 10 - cam, 325,
            self.goal_x + 65 - cam, 345,
            self.goal_x + 10 - cam, 365,
            fill=flag_color
        )

        self.draw_player(cam)

        # Верхняя панель (HUD)
        hearts = "❤️" * self.lives
        fire_tag = " | 🔥 ОГОНЬ (F)" if self.fire_power else ""
        hud_left = f"Ур: {self.level}/{TOTAL_LEVELS} — {self.loc['name']} | Очки: {self.score} | {hearts}{fire_tag}"
        self.canvas.create_rectangle(0, 0, WIDTH, 42, fill="#000000", stipple="gray50", outline="")
        self.canvas.create_text(14, 21, anchor="w", text=hud_left, font=("Arial", 11, "bold"), fill="white")
        self.canvas.create_text(WIDTH - 14, 21, anchor="e", text="[ESC] Меню", font=("Arial", 11, "bold"), fill="#FFD700")

        if self.status_timer > 0:
            self.canvas.create_text(WIDTH - 14, 58, anchor="e", text=f"💾 {self.status_message}", font=("Arial", 11, "bold"), fill="#55FF55")

        if boss_alive and self.px > self.boss.start_x - 300:
            boss_title = "ФИНАЛЬНЫЙ ИМПЕРАТОР БОУЗЕР!" if self.boss.is_final else "БОСС ЗАМКА (УРОВЕНЬ 5)!"
            self.canvas.create_text(
                WIDTH // 2, 65,
                text=f"{boss_title} Прыгай на голову или стреляй (F)!",
                font=("Arial", 14, "bold"), fill="#FFD700"
            )

        if self.game_over or self.win:
            self.canvas.create_rectangle(140, 175, WIDTH - 140, 345, fill="#111111", stipple="gray75", outline="white", width=2)
            title = "ИГРА ОКОНЧЕНА!" if self.game_over else f"ВСЕ 10 ЛОКАЦИЙ ПРОЙДЕНЫ! Счёт: {self.score}"
            color = "#FF5555" if self.game_over else "#55FF55"
            self.canvas.create_text(WIDTH // 2, 225, text=title, font=("Arial", 19, "bold"), fill=color)
            self.canvas.create_text(WIDTH // 2, 275, text="Нажмите R — начать заново", font=("Arial", 13), fill="white")
            self.canvas.create_text(WIDTH // 2, 310, text="Нажмите M — выйти в главное меню", font=("Arial", 13), fill="#FFD700")

    def game_loop(self):
        if self.state == "PLAYING":
            self.update()
            self.draw()
        self.root.after(FPS_MS, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = KodGeroya10(root)
    root.mainloop()
