# Игра "Сбор грибов" на Pygame Zero (в стиле The Spell Brigade)
# WASD / стрелки - движение, мышь - прицел (персонаж поворачивается к курсору)
# Собирай грибы, повышай уровень и выбирай улучшения!
# Обычный гриб = 10 очков, золотой = 50, ядовитый = -1 жизнь

import random

WIDTH = 800
HEIGHT = 600
GAME_TIME = 120          # секунд на всю партию
LEVEL_EVERY = 6          # грибов до повышения уровня
START_LIVES = 3
BASE_SPEED = 5
BASE_MAGNET = 30         # радиус сбора
MAX_MUSHROOMS = 22

player = None
mushrooms = []
score = 0
time_left = GAME_TIME
spawn_timer = 0
state = "menu"           # menu / playing / levelup / gameover
level = 1
collected = 0
lives = START_LIVES
flash = 0                # красная вспышка при уроне
choices = []             # текущие улучшения на выбор
stats = {}
mouse_pos = (WIDTH // 2, HEIGHT // 2)   # позиция курсора (pgzero не даёт mouse.pos)
particles = []           # частицы: искры, пыльца, ядовитое облако
floaters = []            # всплывающие надписи "+10", "-1"
decor = []               # цветы и камни на фоне
decor_timer = 0
ambient_timer = 0

# ---------- Улучшения ----------
# (имя, описание, макс. количество)
UPGRADES = [
    ("Лёгкие крылья", "+20% скорости", 5),
    ("Грибной магнит", "+35 к радиусу сбора", 5),
    ("Счастливая поляна", "+8% к шансу золотого гриба", 5),
    ("Запас времени", "+15 секунд", 3),
    ("Щедрая тропа", "+25% к очкам", 5),
    ("Второй шанс", "+1 жизнь", 2),
    ("Грибной дождь", "грибы появляются чаще", 5),
    ("Двойной сбор", "шанс x2 очков за гриб", 3),
]


def reset_stats():
    stats.clear()
    stats.update({
        "speed": 1.0,
        "magnet": BASE_MAGNET,
        "gold": 0.15,
        "score": 1.0,
        "spawn": 0.45,
        "lives": START_LIVES,
        "double": 0.0,
    })


def reset_game():
    global mushrooms, score, time_left, spawn_timer, player
    global level, collected, lives, flash, choices, spawn_count
    mushrooms = []
    score = 0
    time_left = GAME_TIME
    spawn_timer = 0
    level = 1
    collected = 0
    flash = 0
    choices = []
    spawn_count = 0
    reset_stats()
    lives = stats["lives"]
    player = Actor("bird", pos=(WIDTH // 2, HEIGHT // 2))


SPAWN_INTERVAL = 0.45


spawn_count = 0   # счётчик спавнов: каждый 5-й гриб - ядовитый


def spawn_mushroom():
    global spawn_count
    spawn_count += 1
    if spawn_count % 5 == 0:
        name = "bad"          # 1 из 5 грибов - ядовитый
    elif random.random() < 0.03:
        name = "royal"        # редкий королевский гриб
    else:
        name = "golden" if random.random() < stats["gold"] else "mushroom"
    # ищем место, где гриб не пересекается с другими
    for _ in range(30):
        x = random.randint(30, WIDTH - 30)
        y = random.randint(30, HEIGHT - 30)
        if all((x - m.x) ** 2 + (y - m.y) ** 2 > 60 ** 2 for m in mushrooms):
            break
    else:
        return  # не нашли свободное место - пропускаем спавн
    m = Actor(name, pos=(x, y))
    m.kind = name
    m.life = random.uniform(9, 14)   # грибы пропадают, если не собрать
    mushrooms.append(m)


CARD_W, CARD_H, CARD_GAP = 190, 110, 20


def choice_card_rect(i, n):
    total_w = n * CARD_W + (n - 1) * CARD_GAP
    start_x = (WIDTH - total_w) // 2
    return Rect(start_x + i * (CARD_W + CARD_GAP),
                HEIGHT // 2 - 40, CARD_W, CARD_H)


def roll_choices():
    """Выбрать 3 случайных доступных улучшения."""
    global choices
    owned = {k: v for k, v in stats.items()}
    pool = []
    for name, desc, maxn in UPGRADES:
        count = stats.get("up_" + name, 0)
        if count < maxn:
            pool.append((name, desc))
    choices = random.sample(pool, min(3, len(pool))) if pool else []


def apply_upgrade(name):
    global time_left, lives, choices
    if name == "Лёгкие крылья":
        stats["speed"] *= 1.2
    elif name == "Грибной магнит":
        stats["magnet"] += 35
    elif name == "Счастливая поляна":
        stats["gold"] = min(0.6, stats["gold"] + 0.08)
    elif name == "Запас времени":
        time_left += 15
    elif name == "Щедрая тропа":
        stats["score"] *= 1.25
    elif name == "Второй шанс":
        lives += 1
        stats["lives"] = lives
    elif name == "Грибной дождь":
        stats["spawn"] = max(0.25, stats["spawn"] * 0.85)
    elif name == "Двойной сбор":
        stats["double"] = min(0.5, stats["double"] + 0.15)
    stats["up_" + name] = stats.get("up_" + name, 0) + 1
    choices = []


# ---------- Частицы и эффекты ----------

def burst(x, y, color, n=14, speed=3.0):
    """Вспышка искр в точке."""
    for _ in range(n):
        particles.append({
            "x": x, "y": y,
            "vx": random.uniform(-speed, speed),
            "vy": random.uniform(-speed, speed) - 0.5,
            "life": random.randint(18, 35),
            "color": color,
            "size": random.randint(2, 4),
        })


def add_pollen():
    """Частица пыльцы/листа, дрейфующая по полю."""
    side = random.randint(0, 3)
    if side == 0:
        x, y = -5, random.randint(0, HEIGHT)
    elif side == 1:
        x, y = WIDTH + 5, random.randint(0, HEIGHT)
    elif side == 2:
        x, y = random.randint(0, WIDTH), -5
    else:
        x, y = random.randint(0, WIDTH), HEIGHT + 5
    particles.append({
        "x": x, "y": y,
        "vx": random.uniform(-0.4, 0.4),
        "vy": random.uniform(0.2, 0.6),
        "life": random.randint(200, 400),
        "color": random.choice([(255, 240, 150), (200, 255, 180), (255, 200, 220)]),
        "size": 2,
    })


def add_floater(x, y, text, color):
    floaters.append({"x": x, "y": y, "text": text, "color": color, "life": 50})


def update_particles():
    global ambient_timer
    ambient_timer += 1.0 / 60
    if ambient_timer > 0.4 and len(particles) < 220:
        ambient_timer = 0
        add_pollen()
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.02          # лёгкая "гравитация" для искр
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)
    for f in floaters[:]:
        f["y"] -= 0.8
        f["life"] -= 1
        if f["life"] <= 0:
            floaters.remove(f)


def draw_particles():
    for p in particles:
        s = p["size"]
        screen.draw.filled_rect(Rect(int(p["x"]), int(p["y"]), s, s), p["color"])
    for f in floaters:
        screen.draw.text(f["text"], center=(int(f["x"]), int(f["y"])),
                         fontsize=16, color=f["color"])


def update():
    global state, score, time_left, spawn_timer, level
    global collected, lives, flash

    update_particles()
    if flash > 0:
        flash -= 1

    if state != "playing":
        return

    # персонаж поворачивается к мыши
    player.angle = player.angle_to(mouse_pos)

    time_left -= 1.0 / 60
    if time_left <= 0:
        time_left = 0
        state = "gameover"
        return

    # движение: птица сама летит за курсором
    px, py = player.pos
    dx, dy = mouse_pos[0] - px, mouse_pos[1] - py
    dist = (dx * dx + dy * dy) ** 0.5
    if dist > 8:
        step = min(dist, BASE_SPEED * stats["speed"])
        player.x += dx / dist * step
        player.y += dy / dist * step
    player.clamp_ip(Rect(20, 20, WIDTH - 40, HEIGHT - 40))

    # несобранные грибы со временем исчезают
    for m in mushrooms[:]:
        m.life -= 1.0 / 60
        if m.life <= 0:
            mushrooms.remove(m)
            burst(m.x, m.y, (160, 150, 120), n=6, speed=1.5)

    # спавн грибов
    spawn_timer += 1.0 / 60
    if spawn_timer >= stats["spawn"] and len(mushrooms) < MAX_MUSHROOMS:
        spawn_timer = 0
        spawn_mushroom()

    # сбор: всё в радиусе магнита
    px, py = player.pos
    for m in mushrooms[:]:
        if m.distance_to((px, py)) <= stats["magnet"]:
            mushrooms.remove(m)
            mx, my = m.pos
            if m.kind == "bad":
                lives -= 1
                flash = 15
                burst(mx, my, (150, 60, 180), n=18)
                add_floater(mx, my - 10, "-1", "red")
                if lives <= 0:
                    lives = 0
                    state = "gameover"
                    return
            else:
                collected += 1
                pts = {"mushroom": 10, "golden": 50, "royal": 100}[m.kind]
                color = {"mushroom": (140, 230, 110),
                         "golden": (255, 215, 60),
                         "royal": (80, 235, 215)}[m.kind]
                burst(mx, my, color, n=20 if m.kind != "mushroom" else 12,
                      speed=4.0 if m.kind != "mushroom" else 2.5)
                if random.random() < stats["double"]:
                    pts *= 2
                gained = int(pts * stats["score"])
                score += gained
                add_floater(mx, my - 15, "+%d" % gained, color)
                if collected % LEVEL_EVERY == 0:
                    level += 1
                    state = "levelup"
                    roll_choices()
                    return


def draw():
    if player is None:
        return
    screen.clear()
    screen.blit("background", (0, 0))
    for d in decor:
        d.draw()

    # прицел следует за курсором
    if state == "playing":
        mx, my = mouse_pos
        screen.draw.circle((mx, my), 10, (255, 255, 255))
        screen.draw.line((mx - 16, my), (mx - 5, my), (255, 255, 255))
        screen.draw.line((mx + 5, my), (mx + 16, my), (255, 255, 255))
        screen.draw.line((mx, my - 16), (mx, my - 5), (255, 255, 255))
        screen.draw.line((mx, my + 5), (mx, my + 16), (255, 255, 255))

    for m in mushrooms:
        m.draw()
    player.draw()
    draw_particles()
    draw_hud()

    if flash > 0:
        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (255, 0, 0, 60))

    if state == "menu":
        screen.draw.text("СБОР ГРИБОВ", center=(WIDTH // 2, HEIGHT // 2 - 110),
                         fontsize=48, color=(255, 255, 0))
        screen.draw.text("Мышь - полёт за курсором, клавиши 1-3 - выбор улучшения",
                         center=(WIDTH // 2, HEIGHT // 2 - 60),
                         fontsize=20, color="white")
        screen.draw.text("Гриб = 10, золотой = 50, королевский = 100, ядовитый = -1",
                         center=(WIDTH // 2, HEIGHT // 2 - 25),
                         fontsize=18, color="lightgreen")
        screen.draw.text("Каждые %d грибов - уровень и улучшение" % LEVEL_EVERY,
                         center=(WIDTH // 2, HEIGHT // 2 + 10), fontsize=20, color=(150, 200, 255))
        screen.draw.text("Нажми любую клавишу чтобы начать", center=(WIDTH // 2, HEIGHT // 2 + 60),
                         fontsize=24, color=(255, 200, 100))

    if state == "levelup":
        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 0, 0, 180))
        screen.draw.text("УРОВЕНЬ %d!" % level, center=(WIDTH // 2, HEIGHT // 2 - 160),
                         fontsize=44, color=(255, 255, 0))
        screen.draw.text("Выбери улучшение (клавиши 1-3 или мышь):",
                         center=(WIDTH // 2, HEIGHT // 2 - 115), fontsize=20, color="white")
        for i, (name, desc) in enumerate(choices):
            r = choice_card_rect(i, len(choices))
            screen.draw.filled_rect(r, (50, 50, 80))
            screen.draw.rect(r, (255, 255, 0))
            screen.draw.text(str(i + 1), topleft=(r.x + 8, r.y + 6), fontsize=18, color=(255, 255, 0))
            screen.draw.text(name, center=(r.centerx, r.y + 38), fontsize=16, color="white")
            screen.draw.text(desc, center=(r.centerx, r.y + 68), fontsize=13, color=(180, 220, 255))
        if not choices:
            screen.draw.text("Все улучшения максимальны!", center=(WIDTH // 2, HEIGHT // 2),
                             fontsize=24, color="white")

    if state == "gameover":
        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 0, 0, 160))
        screen.draw.text("ИГРА ОКОНЧЕНА", center=(WIDTH // 2, HEIGHT // 2 - 80),
                         fontsize=48, color="red")
        screen.draw.text("Уровень: %d   Счёт: %d" % (level, score),
                         center=(WIDTH // 2, HEIGHT // 2 - 10), fontsize=32, color="white")
        screen.draw.text("Нажми любую клавишу для новой игры", center=(WIDTH // 2, HEIGHT // 2 + 60),
                         fontsize=22, color=(255, 200, 100))


def draw_hud():
    screen.draw.text("ОЧКИ: %d" % score, topleft=(20, 15), fontsize=30, color="white")
    screen.draw.text("УР: %d" % level, topleft=(20, 55), fontsize=24, color=(150, 200, 255))
    screen.draw.text("Жизни: %d" % lives, topleft=(WIDTH - 140, 15),
                     fontsize=28, color="red")
    color = "white" if time_left > 15 else "red"
    screen.draw.text("ВРЕМЯ: %d" % int(time_left + 0.999),
                     topleft=(WIDTH - 160, 55), fontsize=28, color=color)


def on_key_down(key):
    global state
    if state == "menu" or state == "gameover":
        reset_game()
        state = "playing"
    elif state == "levelup" and choices:
        # key - объект keys IntEnum; сравниваем по значению pygame-констант
        num = {49: 0, 50: 1, 51: 2}.get(getattr(key, "value", -1))
        if num is not None and num < len(choices):
            apply_upgrade(choices[num][0])
            state = "playing"


def on_mouse_move(pos, buttons, rel):
    global mouse_pos
    mouse_pos = pos


def on_mouse_down(button, pos):
    global state
    if state != "levelup" or not choices:
        return
    for i in range(len(choices)):
        if choice_card_rect(i, len(choices)).collidepoint(pos):
            apply_upgrade(choices[i][0])
            state = "playing"
            return


# pgzero 1.2 не вызывает init(), поэтому настройка - на уровне модуля
reset_game()
# декор: цветы и камни в случайных местах
for _ in range(14):
    decor.append(Actor("flower", pos=(random.randint(20, WIDTH - 20),
                                     random.randint(20, HEIGHT - 20))))
for _ in range(10):
    decor.append(Actor("stone", pos=(random.randint(20, WIDTH - 20),
                                     random.randint(20, HEIGHT - 20))))
