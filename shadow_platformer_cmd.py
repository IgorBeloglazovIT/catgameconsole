import ctypes
import math
import os
import random
import sys
import time
try:
    import msvcrt
    HAS_MSVCRT = True
except ImportError:
    HAS_MSVCRT = False



def init_windows_console():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if os.name == "nt":
        os.system("chcp 65001 > nul")
        os.system("title КОТ «ТЕНЬ»: Ночные улицы и Крыши [Крупный масштаб HD]")
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def restore_console():
    try:
        sys.stdout.write("\033[0m\033[?25h\n")
        sys.stdout.flush()
    except Exception:
        pass

def fg_rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def bg_rgb(r, g, b):
    return f"\033[48;2;{r};{g};{b}m"

RESET = "\033[0m"
BOLD = "\033[1m"
PALETTE = {

    "night_bg": bg_rgb(5, 7, 14),
    "shadow_bg": bg_rgb(16, 10, 34),
    "lantern_bg": bg_rgb(38, 30, 12),
    "roof_bg": bg_rgb(18, 26, 40),

    "moon_fg": fg_rgb(235, 248, 255),
    "moon_beam": fg_rgb(110, 205, 255),
    "star_fg": fg_rgb(150, 195, 240),
    "pipe_fg": fg_rgb(95, 145, 190),
    "wire_fg": fg_rgb(115, 225, 255),
    "spark_fg": fg_rgb(255, 250, 110),
    "lantern_fg": fg_rgb(255, 210, 75),
    "puddle_fg": fg_rgb(85, 215, 255),
    "splash_fg": fg_rgb(215, 250, 255),
    "shadow_fg": fg_rgb(135, 105, 220),
    "trash_fg": fg_rgb(155, 175, 190),
    "ac_fg": fg_rgb(130, 175, 210),
    "wasp_nest_fg": fg_rgb(255, 190, 45),
    "wasp_fg": fg_rgb(255, 240, 40),

    "cat_suit": fg_rgb(85, 130, 185),
    "cat_body_bg": bg_rgb(14, 20, 36),
    "cat_eyes": fg_rgb(255, 255, 255),
    "cat_crescent": fg_rgb(255, 255, 255),
    "cat_cape_white": fg_rgb(255, 255, 255),
    "cat_scarf": fg_rgb(140, 195, 245),
    "cat_chain": fg_rgb(220, 240, 255),
    "cat_stealth": fg_rgb(180, 145, 255),
    "slash_fg": fg_rgb(175, 248, 255),


    "rat_fg": fg_rgb(255, 145, 120),
    "needle_fg": fg_rgb(255, 80, 80),
    "pigeon_fg": fg_rgb(190, 225, 255),
    "sparrow_fg": fg_rgb(255, 215, 100),
    "dog_fg": fg_rgb(255, 175, 80),
    "catcher_fg": fg_rgb(255, 130, 60),
    "raccoon_fg": fg_rgb(205, 170, 255),
    "stray_fg": fg_rgb(255, 150, 205),
    "baron_fg": fg_rgb(255, 225, 60),
    "shield_fg": fg_rgb(175, 215, 240),
    "danger_fg": fg_rgb(255, 75, 75),
    "heal_fg": fg_rgb(90, 250, 155),
}




TARGET_FPS = 60
FRAME_TIME = 1.0 / TARGET_FPS
BASE_DT = 0.25
MAX_FRAME_DT = 0.05
SPEED_MULTIPLIER = 1.2
MAX_K = 4.0


BORDER_H = "═" * 108
SPACE_ROW = " " * 108
BORDER_V = "║"


VIEW_W = 108
VIEW_H = 25
WORLD_W = 180
GROUND_Y = 22






def create_shadow_hero(name, suit_style, difficulty):
    """Создаёт словарь состояния главного героя — чёрного кота «Тень»."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Имя героя не может быть пустым.")
    if suit_style not in ("claws", "whip", "phantom"):
        raise ValueError(f"Неизвестный стиль костюма: {suit_style}")
    if difficulty not in ("easy", "normal", "hard"):
        raise ValueError(f"Неизвестный уровень сложности: {difficulty}")

    diff_hp_mult = {"easy": 1.3, "normal": 1.0, "hard": 0.85}[difficulty]
    styles = {
        "claws": {
            "style_title": "Серебряный Коготь",
            "max_hp": int(125 * diff_hp_mult),
            "max_energy": 100,
            "claw_damage": 36,
            "whip_damage": 25,
            "lunar_damage": 75,
        },
        "whip": {
            "style_title": "Хвост-Хлыст",
            "max_hp": int(115 * diff_hp_mult),
            "max_energy": 115,
            "claw_damage": 27,
            "whip_damage": 38,
            "lunar_damage": 75,
        },
        "phantom": {
            "style_title": "Лунный Призрак",
            "max_hp": int(105 * diff_hp_mult),
            "max_energy": 145,
            "claw_damage": 28,
            "whip_damage": 28,
            "lunar_damage": 90,
        },
    }
    cfg = styles[suit_style]
    return {
        "name": name.strip(),
        "style": suit_style,
        "style_title": cfg["style_title"],
        "hp": cfg["max_hp"],
        "max_hp": cfg["max_hp"],
        "energy": cfg["max_energy"],
        "max_energy": cfg["max_energy"],
        "claw_damage": cfg["claw_damage"],
        "whip_damage": cfg["whip_damage"],
        "lunar_damage": cfg["lunar_damage"],
        "x": 14.0,
        "y": float(GROUND_Y - 1),
        "vx": 0.0,
        "vy": 0.0,
        "facing": 1,
        "step_frame": 0,
        "on_ground": True,
        "on_wall": False,
        "in_shadow": False,
        "cape_flash": 0,
        "attack_anim": "",
        "attack_timer": 0.0,
        "net_trapped": 0.0,
        "wasp_chase": 0.0,
        "hurt_cd": 0.0,
        "step_timer": 0.0,
        "heavy_items": 2,
        "coins": 0,
        "level": 1,
        "form_name": "Форма I: Ночной Силуэт",
        "xp": 0,
        "score": 0,
    }






def create_stage_world(stage_index, difficulty):
    """Генерирует один из 4 этапов в крупном масштабе без фонового шума."""
    if stage_index not in (1, 2, 3, 4):
        raise ValueError("Этап должен быть числом от 1 до 4.")
    if difficulty not in ("easy", "normal", "hard"):
        raise ValueError("Некорректный уровень сложности.")

    hp_scale = {"easy": 0.8, "normal": 1.0, "hard": 1.25}[difficulty]
    dmg_scale = {"easy": 0.75, "normal": 1.0, "hard": 1.2}[difficulty]
    stars = [(x, y) for x in range(8, 92, 11) for y in (1, 2) if (x + y) % 2 == 0]

    if stage_index == 1:
        title = "ЭТАП 1: НОЧНАЯ ПОДВОРОТНЯ (КРЫСИНАЯ БАНДА)"
        platforms = [
            {"x": 32, "y": 16, "w": 16, "type": "trash"},
            {"x": 62, "y": 11, "w": 28, "type": "wire"},
            {"x": 106, "y": 16, "w": 16, "type": "ac"},
            {"x": 136, "y": 11, "w": 24, "type": "wire"},
        ]
        walls = [
            {"x": 58, "y1": 8, "y2": 21},
            {"x": 132, "y1": 8, "y2": 21},
        ]
        shadows = [(20, 30), (84, 96), (124, 134)]
        lanterns = [48, 102, 156]
        puddles = [(34, 45), (70, 82)]
        wasp_nests = []
        items = [
            {"x": 39, "y": 15, "kind": "heavy", "name": "Ржавая деталь"},
            {"x": 75, "y": 10, "kind": "energy", "name": "Осколок Луны"},
            {"x": 114, "y": 15, "kind": "heal", "name": "Молочный тоник"},
        ]
        enemies = [
            {
                "id": 1, "type": "rat_runner", "name": "Крыса-Бегун",
                "x": 52.0, "y": float(GROUND_Y - 1), "vx": -1.0,
                "hp": 20, "max_hp": 20,
                "dmg": int(10 * dmg_scale), "facing": -1, "state": "patrol",
                "timer": 0.0, "shielded": False,
            },
            {
                "id": 2, "type": "rat_needle", "name": "Крыса с Иглой",
                "x": 80.0, "y": float(GROUND_Y - 1), "vx": -0.6,
                "hp": int(45 * hp_scale), "max_hp": int(45 * hp_scale),
                "dmg": int(15 * dmg_scale), "facing": -1, "state": "guard",
                "timer": 0.0, "shielded": True,
            },
            {
                "id": 3, "type": "rat_thrower", "name": "Крыса-Метатель",
                "x": 114.0, "y": 15.0, "vx": 0.0,
                "hp": int(35 * hp_scale), "max_hp": int(35 * hp_scale),
                "dmg": int(13 * dmg_scale), "facing": -1, "state": "throw",
                "timer": 2.0, "shielded": False,
            },
            {
                "id": 4, "type": "stray_cat", "name": "Помоечный Кот",
                "x": 140.0, "y": float(GROUND_Y - 1), "vx": 0.0,
                "hp": int(40 * hp_scale), "max_hp": int(40 * hp_scale),
                "dmg": int(14 * dmg_scale), "facing": -1, "state": "box",
                "timer": 0.0, "shielded": False,
            },
            {
                "id": 5, "type": "raccoon", "name": "Енот-Вор",
                "x": 162.0, "y": float(GROUND_Y - 1), "vx": -1.1,
                "hp": int(30 * hp_scale), "max_hp": int(30 * hp_scale),
                "dmg": int(8 * dmg_scale), "facing": -1, "state": "steal",
                "timer": 0.0, "shielded": False,
            },
        ]

    elif stage_index == 2:
        title = "ЭТАП 2: КАРНИЗЫ И ПРОВОДА (ГОЛУБИНАЯ МАФИЯ И КРЫСОЛОВ)"
        platforms = [
            {"x": 28, "y": 15, "w": 18, "type": "ledge"},
            {"x": 58, "y": 11, "w": 32, "type": "wire"},
            {"x": 104, "y": 15, "w": 18, "type": "ac"},
            {"x": 134, "y": 11, "w": 28, "type": "wire"},
        ]
        walls = [
            {"x": 54, "y1": 7, "y2": 21},
            {"x": 128, "y1": 7, "y2": 21},
        ]
        shadows = [(24, 35), (72, 84), (118, 127)]
        lanterns = [46, 98, 152]
        puddles = [(36, 48), (86, 96)]
        wasp_nests = [
            {"x": 82, "y": 8, "active": True},
            {"x": 144, "y": 8, "active": True},
        ]
        items = [
            {"x": 36, "y": 14, "kind": "energy", "name": "Осколок Луны"},
            {"x": 112, "y": 14, "kind": "heal", "name": "Лунная мята"},
        ]
        enemies = [
            {
                "id": 10, "type": "sparrow_scout", "name": "Воробей-Разведчик",
                "x": 38.0, "y": 14.0, "vx": 0.0,
                "hp": int(25 * hp_scale), "max_hp": int(25 * hp_scale),
                "dmg": 0, "facing": -1, "state": "watch",
                "timer": 4.5, "shielded": False,
            },
            {
                "id": 11, "type": "pigeon_bomber", "name": "Голубь-Бомбардир",
                "x": 70.0, "y": 6.0, "vx": 1.0,
                "hp": int(35 * hp_scale), "max_hp": int(35 * hp_scale),
                "dmg": int(14 * dmg_scale), "facing": -1, "state": "fly",
                "timer": 1.8, "shielded": False,
            },
            {
                "id": 12, "type": "rat_catcher", "name": "Крысолов",
                "x": 96.0, "y": float(GROUND_Y - 1), "vx": -0.5,
                "hp": int(70 * hp_scale), "max_hp": int(70 * hp_scale),
                "dmg": int(14 * dmg_scale), "facing": -1, "state": "ready",
                "timer": 2.2, "shielded": False,
            },
            {
                "id": 13, "type": "pigeon_diver", "name": "Голубь-Пикировщик",
                "x": 142.0, "y": 6.0, "vx": -0.8,
                "hp": int(40 * hp_scale), "max_hp": int(40 * hp_scale),
                "dmg": int(16 * dmg_scale), "facing": -1, "state": "fly",
                "timer": 2.2, "shielded": False,
            },
        ]

    elif stage_index == 3:
        title = "ЭТАП 3: ВЕНТИЛЯЦИОННЫЕ КРЫШИ (СОБАЧИЙ ПАТРУЛЬ)"
        platforms = [
            {"x": 30, "y": 15, "w": 18, "type": "ac"},
            {"x": 62, "y": 11, "w": 30, "type": "wire"},
            {"x": 108, "y": 15, "w": 20, "type": "ledge"},
        ]
        walls = [
            {"x": 56, "y1": 7, "y2": 21},
            {"x": 102, "y1": 7, "y2": 21},
        ]
        shadows = [(20, 30), (66, 78), (112, 124)]
        lanterns = [44, 92, 146]
        puddles = [(32, 42), (80, 90)]
        wasp_nests = [{"x": 78, "y": 8, "active": True}]
        items = [
            {"x": 38, "y": 14, "kind": "heavy", "name": "Чугунная решетка"},
            {"x": 74, "y": 10, "kind": "heavy", "name": "Стальной болт"},
            {"x": 116, "y": 14, "kind": "heal", "name": "Серебряный эликсир"},
        ]
        enemies = [
            {
                "id": 20, "type": "chihuahua", "name": "Чихуахуа-Берсерк",
                "x": 48.0, "y": float(GROUND_Y - 1), "vx": -1.8,
                "hp": int(50 * hp_scale), "max_hp": int(50 * hp_scale),
                "dmg": int(16 * dmg_scale), "facing": -1, "state": "dash",
                "timer": 0.0, "shielded": False,
            },
            {
                "id": 21, "type": "dachshund", "name": "Такса-Нора",
                "x": 84.0, "y": float(GROUND_Y - 1), "vx": 0.0,
                "hp": int(45 * hp_scale), "max_hp": int(45 * hp_scale),
                "dmg": int(16 * dmg_scale), "facing": -1, "state": "vent",
                "timer": 0.0, "shielded": True,
            },
            {
                "id": 22, "type": "pug_tank", "name": "Мопс-Толстяк",
                "x": 136.0, "y": float(GROUND_Y - 1), "vx": -0.6,
                "hp": int(95 * hp_scale), "max_hp": int(95 * hp_scale),
                "dmg": int(20 * dmg_scale), "facing": -1, "state": "march",
                "timer": 1.6, "shielded": False,
            },
        ]

    else:
        title = "ФИНАЛ: МУСОРНЫЙ ПОЛИГОН (БОСС — КРЫСИНЫЙ БАРОН)"
        platforms = [
            {"x": 26, "y": 15, "w": 18, "type": "trash"},
            {"x": 54, "y": 11, "w": 36, "type": "wire"},
            {"x": 102, "y": 15, "w": 18, "type": "trash"},
        ]
        walls = [
            {"x": 20, "y1": 7, "y2": 21},
            {"x": 140, "y1": 7, "y2": 21},
        ]
        shadows = [(28, 40), (104, 116)]
        lanterns = [48, 96]
        puddles = [(42, 54), (84, 94)]
        wasp_nests = [{"x": 72, "y": 8, "active": True}]
        items = [
            {"x": 34, "y": 14, "kind": "energy", "name": "Лунный Кристалл"},
            {"x": 110, "y": 14, "kind": "heal", "name": "Кошачий эликсир"},
        ]
        enemies = [
            {
                "id": 99, "type": "rat_baron", "name": "БОСС: КРЫСИНЫЙ БАРОН",
                "x": 82.0, "y": float(GROUND_Y - 1), "vx": -0.5,
                "hp": int(170 * hp_scale), "max_hp": int(170 * hp_scale),
                "dmg": int(22 * dmg_scale), "facing": -1,
                "state": "shield_guard",
                "timer": 1.8,
                "shielded": True,
            }
        ]

    return {
        "stage": stage_index,
        "title": title,
        "difficulty": difficulty,
        "camera_x": 0,
        "platforms": platforms,
        "walls": walls,
        "shadows": shadows,
        "lanterns": lanterns,
        "puddles": puddles,
        "wasp_nests": wasp_nests,
        "items": items,
        "enemies": enemies,
        "projectiles": [],
        "splashes": [],
        "wasp_swarms": [],
        "screen_shake": 0,
        "stars": stars,
        "messages": [f"Локация: {title}"],
    }


def add_log(world, text):
    """Добавляет запись в журнал событий."""
    world["messages"].append(text)
    if len(world["messages"]) > 3:
        world["messages"] = world["messages"][-3:]






def is_in_shadow_zone(x_pos, world):
    """Проверяет, находится ли герой в зоне глубокой тени."""
    ix = int(round(x_pos))
    for x1, x2 in world["shadows"]:
        if x1 <= ix <= x2:
            return True
    return False


def is_in_puddle(x_pos, y_pos, world):
    """Проверяет, бежит ли герой по луже на крыше."""
    if int(round(y_pos)) < GROUND_Y - 1:
        return False
    ix = int(round(x_pos))
    for x1, x2 in world["puddles"]:
        if x1 <= ix <= x2:
            return True
    return False


def update_hero_physics(hero, world, move_dir, jump_pressed, dt=FRAME_TIME):
    """Обновляет кота «Тень» с шкалированием по dt для стабильных 60 FPS."""
    k = max(0.0, dt) / BASE_DT
    if k > MAX_K:
        k = MAX_K

    if hero.get("hurt_cd", 0.0) > 0:
        hero["hurt_cd"] = max(0.0, hero["hurt_cd"] - dt)

    if hero["net_trapped"] > 0:
        hero["net_trapped"] = max(0.0, hero["net_trapped"] - dt)
        return

    old_x, old_y = hero["x"], hero["y"]
    speed = 3.5
    if move_dir != 0:
        hero["facing"] = 1 if move_dir > 0 else -1
        hero["vx"] = move_dir * speed
        hero["step_timer"] += dt
        if hero["step_timer"] >= 0.12:
            hero["step_frame"] = (hero["step_frame"] + 1) % 2
            hero["step_timer"] = 0.0
    else:
        hero["vx"] = 0.0
        hero["step_timer"] = 0.0

    new_x = max(8.0, min(float(WORLD_W - 10), old_x + hero["vx"] * k))

    touching_wall = False
    for wall in world["walls"]:
        if abs(new_x - wall["x"]) <= 3.0 and wall["y1"] <= old_y <= wall["y2"]:
            touching_wall = True
            if move_dir != 0 and int(round(old_y)) < GROUND_Y - 1:
                new_x = old_x
            break
    hero["on_wall"] = touching_wall and not hero["on_ground"]

    if jump_pressed:
        if hero["on_ground"]:
            hero["vy"] = -3.4
            hero["on_ground"] = False
            hero["cape_flash"] = 0.45
            add_log(world, "ПРЫЖОК! Белая подкладка плаща Тени широко распахнулась!")
        elif hero["on_wall"]:
            hero["vy"] = -3.5
            hero["facing"] = -hero["facing"]
            new_x = max(8.0, min(float(WORLD_W - 10), new_x + hero["facing"] * 5.0))
            hero["cape_flash"] = 0.5
            add_log(world, "WALL-JUMP! Тень оттолкнулся когтями от трубы высоко вверх!")

    if not hero["on_ground"]:
        hero["vy"] = min(2.8, hero["vy"] + 0.8 * k)

    new_y = old_y + hero["vy"] * k
    hero["on_ground"] = False


    for plat in world["platforms"]:
        px1, px2 = plat["x"], plat["x"] + plat["w"] - 1
        py = plat["y"] - 1
        if px1 <= new_x <= px2 and old_y <= py + 0.8 <= new_y and hero["vy"] >= 0:
            new_y = float(py)
            hero["vy"] = 0.0
            hero["on_ground"] = True
            break


    for enemy in world["enemies"]:
        if enemy["type"] == "rat_baron" and enemy["hp"] > 0:
            if abs(new_x - enemy["x"]) <= 6.5 and new_y >= enemy["y"] - 6.2 and old_y <= enemy["y"] - 4.0:
                new_y = enemy["y"] - 6.0
                hero["vy"] = 0.0
                hero["on_ground"] = True
                add_log(world, "Тень приземлился прямо на щит Крысиного Барона! Бей хвостом [K]!")

    if new_y >= GROUND_Y - 1:
        new_y = float(GROUND_Y - 1)
        hero["vy"] = 0.0
        hero["on_ground"] = True

    hero["x"], hero["y"] = new_x, new_y


    target_cam = int(round(hero["x"])) - VIEW_W // 3
    world["camera_x"] = max(0, min(WORLD_W - VIEW_W, target_cam))


    if move_dir != 0 and is_in_puddle(new_x, new_y, world):
        world["splashes"].append({"x": int(round(new_x)), "y": GROUND_Y - 2, "ttl": 0.35})


    was_shadow = hero["in_shadow"]
    hero["in_shadow"] = is_in_shadow_zone(new_x, world) and hero["on_ground"]
    if hero["in_shadow"] and not was_shadow:
        add_log(world, "СТЕЛС: В тени костюм слился с ночью — видны лишь полумесяц ☾ и глаза-щели!")
    if hero["in_shadow"]:
        hero["energy"] = min(hero["max_energy"], hero["energy"] + 8 * dt)
        if hero["wasp_chase"] > 0:
            hero["wasp_chase"] = max(0.0, hero["wasp_chase"] - dt * 2.2)


    remaining_items = []
    for item in world["items"]:
        if abs(hero["x"] - item["x"]) <= 4.0 and abs(hero["y"] - item["y"]) <= 4.0:
            if item["kind"] == "heal":
                hero["hp"] = min(hero["max_hp"], hero["hp"] + 40)
                add_log(world, f"Подобран предмет «{item['name']}»: +40 HP!")
            elif item["kind"] == "energy":
                hero["energy"] = min(hero["max_energy"], hero["energy"] + 50)
                add_log(world, f"Подобран «{item['name']}»: +50 Лунной энергии!")
            elif item["kind"] == "heavy":
                hero["heavy_items"] += 1
                add_log(world, f"Подобран тяжелый предмет «{item['name']}» (для броска [F])!")
            hero["score"] += 25
        else:
            remaining_items.append(item)
    world["items"] = remaining_items

    if hero["cape_flash"] > 0:
        hero["cape_flash"] = max(0.0, hero["cape_flash"] - dt)
    if hero["attack_timer"] > 0:
        hero["attack_timer"] = max(0.0, hero["attack_timer"] - dt)
        if hero["attack_timer"] == 0:
            hero["attack_anim"] = ""






def perform_hero_attack(hero, world, attack_kind):
    """Выполняет атаку когтями [J], хвостом-хлыстом [K], «Лунной Тенью» [L] или бросок [F]."""
    if attack_kind not in ("claws", "whip", "lunar", "throw", "rip_net"):
        raise ValueError(f"Неизвестный тип атаки: {attack_kind}")

    if hero["net_trapped"] > 0:
        hero["net_trapped"] = max(0.0, hero["net_trapped"] - 0.9)
        if hero["net_trapped"] == 0:
            add_log(world, "Тень разорвал когтями стальную сеть Крысолова!")
        else:
            add_log(world, "Тень рвёт сеть когтями! Нажми атаку ещё раз!")
        return

    if attack_kind == "throw":
        if hero["heavy_items"] <= 0:
            add_log(world, "Нет тяжелых предметов для броска [F]!")
            return
        hero["heavy_items"] -= 1
        world["projectiles"].append({
            "owner": "hero",
            "kind": "heavy_brick",
            "x": hero["x"] + hero["facing"] * 4,
            "y": hero["y"] - 3,
            "vx": hero["facing"] * 5.0,
            "vy": 0.0,
            "dmg": 40,
            "char": "▣",
        })
        add_log(world, "Тень метнул тяжелый предмет вперед!")
        return

    if attack_kind == "lunar":
        cost = 40
        if hero["energy"] < cost:
            add_log(world, f"Недостаточно Лунной энергии для «Лунной Тени» (нужно {cost})!")
            return
        alive = [e for e in world["enemies"] if e["hp"] > 0]
        if not alive:
            return
        target = min(alive, key=lambda e: abs(e["x"] - hero["x"]))
        hero["energy"] -= cost
        behind_offset = -6.0 if target["facing"] >= 0 else 6.0
        hero["x"] = max(8.0, min(float(WORLD_W - 10), target["x"] + behind_offset))
        hero["y"] = target["y"]
        hero["facing"] = 1 if target["x"] >= hero["x"] else -1
        hero["attack_anim"] = "lunar"
        hero["attack_timer"] = 0.45
        hero["cape_flash"] = 0.45
        dmg = hero["lunar_damage"]
        target["hp"] = max(0, target["hp"] - dmg)
        target["shielded"] = False
        world["camera_x"] = max(0, min(WORLD_W - VIEW_W, int(round(hero["x"])) - VIEW_W // 3))
        add_log(
            world,
            f"☾ ЛУННАЯ ТЕНЬ! Вспышка белого полумесяца за спиной «{target['name']}» (-{dmg} HP)!",
        )
        check_enemy_defeat(hero, world, target)
        return

    is_whip = attack_kind == "whip"
    reach = 15.0 if is_whip else 9.5
    base_dmg = hero["whip_damage"] if is_whip else hero["claw_damage"]
    hero["attack_anim"] = attack_kind
    hero["attack_timer"] = 0.4
    hero["energy"] = min(hero["max_energy"], hero["energy"] + 8)

    hit_any = False
    for enemy in world["enemies"]:
        if enemy["hp"] <= 0:
            continue
        dx = enemy["x"] - hero["x"]
        dy = enemy["y"] - hero["y"]
        in_front = (dx * hero["facing"] >= -3.0) or abs(dx) <= 5.0
        if abs(dx) <= reach and abs(dy) <= 7.0 and in_front:
            hit_any = True
            above_enemy = hero["y"] < enemy["y"] - 2.5

            if enemy["type"] == "rat_needle" and enemy["shielded"] and not above_enemy:
                add_log(
                    world,
                    "Крыса с Иглой выставила длинную пику спереди! Перепрыгни [W] и бей сверху!",
                )
                continue

            if enemy["type"] == "dachshund" and enemy["shielded"]:
                add_log(
                    world,
                    "Такса-Нора в вентиляционной шахте! Брось в неё тяжелый предмет [F]!",
                )
                continue

            if enemy["type"] == "rat_baron" and enemy["shielded"]:
                if above_enemy and is_whip:
                    dmg = int(base_dmg * 1.65)
                    enemy["hp"] = max(0, enemy["hp"] - dmg)
                    add_log(
                        world,
                        f"УДАР ХВОСТОМ СВЕРХУ! Тень хлестнул по голове Крысиного Барона (-{dmg} HP)!",
                    )
                    check_enemy_defeat(hero, world, enemy)
                else:
                    add_log(
                        world,
                        "Крысиный Барон закрыт щитом-крышкой! Запрыгни на щит [W] и бей хвостом [K]!",
                    )
                continue

            mult = 1.8 if enemy.get("state") == "stunned" else 1.0
            if hero["in_shadow"]:
                mult *= 1.5
                hero["in_shadow"] = False

            dmg = int(base_dmg * mult)
            if enemy["type"] == "rat_runner":
                dmg = max(dmg, enemy["hp"])

            enemy["hp"] = max(0, enemy["hp"] - dmg)
            weapon_str = "хвостом-хлыстом" if is_whip else "когтями"
            add_log(world, f"Тень нанёс удар {weapon_str} по «{enemy['name']}» (-{dmg} HP)!")
            check_enemy_defeat(hero, world, enemy)

    if not hit_any:
        weapon_str = "хвост-хлыст" if is_whip else "когти"
        add_log(world, f"Тень рассёк воздух ({weapon_str}).")


def check_enemy_defeat(hero, world, enemy):
    """Повышает уровень и раскрывает новые формы костюма кота «Тень»."""
    if enemy["hp"] > 0:
        return
    xp_gain = 50 if enemy["type"] != "rat_baron" else 160
    hero["xp"] += xp_gain
    hero["coins"] += 15
    hero["score"] += xp_gain * 2
    add_log(world, f"Враг «{enemy['name']}» повержен! (+{xp_gain} XP)")
    if hero["xp"] >= hero["level"] * 90:
        hero["level"] += 1
        hero["max_hp"] += 20
        hero["hp"] = min(hero["max_hp"], hero["hp"] + 35)
        hero["claw_damage"] += 6
        hero["whip_damage"] += 6
        hero["lunar_damage"] += 12
        forms = {
            2: "Форма II: Серебряный Вихрь",
            3: "Форма III: Владыка Полумесяца",
            4: "Форма IV: Истинная Лунная Тень",
        }
        hero["form_name"] = forms.get(hero["level"], f"Форма {hero['level']}: Легенда Ночи")
        add_log(world, f"НОВЫЙ УРОВЕНЬ {hero['level']}! Открыта {hero['form_name']}!")






def trigger_wasp_nest(world, nest, target_kind, target_ref=None):
    """Активирует гнездо Злых Ос (комбо против Крысолова или погоня 5 сек за котом)."""
    if not nest["active"]:
        return
    nest["active"] = False
    if target_kind == "catcher" and target_ref is not None:
        world["wasp_swarms"].append({
            "x": float(nest["x"]),
            "y": float(nest["y"]),
            "timer": 5.0,
            "target": "catcher",
            "enemy_ref": target_ref,
        })
        add_log(
            world,
            "КОМБО! Сеть Крысолова попала в гнездо! Злые осы атакуют самого Крысолова!",
        )
    else:
        world["wasp_swarms"].append({
            "x": float(nest["x"]),
            "y": float(nest["y"]),
            "timer": 5.0,
            "target": "hero",
            "enemy_ref": None,
        })
        add_log(
            world,
            "РОЙ ОС (5 сек)! Тень задел гнездо — спасайтесь бегом или уходите в глубокую тень!",
        )


def hurt_hero(hero, amount):
    """Наносит урон герою с короткой неуязвимостью (для стабильных 60 FPS)."""
    if hero.get("hurt_cd", 0.0) > 0:
        return
    hero["hp"] = max(0, hero["hp"] - amount)
    hero["hurt_cd"] = 0.45


def update_enemies_and_environment(hero, world, dt=FRAME_TIME):
    """Обновляет все фракции врагов, снаряды, сети и рой ос с dt-шкалированием."""
    k = max(0.0, dt) / BASE_DT
    if k > MAX_K:
        k = MAX_K


    if world["splashes"]:
        kept_splashes = []
        for sp in world["splashes"]:
            sp["ttl"] -= dt
            if sp["ttl"] > 0:
                kept_splashes.append(sp)
        world["splashes"] = kept_splashes

    if world["screen_shake"] > 0:
        world["screen_shake"] = max(0.0, world["screen_shake"] - dt)

    for nest in world["wasp_nests"]:
        if nest["active"] and abs(hero["x"] - nest["x"]) <= 4.0 and abs(hero["y"] - 4 - nest["y"]) <= 3.5:
            trigger_wasp_nest(world, nest, "hero")
            hero["wasp_chase"] = 5.0

    active_swarms = []
    for swarm in world["wasp_swarms"]:
        swarm["timer"] -= dt
        if swarm["timer"] <= 0:
            add_log(world, "Рой злых ос улетел.")
            continue
        swarm["damage_timer"] = max(0.0, swarm.get("damage_timer", 0.0) - dt)

        if swarm["target"] == "catcher" and swarm["enemy_ref"] and swarm["enemy_ref"]["hp"] > 0:
            en = swarm["enemy_ref"]
            swarm["x"] += (en["x"] - swarm["x"]) * 0.5 * k
            swarm["y"] += (en["y"] - 3 - swarm["y"]) * 0.5 * k
            if swarm["damage_timer"] <= 0:
                en["hp"] = max(0, en["hp"] - 15)
                swarm["damage_timer"] = 0.25
            en["state"] = "panicked"
            add_log(world, f"Злые осы жалят Крысолова! (Осталось {en['hp']} HP)")
            check_enemy_defeat(hero, world, en)
        elif swarm["target"] == "hero":
            if hero["in_shadow"]:
                swarm["timer"] -= dt * 1.6
            else:
                swarm["x"] += (hero["x"] - swarm["x"]) * 0.45 * k
                swarm["y"] += (hero["y"] - 3 - swarm["y"]) * 0.45 * k
                if abs(swarm["x"] - hero["x"]) <= 4.0 and abs(swarm["y"] - (hero["y"] - 3)) <= 3.5:
                    if swarm["damage_timer"] <= 0:
                        hurt_hero(hero, 5)
                        swarm["damage_timer"] = 0.25
        active_swarms.append(swarm)
    world["wasp_swarms"] = active_swarms
    hero["wasp_chase"] = max(
        0.0,
        max([s["timer"] for s in active_swarms if s["target"] == "hero"], default=0.0),
    )

    remaining_proj = []
    for proj in world["projectiles"]:
        proj["x"] += proj["vx"] * k
        proj["y"] += proj["vy"] * k
        if proj.get("arc"):
            proj["vy"] += 0.3 * k

        if not (2 <= proj["x"] <= WORLD_W - 3 and 1 <= proj["y"] <= GROUND_Y):
            continue

        if proj["kind"] == "net":
            hit_nest = False
            for nest in world["wasp_nests"]:
                if nest["active"] and abs(proj["x"] - nest["x"]) <= 5.0 and abs(proj["y"] - nest["y"]) <= 4.0:
                    trigger_wasp_nest(world, nest, "catcher", proj.get("catcher_ref"))
                    hero["score"] += 120
                    hit_nest = True
                    break
            if hit_nest:
                continue

            if abs(proj["x"] - hero["x"]) <= 4.0 and abs(proj["y"] - (hero["y"] - 3)) <= 4.0:
                hero["net_trapped"] = 2.0
                add_log(
                    world,
                    "СЕТЬ КРЫСОЛОВА! Тень пойман на 2 сек! Быстро жми [J] или [K], чтобы порвать!",
                )
                continue

        elif proj["owner"] == "enemy":
            if abs(proj["x"] - hero["x"]) <= 3.5 and abs(proj["y"] - (hero["y"] - 3)) <= 3.5:
                if not hero["in_shadow"]:
                    hurt_hero(hero, proj["dmg"])
                    add_log(world, f"Тень задет снарядом (-{proj['dmg']} HP)!")
                continue

        elif proj["owner"] == "hero":
            hit_enemy = False
            for enemy in world["enemies"]:
                if enemy["hp"] <= 0:
                    continue
                if abs(proj["x"] - enemy["x"]) <= 4.5 and abs(proj["y"] - (enemy["y"] - 2)) <= 4.5:
                    enemy["hp"] = max(0, enemy["hp"] - proj["dmg"])
                    if enemy["type"] == "dachshund":
                        enemy["shielded"] = False
                        enemy["state"] = "stunned"
                        add_log(
                            world,
                            "ТОЧНЫЙ БРОСОК! Такса-Нора выбита из вентиляции и оглушена!",
                        )
                    else:
                        add_log(world, f"Тяжелый предмет попал в «{enemy['name']}» (-{proj['dmg']} HP)!")
                    check_enemy_defeat(hero, world, enemy)
                    hit_enemy = True
                    break
            if hit_enemy:
                continue

        remaining_proj.append(proj)
    world["projectiles"] = remaining_proj

    new_spawns = []
    for enemy in world["enemies"]:
        if enemy["hp"] <= 0:
            continue

        etype = enemy["type"]
        dx = hero["x"] - enemy["x"]
        dist = abs(dx)
        if dist > 65:
            continue

        if dx != 0 and not hero["in_shadow"]:
            enemy["facing"] = 1 if dx > 0 else -1

        if etype == "rat_runner":
            if not hero["in_shadow"]:
                enemy["x"] += (1.3 if dx > 0 else -1.3) * k
            if dist <= 4.0 and abs(hero["y"] - enemy["y"]) <= 3.0:
                hurt_hero(hero, enemy["dmg"])
                add_log(world, f"Крыса-Бегун протаранила Тень (-{enemy['dmg']} HP)!")

        elif etype == "rat_needle":
            if dist <= 18.0 and not hero["in_shadow"]:
                enemy["x"] += (0.9 if dx > 0 else -0.9) * k
            if dist <= 4.5 and abs(hero["y"] - enemy["y"]) <= 2.5:
                hurt_hero(hero, enemy["dmg"])
                add_log(world, f"Крыса с Иглой сделала выпад пикой (-{enemy['dmg']} HP)!")

        elif etype == "rat_thrower":
            enemy["timer"] -= dt
            if enemy["timer"] <= 0 and not hero["in_shadow"]:
                enemy["timer"] = 2.1
                world["projectiles"].append({
                    "owner": "enemy", "kind": "lid",
                    "x": enemy["x"], "y": enemy["y"] - 3,
                    "vx": (2.6 if dx > 0 else -2.6), "vy": -0.7,
                    "arc": True, "dmg": enemy["dmg"], "char": "Θ",
                })
                add_log(world, "Крыса-Метатель кинула крышку бака по дуге!")

        elif etype == "stray_cat":
            if enemy["state"] == "box" and dist <= 12.0 and not hero["in_shadow"]:
                enemy["state"] = "ambush"
                add_log(world, "ЗАСАДА! Помоечный Кот выпрыгнул из коробки!")
            elif enemy["state"] == "ambush":
                enemy["x"] += (1.3 if dx > 0 else -1.3) * k
                if dist <= 4.0 and abs(hero["y"] - enemy["y"]) <= 3.0:
                    hurt_hero(hero, enemy["dmg"])
                    add_log(world, f"Помоечный Кот оцарапал Тень (-{enemy['dmg']} HP)!")

        elif etype == "raccoon":
            if enemy["state"] == "steal":
                enemy["x"] += (1.5 if dx > 0 else -1.5) * k
                if dist <= 4.0 and abs(hero["y"] - enemy["y"]) <= 3.0:
                    hero["energy"] = max(0, hero["energy"] - 20)
                    enemy["state"] = "flee"
                    add_log(world, "Енот-Вор стащил Лунную энергию и бросился наутёк!")
            else:
                enemy["x"] = min(float(WORLD_W - 8), enemy["x"] + 2.2 * k)

        elif etype == "pigeon_bomber":
            enemy["x"] += enemy["vx"] * k
            if enemy["x"] < 30 or enemy["x"] > 140:
                enemy["vx"] = -enemy["vx"]
            enemy["timer"] -= dt
            if abs(dx) <= 9.0 and enemy["timer"] <= 0:
                enemy["timer"] = 1.9
                world["projectiles"].append({
                    "owner": "enemy", "kind": "bomb",
                    "x": enemy["x"], "y": enemy["y"] + 1,
                    "vx": 0.0, "vy": 1.6, "dmg": enemy["dmg"], "char": "●",
                })
                add_log(world, "Голубь-Бомбардир сбросил бомбу с неба!")

        elif etype == "pigeon_diver":
            enemy["timer"] -= dt
            if enemy["timer"] <= 0 and dist <= 22.0 and not hero["in_shadow"]:
                enemy["timer"] = 2.3
                enemy["x"] += (3.0 if dx > 0 else -3.0) * k
                if dist <= 5.0:
                    hurt_hero(hero, enemy["dmg"])
                    add_log(world, f"Голубь-Пикировщик атаковал с пике (-{enemy['dmg']} HP)!")

        elif etype == "sparrow_scout":
            if dist <= 25.0 and not hero["in_shadow"]:
                enemy["timer"] -= dt
                if enemy["timer"] <= 0:
                    enemy["timer"] = 6.5
                    new_spawns.append({
                        "id": random.randint(100, 999),
                        "type": "rat_runner",
                        "name": "Крыса-Подмога",
                        "x": min(float(WORLD_W - 12), enemy["x"] + 12.0),
                        "y": float(GROUND_Y - 1), "vx": -1.1, "hp": 20, "max_hp": 20,
                        "dmg": 10, "facing": -1, "state": "patrol",
                        "timer": 0.0, "shielded": False,
                    })
                    add_log(world, "ТРЕВОГА! Воробей-Разведчик криком призвал подмогу!")

        elif etype == "rat_catcher":
            if enemy["state"] == "panicked":
                continue
            enemy["timer"] -= dt
            if enemy["timer"] <= 0:
                enemy["timer"] = 2.5
                aim_y = hero["y"] - 3.0
                for nest in world["wasp_nests"]:
                    if nest["active"] and abs(hero["x"] - nest["x"]) <= 14.0:
                        aim_y = float(nest["y"])
                        break
                vy_net = (aim_y - (enemy["y"] - 3.0)) / 6.0
                world["projectiles"].append({
                    "owner": "enemy",
                    "kind": "net",
                    "x": enemy["x"] + enemy["facing"] * 4,
                    "y": enemy["y"] - 3.0,
                    "vx": enemy["facing"] * 3.8,
                    "vy": vy_net,
                    "dmg": 5,
                    "char": "#",
                    "catcher_ref": enemy,
                })
                add_log(
                    world,
                    "Крысолов выстрелил сетью! Увернись под гнездом ос (❖), чтобы сбить рой!",
                )

        elif etype == "chihuahua":
            if enemy["state"] == "stunned":
                enemy["timer"] -= dt
                if enemy["timer"] <= 0:
                    enemy["state"] = "dash"
            else:
                step = 2.6 if enemy["facing"] > 0 else -2.6
                enemy["x"] += step * k
                for wall in world["walls"]:
                    if abs(enemy["x"] - wall["x"]) <= 3.0:
                        enemy["state"] = "stunned"
                        enemy["timer"] = 2.2
                        add_log(
                            world,
                            "БАМ! Чихуахуа-Берсерк врезался лбом в трубу и оглушён (***)!",
                        )
                        break
                if dist <= 4.0 and abs(hero["y"] - enemy["y"]) <= 3.0:
                    hurt_hero(hero, enemy["dmg"])
                    add_log(world, f"Чихуахуа-Берсерк укусил в рывке (-{enemy['dmg']} HP)!")

        elif etype == "pug_tank":
            enemy["x"] += (0.8 if dx > 0 else -0.8) * k
            enemy["timer"] -= dt
            if enemy["timer"] <= 0:
                enemy["timer"] = 1.5
                world["screen_shake"] = 0.25
                if dist <= 12.0 and hero["on_ground"]:
                    hurt_hero(hero, int(enemy["dmg"] * 0.6))
                    add_log(world, "ЗЕМЛЕТРЯСЕНИЕ! От шагов Мопса-Толстяка трясётся весь экран!")

        elif etype == "dachshund":
            if enemy["state"] != "stunned" and dist <= 4.5 and abs(hero["y"] - enemy["y"]) <= 3.0:
                hurt_hero(hero, enemy["dmg"])
                add_log(
                    world,
                    f"Такса-Нора укусила из вентиляции (-{enemy['dmg']} HP)! Брось предмет [F]!",
                )

        elif etype == "rat_baron":
            enemy["timer"] -= dt
            if enemy["timer"] <= 0:
                enemy["timer"] = 1.9
                world["projectiles"].append({
                    "owner": "enemy", "kind": "garbage",
                    "x": enemy["x"] + enemy["facing"] * 5,
                    "y": enemy["y"] - 3.0,
                    "vx": enemy["facing"] * 3.0,
                    "vy": -0.4,
                    "arc": True,
                    "dmg": enemy["dmg"],
                    "char": "☣",
                })
                add_log(
                    world,
                    "Крысиный Барон метнул объедки из-за щита! Запрыгни на щит [W] и бей хвостом [K]!",
                )

    world["enemies"].extend(new_spawns)






def put_sprite_line(chars, fgs, bgs, x, y, text, fg_col, bg_col=None):
    """Рисует одну строку крупного спрайта в экранных координатах (x, y)."""
    if not (0 <= y < VIEW_H):
        return
    for i, ch in enumerate(text):
        px = x + i
        if 1 <= px < VIEW_W - 1 and ch != " ":
            chars[y][px] = ch
            fgs[y][px] = fg_col
            if bg_col is not None:
                bgs[y][px] = bg_col


def render_cmd_frame(hero, world):
    """
    Отрисовывает кадр в крупном масштабе:
    - Абсолютно чистое ночное небо без домов на заднем плане;
    - Крупная детализированная Луна и звёзды;
    - Детализированный 7-строчный спрайт кота «Тень» (уши, белые глаза-щели,
      хвост-шарф вокруг шеи, серебряный полумесяц ☾ на груди, белая подкладка
      плаща в прыжке и серебряная цепочка на лапе);
    - Крупные 5-7-строчные спрайты всех врагов, объектов и Босса.
    """
    cam_x = world["camera_x"]
    chars = [[" " for _ in range(VIEW_W)] for _ in range(VIEW_H)]
    fgs = [[PALETTE["star_fg"] for _ in range(VIEW_W)] for _ in range(VIEW_H)]
    bgs = [[PALETTE["night_bg"] for _ in range(VIEW_W)] for _ in range(VIEW_H)]


    moon_art = [
        "   ▄▄█████▄▄   ",
        " ▄██▛▀▀▀▀▀▜██▄ ",
        "▐██▌   ☾   ▐██▌",
        " ▀██▙▄▄▄▄▄▟██▀ ",
        "   ▀▀█████▀▀   ",
    ]
    for my, line in enumerate(moon_art):
        put_sprite_line(chars, fgs, bgs, VIEW_W - 18, 1 + my, line, PALETTE["moon_fg"])

    for sx, sy in world["stars"]:
        if 2 <= sx < VIEW_W - 20:
            chars[sy][sx] = "✦" if (sx + int(hero["x"])) % 2 == 0 else "·"
            fgs[sy][sx] = PALETTE["star_fg"]


    for lx_world in world["lanterns"]:
        lx = lx_world - cam_x
        if 4 <= lx < VIEW_W - 4:
            put_sprite_line(chars, fgs, bgs, lx - 3, GROUND_Y - 10, "  ▄███▄  ", PALETTE["lantern_fg"])
            put_sprite_line(chars, fgs, bgs, lx - 3, GROUND_Y - 9,  " ▐╬███╬▌ ", PALETTE["spark_fg"])
            put_sprite_line(chars, fgs, bgs, lx - 3, GROUND_Y - 8,  "  ▀▀▀▀▀  ", PALETTE["lantern_fg"])
            for ly in range(GROUND_Y - 7, GROUND_Y):
                put_sprite_line(chars, fgs, bgs, lx, ly, "║", PALETTE["lantern_fg"])
                cone_w = (ly - (GROUND_Y - 8)) // 2 + 2
                for wx in range(max(1, lx - cone_w), min(VIEW_W - 1, lx + cone_w + 1)):
                    bgs[ly][wx] = PALETTE["lantern_bg"]


    for sx1_w, sx2_w in world["shadows"]:
        sx1, sx2 = sx1_w - cam_x, sx2_w - cam_x
        for y in range(GROUND_Y - 6, GROUND_Y):
            for x in range(max(1, sx1), min(VIEW_W - 1, sx2 + 1)):
                bgs[y][x] = PALETTE["shadow_bg"]
                if y == GROUND_Y - 1 and chars[y][x] == " ":
                    chars[y][x] = "░"
                    fgs[y][x] = PALETTE["shadow_fg"]


    for wall in world["walls"]:
        wx = wall["x"] - cam_x
        for wy in range(wall["y1"], wall["y2"] + 1):
            if 2 <= wx < VIEW_W - 3 and 0 <= wy < VIEW_H:
                seg = "╠█╣" if wy % 3 == 0 else "║█║"
                put_sprite_line(chars, fgs, bgs, wx - 1, wy, seg, PALETTE["pipe_fg"])


    for plat in world["platforms"]:
        py = plat["y"]
        px1 = plat["x"] - cam_x
        pw = plat["w"]
        if plat["type"] == "wire":
            for i in range(pw):
                px = px1 + i
                if 1 <= px < VIEW_W - 1:
                    ch = "⚡" if i % 6 == 3 else "═"
                    col = PALETTE["spark_fg"] if ch == "⚡" else PALETTE["wire_fg"]
                    chars[py][px] = ch
                    fgs[py][px] = col
        elif plat["type"] == "trash":

            top_line = "▄" * pw
            mid1 = "▐" + "█" * max(0, pw - 2) + "▌"
            mid2 = "▐" + "▒" * max(0, pw - 2) + "▌"
            bot_line = "▀" * pw
            put_sprite_line(chars, fgs, bgs, px1, py,     top_line, PALETTE["trash_fg"])
            put_sprite_line(chars, fgs, bgs, px1, py + 1, mid1,     PALETTE["trash_fg"])
            put_sprite_line(chars, fgs, bgs, px1, py + 2, mid2,     PALETTE["trash_fg"])
            put_sprite_line(chars, fgs, bgs, px1, py + 3, bot_line, PALETTE["trash_fg"])
        elif plat["type"] == "ac":

            top_line = "╔" + "═" * max(0, pw - 2) + "╗"
            mid_line = "║ (⊛) " + "≡" * max(0, pw - 8) + "║"
            bot_line = "╚" + "═" * max(0, pw - 2) + "╝"
            put_sprite_line(chars, fgs, bgs, px1, py,     top_line, PALETTE["ac_fg"])
            put_sprite_line(chars, fgs, bgs, px1, py + 1, mid_line, PALETTE["ac_fg"])
            put_sprite_line(chars, fgs, bgs, px1, py + 2, bot_line, PALETTE["ac_fg"])
        else:
            put_sprite_line(chars, fgs, bgs, px1, py, "▀" * pw, PALETTE["moon_beam"])


    for x in range(1, VIEW_W - 1):
        chars[GROUND_Y][x] = "▀"
        fgs[GROUND_Y][x] = PALETTE["moon_beam"]
        bgs[GROUND_Y][x] = PALETTE["roof_bg"]
        for ry in range(GROUND_Y + 1, VIEW_H):
            chars[ry][x] = "▒" if (x + ry) % 2 == 0 else "░"
            fgs[ry][x] = PALETTE["pipe_fg"]
            bgs[ry][x] = PALETTE["roof_bg"]

    for px1_w, px2_w in world["puddles"]:
        px1, px2 = px1_w - cam_x, px2_w - cam_x
        for x in range(max(1, px1), min(VIEW_W - 1, px2 + 1)):
            chars[GROUND_Y][x] = "☾" if x == (px1 + px2) // 2 else "≈"
            fgs[GROUND_Y][x] = PALETTE["puddle_fg"]

    for sp in world["splashes"]:
        sx = sp["x"] - cam_x
        put_sprite_line(chars, fgs, bgs, sx - 2, sp["y"] - 1, "· ∵ ·", PALETTE["splash_fg"])
        put_sprite_line(chars, fgs, bgs, sx - 2, sp["y"],     "∵   ∵", PALETTE["splash_fg"])


    for nest in world["wasp_nests"]:
        if nest["active"]:
            nx, ny = nest["x"] - cam_x, nest["y"]
            put_sprite_line(chars, fgs, bgs, nx - 3, ny - 1, "╔═❖❖❖═╗", PALETTE["wasp_nest_fg"])
            put_sprite_line(chars, fgs, bgs, nx - 3, ny,     "║❖ОСЫ❖║", PALETTE["wasp_nest_fg"])
            put_sprite_line(chars, fgs, bgs, nx - 3, ny + 1, "╚══❖══╝", PALETTE["wasp_nest_fg"])


    for item in world["items"]:
        ix, iy = int(item["x"]) - cam_x, int(item["y"])
        if item["kind"] == "heal":
            put_sprite_line(chars, fgs, bgs, ix - 3, iy - 1, "╔═[+HP]═╗", PALETTE["heal_fg"])
            put_sprite_line(chars, fgs, bgs, ix - 3, iy,     "╚══ ♥ ══╝", PALETTE["heal_fg"])
        elif item["kind"] == "energy":
            put_sprite_line(chars, fgs, bgs, ix - 3, iy - 1, "╔═[ЛУНА]╗", PALETTE["moon_fg"])
            put_sprite_line(chars, fgs, bgs, ix - 3, iy,     "╚══ ☾ ══╝", PALETTE["moon_fg"])
        else:
            put_sprite_line(chars, fgs, bgs, ix - 3, iy - 1, "╔[БРОСОК]", PALETTE["lantern_fg"])
            put_sprite_line(chars, fgs, bgs, ix - 3, iy,     "╚══ ◈ ══╝", PALETTE["lantern_fg"])


    for enemy in world["enemies"]:
        if enemy["hp"] <= 0:
            continue
        ex = int(round(enemy["x"])) - cam_x
        ey = int(round(enemy["y"]))
        if not (-10 <= ex <= VIEW_W + 10):
            continue
        et = enemy["type"]

        if et == "rat_runner":
            tag = f"[Крыса-Бегун: {enemy['hp']} HP]"
            art = [
                "   (\\_/)   ",
                "  ▄(•_•)▄  ",
                " ▐███████▌~",
                "  ▀▀   ▀▀  ",
            ]
            col = PALETTE["rat_fg"]
        elif et == "rat_needle":
            tag = f"[Крыса с Иглой: {enemy['hp']} HP — ПРЫГНИ СВЕРХУ W]"
            if enemy["facing"] < 0:
                art = [
                    "      (\\_/)  ",
                    "     ▄(•_•)▄ ",
                    "◄════╬██████▌",
                    "     ▐██▌▐██▌",
                    "      ▀▀  ▀▀ ",
                ]
            else:
                art = [
                    "  (\\_/)      ",
                    " ▄(•_•)▄     ",
                    "▐██████╬════►",
                    "▐██▌▐██▌     ",
                    " ▀▀  ▀▀      ",
                ]
            col = PALETTE["needle_fg"]
        elif et == "rat_thrower":
            tag = f"[Крыса-Метатель: {enemy['hp']} HP]"
            art = [
                "  (\\_/) (Θ)",
                " ▄(•_•)▄ ╱ ",
                "▐███████▌  ",
                " ▀▀   ▀▀   ",
            ]
            col = PALETTE["rat_fg"]
        elif et == "stray_cat":
            if enemy["state"] == "box":
                tag = "[Подозрительная коробка ?]"
                art = [
                    " ╔═════════╗ ",
                    " ║  ?   ?  ║ ",
                    " ║ КОРОБКА ║ ",
                    " ╚═════════╝ ",
                ]
            else:
                tag = f"[Помоечный Кот: {enemy['hp']} HP]"
                art = [
                    "  /\\___/\\  ",
                    " ▐ > x < ▌ ",
                    " ╱███████╲~",
                    "  ▀▀   ▀▀  ",
                ]
            col = PALETTE["stray_fg"]
        elif et == "raccoon":
            tag = f"[Енот-Вор: {enemy['hp']} HP]"
            art = [
                "  /\\___/\\  ",
                " ▐ ▓▓•$•▓▓▌",
                " ▐███████▌~",
                "  ▀▀   ▀▀  ",
            ]
            col = PALETTE["raccoon_fg"]
        elif et == "pigeon_bomber":
            tag = f"[Голубь-Бомбардир: {enemy['hp']} HP]"
            art = [
                " ◢██◣ (\\/) ◢██◣ ",
                "▀▀███▄(•v•)▄███▀▀",
                "      ▐(●)▌      ",
            ]
            col = PALETTE["pigeon_fg"]
        elif et == "pigeon_diver":
            tag = f"[Голубь-Пикировщик: {enemy['hp']} HP]"
            art = [
                "  ╲╲██◣(\\/)◢██╱╱ ",
                "    ▀██(•v•)██▀  ",
                "       ▼▼▼▼      ",
            ]
            col = PALETTE["pigeon_fg"]
        elif et == "sparrow_scout":
            tag = f"[Воробей-Разведчик: {enemy['hp']} HP — ТРЕВОГА!]"
            art = [
                "   !!! ТРЕВОГА !!!",
                "    ◢█◣(•>)◢█◣   ",
                "      ▀▀  ▀▀     ",
            ]
            col = PALETTE["sparrow_fg"]
        elif et == "rat_catcher":
            tag = f"[Крысолов на тележке: {enemy['hp']} HP]"
            art = [
                "     (\\_/) [Инж] ",
                "  ╔══(•_•)═══╦═╗ ",
                "##╬═[ПРУЖИНА]╣█║ ",
                "  ╚═(¤)═════(¤)╝ ",
            ]
            col = PALETTE["catcher_fg"]
        elif et == "chihuahua":
            tag = "[Чихуахуа ОГЛУШЁН ***]" if enemy["state"] == "stunned" else f"[Чихуахуа-Берсерк: {enemy['hp']} HP]"
            art = [
                "   *  /\\_/\\  * ",
                "     ( @ _ @ ) " if enemy["state"] == "stunned" else "     ( ◣ _ ◢ ) ",
                "    ▄▐███████▌▄",
                "     ▀▀     ▀▀ ",
            ]
            col = PALETTE["dog_fg"]
        elif et == "pug_tank":
            tag = f"[МОПС-ТОЛСТЯК (ТАНК): {enemy['hp']} HP]"
            art = [
                "   ▄█████████▄   ",
                " ▄██ (●) _ (●) ██▄",
                "▐█████████████████▌",
                "▐█████████████████▌",
                "  ▀▀▀         ▀▀▀ ",
            ]
            col = PALETTE["dog_fg"]
        elif et == "dachshund":
            tag = f"[Такса-Нора: {enemy['hp']} HP — БРОСЬ ПРЕДМЕТ F]"
            art = [
                " ╔═══ВЕНТИЛЯЦИЯ═══╗",
                " ║  /\\_______/\\   ║",
                " ║ ( •  ᴥ  •  )   ║",
                " ╚════════════════╝",
            ]
            col = PALETTE["dog_fg"]
        elif et == "rat_baron":
            tag = f"♛ БОСС: КРЫСИНЫЙ БАРОН ({enemy['hp']}/{enemy['max_hp']} HP) [ЗАПРЫГНИ НА ЩИТ W -> БЕЙ ХВОСТОМ K]"
            if enemy["facing"] < 0:
                art = [
                    "        ♛♛♛        ",
                    "      /\\___/\\      ",
                    "▐██▌ ▐ ಠ _ ಠ ▌     ",
                    "▐ЩИТ▌▐██╬¤╬██▌     ",
                    "▐███▌▐███████▌══~  ",
                    "▐██▌ ▐██▌ ▐██▌     ",
                    "      ▀▀   ▀▀      ",
                ]
            else:
                art = [
                    "        ♛♛♛        ",
                    "      /\\___/\\      ",
                    "     ▐ ಠ _ ಠ ▌ ▐██▌",
                    "     ▐██╬¤╬██▌▐ЩИТ▌",
                    "  ~══▐███████▌▐███▌",
                    "     ▐██▌ ▐██▌ ▐██▌",
                    "      ▀▀   ▀▀      ",
                ]
            col = PALETTE["baron_fg"]
        else:
            tag = enemy["name"]
            art = [" (•_•) ", " /   \\ "]
            col = PALETTE["danger_fg"]

        h_art = len(art)
        for row_idx, line in enumerate(art):
            put_sprite_line(chars, fgs, bgs, ex - len(line) // 2, ey - h_art + 1 + row_idx, line, col)


    for proj in world["projectiles"]:
        px, py = int(round(proj["x"])) - cam_x, int(round(proj["y"]))
        col = PALETTE["catcher_fg"] if proj["kind"] == "net" else PALETTE["danger_fg"]
        sprite = "╔#СЕТЬ#╗" if proj["kind"] == "net" else f"({proj['char']})"
        put_sprite_line(chars, fgs, bgs, px - len(sprite) // 2, py, sprite, col)

    for swarm in world["wasp_swarms"]:
        wx, wy = int(round(swarm["x"])) - cam_x, int(round(swarm["y"]))
        put_sprite_line(
            chars, fgs, bgs, wx - 2, wy - 1,
            f"{int(math.ceil(swarm['timer']))}с", PALETTE["wasp_fg"]
        )
        put_sprite_line(chars, fgs, bgs, wx - 4, wy, "❖≈❖≈❖≈❖", PALETTE["wasp_fg"])





    hx = int(round(hero["x"])) - cam_x
    hy = int(round(hero["y"]))

    if hero["net_trapped"] > 0:

        net_art = [
            "  #  /\\   /\\  #  ",
            " #  ▐█ ▀ ▀ █▌  # ",
            " # ~═╡█████╞═  # ",
            " #  ╱▐█ ☾ █▌╲  # ",
            " # ▐▓▌█████▐▓▌ # ",
            " #   ▐█▌ ▐█╬¤  # ",
            "  #  ▀▀   ▀▀  #  ",
        ]
        for idx, line in enumerate(net_art):
            put_sprite_line(chars, fgs, bgs, hx - 8, hy - 6 + idx, line, PALETTE["catcher_fg"])

    elif hero["in_shadow"]:


        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 6,
            "   ·     ·   ", PALETTE["cat_stealth"], PALETTE["shadow_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 5,
            "    ▀   ▀    ", PALETTE["cat_eyes"], PALETTE["shadow_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 4,
            "   ░░   ░░   ", PALETTE["cat_stealth"], PALETTE["shadow_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 3,
            "     (☾)     ", PALETTE["cat_crescent"], PALETTE["shadow_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 2,
            "    ░   ░    ", PALETTE["cat_stealth"], PALETTE["shadow_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 1,
            "         ╬¤  ", PALETTE["cat_chain"], PALETTE["shadow_bg"]
        )

    else:


        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 6,
            "   /\\   /\\   ", PALETTE["cat_suit"], PALETTE["cat_body_bg"]
        )

        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 5,
            "  ▐█     █▌  ", PALETTE["cat_suit"], PALETTE["cat_body_bg"]
        )
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 5,
            "     ▀ ▀     ", PALETTE["cat_eyes"], PALETTE["cat_body_bg"]
        )

        scarf_line = "~══╡█████╞╗  " if hero["facing"] > 0 else "  ╔╡█████╞══~"
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 4,
            scarf_line, PALETTE["cat_scarf"], PALETTE["cat_body_bg"]
        )

        if hero["cape_flash"] > 0:

            put_sprite_line(
                chars, fgs, bgs, hx - 7, hy - 3,
                "◢▀▀▌█   █▐▀▀◣", PALETTE["cat_cape_white"], PALETTE["cat_body_bg"]
            )
            put_sprite_line(
                chars, fgs, bgs, hx - 7, hy - 3,
                "      ☾      ", PALETTE["cat_crescent"], PALETTE["cat_body_bg"]
            )
            put_sprite_line(
                chars, fgs, bgs, hx - 7, hy - 2,
                "▀══▌█████▐══▀", PALETTE["cat_cape_white"], PALETTE["cat_body_bg"]
            )
        else:
            put_sprite_line(
                chars, fgs, bgs, hx - 6, hy - 3,
                "  ╱▐█   █▌╲  ", PALETTE["cat_suit"], PALETTE["cat_body_bg"]
            )
            put_sprite_line(
                chars, fgs, bgs, hx - 6, hy - 3,
                "      ☾      ", PALETTE["cat_crescent"], PALETTE["cat_body_bg"]
            )
            torso_line = " ▐▓▌█████▐▓➢ " if hero["facing"] > 0 else " ◄▓▌█████▐▓▌ "
            put_sprite_line(
                chars, fgs, bgs, hx - 6, hy - 2,
                torso_line, PALETTE["cat_suit"], PALETTE["cat_body_bg"]
            )

        legs_line = "   ▐█▌ ▐█╬¤  " if hero["facing"] > 0 else "  ¤╬█▌ ▐█▌   "
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy - 1,
            legs_line, PALETTE["cat_chain"], PALETTE["cat_body_bg"]
        )

        feet_line = "   ▀▀   ▀▀   " if hero["step_frame"] == 0 else "  ▀▀     ▀▀  "
        put_sprite_line(
            chars, fgs, bgs, hx - 6, hy,
            feet_line, PALETTE["cat_suit"], PALETTE["cat_body_bg"]
        )


    if hero["attack_anim"] == "claws":
        sx = hx + (7 if hero["facing"] > 0 else -11)
        put_sprite_line(chars, fgs, bgs, sx, hy - 5, "  ╱╱╱ ", PALETTE["slash_fg"])
        put_sprite_line(chars, fgs, bgs, sx, hy - 4, " ╱╱╱  ", PALETTE["slash_fg"])
        put_sprite_line(chars, fgs, bgs, sx, hy - 3, "██✕██►", PALETTE["cat_crescent"])
        put_sprite_line(chars, fgs, bgs, sx, hy - 2, " ╲╲╲  ", PALETTE["slash_fg"])
        put_sprite_line(chars, fgs, bgs, sx, hy - 1, "  ╲╲╲ ", PALETTE["slash_fg"])
    elif hero["attack_anim"] == "whip":
        if hero["facing"] > 0:
            put_sprite_line(
                chars, fgs, bgs, hx + 6, hy - 4,
                "═══~~~═══~~~⚡► ХЛЫСТ!", PALETTE["slash_fg"]
            )
        else:
            put_sprite_line(
                chars, fgs, bgs, hx - 25, hy - 4,
                "!ХЛЫСТ ◄⚡~~~═══~~~═══", PALETTE["slash_fg"]
            )
    elif hero["attack_anim"] == "lunar":
        put_sprite_line(chars, fgs, bgs, hx - 7, hy - 6, "✦ ▄▛▀▀ ☾ ▀▀▜▄ ✦", PALETTE["cat_crescent"])
        put_sprite_line(chars, fgs, bgs, hx - 7, hy - 3, "✦ ЛУННАЯ ТЕНЬ ✦", PALETTE["slash_fg"])


    shake_pad = "  " if int(world["screen_shake"] * TARGET_FPS) % 2 == 1 else ""
    lines = ["\033[H"]
    border_col = PALETTE["moon_beam"]

    lines.append(f"{shake_pad}{border_col}╔{BORDER_H}╗{RESET}")

    hp_bars = int(round((hero["hp"] / max(1, hero["max_hp"])) * 16))
    hp_str = "█" * hp_bars + "░" * (16 - hp_bars)
    en_bars = int(round((hero["energy"] / max(1, hero["max_energy"])) * 14))
    en_str = "█" * en_bars + "░" * (14 - en_bars)
    stealth_tag = (
        f"{PALETTE['cat_stealth']}[СТЕЛС: В ТЕНИ ☾ — ВИДНЫ ТОЛЬКО ПОЛУМЕСЯЦ И ГЛАЗА]{RESET}"
        if hero["in_shadow"]
        else f"{PALETTE['lantern_fg']}[НА СВЕТУ]{RESET}"
    )

    lines.append(
        f"{shake_pad}{border_col}║{RESET} "
        f"{BOLD}{PALETTE['cat_crescent']}☾ КОТ «ТЕНЬ» ({hero['style_title']}){RESET} | "
        f"HP:{PALETTE['heal_fg']}[{hp_str}]{hero['hp']}/{hero['max_hp']}{RESET} | "
        f"ЛУНА:{PALETTE['moon_beam']}[{en_str}]{hero['energy']}{RESET} | "
        f"{stealth_tag}"
    )
    lines.append(
        f"{shake_pad}{border_col}║{RESET} "
        f"{PALETTE['cat_scarf']}{hero['form_name']}{RESET} | "
        f"Цепь и Когти: {hero['claw_damage']} | Хвост-Хлыст: {hero['whip_damage']} | "
        f"Броски[F]: {hero['heavy_items']} | Очки: {hero['score']} | "
        f"{PALETTE['lantern_fg']}{world['title']}{RESET}"
    )
    lines.append(f"{shake_pad}{border_col}╠{BORDER_H}╣{RESET}")

    for y in range(VIEW_H):
        row_parts = [f"{shake_pad}{border_col}║{RESET}"]
        cur_fg, cur_bg = "", ""
        for x in range(VIEW_W):
            fg, bg, ch = fgs[y][x], bgs[y][x], chars[y][x]
            if fg != cur_fg or bg != cur_bg:
                row_parts.append(f"{bg}{fg}")
                cur_fg, cur_bg = fg, bg
            row_parts.append(ch)
        row_parts.append(f"{RESET}{border_col}║{RESET}")
        lines.append("".join(row_parts))

    lines.append(f"{shake_pad}{border_col}╠{BORDER_H}╣{RESET}")

    alive_enemies = [e for e in world["enemies"] if e["hp"] > 0]
    if alive_enemies:
        e_summary = " | ".join(
            f"{e['name']} ({e['hp']}/{e['max_hp']} HP)" for e in alive_enemies[:4]
        )
    else:
        e_summary = "ВСЕ ВРАГИ НА ЭТАПЕ ПОВЕРЖЕНЫ! Беги вправо [D] для перехода на следующую локацию >>"

    lines.append(
        f"{shake_pad}{border_col}║{RESET} {PALETTE['rat_fg']}Враги на крыше:{RESET} {e_summary:<90}"
    )
    lines.append(
        f"{shake_pad}{border_col}║{RESET} {PALETTE['moon_beam']}Управление:{RESET} "
        f"[A/D] Бег | [W/Пробел] Прыжок (белый плащ) и Wall-Jump от труб | [E/Z] Прыжок вперёд/назад         "
    )
    lines.append(
        f"{shake_pad}{border_col}║{RESET}             "
        f"[J] Когти и Цепь | [K] Хвост-Хлыст | [L] Суперудар «Лунная Тень» | [F] Бросок | [Q] Выход          "
    )
    lines.append(f"{shake_pad}{border_col}╠{BORDER_H}╣{RESET}")

    msgs = world["messages"][-3:]
    while len(msgs) < 3:
        msgs.insert(0, "")
    for m in msgs:
        lines.append(f"{shake_pad}{border_col}║{RESET} > {m:<105}")

    lines.append(f"{shake_pad}{border_col}╚{BORDER_H}╝{RESET}")

    sys.stdout.write("\n".join(lines))
    sys.stdout.flush()


def render_lose_screen(hero, world):
    """
    Отрисовывает полноценный цветной экран поражения (GAME OVER / LOSE SCREEN)
    с крупным артом расколотого полумесяца и поверженного кота «Тень».
    """
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
    red = PALETTE["danger_fg"]
    dim_blue = PALETTE["cat_suit"]
    white = PALETTE["cat_crescent"]
    puddle = PALETTE["puddle_fg"]
    yellow = PALETTE["lantern_fg"]
    bg_dark = PALETTE["night_bg"]

    last_event = world["messages"][-1] if world["messages"] else "Тень пал в неравном бою..."

    art_lines = [
        f"{red}╔{'═' * 96}╗{RESET}",
        f"{red}║{bg_dark}{' ' * 96}{RESET}{red}║{RESET}",
        f"{red}║{bg_dark}   {BOLD}{red}███╗   ███╗ ██╗  ██╗ ███████╗ ███╗   ██╗    ██████╗   █████╗      ██╗  ██╗  █████╗  ██████╗ {RESET}{bg_dark}  {red}║{RESET}",
        f"{red}║{bg_dark}   {BOLD}{red}████╗ ████║ ██║  ██║ ██╔════╝ ████╗  ██║    ██╔══██╗ ██╔══██╗    ██║  ██║ ██╔══██╗ ██╔══██╗{RESET}{bg_dark}  {red}║{RESET}",
        f"{red}║{bg_dark}   {BOLD}{red}██╔████╔██║ ███████║ █████╗   ██╔██╗ ██║    ██████╔╝ ███████║   ███████║ ███████║ ██████╔╝{RESET}{bg_dark}  {red}║{RESET}",
        f"{red}║{bg_dark}   {BOLD}{red}██║╚██╔╝██║ ██╔══██║ ██╔══╝   ██║╚██╗██║    ██╔═══╝  ██╔══██║   ██╔══██║ ██╔══██║ ██╔══██╗{RESET}{bg_dark}  {red}║{RESET}",
        f"{red}║{bg_dark}   {BOLD}{red}██║ ╚═╝ ██║ ██║  ██║ ███████╗ ██║ ╚████║    ██║      ██║  ██║   ██║  ██║ ██║  ██║ ██║  ██║{RESET}{bg_dark}  {red}║{RESET}",
        f"{red}║{bg_dark}{' ' * 96}{RESET}{red}║{RESET}",
        f"{red}║{bg_dark}                     { BOLD }{red}П О Р А Ж Е Н И Е   —   Л У Н А   П О Г А С Л А{RESET}{bg_dark}                             {red}║{RESET}",
        f"{red}╠{'═' * 96}╣{RESET}",
        f"{red}║{bg_dark}{' ' * 96}{RESET}{red}║{RESET}",
        f"{red}║{bg_dark}                                        {dim_blue}▄▄█████▄▄{RESET}{bg_dark}                                               {red}║{RESET}",
        f"{red}║{bg_dark}                                      {dim_blue}▄██▛▀{red}  ╱  {dim_blue}▀▜██▄{RESET}{bg_dark}                                           {red}║{RESET}",
        f"{red}║{bg_dark}                                     {dim_blue}▐██▌   {red}⚡{white}☾{red}╱   {dim_blue}▐██▌{RESET}{bg_dark}                                          {red}║{RESET}",
        f"{red}║{bg_dark}                                      {dim_blue}▀██▙▄{red} ╱   {dim_blue}▄▟██▀{RESET}{bg_dark}                                           {red}║{RESET}",
        f"{red}║{bg_dark}                                        {dim_blue}▀▀█████▀▀{RESET}{bg_dark}                                               {red}║{RESET}",
        f"{red}║{bg_dark}{' ' * 96}{RESET}{red}║{RESET}",
        f"{red}║{bg_dark}                                   {dim_blue}/\\___/\\{RESET}{bg_dark}                                                      {red}║{RESET}",
        f"{red}║{bg_dark}                         {dim_blue}~═══════▄▐█{red} x x {dim_blue}█▌▄▄═══════╗{RESET}{bg_dark}                                           {red}║{RESET}",
        f"{red}║{bg_dark}                                {dim_blue}╱▐████{white} ☾ {dim_blue}████▌╲     ╬¤{RESET}{bg_dark}                                          {red}║{RESET}",
        f"{red}║{bg_dark}                   {puddle}≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈▀▀▀▀▀▀▀▀▀▀▀≈≈≈≈≈≈≈☾≈≈≈≈≈≈≈≈≈≈≈≈≈{RESET}{bg_dark}                              {red}║{RESET}",
        f"{red}║{bg_dark}{' ' * 96}{RESET}{red}║{RESET}",
        f"{red}╠{'═' * 96}╣{RESET}",
        f"{red}║{RESET}  {yellow}Локация гибели:{RESET} {world['title']:<77} {red}║{RESET}",
        f"{red}║{RESET}  {yellow}Последний удар:{RESET} {last_event:<77} {red}║{RESET}",
        f"{red}║{RESET}  {yellow}Герой и форма :{RESET} {hero['name']} ({hero['style_title']} — {hero['form_name']}){' ' * max(0, 50 - len(hero['style_title']) - len(hero['form_name']))} {red}║{RESET}",
        f"{red}║{RESET}  {yellow}Итоговый счёт :{RESET} {BOLD}{white}{hero['score']} очков{RESET} (Уровень {hero['level']}, Собрано жетонов: {hero['coins']}){' ' * 40} {red}║{RESET}",
        f"{red}╠{'═' * 96}╣{RESET}",
        f"{red}║{RESET}  {white}Нажми [R] — Взять реванш и начать заново   |   Нажми [Q] или [Enter] — Завершить партию{RESET}       {red}║{RESET}",
        f"{red}╚{'═' * 96}╝{RESET}",
    ]
    print("\n".join(art_lines))


def render_victory_screen(hero, world):
    """Отрисовывает финальный экран победы над Крысиным Бароном."""
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
    gold = PALETTE["baron_fg"]
    cyan = PALETTE["moon_beam"]
    white = PALETTE["cat_crescent"]
    bg_dark = PALETTE["night_bg"]

    art_lines = [
        f"{gold}╔{'═' * 96}╗{RESET}",
        f"{gold}║{bg_dark}{' ' * 96}{RESET}{gold}║{RESET}",
        f"{gold}║{bg_dark}                 {BOLD}{gold}☾  П О Б Е Д А !   Л Е Г Е Н Д А   Н О Ч Н Ы Х   К Р Ы Ш  ☾{RESET}{bg_dark}                    {gold}║{RESET}",
        f"{gold}║{bg_dark}{' ' * 96}{RESET}{gold}║{RESET}",
        f"{gold}║{bg_dark}                                         {white}/\\   /\\{RESET}{bg_dark}                                                {gold}║{RESET}",
        f"{gold}║{bg_dark}                                        {cyan}▐█ {white}▀ ▀{cyan} █▌{RESET}{bg_dark}                                               {gold}║{RESET}",
        f"{gold}║{bg_dark}                                      {cyan}~══╡█████╞╗{RESET}{bg_dark}                                               {gold}║{RESET}",
        f"{gold}║{bg_dark}                                      {white}◢▀▀▌█ {gold}☾{white} █▐▀▀◣{RESET}{bg_dark}                                             {gold}║{RESET}",
        f"{gold}║{bg_dark}                                      {white}▀══▌█████▐══▀{RESET}{bg_dark}                                             {gold}║{RESET}",
        f"{gold}║{bg_dark}                                         {cyan}▐█▌ ▐█╬¤{RESET}{bg_dark}                                               {gold}║{RESET}",
        f"{gold}║{bg_dark}                                         {cyan}▀▀   ▀▀{RESET}{bg_dark}                                                {gold}║{RESET}",
        f"{gold}║{bg_dark}{' ' * 96}{RESET}{gold}║{RESET}",
        f"{gold}╠{'═' * 96}╣{RESET}",
        f"{gold}║{RESET}  Крысиный Барон повержен! Ночные улицы и крыши под защитой кота «{hero['name']}»!                       {gold}║{RESET}",
        f"{gold}║{RESET}  Пробуждённая форма: {cyan}{hero['form_name']}{RESET} | Стиль: {white}{hero['style_title']}{RESET} | Итоговый счёт: {BOLD}{gold}{hero['score']} очков{RESET}          {gold}║{RESET}",
        f"{gold}╚{'═' * 96}╝{RESET}",
    ]
    print("\n".join(art_lines))






def save_and_load_records(filepath, new_record=None):
    """Сохраняет результат партии в файл и возвращает список лучших результатов."""
    if not isinstance(filepath, str) or not filepath.strip():
        raise ValueError("Путь к файлу рекордов не может быть пустым.")

    records = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) == 5:
                        try:
                            records.append({
                                "name": parts[0],
                                "style": parts[1],
                                "outcome": parts[2],
                                "difficulty": parts[3],
                                "score": int(parts[4]),
                            })
                        except ValueError:
                            continue
        except OSError:
            records = []

    if new_record is not None:
        if not isinstance(new_record, dict) or "score" not in new_record:
            raise ValueError("Некорректный формат записи рекорда.")
        records.append({
            "name": str(new_record.get("name", "Тень")),
            "style": str(new_record.get("style", "claws")),
            "outcome": str(new_record.get("outcome", "Победа")),
            "difficulty": str(new_record.get("difficulty", "normal")),
            "score": int(new_record["score"]),
        })
        records.sort(key=lambda r: r["score"], reverse=True)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                for r in records[:15]:
                    f.write(
                        f"{r['name']}|{r['style']}|{r['outcome']}|"
                        f"{r['difficulty']}|{r['score']}\n"
                    )
        except OSError:
            pass

    records.sort(key=lambda r: r["score"], reverse=True)
    return records[:10]


def read_pending_keys():
    """Считывает ВСЕ накопленные нажатия без блокировки (для 60 FPS)."""
    keys = []
    if not HAS_MSVCRT:
        return keys
    arrow_map = {"K": "a", "M": "d", "H": "w", "P": "s"}
    try:
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                ext = msvcrt.getwch()
                key = arrow_map.get(ext, "")
                if key:
                    keys.append(key)
            else:
                keys.append(ch.lower())
    except Exception:
        return keys
    return keys


def read_realtime_command(timeout=0.0):
    """Совместимый алиас: возвращает последнее нажатие без блокирующего sleep."""
    keys = read_pending_keys()
    return keys[-1] if keys else None


def flush_console_input():
    """Очищает буфер ввода консоли, чтобы нажатия в игре не попали в input()."""
    if HAS_MSVCRT:
        try:
            while msvcrt.kbhit():
                msvcrt.getwch()
        except Exception:
            pass


def run_shadow_platformer_cmd():
    """Главный цикл консольного платформера «Тень: Ночные улицы и Крыши»."""
    init_windows_console()
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

    print(f"{PALETTE['moon_beam']}╔{'═' * 88}╗{RESET}")
    print(
        f"{PALETTE['moon_beam']}║{RESET} "
        f"{BOLD}{PALETTE['cat_crescent']}☾ КОТ «ТЕНЬ»: НОЧНЫЕ УЛИЦЫ И КРЫШИ — КРУПНЫЙ МАСШТАБ (7-СТРОЧНЫЙ СПРАЙТ ГЕРОЯ) ☾{RESET}       "
        f"{PALETTE['moon_beam']}║{RESET}"
    )
    print(f"{PALETTE['moon_beam']}╠{'═' * 88}╣{RESET}")
    print(
        f"{PALETTE['moon_beam']}║{RESET}     {PALETTE['cat_suit']}/\\   /\\{RESET}      "
        f"• Чёрный кот-супергерой. Глаза — ярко-белые щели без зрачков ({PALETTE['cat_eyes']}▀ ▀{RESET}).   {PALETTE['moon_beam']}║{RESET}"
    )
    print(
        f"{PALETTE['moon_beam']}║{RESET}    {PALETTE['cat_suit']}▐█{RESET} {PALETTE['cat_eyes']}▀ ▀{RESET} {PALETTE['cat_suit']}█▌{RESET}     "
        f"• Хвост обмотан вокруг шеи как шарф ({PALETTE['cat_scarf']}~══╡█████╞╗{RESET}).                    {PALETTE['moon_beam']}║{RESET}"
    )
    print(
        f"{PALETTE['moon_beam']}║{RESET}  {PALETTE['cat_scarf']}~══╡█████╞╗{RESET}     "
        f"• На груди светится серебряный полумесяц ({PALETTE['cat_crescent']}☾{RESET}).                         {PALETTE['moon_beam']}║{RESET}"
    )
    print(
        f"{PALETTE['moon_beam']}║{RESET}    {PALETTE['cat_suit']}╱▐█{RESET} {PALETTE['cat_crescent']}☾{RESET} {PALETTE['cat_suit']}█▌╲{RESET}     "
        f"• При прыжке распахивается белая подкладка плаща ({PALETTE['cat_cape_white']}◢▀▀▌█ ☾ █▐▀▀◣{RESET}).     {PALETTE['moon_beam']}║{RESET}"
    )
    print(
        f"{PALETTE['moon_beam']}║{RESET}   {PALETTE['cat_suit']}▐▓▌█████▐▓➢{RESET}    "
        f"• На лапе — серебряная цепочка ({PALETTE['cat_chain']}╬¤{RESET}). В тени видны лишь глаза и {PALETTE['cat_crescent']}☾{RESET}!     {PALETTE['moon_beam']}║{RESET}"
    )
    print(
        f"{PALETTE['moon_beam']}║{RESET}     {PALETTE['cat_chain']}▐█▌ ▐█╬¤{RESET}                                                                           "
        f"{PALETTE['moon_beam']}║{RESET}"
    )
    print(f"{PALETTE['moon_beam']}╚{'═' * 88}╝{RESET}\n")

    print("Выбери уровень сложности:")
    print("  1 — Лёгкий (больше здоровья, враги слабее)")
    print("  2 — Нормальный (классический баланс ночных крыш)")
    print("  3 — Сложный (опасные банды, высокий урон босса)")
    diff_map = {"1": "easy", "2": "normal", "3": "hard"}
    diff_choice = input("\nТвой выбор [1-3, по умолчанию 2]: ").strip()
    difficulty = diff_map.get(diff_choice, "normal")

    print("\nВыбери боевой стиль костюма кота «Тень»:")
    print("  1 — Серебряный Коготь (сокрушительный ближний бой когтями и цепью)")
    print("  2 — Хвост-Хлыст (длинный удар хвостом и пробитие щита Барона сверху)")
    print("  3 — Лунный Призрак (больше энергии для телепорта за спину «Лунная Тень»)")
    style_map = {"1": "claws", "2": "whip", "3": "phantom"}
    style_choice = input("\nТвой выбор [1-3, по умолчанию 1]: ").strip()
    suit_style = style_map.get(style_choice, "claws")

    hero = create_shadow_hero("Тень", suit_style, difficulty)
    current_stage = 1
    world = create_stage_world(current_stage, difficulty)

    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
    outcome = "Поражение"

    try:
        start_time = time.perf_counter()
        last_time = start_time
        frame_count = 0
        fps = 0.0
        while True:
            frame_start = time.perf_counter()
            game_dt = min(MAX_FRAME_DT, max(0.0, frame_start - last_time))
            dt = game_dt * SPEED_MULTIPLIER
            last_time = frame_start


            if hero["hp"] <= 0:
                outcome = "Поражение"
                flush_console_input()
                try:
                    render_lose_screen(hero, world)
                except Exception:
                    print(
                        f"\n{PALETTE['danger_fg']}"
                        "П О Р А Ж Е Н И Е   —   Л У Н А   П О Г А С Л А"
                        f"{RESET}"
                    )
                retry_key = ""
                try:
                    flush_console_input()
                    retry_key = input(
                        "\nВыбор [R - Реванш / Enter - Завершить]: "
                    ).strip().lower()
                except (EOFError, KeyboardInterrupt):
                    retry_key = ""
                except Exception:
                    retry_key = ""

                if retry_key in ("r", "к"):
                    hero = create_shadow_hero("Тень", suit_style, difficulty)
                    current_stage = 1
                    world = create_stage_world(current_stage, difficulty)
                    sys.stdout.write("\033[2J\033[H")
                    sys.stdout.flush()
                    last_time = time.perf_counter()
                    continue
                break


            alive_enemies = [e for e in world["enemies"] if e["hp"] > 0]
            if not alive_enemies:
                if current_stage == 4:
                    outcome = "Победа"
                    hero["score"] += 500
                    try:
                        render_victory_screen(hero, world)
                    except Exception:
                        print(
                            f"\n{PALETTE['baron_fg']}"
                            "☾ ПОБЕДА! Крысиный Барон повержен!"
                            f"{RESET}"
                        )
                    break
                elif hero["x"] >= WORLD_W - 25:
                    current_stage += 1
                    world = create_stage_world(current_stage, difficulty)
                    hero["x"] = 14.0
                    hero["y"] = float(GROUND_Y - 1)
                    hero["hp"] = min(hero["max_hp"], hero["hp"] + 35)
                    hero["energy"] = min(hero["max_energy"], hero["energy"] + 45)
                    last_time = time.perf_counter()
                    continue


            keys = read_pending_keys()
            key_set = set(keys)
            move_dir = 0
            jump_pressed = False

            if any(k in key_set for k in ("q", "й", "\x1b")):
                outcome = "Выход"
                print("\nВыход из игры...")
                break

            move_left = any(k in key_set for k in ("a", "ф"))
            move_right = any(k in key_set for k in ("d", "в"))
            if move_left and not move_right:
                move_dir = -1
            elif move_right and not move_left:
                move_dir = 1

            if any(k in key_set for k in ("w", "ц", " ", "\r")):
                jump_pressed = True
            if any(k in key_set for k in ("e", "у")):
                move_dir = 1
                jump_pressed = True
            if any(k in key_set for k in ("z", "я")):
                move_dir = -1
                jump_pressed = True

            if any(k in key_set for k in ("j", "о")):
                perform_hero_attack(hero, world, "claws")
            if any(k in key_set for k in ("k", "л")):
                perform_hero_attack(hero, world, "whip")
            if any(k in key_set for k in ("l", "д")):
                perform_hero_attack(hero, world, "lunar")
            if any(k in key_set for k in ("f", "а")):
                perform_hero_attack(hero, world, "throw")


            update_hero_physics(hero, world, move_dir, jump_pressed, dt=dt)
            update_enemies_and_environment(hero, world, dt=dt)


            render_cmd_frame(hero, world)


            frame_count += 1
            now = time.perf_counter()
            elapsed_total = now - start_time
            if elapsed_total >= 1.0:
                fps = frame_count / elapsed_total
                frame_count = 0
                start_time = now
            time.sleep(max(0.0, FRAME_TIME - (now - frame_start)))

    finally:
        restore_console()

    records_file = "shadow_rooftops_records.txt"
    top_list = save_and_load_records(
        records_file,
        {
            "name": hero["name"],
            "style": hero["style_title"],
            "outcome": outcome,
            "difficulty": difficulty,
            "score": hero["score"],
        },
    )
    print("\n=== ТАБЛИЦА ЛУЧШИХ РЕЗУЛЬТАТОВ НОЧНЫХ КРЫШ ===")
    for idx, rec in enumerate(top_list[:5], 1):
        print(
            f" {idx}. {rec['name']} ({rec['style']}) | {rec['outcome']} | "
            f"Сложность: {rec['difficulty']} | Очки: {rec['score']}"
        )


if __name__ == "__main__":
    run_shadow_platformer_cmd()
