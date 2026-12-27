# Генератор спрайтов для игры "Сбор грибов"
# Запусти один раз: python make_images.py
from PIL import Image, ImageDraw
import os
import random

os.makedirs("images", exist_ok=True)
random.seed(7)
S = 64  # размер спрайта


def shade(color, f):
    """Осветлить/затемнить RGB-цвет."""
    r, g, b = color[:3]
    a = color[3] if len(color) > 3 else 255
    return (min(255, int(r * f)), min(255, int(g * f)),
            min(255, int(b * f)), a)


# ============ ГЕРОЙ: птичка-синяя птица ============
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
# хвост
d.polygon([(14, 38), (2, 30), (10, 46)], fill=(25, 55, 110, 255))
d.polygon([(14, 44), (4, 48), (14, 52)], fill=(45, 80, 150, 255))
# тело
d.ellipse([16, 26, 48, 56], fill=(70, 130, 210, 255))
d.ellipse([20, 30, 44, 50], fill=(110, 165, 235, 255))
# грудка
d.ellipse([30, 34, 50, 54], fill=(150, 195, 245, 255))
# голова
d.ellipse([36, 12, 58, 36], fill=(95, 155, 230, 255))
d.ellipse([40, 16, 54, 30], fill=(140, 185, 245, 255))
# хохолок
d.polygon([(40, 14), (36, 2), (46, 10)], fill=(200, 60, 60, 255))
# клюв (смотрит вправо)
d.polygon([(56, 22), (64, 27), (56, 32)], fill=(250, 190, 50, 255))
d.polygon([(56, 26), (62, 28), (56, 30)], fill=(220, 140, 30, 255))
# глаз
d.ellipse([46, 20, 52, 26], fill=(255, 255, 255, 255))
d.ellipse([48, 21, 51, 24], fill=(20, 20, 30, 255))
d.ellipse([49, 22, 50, 23], fill=(255, 255, 255, 255))
# крыло
d.ellipse([20, 34, 38, 50], fill=(45, 95, 175, 255))
d.ellipse([24, 38, 34, 46], fill=(70, 130, 210, 255))
img.save("images/bird.png")


# ============ ГРИБЫ ============
def draw_mushroom(cap_color, spot_color, stem_color=(240, 220, 190, 255)):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([24, 38, 40, 60], fill=stem_color)
    d.rectangle([28, 36, 36, 52], fill=stem_color)
    # шляпка с градиентом: тёмный низ, светлый верх
    d.pieslice([8, 8, 56, 50], 180, 360, fill=cap_color)
    d.rectangle([8, 26, 56, 34], fill=cap_color)
    d.pieslice([8, 8, 56, 38], 180, 360, fill=shade(cap_color, 1.15))
    d.rectangle([8, 26, 56, 30], fill=shade(cap_color, 1.15))
    for x, y in [(20, 16), (32, 12), (44, 18), (26, 26), (40, 26)]:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=spot_color)
    return img


img = draw_mushroom((205, 45, 40, 255), (255, 245, 230, 255))
img.save("images/mushroom.png")

img = draw_mushroom((235, 175, 30, 255), (255, 240, 170, 255), (240, 215, 160, 255))
# искры вокруг золотого
d = ImageDraw.Draw(img)
for x, y in [(6, 10), (58, 12), (8, 44), (56, 46)]:
    d.line([(x - 3, y), (x + 3, y)], fill=(255, 255, 200, 255), width=2)
    d.line([(x, y - 3), (x, y + 3)], fill=(255, 255, 200, 255), width=2)
img.save("images/golden.png")

img = draw_mushroom((140, 55, 170, 255), (90, 220, 90, 255), (150, 130, 160, 255))
d = ImageDraw.Draw(img)
d.line([(30, 10), (34, 18)], fill=(90, 220, 90, 255), width=2)  # "пар"
d.line([(42, 6), (38, 14)], fill=(90, 220, 90, 255), width=2)
img.save("images/bad.png")

# Королевский гриб - крупный, бирюзовый, 96x96
img = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.ellipse([34, 56, 62, 86], fill=(220, 210, 190, 255))
d.rectangle([42, 54, 54, 78], fill=(220, 210, 190, 255))
d.pieslice([12, 10, 84, 62], 180, 360, fill=(30, 170, 160, 255))
d.rectangle([12, 34, 84, 46], fill=(30, 170, 160, 255))
d.pieslice([12, 10, 84, 46], 180, 360, fill=(80, 220, 205, 255))
d.rectangle([12, 34, 84, 38], fill=(80, 220, 205, 255))
for x, y in [(30, 22), (50, 16), (66, 26), (38, 36), (60, 38)]:
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 255))
img.save("images/royal.png")


# ============ ДЕКОР ============
# Цветок
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.line([(32, 60), (32, 34)], fill=(60, 140, 60, 255), width=3)
d.ellipse([28, 44, 36, 52], fill=(50, 120, 50, 255))
for i in range(5):
    import math
    ang = i * 2 * math.pi / 5 - math.pi / 2
    cx, cy = 32 + 14 * math.cos(ang), 28 + 14 * math.sin(ang)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 140, 180, 255))
d.ellipse([26, 22, 38, 34], fill=(255, 220, 60, 255))
img.save("images/flower.png")

# Камешек
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.ellipse([14, 30, 50, 56], fill=(130, 130, 135, 255))
d.ellipse([18, 30, 44, 44], fill=(165, 165, 170, 255))
img.save("images/stone.png")

# ============ ФОН 800x600 ============
W, H = 800, 600
img = Image.new("RGB", (W, H))
px = img.load()
for y in range(H):
    # вертикальный градиент травы
    t = y / H
    r = int(70 + 30 * (1 - t))
    g = int(140 + 40 * (1 - t))
    b = int(55 + 15 * (1 - t))
    for x in range(W):
        # лёгкий шум
        n = random.randint(-8, 8)
        px[x, y] = (max(0, min(255, r + n)),
                    max(0, min(255, g + n)),
                    max(0, min(255, b + n)))
# пятна-"проплешины"
d = ImageDraw.Draw(img)
for _ in range(25):
    x, y = random.randint(0, W), random.randint(0, H)
    rad = random.randint(15, 50)
    d.ellipse([x - rad, y - rad, x + rad, y + rad],
              fill=(int(60 + random.randint(-10, 10)),
                    int(125 + random.randint(-10, 10)),
                    int(48 + random.randint(-8, 8))))
# редкие цветочки-точки на фоне
for _ in range(40):
    x, y = random.randint(0, W - 4), random.randint(0, H - 4)
    col = random.choice([(255, 180, 200), (255, 230, 120), (200, 200, 255)])
    d.ellipse([x, y, x + 3, y + 3], fill=col)
img.save("images/background.png")

print("Спрайты и фон созданы в папке images/")
