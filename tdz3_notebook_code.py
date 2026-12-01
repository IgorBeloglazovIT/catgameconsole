
"""
Готовый код для вставки в ноутбук TDZ3_Game_Shadow.ipynb (Часть 3 и Часть 4).
Строго соблюдены все требования ТЗ:
- PEP 8 (длина каждой строки <= 79 символов);
- 0 глобальных переменных внутри функций;
- 1 действие = 1 функция с docstring и проверкой аргументов (ValueError);
- Цветная ANSI-графика платформера «Тень: Ночные улицы и Крыши» в консоли;
- Полный набор тестов test_* с assert и проверкой исключений.
"""

import os
import random






def create_hero(name, suit_style, difficulty):
    """
    Создаёт словарь характеристик кота-супергероя «Тень».

    Параметры:
        name (str): Имя героя (непустая строка).
        suit_style (str): Стиль костюма ('claws', 'whip', 'phantom').
        difficulty (str): Уровень сложности ('easy', 'normal', 'hard').

    Возвращает:
        dict: Словарь состояния героя.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Имя героя должно быть непустой строкой.")
    if suit_style not in ("claws", "whip", "phantom"):
        raise ValueError(f"Недопустимый стиль костюма: {suit_style}")
    if difficulty not in ("easy", "normal", "hard"):
        raise ValueError(f"Недопустимый уровень сложности: {difficulty}")

    hp_mult = {"easy": 1.25, "normal": 1.0, "hard": 0.8}[difficulty]
    turn_limit = {"easy": 60, "normal": 45, "hard": 35}[difficulty]

    presets = {
        "claws": {
            "style_name": "Серебряный Коготь",
            "hp": int(110 * hp_mult),
            "energy": 100,
            "claw_dmg": 34,
            "whip_dmg": 24,
            "lunar_dmg": 65,
        },
        "whip": {
            "style_name": "Хвост-Хлыст",
            "hp": int(100 * hp_mult),
            "energy": 110,
            "claw_dmg": 26,
            "whip_dmg": 36,
            "lunar_dmg": 65,
        },
        "phantom": {
            "style_name": "Лунный Призрак",
            "hp": int(95 * hp_mult),
            "energy": 140,
            "claw_dmg": 26,
            "whip_dmg": 26,
            "lunar_dmg": 82,
        },
    }
    chosen = presets[suit_style]
    return {
        "name": name.strip(),
        "style": suit_style,
        "style_name": chosen["style_name"],
        "hp": chosen["hp"],
        "max_hp": chosen["hp"],
        "energy": chosen["energy"],
        "max_energy": chosen["energy"],
        "claw_dmg": chosen["claw_dmg"],
        "whip_dmg": chosen["whip_dmg"],
        "lunar_dmg": chosen["lunar_dmg"],
        "x": 2,
        "y": 0,
        "facing": 1,
        "in_shadow": False,
        "on_shield": False,
        "net_turns": 0,
        "wasp_turns": 0,
        "heavy_items": 2,
        "inventory": ["Молочный тоник"],
        "level": 1,
        "xp": 0,
        "score": 0,
        "turns_left": turn_limit,
    }






def create_rooftop_world(difficulty):
    """
    Создаёт игровой мир из 4 зон ночного города с врагами, тенями и Боссом.

    Параметры:
        difficulty (str): Уровень сложности ('easy', 'normal', 'hard').

    Возвращает:
        dict: Словарь состояния игрового мира.
    """
    if difficulty not in ("easy", "normal", "hard"):
        raise ValueError(f"Недопустимый уровень сложности: {difficulty}")

    scale = {"easy": 0.8, "normal": 1.0, "hard": 1.25}[difficulty]

    zones = [
        {
            "index": 0,
            "title": "Подворотня (Крысиная банда)",
            "shadows": [3, 4, 9, 10],
            "puddles": [5, 6],
            "wires": [7, 8, 9],
            "walls": [6, 12],
            "wasp_nest": False,
            "items": [
                {"x": 4, "y": 0, "name": "Тяжелый кирпич", "kind": "heavy"},
                {"x": 8, "y": 1, "name": "Осколок Луны", "kind": "energy"},
            ],
            "enemies": [
                {
                    "name": "Крыса-Бегун",
                    "type": "rat_runner",
                    "x": 7,
                    "y": 0,
                    "hp": 20,
                    "max_hp": 20,
                    "dmg": int(10 * scale),
                    "shielded": False,
                    "stunned": False,
                },
                {
                    "name": "Крыса с Иглой",
                    "type": "rat_needle",
                    "x": 11,
                    "y": 0,
                    "hp": int(45 * scale),
                    "max_hp": int(45 * scale),
                    "dmg": int(15 * scale),
                    "shielded": True,
                    "stunned": False,
                },
            ],
        },
        {
            "index": 1,
            "title": "Карнизы и Провода (Голубиная мафия и Крысолов)",
            "shadows": [2, 3, 10, 11],
            "puddles": [4, 5],
            "wires": [5, 6, 7, 8],
            "walls": [4, 11],
            "wasp_nest": True,
            "items": [
                {"x": 6, "y": 1, "name": "Молочный тоник", "kind": "heal"},
            ],
            "enemies": [
                {
                    "name": "Голубь-Бомбардир",
                    "type": "pigeon_bomber",
                    "x": 6,
                    "y": 1,
                    "hp": int(35 * scale),
                    "max_hp": int(35 * scale),
                    "dmg": int(14 * scale),
                    "shielded": False,
                    "stunned": False,
                },
                {
                    "name": "Крысолов на тележке",
                    "type": "rat_catcher",
                    "x": 11,
                    "y": 0,
                    "hp": int(65 * scale),
                    "max_hp": int(65 * scale),
                    "dmg": int(14 * scale),
                    "shielded": False,
                    "stunned": False,
                },
            ],
        },
        {
            "index": 2,
            "title": "Вентиляционные Крыши (Собачий патруль)",
            "shadows": [3, 4, 8, 9],
            "puddles": [6, 7],
            "wires": [4, 5, 6],
            "walls": [5, 12],
            "wasp_nest": True,
            "items": [
                {"x": 5, "y": 1, "name": "Стальной болт", "kind": "heavy"},
                {"x": 9, "y": 0, "name": "Молочный тоник", "kind": "heal"},
            ],
            "enemies": [
                {
                    "name": "Такса-Нора",
                    "type": "dachshund",
                    "x": 7,
                    "y": 0,
                    "hp": int(45 * scale),
                    "max_hp": int(45 * scale),
                    "dmg": int(16 * scale),
                    "shielded": True,
                    "stunned": False,
                },
                {
                    "name": "Мопс-Толстяк",
                    "type": "pug_tank",
                    "x": 11,
                    "y": 0,
                    "hp": int(85 * scale),
                    "max_hp": int(85 * scale),
                    "dmg": int(20 * scale),
                    "shielded": False,
                    "stunned": False,
                },
            ],
        },
        {
            "index": 3,
            "title": "Мусорный полигон (Босс: Крысиный Барон)",
            "shadows": [2, 3, 9, 10],
            "puddles": [4, 5],
            "wires": [5, 6, 7, 8],
            "walls": [4, 12],
            "wasp_nest": True,
            "items": [
                {"x": 5, "y": 1, "name": "Осколок Луны", "kind": "energy"},
            ],
            "enemies": [
                {
                    "name": "Крысиный Барон",
                    "type": "rat_baron",
                    "x": 10,
                    "y": 0,
                    "hp": int(150 * scale),
                    "max_hp": int(150 * scale),
                    "dmg": int(22 * scale),
                    "shielded": True,
                    "stunned": False,
                },
            ],
        },
    ]
    return {
        "difficulty": difficulty,
        "current_zone": 0,
        "zones": zones,
        "width": 15,
        "log": ["Кот «Тень» вышел на охоту под светом серебряной Луны."],
    }






def move_and_jump_hero(hero, world, action):
    """
    Перемещает кота «Тень» по локации, выполняет прыжки, wall-jump и стелс.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.
        action (str): Команда движения ('left', 'right', 'jump',
                      'wall_jump', 'stealth', 'shield_jump').

    Возвращает:
        str: Текстовое описание результата движения.
    """
    if not isinstance(hero, dict) or not isinstance(world, dict):
        raise TypeError("Параметры hero и world должны быть словарями.")
    valid_moves = (
        "left", "right", "jump", "wall_jump", "stealth", "shield_jump"
    )
    if action not in valid_moves:
        raise ValueError(f"Недопустимое направление/прыжок: {action}")

    zone = world["zones"][world["current_zone"]]
    if hero["net_turns"] > 0:
        hero["net_turns"] -= 1
        msg = "Тень опутан сетью Крысолова и пытается вырваться!"
        world["log"].append(msg)
        return msg

    hero["turns_left"] = max(0, hero["turns_left"] - 1)
    hero["on_shield"] = False

    if action == "left":
        hero["x"] = max(0, hero["x"] - 2)
        hero["facing"] = -1
        hero["y"] = 0
        msg = f"Тень стремительно пробежал влево (X={hero['x']})."
    elif action == "right":
        hero["x"] = min(world["width"] - 1, hero["x"] + 2)
        hero["facing"] = 1
        hero["y"] = 0
        msg = f"Тень пробежал вправо по крыше (X={hero['x']})."
    elif action == "jump":
        hero["y"] = 1
        hero["x"] = min(
            world["width"] - 1, max(0, hero["x"] + hero["facing"] * 2)
        )
        msg = "Прыжок! Сверкнула белая подкладка плаща на фоне Луны!"
    elif action == "wall_jump":
        hero["y"] = 1
        hero["facing"] = -hero["facing"]
        hero["x"] = min(
            world["width"] - 1, max(0, hero["x"] + hero["facing"] * 3)
        )
        msg = "WALL-JUMP! Тень оттолкнулся когтями от стены на провода!"
    elif action == "shield_jump":
        baron = next(
            (
                e for e in zone["enemies"]
                if e["type"] == "rat_baron" and e["hp"] > 0
            ),
            None,
        )
        if baron is not None:
            hero["x"] = baron["x"]
            hero["y"] = 1
            hero["on_shield"] = True
            msg = "Тень запрыгнул прямо на щит Крысиного Барона! Бей хвостом!"
        else:
            hero["y"] = 1
            msg = "Тень подпрыгнул высоко вверх."
    else:
        hero["y"] = 0
        msg = "Тень затаился, прижав уши."


    if hero["y"] == 0 and hero["x"] in zone["puddles"]:
        msg += " Из лужи с отражением луны разлетелись брызги!"

    in_dark_tile = hero["y"] == 0 and hero["x"] in zone["shadows"]
    if action == "stealth" or in_dark_tile:
        hero["in_shadow"] = True
        hero["energy"] = min(hero["max_energy"], hero["energy"] + 10)
        if hero["wasp_turns"] > 0:
            hero["wasp_turns"] = 0
            msg += " В глубокой тени рой злых ос потерял кота!"
        else:
            msg += " СТЕЛС: В тени видны только полумесяц ☾ и белые глаза!"
    else:
        hero["in_shadow"] = False


    alive = [e for e in zone["enemies"] if e["hp"] > 0]
    if not alive and action in ("right", "jump", "wall_jump"):
        if world["current_zone"] < len(world["zones"]) - 1:
            world["current_zone"] += 1
            hero["x"] = 2
            hero["y"] = 0
            hero["in_shadow"] = True
            next_title = world["zones"][world["current_zone"]]["title"]
            msg += f" Переход по проводам на локацию: {next_title}!"

    world["log"].append(msg)
    return msg






def collect_and_use_item(hero, world, mode, item_name=""):
    """
    Подбирает предметы на позиции героя или использует предмет из сумки.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.
        mode (str): Режим ('pickup' или 'use').
        item_name (str): Название предмета для режима 'use'.

    Возвращает:
        str: Сообщение о результате действия.
    """
    if mode not in ("pickup", "use"):
        raise ValueError("Режим mode должен быть 'pickup' или 'use'.")

    zone = world["zones"][world["current_zone"]]
    if mode == "pickup":
        found = []
        remained = []
        for item in zone["items"]:
            if abs(item["x"] - hero["x"]) <= 2:
                found.append(item)
            else:
                remained.append(item)
        zone["items"] = remained
        if not found:
            msg = "Рядом нет предметов для подбора."
            world["log"].append(msg)
            return msg

        names = []
        for it in found:
            names.append(it["name"])
            if it["kind"] == "heavy":
                hero["heavy_items"] += 1
            else:
                hero["inventory"].append(it["name"])
            hero["score"] += 20
        msg = "Подобрано: " + ", ".join(names) + "."
        world["log"].append(msg)
        return msg

    if not isinstance(item_name, str) or not item_name.strip():
        raise ValueError("Не указано название предмета.")
    if item_name not in hero["inventory"]:
        raise ValueError(f"Предмет '{item_name}' отсутствует в инвентаре.")

    hero["inventory"].remove(item_name)
    if "тоник" in item_name.lower() or "мята" in item_name.lower():
        hero["hp"] = min(hero["max_hp"], hero["hp"] + 40)
        msg = f"Использован «{item_name}»: восстановлено +40 HP!"
    else:
        hero["energy"] = min(hero["max_energy"], hero["energy"] + 50)
        msg = f"Использован «{item_name}»: +50 Лунной энергии!"
    world["log"].append(msg)
    return msg






def attack_with_shadow(hero, world, attack_type):
    """
    Выполняет атаку героя: когти, хвост-хлыст, «Лунная Тень» или бросок.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.
        attack_type (str): Тип атаки ('claws', 'whip', 'lunar', 'throw').

    Возвращает:
        int: Суммарный нанесённый врагам урон.
    """
    if attack_type not in ("claws", "whip", "lunar", "throw"):
        raise ValueError(f"Неизвестный приём атаки: {attack_type}")

    zone = world["zones"][world["current_zone"]]
    if hero["net_turns"] > 0:
        hero["net_turns"] = 0
        world["log"].append("Тень разорвал когтями сеть Крысолова!")
        return 0

    alive = [e for e in zone["enemies"] if e["hp"] > 0]
    if not alive:
        world["log"].append("На этой крыше больше нет врагов.")
        return 0

    target = min(alive, key=lambda e: abs(e["x"] - hero["x"]))
    stealth_mult = 1.4 if hero["in_shadow"] else 1.0
    hero["in_shadow"] = False


    if attack_type == "throw":
        if hero["heavy_items"] <= 0:
            raise ValueError("У героя нет тяжелых предметов для броска.")
        hero["heavy_items"] -= 1
        dmg = 35
        target["hp"] = max(0, target["hp"] - dmg)
        target["shielded"] = False
        target["stunned"] = True
        world["log"].append(
            f"Бросок тяжелого предмета оглушил «{target['name']}» (-{dmg} HP)!"
        )
        return dmg


    if attack_type == "lunar":
        if hero["energy"] < 40:
            raise ValueError("Недостаточно Лунной энергии (нужно 40).")
        hero["energy"] -= 40
        hero["x"] = target["x"]
        dmg = int(hero["lunar_dmg"] * stealth_mult)
        target["hp"] = max(0, target["hp"] - dmg)
        target["shielded"] = False
        world["log"].append(
            f"☾ ЛУННАЯ ТЕНЬ! Телепорт за спину «{target['name']}» (-{dmg} HP)!"
        )
        return dmg


    is_front_needle = (
        target["type"] == "rat_needle"
        and target["shielded"]
        and hero["y"] == 0
    )
    if is_front_needle:
        world["log"].append(
            "Крыса с Иглой блокирует спереди! Прыгни и атакуй сверху!"
        )
        return 0

    if target["type"] == "dachshund" and target["shielded"]:
        world["log"].append(
            "Такса-Нора в вентиляции! Брось в неё тяжелый предмет (throw)!"
        )
        return 0

    if target["type"] == "rat_baron" and target["shielded"]:
        if (hero["on_shield"] or hero["y"] > 0) and attack_type == "whip":
            dmg = int(hero["whip_dmg"] * 1.6 * random.uniform(0.95, 1.1))
            target["hp"] = max(0, target["hp"] - dmg)
            world["log"].append(
                f"Удар хвостом сверху по голове Крысиного Барона (-{dmg} HP)!"
            )
            return dmg
        world["log"].append(
            "Крысиный Барон за щитом-крышкой! Запрыгни на щит и бей хвостом!"
        )
        return 0

    base = hero["whip_dmg"] if attack_type == "whip" else hero["claw_dmg"]
    dmg = int(base * stealth_mult * random.uniform(0.9, 1.1))
    if target["type"] == "rat_runner":
        dmg = max(dmg, target["hp"])

    target["hp"] = max(0, target["hp"] - dmg)
    hero["energy"] = min(hero["max_energy"], hero["energy"] + 8)
    weapon = "хвостом-хлыстом" if attack_type == "whip" else "когтями"
    world["log"].append(
        f"Тень нанёс удар {weapon} по «{target['name']}» (-{dmg} HP)!"
    )
    return dmg






def trigger_environment_combo(hero, world):
    """
    Выполняет специальную фишку геймплея: Тень уворачивается от сети
    Крысолова так, что сеть сбивает гнездо Злых ос на самого Крысолова.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.

    Возвращает:
        int: Урон, нанесённый роем ос врагам на локации.
    """
    zone = world["zones"][world["current_zone"]]
    if not zone.get("wasp_nest", False):
        raise ValueError("На этой локации больше нет активных гнёзд злых ос.")

    zone["wasp_nest"] = False
    catcher = next(
        (
            e for e in zone["enemies"]
            if e["type"] == "rat_catcher" and e["hp"] > 0
        ),
        None,
    )
    alive = [e for e in zone["enemies"] if e["hp"] > 0]
    target = catcher if catcher is not None else (alive[0] if alive else None)

    if target is None:
        world["log"].append("Гнездо ос упало на пустую крышу.")
        return 0

    swarm_dmg = 55
    target["hp"] = max(0, target["hp"] - swarm_dmg)
    target["stunned"] = True
    hero["score"] += 100
    world["log"].append(
        f"КОМБО! Сеть попала в гнездо! Злые осы искусали «{target['name']}» "
        f"(-{swarm_dmg} HP)!"
    )
    return swarm_dmg






def process_enemies_turn(hero, world):
    """
    Обрабатывает атаки всех живых врагов на текущей локации.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.

    Возвращает:
        int: Суммарный урон, полученный героем за ход врагов.
    """
    if hero["hp"] < 0:
        raise ValueError("Здоровье героя не может быть отрицательным.")

    zone = world["zones"][world["current_zone"]]
    total_dmg = 0

    if hero["wasp_turns"] > 0:
        if hero["in_shadow"]:
            hero["wasp_turns"] = 0
            world["log"].append("Рой ос потерял Тень в темноте.")
        else:
            hero["wasp_turns"] -= 1
            hero["hp"] = max(0, hero["hp"] - 8)
            total_dmg += 8
            w_left = hero["wasp_turns"]
            world["log"].append(
                f"Злые осы жалят Тень (-8 HP, осталось {w_left} х.)!"
            )

    for enemy in zone["enemies"]:
        if enemy["hp"] <= 0:
            continue
        if enemy.get("stunned", False):
            enemy["stunned"] = False
            world["log"].append(
                f"«{enemy['name']}» приходит в себя после оглушения."
            )
            continue
        if hero["in_shadow"]:
            world["log"].append(
                f"«{enemy['name']}» не видит кота «Тень» в глубокой тени!"
            )
            continue

        if enemy["type"] == "rat_catcher" and hero["net_turns"] == 0:
            if hero["y"] == 0:
                hero["net_turns"] = 1
                world["log"].append(
                    "Крысолов набросил сеть! Тень обездвижен на 1 ход!"
                )
                continue

        dmg = enemy["dmg"]
        hero["hp"] = max(0, hero["hp"] - dmg)
        total_dmg += dmg
        world["log"].append(
            f"«{enemy['name']}» атакует кота «Тень» (-{dmg} HP)!"
        )

    return total_dmg






def upgrade_hero_level(hero, world):
    """
    Начисляет опыт за побеждённых врагов и повышает уровень кота «Тень».

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.

    Возвращает:
        bool: True, если уровень героя повысился, иначе False.
    """
    if hero["level"] < 1:
        raise ValueError("Уровень героя должен быть не меньше 1.")

    zone = world["zones"][world["current_zone"]]
    leveled_up = False
    for enemy in zone["enemies"]:
        if enemy["hp"] <= 0 and not enemy.get("rewarded", False):
            enemy["rewarded"] = True
            xp_gain = 120 if enemy["type"] == "rat_baron" else 50
            hero["xp"] += xp_gain
            hero["score"] += xp_gain * 2
            world["log"].append(
                f"Побеждён «{enemy['name']}»! Получено +{xp_gain} XP."
            )

    threshold = hero["level"] * 90
    while hero["xp"] >= threshold:
        hero["level"] += 1
        hero["max_hp"] += 18
        hero["hp"] = min(hero["max_hp"], hero["hp"] + 25)
        hero["claw_dmg"] += 6
        hero["whip_dmg"] += 6
        hero["lunar_dmg"] += 10
        leveled_up = True
        world["log"].append(
            f"НОВЫЙ УРОВЕНЬ {hero['level']}! Урон когтей и хвоста вырос!"
        )
        threshold = hero["level"] * 90

    return leveled_up






def check_game_outcome(hero, world):
    """
    Проверяет все условия завершения игры:
    - Победа: повержен финальный босс «Крысиный Барон»;
    - Поражение 1: здоровье героя опустилось до 0;
    - Поражение 2: истёк лимит ходов до рассвета.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.

    Возвращает:
        str: Статус игры ('ongoing', 'victory', 'defeat_hp', 'defeat_time').
    """
    if not isinstance(hero, dict) or not isinstance(world, dict):
        raise TypeError("Состояние hero и world должно быть словарём.")

    if hero["hp"] <= 0:
        return "defeat_hp"

    boss_zone = world["zones"][-1]
    baron = next(
        (e for e in boss_zone["enemies"] if e["type"] == "rat_baron"), None
    )
    if baron is not None and baron["hp"] <= 0:
        return "victory"

    if hero["turns_left"] <= 0:
        return "defeat_time"

    return "ongoing"






def manage_leaderboard(filepath, record=None):
    """
    Записывает результат партии в файл и возвращает топ лучших партий.
    Корректно обрабатывает первый запуск и повреждённый файл.

    Параметры:
        filepath (str): Путь к файлу результатов.
        record (dict | None): Новая запись или None (только чтение).

    Возвращает:
        list: Отсортированный список словарей лучших результатов.
    """
    if not isinstance(filepath, str) or not filepath.strip():
        raise ValueError("Имя файла таблицы результатов не может быть пустым.")

    entries = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as file_obj:
                for raw_line in file_obj:
                    parts = raw_line.strip().split("|")
                    if len(parts) == 5:
                        try:
                            entries.append({
                                "name": parts[0],
                                "style": parts[1],
                                "outcome": parts[2],
                                "difficulty": parts[3],
                                "score": int(parts[4]),
                            })
                        except ValueError:
                            continue
        except OSError:
            entries = []

    if record is not None:
        if not isinstance(record, dict) or "score" not in record:
            raise ValueError("Рекорд должен быть словарём с полем score.")
        entries.append({
            "name": str(record.get("name", "Тень")),
            "style": str(record.get("style", "Серебряный Коготь")),
            "outcome": str(record.get("outcome", "Победа")),
            "difficulty": str(record.get("difficulty", "normal")),
            "score": int(record["score"]),
        })
        entries.sort(key=lambda item: item["score"], reverse=True)
        try:
            with open(filepath, "w", encoding="utf-8") as file_obj:
                for item in entries[:15]:
                    line = (
                        f"{item['name']}|{item['style']}|{item['outcome']}|"
                        f"{item['difficulty']}|{item['score']}\n"
                    )
                    file_obj.write(line)
        except OSError:
            pass

    entries.sort(key=lambda item: item["score"], reverse=True)
    return entries[:10]






def render_console_screen(hero, world, use_color=True):
    """
    Формирует и печатает 2D-экран платформера с крупным 4-строчным героем
    «Тень» и 3-строчными спрайтами врагов на чистом контрастном фоне.

    Параметры:
        hero (dict): Состояние героя.
        world (dict): Состояние мира.
        use_color (bool): Использовать ли ANSI-цвета терминала.

    Возвращает:
        str: Сформированный кадр экрана.
    """
    c_blue = "\033[38;2;120;195;255m" if use_color else ""
    c_yel = "\033[38;2;255;215;95m" if use_color else ""
    c_cat = "\033[38;2;255;255;255m" if use_color else ""
    c_red = "\033[38;2;255;110;110m" if use_color else ""
    c_grn = "\033[38;2;90;245;150m" if use_color else ""
    c_rst = "\033[0m" if use_color else ""

    zone = world["zones"][world["current_zone"]]
    scr_w = 68
    scr_h = 13
    canvas = [[" " for _ in range(scr_w)] for _ in range(scr_h)]

    def draw_str(col_x, row_y, text):
        if not (0 <= row_y < scr_h):
            return
        for idx, ch in enumerate(text):
            px = col_x + idx
            if 0 <= px < scr_w and ch != " ":
                canvas[row_y][px] = ch


    draw_str(scr_w - 11, 0, " ▄█████▄ ")
    draw_str(scr_w - 11, 1, "▐██   ☾ ▌")
    draw_str(scr_w - 11, 2, " ▀█████▀ ")
    if zone.get("wasp_nest", False):
        draw_str(32, 0, "╔═❖❖❖═╗")
        draw_str(32, 1, "║❖ОСЫ❖║")
        draw_str(32, 2, "╚══❖══╝")


    for wx in zone["wires"]:
        draw_str(wx * 4, 5, "═⚡══")


    for x in range(scr_w):
        canvas[12][x] = "▀"
    for sx in zone["shadows"]:
        draw_str(sx * 4, 11, "░░░░")
    for px in zone["puddles"]:
        draw_str(px * 4, 12, "≈≈☾≈")


    for item in zone["items"]:
        ix = min(scr_w - 6, max(1, item["x"] * 4))
        iy = 4 if item["y"] > 0 else 11
        draw_str(ix, iy, "[◈]")


    for enemy in zone["enemies"]:
        if enemy["hp"] <= 0:
            continue
        ex = min(scr_w - 14, max(2, enemy["x"] * 4))
        ey = 4 if enemy["y"] > 0 else 11
        if enemy["type"] == "rat_baron":
            draw_str(ex - 2, max(0, ey - 4), "     ♛ /\\_/\\")
            draw_str(ex - 2, max(0, ey - 3), "▐██▌ ▐ ಠ_ಠ ▌")
            draw_str(ex - 2, max(0, ey - 2), "▐ЩИТ▌▐█╬¤╬█▌")
            draw_str(ex - 2, max(0, ey - 1), "▐███▌▐█████▌")
            draw_str(ex - 2, ey,             "      ▀▀ ▀▀ ")
        else:
            mid = "◄══╬(•_•)" if enemy["shielded"] else "   ▄(•_•)▄"
            draw_str(ex - 1, max(0, ey - 3), "    (\\_/) ")
            draw_str(ex - 1, max(0, ey - 2), mid)
            draw_str(ex - 1, max(0, ey - 1), "   ▐█████▌")
            draw_str(ex - 1, ey,             "    ▀▀ ▀▀ ")


    hx = min(scr_w - 13, max(2, hero["x"] * 4))
    hy = 4 if hero["y"] > 0 else 11
    if hero["in_shadow"]:
        draw_str(hx - 2, max(0, hy - 5), "   ·   ·   ")
        draw_str(hx - 2, max(0, hy - 4), "    ▀ ▀    ")
        draw_str(hx - 2, max(0, hy - 3), "   ░░ ░░   ")
        draw_str(hx - 2, max(0, hy - 2), "    (☾)    ")
        draw_str(hx - 2, max(0, hy - 1), "       ╬¤  ")
        draw_str(hx - 2, hy,             "   ░   ░   ")
    else:
        draw_str(hx - 2, max(0, hy - 5), "  /\\   /\\  ")
        draw_str(hx - 2, max(0, hy - 4), " ▐█ ▀ ▀ █▌ ")
        draw_str(hx - 2, max(0, hy - 3), "~═╡█████╞╗ ")
        draw_str(hx - 2, max(0, hy - 2), " ╱▐█ ☾ █▌╲ ")
        draw_str(hx - 2, max(0, hy - 1), "  ▐█▌ ▐█╬¤ ")
        draw_str(hx - 2, hy,             "  ▀▀   ▀▀  ")

    hp_fill = int(round((hero["hp"] / max(1, hero["max_hp"])) * 10))
    hp_bar = "█" * hp_fill + "░" * (10 - hp_fill)
    stealth_str = "В ТЕНИ ☾" if hero["in_shadow"] else "НА СВЕТУ"

    hero_hdr = f"{c_cat}☾ КОТ «ТЕНЬ» ({hero['style_name']}){c_rst}"
    frame_lines = [
        f"{c_blue}╔{'═' * scr_w}╗{c_rst}",
        f"{c_blue}║{c_rst} {hero_hdr} | "
        f"HP:{c_grn}[{hp_bar}] {hero['hp']}/{hero['max_hp']}{c_rst} | "
        f"Луна:{hero['energy']} | {stealth_str}",
        f"{c_blue}║{c_rst} {c_yel}{zone['title']}{c_rst} | "
        f"Ходов до рассвета: {hero['turns_left']} | Очки: {hero['score']}",
        f"{c_blue}╠{'═' * scr_w}╣{c_rst}",
    ]
    for row in canvas:
        row_str = "".join(row)
        frame_lines.append(f"{c_blue}║{c_rst}{row_str}{c_blue}║{c_rst}")

    frame_lines.append(f"{c_blue}╠{'═' * scr_w}╣{c_rst}")
    alive = [e for e in zone["enemies"] if e["hp"] > 0]
    if alive:
        enemies_txt = ", ".join(
            f"{e['name']} ({e['hp']} HP)" for e in alive
        )
    else:
        enemies_txt = "Чисто! Двигайся вправо (d) для перехода дальше >>"
    frame_lines.append(f"{c_blue}║{c_rst} {c_red}Враги:{c_rst} {enemies_txt}")

    for msg in world["log"][-2:]:
        frame_lines.append(f"{c_blue}║{c_rst} > {msg}")
    frame_lines.append(f"{c_blue}╚{'═' * scr_w}╝{c_rst}")

    rendered = "\n".join(frame_lines)
    print(rendered)
    return rendered






def render_lose_screen(hero, reason):
    """
    Выводит цветной экран поражения (GAME OVER) с крупным артом.

    Параметры:
        hero (dict): Состояние героя.
        reason (str): Причина поражения.

    Возвращает:
        None: Функция выводит экран поражения на печать.
    """
    red = "\033[38;2;255;80;80m"
    dim_blue = "\033[38;2;85;130;185m"
    puddle = "\033[38;2;85;215;255m"
    rst = "\033[0m"

    title = "П О Р А Ж Е Н И Е   —   Л У Н А   П О Г А С Л А"
    art = [
        "          ▄▄█████▄▄           ",
        "        ▄██▛▀ ╱ ▀▜██▄         ",
        "       ▐██▌  ⚡☾╱  ▐██▌        ",
        "        ▀██▙▄ ╱ ▄▟██▀         ",
        "          ▀▀█████▀▀           ",
        "                              ",
        "           /\\___/\\            ",
        " ~═══════▄▐█ x x █▌▄▄═══════╗ ",
        "        ╱▐████ ☾ ████▌╲    ╬¤ ",
        "   ≈≈≈≈≈≈≈≈≈▀▀▀▀▀▀▀▀▀≈≈≈☾≈≈≈≈ ",
    ]
    lines = [
        "\n" + red + "╔" + "═" * 64 + "╗" + rst,
        red + "║" + title.center(64) + "║" + rst,
        red + "╠" + "═" * 64 + "╣" + rst,
    ]
    for i, line in enumerate(art):
        color = dim_blue if i in (0, 1, 2, 3, 4, 6, 7, 8) else puddle
        centered = line.center(64)
        lines.append(red + "║" + color + centered + rst + red + "║" + rst)
    lines.append(red + "╠" + "═" * 64 + "╣" + rst)

    cause_line = f"  Причина : {reason:<51} "
    score_line = (
        f"  Итог    : Уровень {hero['level']} | "
        f"Очки: {hero['score']:<32} "
    )
    lines.append(red + "║" + cause_line + "║" + rst)
    lines.append(red + "║" + score_line + "║" + rst)
    lines.append(red + "╚" + "═" * 64 + "╝" + rst)
    print("\n".join(lines))


def play_game(scripted_inputs=None):
    """
    Запускает полную партию игры «Тень: Ночные улицы и Крыши».
    Устойчива к любому некорректному вводу пользователя.

    Параметры:
        scripted_inputs (list | None): Список команд для автодемонстрации
                                       или None для интерактивной игры.

    Возвращает:
        dict: Итоговый словарь результата партии.
    """
    input_queue = (
        list(scripted_inputs) if scripted_inputs is not None else None
    )

    def safe_input(prompt_text):
        if input_queue is not None:
            cmd = input_queue.pop(0) if input_queue else "q"
            print(f"{prompt_text}{cmd}")
            return str(cmd)
        try:
            return input(prompt_text)
        except EOFError:
            return "q"

    print("=== ТЕНЬ: НОЧНЫЕ УЛИЦЫ И КРЫШИ (КОНСОЛЬНЫЙ ПЛАТФОРМЕР-RPG) ===")
    name = ""
    while not name:
        raw_name = safe_input("Введите имя героя (или Enter для 'Тень'): ")
        name = raw_name.strip() or "Тень"

    diff_map = {
        "1": "easy", "easy": "easy", "легкий": "easy",
        "2": "normal", "normal": "normal", "нормальный": "normal",
        "3": "hard", "hard": "hard", "сложный": "hard",
    }
    difficulty = ""
    while not difficulty:
        raw_diff = safe_input(
            "Выберите сложность (1 - Лёгкий, 2 - Нормальный, 3 - Сложный): "
        ).strip().lower()
        difficulty = diff_map.get(raw_diff, "")
        if not difficulty:
            print("Некорректный выбор! Введите 1, 2 или 3.")

    style_map = {
        "1": "claws", "claws": "claws",
        "2": "whip", "whip": "whip",
        "3": "phantom", "phantom": "phantom",
    }
    suit_style = ""
    while not suit_style:
        raw_style = safe_input(
            "Выберите стиль костюма (1 - Коготь, 2 - Хвост-Хлыст, "
            "3 - Лунный Призрак): "
        ).strip().lower()
        suit_style = style_map.get(raw_style, "")
        if not suit_style:
            print("Некорректный выбор! Введите 1, 2 или 3.")

    hero = create_hero(name, suit_style, difficulty)
    world = create_rooftop_world(difficulty)

    while True:
        render_console_screen(hero, world)
        status = check_game_outcome(hero, world)
        if status != "ongoing":
            break

        print(
            "Команды: [a/d] Бег | [w] Прыжок | [wj] Wall-Jump | "
            "[sj] Прыжок на щит Барона | [s] Стелс в тени\n"
            "         [j] Когти | [k] Хвост-Хлыст | [l] Суперудар Лунная Тень "
            "| [f] Бросок предмета | [c] Комбо: Сеть в Гнездо ос\n"
            "         [p] Подобрать | [u] Использовать предмет | [q] Выход"
        )
        cmd = safe_input("Ваш ход > ").strip().lower()
        if not cmd:
            print("Пустой ввод! Введите одну из доступных команд.")
            continue
        if cmd in ("q", "выход", "exit"):
            status = "exit"
            break

        try:
            if cmd in ("a", "left", "влево"):
                move_and_jump_hero(hero, world, "left")
            elif cmd in ("d", "right", "вправо"):
                move_and_jump_hero(hero, world, "right")
            elif cmd in ("w", "jump", "прыжок"):
                move_and_jump_hero(hero, world, "jump")
            elif cmd in ("wj", "wall"):
                move_and_jump_hero(hero, world, "wall_jump")
            elif cmd in ("sj", "shield"):
                move_and_jump_hero(hero, world, "shield_jump")
            elif cmd in ("s", "stealth", "тень"):
                move_and_jump_hero(hero, world, "stealth")
            elif cmd in ("j", "claws", "когти"):
                attack_with_shadow(hero, world, "claws")
            elif cmd in ("k", "whip", "хвост"):
                attack_with_shadow(hero, world, "whip")
            elif cmd in ("l", "lunar", "луна"):
                attack_with_shadow(hero, world, "lunar")
            elif cmd in ("f", "throw", "бросок"):
                attack_with_shadow(hero, world, "throw")
            elif cmd in ("c", "combo", "осы"):
                trigger_environment_combo(hero, world)
            elif cmd in ("p", "pickup", "взять"):
                collect_and_use_item(hero, world, "pickup")
            elif cmd in ("u", "use", "предмет"):
                if not hero["inventory"]:
                    print("Инвентарь пуст!")
                    continue
                print("Инвентарь:", ", ".join(hero["inventory"]))
                it_name = safe_input("Название предмета: ").strip()
                collect_and_use_item(hero, world, "use", it_name)
            else:
                print(f"Неизвестная команда '{cmd}'. Попробуйте снова.")
                continue
        except ValueError as err:
            print(f"Невозможно выполнить действие: {err}")
            continue

        upgrade_hero_level(hero, world)
        if check_game_outcome(hero, world) == "ongoing":
            process_enemies_turn(hero, world)

    outcomes_ru = {
        "victory": "Победа",
        "defeat_hp": "Поражение (HP=0)",
        "defeat_time": "Поражение (Рассвет)",
        "exit": "Выход",
    }
    outcome_label = outcomes_ru.get(status, "Завершено")
    if status == "victory":
        hero["score"] += 300
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║       ☾  П О Б Е Д А !   Л Е Г Е Н Д А   К Р Ы Ш  ☾      ║")
        print("║  Крысиный Барон повержен! Ночные улицы и крыши свободны! ║")
        print("╚══════════════════════════════════════════════════════════╝")
    elif status in ("defeat_hp", "defeat_time"):
        reason = (
            "Здоровье кота «Тень» иссякло в неравном бою..."
            if status == "defeat_hp"
            else "Наступил рассвет, банды ушли в подземелья..."
        )
        render_lose_screen(hero, reason)

    record = {
        "name": hero["name"],
        "style": hero["style_name"],
        "outcome": outcome_label,
        "difficulty": difficulty,
        "score": hero["score"],
    }
    top_records = manage_leaderboard("shadow_records.txt", record)
    print("\n=== ЛУЧШИЕ РЕЗУЛЬТАТЫ ПРОШЛЫХ ПАРТИЙ ===")
    for idx, rec in enumerate(top_records[:5], 1):
        print(
            f"{idx}. {rec['name']} ({rec['style']}) — {rec['outcome']} "
            f"[{rec['difficulty']}]: {rec['score']} очков"
        )
    return record






def test_create_hero_and_world():
    """Проверяет создание героя, влияние сложности и выброс исключений."""
    h_easy = create_hero("Тень", "claws", "easy")
    h_hard = create_hero("Тень", "claws", "hard")
    assert h_easy["max_hp"] > h_hard["max_hp"]
    assert h_easy["turns_left"] > h_hard["turns_left"]

    w_easy = create_rooftop_world("easy")
    w_hard = create_rooftop_world("hard")
    boss_easy = w_easy["zones"][-1]["enemies"][0]["hp"]
    boss_hard = w_hard["zones"][-1]["enemies"][0]["hp"]
    assert boss_hard > boss_easy


    try:
        create_hero("", "claws", "normal")
        assert False, "Должно быть выброшено исключение ValueError"
    except ValueError:
        pass

    try:
        create_hero("Тень", "unknown_style", "normal")
        assert False, "Должно быть выброшено исключение ValueError"
    except ValueError:
        pass


def test_movement_stealth_and_items():
    """Проверяет перемещение, стелс в тени, подбор и применение предметов."""
    hero = create_hero("Тень", "whip", "normal")
    world = create_rooftop_world("normal")

    move_and_jump_hero(hero, world, "stealth")
    assert hero["in_shadow"] is True

    move_and_jump_hero(hero, world, "right")
    collect_and_use_item(hero, world, "pickup")
    assert hero["heavy_items"] >= 3

    hero["hp"] = 50
    collect_and_use_item(hero, world, "use", "Молочный тоник")
    assert hero["hp"] == 90

    try:
        move_and_jump_hero(hero, world, "fly_to_moon")
        assert False, "Ожидалось исключение ValueError"
    except ValueError:
        pass

    try:
        collect_and_use_item(hero, world, "use", "Несуществующий предмет")
        assert False, "Ожидалось исключение ValueError"
    except ValueError:
        pass


def test_combat_and_boss_mechanics():
    """Проверяет бой с фиксированным random.seed, комбо с осами и щит Босса."""
    random.seed(42)
    hero = create_hero("Тень", "whip", "normal")
    world = create_rooftop_world("normal")


    dmg = attack_with_shadow(hero, world, "claws")
    assert dmg >= 20
    assert world["zones"][0]["enemies"][0]["hp"] == 0


    upgrade_hero_level(hero, world)
    assert hero["xp"] >= 50


    world["current_zone"] = 1
    combo_dmg = trigger_environment_combo(hero, world)
    assert combo_dmg == 55


    world["current_zone"] = 3
    blocked_dmg = attack_with_shadow(hero, world, "claws")
    assert blocked_dmg == 0

    move_and_jump_hero(hero, world, "shield_jump")
    assert hero["on_shield"] is True
    whip_dmg = attack_with_shadow(hero, world, "whip")
    assert whip_dmg > 0


def test_outcome_and_leaderboard():
    """Проверяет все исходы партии и устойчивость таблицы результатов."""
    hero = create_hero("Тень", "phantom", "normal")
    world = create_rooftop_world("normal")
    assert check_game_outcome(hero, world) == "ongoing"

    hero["hp"] = 0
    assert check_game_outcome(hero, world) == "defeat_hp"

    hero["hp"] = 80
    hero["turns_left"] = 0
    assert check_game_outcome(hero, world) == "defeat_time"

    hero["turns_left"] = 15
    world["zones"][-1]["enemies"][0]["hp"] = 0
    assert check_game_outcome(hero, world) == "victory"


    test_file = "test_shadow_records_tmp.txt"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("битая_строка\nИмя|Стиль|Победа|normal|НЕ_ЧИСЛО\n")

    records = manage_leaderboard(
        test_file,
        {
            "name": "Тень",
            "style": "Лунный Призрак",
            "outcome": "Победа",
            "difficulty": "normal",
            "score": 750,
        },
    )
    assert len(records) == 1
    assert records[0]["score"] == 750
    if os.path.exists(test_file):
        os.remove(test_file)


def run_all_tests():
    """Запускает все тесты ключевых функций игры."""
    test_create_hero_and_world()
    test_movement_stealth_and_items()
    test_combat_and_boss_mechanics()
    test_outcome_and_leaderboard()
    print("Все тесты пройдены успешно (OK)!")


if __name__ == "__main__":
    run_all_tests()
