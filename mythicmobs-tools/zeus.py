"""신들의 왕 제우스 모델 생성: python3 mythicmobs-tools/zeus.py
결과: mythicmobs-zeus/zeus.bbmodel, zeus.png
태양 대신전의 은하 제단에서 부르는 보스. 키 약 5블록 (번개 관 포함). 두 발로 땅을 딛고 선다.

- 머리: 엄한 눈썹과 곧은 코, 뒤로 넘겨 어깨까지 내려온 은빛 머리, 세 겹으로 늘어진 큰 수염과 콧수염,
  이마를 두른 금 월계관 (잎 여덟 쌍), 뒤로 솟은 번개 모양 관. 눈은 빛나지 않는다.
- 몸통: 가슴과 배 근육을 새긴 금 갑옷, 왼쪽 어깨에서 오른쪽 허리로 두른 흰 천, 번개를 새긴 허리띠, 금 끝 가죽 술.
- 아랫도리: 주름 잡힌 흰 옷 (금 뇌문 단) 네 폭이 따로 흔들린다. 금 정강이받이와 끈 샌들.
- 어깨: 뭉게뭉게 피어오른 먹구름 두 덩이 (금빛 번개 줄이 흐른다). 왼쪽 구름 위에 작은 금독수리가 앉아 있다.
- 망토: 남색 세 마디, 금 뇌문 테두리. 안감은 하늘색.
- 등 뒤: 뇌문을 새긴 금 고리와, 고리에서 뻗는 번개 빛살 여덟 갈래 (천천히 돈다).
- 무기: 번개 창 케라우노스. 가운데 금 손잡이, 위아래로 세 갈래 번개가 뻗는다.
무늬는 점 대신 줄과 판 모양만 쓴다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-zeus")

M = Model("zeus", (512, 512), {
    "gold_hi": (255, 226, 132), "gold": (230, 180, 70), "gold_d": (182, 130, 44), "gold_dd": (126, 84, 30),
    "skin_hi": (238, 192, 150), "skin": (218, 166, 124), "skin_d": (188, 134, 98), "skin_dd": (150, 100, 74),
    "cloth_hi": (250, 248, 242), "cloth": (228, 226, 224), "cloth_d": (194, 194, 204), "cloth_dd": (152, 154, 174),
    "hair_hi": (246, 246, 250), "hair": (216, 218, 228), "hair_d": (172, 176, 194), "hair_dd": (128, 132, 154),
    "navy_hi": (62, 84, 150), "navy": (40, 56, 112), "navy_d": (28, 38, 82), "sky": (112, 160, 214), "sky_d": (78, 120, 178),
    "cl_hi": (176, 184, 204), "cl": (128, 136, 162), "cl_d": (90, 96, 124), "cl_dd": (60, 64, 92),
    "bolt_w": (255, 255, 236), "bolt": (255, 238, 130), "bolt_d": (250, 194, 60), "bolt_b": (120, 190, 255),
    "leather": (122, 74, 46), "leather_d": (86, 50, 34),
    "eg": (150, 100, 52), "eg_d": (108, 68, 38), "eg_dd": (76, 46, 28), "eg_hi": (206, 158, 88), "eg_w": (244, 236, 214),
    "eye": (46, 70, 120), "white": (240, 240, 240), "dark": (58, 44, 50),
}, seed=2718)

CLEAR = (0, 0, 0, 0)


# ---------------------------------------------------------------- 칠하기 도구
def solid(c):
    return lambda *a: c


def bevel(hi, mid, lo):
    def fn(x, y, w, h):
        if h > 2 and y == h - 1 or w > 2 and x == w - 1:
            return lo
        if h > 2 and y == 0 or w > 2 and x == 0:
            return hi
        return mid
    return fn


def box(hi, mid, lo, bot=None):
    return {"*": bevel(hi, mid, lo), "up": solid(hi), "down": solid(bot or lo)}


GOLD = box("gold_hi", "gold", "gold_d", "gold_dd")
KEY = ("111111", "000001", "011101", "010001", "011111")      # 뇌문 한 마디 (6 x 5)


def key(x, y, a="gold", b="navy_d"):
    return a if KEY[y % 5][x % 6] == "1" else b


def folds(shift=0, hem=None, top="cloth_hi"):
    """주름 잡힌 천: 세로로 밝은 등과 그늘진 골이 이어진다. hem: 아래쪽 금 단의 줄 수"""
    tone = ("cloth_hi", "cloth", "cloth", "cloth_d", "cloth_dd", "cloth_d", "cloth")

    def fn(x, y, w, h):
        if hem and y >= h - hem:
            k = y - (h - hem)
            return "gold_d" if k == hem - 1 else "gold_hi" if k == 0 else key(x + shift, k - 1, "gold", "cloth") if hem == 7 else "gold"
        if y == 0:
            return top
        return tone[(x + shift + (1 if y > h * 0.55 else 0)) % 7]
    return fn


def plane_front(cx0, cy1, shape):
    return {"*": solid(CLEAR),
            "north": lambda x, y, w, h: shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True),
            "south": lambda x, y, w, h: shape(cx0 + x + 0.5, cy1 - y - 0.5, False)}


def snap(v):
    return round(v * 2) / 2


# ---------------------------------------------------------------- 뼈대와 다리
M.bone("root", (0, 0, 0))
M.bone("body", (0, 32, 0), parent="root")
M.bone("hips", (0, 32, 0), parent="root")
M.cube("hips", "pelvis", (-7, 27, -4.5), (14, 6, 9), {"*": folds(1)})


def skin(line=None):
    """살결: 왼쪽 밝게, 오른쪽 그늘. line: 근육 줄 (y -> 색)"""
    def fn(x, y, w, h):
        if line and y in line:
            return "skin_d"
        return "skin_hi" if x == 0 else "skin_d" if x == w - 1 else "skin"
    return fn


def greave(x, y, w, h):
    """정강이받이: 가운데 세운 능선, 위아래 테, 번개 새김"""
    if y in (0, h - 1):
        return "gold_hi"
    c = (w - 1) / 2
    if abs(x - c) < 0.8:
        return "gold_hi" if x <= c else "gold"
    if (x - y // 2) % 4 == 0 and 2 < y < h - 3:
        return "gold_d"
    return "gold_d" if x == w - 1 else "gold"


for s, sd in (("l", -1), ("r", 1)):
    lx = 4.5 * sd
    M.bone(f"leg_{s}", (lx, 30, 0), parent="hips")
    M.cube(f"leg_{s}", f"thigh_{s}", (lx - 3.5, 16, -3.5), (7, 14, 7), {"*": skin((9,)), "down": solid("skin_dd")})
    M.bone(f"shin_{s}", (lx, 16.5, 0), parent=f"leg_{s}")
    M.cube(f"shin_{s}", f"calf_{s}", (lx - 3, 3, -3), (6, 14, 6.5), {"*": skin((4,)), "down": solid("skin_dd")})
    M.cube(f"shin_{s}", f"greave_{s}", (lx - 3.5, 4, -4), (7, 12, 3), {**GOLD, "north": greave})
    M.cube(f"shin_{s}", f"knee_{s}", (lx - 2.5, 14.5, -5), (5, 4.5, 2), {**GOLD, "north": bevel("gold_hi", "gold", "gold_dd")})
    M.cube(f"shin_{s}", f"knee_{s}b", (lx - 1, 16, -5.5), (2, 2, 0.5), {"*": solid("bolt_b"), "north": solid("sky")})
    for k, yy in enumerate((5, 8.5, 12)):                 # 종아리를 감은 샌들 끈
        M.cube(f"shin_{s}", f"strap_{s}{k}", (lx - 3.25, yy, -1.5), (6.5, 1, 5.25), {"*": solid("leather"), "down": solid("leather_d")})
    M.bone(f"foot_{s}", (lx, 3, 0), parent=f"shin_{s}")
    M.cube(f"foot_{s}", f"foot_{s}", (lx - 3, 1, -6.5), (6, 2.5, 10),
           {"*": skin(), "north": lambda x, y, w, h: "skin_dd" if x % 2 else "skin_hi",
            "up": lambda x, y, w, h: "leather" if y in (3, 6) else ("skin_dd" if y < 2 and x % 2 else "skin")})
    M.cube(f"foot_{s}", f"sole_{s}", (lx - 3.5, 0, -7), (7, 1, 11), {"*": solid("leather"), "down": solid("leather_d")})

# ---------------------------------------------------------------- 주름 옷 네 폭 (따로 흔들린다)
M.bone("skirt_n", (0, 31, -5), (-3, 0, 0), parent="hips")
M.cube("skirt_n", "skirt_n", (-8, 11, -6), (16, 20, 1), {"*": folds(0, 7), "up": solid("cloth_hi"), "down": solid("gold_d")})
M.bone("skirt_s", (0, 31, 5), (3, 0, 0), parent="hips")
M.cube("skirt_s", "skirt_s", (-8, 7, 5), (16, 24, 1), {"*": folds(3, 7), "up": solid("cloth_hi"), "down": solid("gold_d")})
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"skirt_{s}", (8 * sd, 31, 0), (0, 0, 3 * sd), parent="hips")
    M.cube(f"skirt_{s}", f"skirt_{s}", (8 if sd > 0 else -9, 9, -5.5), (1, 22, 11), {"*": folds(2 + sd, 7), "up": solid("cloth_hi"), "down": solid("gold_d")})

# 가죽 술: 허리띠 아래 금 끝이 달린 띠 (앞 다섯, 양옆 둘씩)
for k in range(5):
    x = -7 + k * 3
    M.bone(f"tab{k}", (x + 1, 32, -6), (-4, 0, 0), parent="hips")
    M.cube(f"tab{k}", f"tab{k}", (x - 0.25, 22 - (k == 2) * 2, -7), (2.5, 10 + (k == 2) * 2, 1),
           {"*": lambda x, y, w, h: ("gold_hi" if y == h - 4 else "gold") if y >= h - 4 else ("gold_d" if y == 3 else "leather" if x else "leather_d")})

# ---------------------------------------------------------------- 몸통
M.cube("body", "waist", (-7.5, 32, -4.5), (15, 8, 9), {**box("gold_hi", "gold", "gold_d"), "up": solid("gold_d")})
M.cube("body", "chest", (-10, 40, -5.5), (20, 16, 11), {**box("gold_hi", "gold", "gold_d")})


def pecs(x, y, w, h):
    """가슴판: 두 가슴 근육과 가운데 골, 아래 테, 목둘레의 번개 새김"""
    c = (w - 1) / 2
    ax = abs(x - c)
    if y == 0 or y == h - 1:
        return "gold_dd" if y else "gold_hi"
    if ax < 0.6:
        return "gold_dd"
    low = 9.2 - (ax - 4.5) ** 2 * 0.09
    if abs(y - low) < 0.6:
        return "gold_dd"
    if abs(y - low + 1) < 0.6:
        return "gold_d"
    if y < low:
        return "gold_hi" if y < 4 - ax * 0.2 or abs(ax - 2) < 0.6 else "gold"
    return "gold" if (x + y) % 6 else "gold_d"


def abs_plate(x, y, w, h):
    c = (w - 1) / 2
    ax = abs(x - c)
    if ax < 0.6 or y in (2, 5) and ax < 4.5 or abs(ax - 4.5 - y * 0.1) < 0.5:
        return "gold_d" if y not in (2, 5) else "gold_dd"
    return "gold_hi" if y in (0, 3, 6) and ax < 4 else "gold"


M.cube("body", "pecs", (-9, 43, -7), (18, 12, 1.5), {**GOLD, "north": pecs})
M.cube("body", "abs", (-6.5, 33, -5.75), (13, 9, 1.25), {**GOLD, "north": abs_plate})
M.cube("body", "back", (-8.5, 42, 5.5), (17, 13, 1), {**GOLD, "south": lambda x, y, w, h: "gold_dd" if abs(x - 8) < 0.6 or abs(abs(x - 8) - (3 + y * 0.35)) < 0.5 else "gold"})
M.cube("body", "collar", (-6, 55, -5), (12, 3, 10), {"*": lambda x, y, w, h: "gold_hi" if y == 0 else key(x, y + 1), "up": solid("gold_d")})
M.cube("body", "neck", (-3.5, 56, -3.5), (7, 5, 7), {"*": skin(), "up": solid("skin_d")})


def sash():
    """왼쪽 어깨(-x)에서 오른쪽 허리(+x)로 비스듬히 두른 흰 천. 주름은 천을 따라 흐른다."""
    def fn(x, y, front):
        d = (y - 44.5) - (-x) * 0.95                      # 왼쪽 위로 갈수록 높다
        if not -5.5 < d < 5.5:
            return CLEAR
        if abs(d) > 4.4:
            return "gold" if abs(d) > 4.9 else "gold_hi"
        return ("cloth_hi", "cloth", "cloth_d", "cloth_dd", "cloth_d", "cloth")[int(d + 6) % 6]
    return fn


M.cube("body", "sash_n", (-10.5, 32, -7.75), (21, 25, 0), plane_front(-10.5, 57, sash()))
M.cube("body", "sash_n2", (-10.5, 32, -7.25), (21, 25, 0), plane_front(-10.5, 57, sash()))
M.cube("body", "sash_s", (-10.5, 32, 6.9), (21, 25, 0), plane_front(-10.5, 57, sash()))
M.cube("body", "sash_top", (-11, 56, -7), (6, 1.5, 14), {"*": folds(1), "up": lambda x, y, w, h: ("cloth_hi", "cloth", "cloth_d")[x % 3]})
M.cube("body", "sash_pin", (-9, 53, -8.75), (4, 4, 1.25), {**GOLD, "north": lambda x, y, w, h: "sky" if 0 < x < w - 1 and 0 < y < h - 1 else "gold_hi"})


def belt(x, y, w, h):
    return "gold_hi" if y == 0 else "gold_dd" if y == h - 1 else "leather" if x % 4 else "gold_d"


M.cube("body", "belt", (-8.5, 30.5, -5.75), (17, 3.5, 11.5), {"*": belt, "up": solid("gold"), "down": solid("leather_d")})
M.cube("body", "buckle", (-3, 29.5, -7.5), (6, 6, 1.75), {**GOLD, "north": lambda x, y, w, h: "bolt_w" if (x, y) in (
    (3, 1), (2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (3, 4), (2, 4)) else bevel("gold_hi", "navy", "gold_d")(x, y, w, h)})


# ---------------------------------------------------------------- 망토 (세 마디)
def cape_fn(y1, half0, last=False):
    def fn(x, y, front):
        half = half0 + (56 - y) * 0.06
        bottom = 1.5 + (abs(x) * 0.12) + (0.8 if int(x + 30) % 6 < 3 else 0)
        if abs(x) > half or last and y < bottom:
            return CLEAR
        e = half - abs(x)
        if front:
            return "gold_d" if e < 1 else ("sky", "sky", "sky_d", "sky_d", "sky")[int(x + 40) % 5]
        if e < 1 or last and y < bottom + 1:
            return "gold_hi"
        if e < 6:                                          # 양옆 뇌문 줄
            return key(int(y), int(e - 1), "gold", "navy_d")
        if last and y < bottom + 6:
            return key(int(x + 60), int(y - bottom - 1), "gold", "navy_d")
        return ("navy_hi", "navy", "navy", "navy_d", "navy_d", "navy")[int(x + 60) % 6]
    return fn


M.bone("cape", (0, 56, 7), parent="body")
M.cube("cape", "cape1", (-12, 42, 7.5), (24, 14, 0), plane_front(-12, 56, cape_fn(56, 10.5)))
M.bone("cape2", (0, 42, 7.5), parent="cape")
M.cube("cape2", "cape2", (-13, 24, 7.5), (26, 18, 0), plane_front(-13, 42, cape_fn(42, 10.5)))
M.bone("cape3", (0, 24, 7.5), parent="cape2")
M.cube("cape3", "cape3", (-14, 1, 7.5), (28, 23, 0), plane_front(-14, 24, cape_fn(24, 10.5, True)))


# ---------------------------------------------------------------- 어깨의 먹구름
def cloud(k):
    """구름: 위는 밝고 아래로 갈수록 어둡다. k 가 있으면 번개 줄이 흐른다"""
    def fn(x, y, w, h):
        if k is not None and w > 5:                        # 구름을 가로지르는 이어진 번개 줄
            p, q = (x + k) % 6, h // 2
            up = p if p < 4 else 6 - p + (p == 5)
            if y == q + 1 - up + (up > 2):
                return "bolt"
        t = y / max(1, h - 1)
        edge = x in (0, w - 1)
        return "cl_hi" if t < 0.2 else "cl" if t < (0.45 if edge else 0.6) else "cl_d" if t < 0.9 else "cl_dd"
    return fn


def puff(bone, name, c, size, k=None):
    x, y, z = c
    w, h, d = size
    M.cube(bone, name, (x - w / 2, y - h / 2, z - d / 2), size, {"*": cloud(k), "up": bevel("cl_hi", "cl_hi", "cl"), "down": solid("cl_dd")})


for s, sd in (("l", -1), ("r", 1)):
    ax = 14 * sd
    M.bone(f"cloud_{s}", (ax, 55, 0), parent="body")
    for k, (dx, y, z, sz, b) in enumerate((
            (0, 55.5, 0, (11, 7, 12), 1), (4, 53.5, -3, (7, 6, 8), None), (4.5, 54, 4, (7, 6, 7), 2), (-3.5, 58, -2.5, (7, 5, 7), None),
            (1.5, 59.5, 2, (8, 5, 7), None), (-1, 53, -6, (8, 5, 4), 0), (-1.5, 55, 7, (8, 6, 4), None), (7.5, 56, 0.5, (4, 4, 5), None))):
        puff(f"cloud_{s}", f"cloud_{s}{k}", (ax + dx * sd, y, z), sz, b)

    # 팔
    M.bone(f"arm_{s}", (12.5 * sd, 52, 0), parent="body")
    a = 13.5 * sd
    M.cube(f"arm_{s}", f"upper_{s}", (a - 3.5, 40, -3.5), (7, 13, 7), {"*": skin((8,)), "down": solid("skin_dd")})
    M.cube(f"arm_{s}", f"armlet_{s}", (a - 4, 43, -4), (8, 2.5, 8), {"*": lambda x, y, w, h: "gold_hi" if y == 0 else "gold_d" if x % 3 == 0 else "gold", "up": solid("gold_hi")})
    if s == "l":                                           # 왼팔은 두른 천이 덮는다
        M.cube("arm_l", "sleeve", (a - 4.25, 45, -4.25), (8.5, 9, 8.5), {"*": folds(2), "down": solid("cloth_dd")})
        M.cube("arm_l", "sleeve_hem", (a - 4.5, 44, -4.5), (9, 1.5, 9), GOLD)
    M.bone(f"arm_{s}2", (a, 40.5, 0), parent=f"arm_{s}")
    M.cube(f"arm_{s}2", f"fore_{s}", (a - 3, 29, -3), (6, 12, 6), {"*": skin((3,)), "down": solid("skin_dd")})

    def bracer(x, y, w, h):
        if y in (0, h - 1):
            return "gold_hi"
        if y in (1, h - 2):
            return "gold_dd"
        z = (0, 1, 2, 1)[y % 4]
        return "bolt_w" if abs(x - w / 2 + 1.5 - z) < 0.6 else "gold"
    M.cube(f"arm_{s}2", f"bracer_{s}", (a - 3.75, 30, -3.75), (7.5, 8, 7.5), {"*": bracer, "up": solid("gold"), "down": solid("gold_dd")})
    M.cube(f"arm_{s}2", f"bracer_{s}fin", (a + (3.75 if sd > 0 else -4.75), 32, -1.5), (1, 7, 3), GOLD)
    M.bone(f"hand_{s}", (a, 29, 0), parent=f"arm_{s}2")
    M.cube(f"hand_{s}", f"palm_{s}", (a - 3, 25.5, -3), (6, 4, 6), {"*": skin(), "down": solid("skin_dd")})
    M.bone(f"fing_{s}", (a, 25.5, -1), (0, 0, 0), parent=f"hand_{s}")
    M.cube(f"fing_{s}", f"fing_{s}a", (a - 3, 22.5, -3), (6, 3, 2.5), {"*": lambda x, y, w, h: "skin_dd" if x % 2 and w > 3 else "skin", "down": solid("skin_d")})
    M.cube(f"hand_{s}", f"thumb_{s}", (a - 1 - sd * 3.2, 23.5, -1), (2, 3.5, 2), {"*": skin()})

# ---------------------------------------------------------------- 왼쪽 구름 위의 금독수리
EX, EY = -14.5, 62
M.bone("eagle", (EX, EY, 0), (0, -14, 0), parent="cloud_l")
M.bone("eg_body", (EX, EY + 1, 0), (24, 0, 0), parent="eagle")
M.cube("eg_body", "eg_body", (EX - 2, EY + 1, -2), (4, 7, 4), {"*": solid("eg"), "north": lambda x, y, w, h: "eg_w" if y < 2 else "eg_hi" if 0 < x < w - 1 and y < 5 else "eg", "up": solid("eg_w")})
M.cube("eg_body", "eg_tail", (EX - 1.5, EY - 4, 1.5), (3, 6, 1), {"*": lambda x, y, w, h: "eg_w" if y >= h - 2 else "eg_d"})
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"eg_wing_{s}", (EX + 2 * sd, EY + 7, 0), parent="eg_body")
    wing = {"*": lambda x, y, w, h: "eg_hi" if y == 0 else "eg_dd" if y == h - 1 else ("eg", "eg_d")[x % 2], "north": solid("eg_d"), "up": solid("eg_hi")}
    M.cube(f"eg_wing_{s}", f"eg_wing_{s}a", (EX + (2 if sd > 0 else -3), EY + 2, -1.5), (1, 5.5, 4.5), wing)
    M.cube(f"eg_wing_{s}", f"eg_wing_{s}b", (EX + (2 if sd > 0 else -3), EY - 2, 0.5), (1, 4, 3), wing)
    M.cube("eagle", f"eg_leg_{s}", (EX + 1.2 * sd - 0.75, EY - 0.5, -0.75), (1.5, 2.5, 1.5), {"*": solid("gold_d")})
M.bone("eg_head", (EX, EY + 8, -1), parent="eagle")
M.cube("eg_head", "eg_head", (EX - 1.75, EY + 7, -4), (3.5, 3.5, 4), {"*": solid("eg_w"), "south": solid("eg_hi"), "east": lambda x, y, w, h: "dark" if (x, y) == (2, 1) else "eg_w",
                                                                    "west": lambda x, y, w, h: "dark" if (x, y) == (1, 1) else "eg_w"})
M.cube("eg_head", "eg_beak", (EX - 0.75, EY + 7.5, -6), (1.5, 1.75, 2), {"*": solid("gold"), "up": solid("gold_hi")})
M.cube("eg_head", "eg_hook", (EX - 0.5, EY + 6.75, -6), (1, 1, 1), {"*": solid("gold_d")})

# ---------------------------------------------------------------- 머리
M.bone("hi_head", (0, 59, 0), parent="body")


def face(x, y, w, h):
    """엄한 얼굴: 이마 주름, 눈썹 그늘, 작은 눈(빛나지 않음), 광대"""
    ax = abs(x - (w - 1) / 2)
    if y == 2 and ax < 3:
        return "skin_d"
    if y == 4 and 1 < ax < 4.5:
        return "skin_dd"
    if y == 5 and 1 < ax < 4:
        return "white" if ax > 3 else "eye" if ax > 2 else "white"
    if y == 6 and 1 < ax < 4:
        return "skin_d"
    return "skin_hi" if y < 3 or ax < 1 else "skin"


def strands(shift=0, a=1.3):
    """머릿결: 물결치며 흐르는 세로 줄"""
    tone = ("hair_hi", "hair_hi", "hair", "hair", "hair_d")

    def fn(x, y, w, h):
        k = int(x + shift + a * 0.6 * math.sin(y * 0.42 + shift) + 20) % 5
        return "hair_d" if y == h - 1 and h > 3 and k > 1 else tone[k]
    return fn


HAIR = {"*": strands(), "up": strands(2), "down": solid("hair_dd")}
M.cube("hi_head", "head", (-5, 60, -5), (10, 11, 10), {"*": skin(), "north": face})
for s, sd in (("l", -1), ("r", 1)):
    M.cube("hi_head", f"brow_{s}", (0.75 if sd > 0 else -4.75, 66, -6), (4, 1.5, 1.25), {"*": solid("hair"), "up": solid("hair_hi"), "down": solid("hair_dd")})
M.cube("hi_head", "nose", (-1, 63, -6.75), (2, 4, 2), {"*": solid("skin"), "north": lambda x, y, w, h: "skin_hi" if x == 0 else "skin", "down": solid("skin_dd")})
# 머리카락: 정수리, 앞머리, 옆, 뒤로 두 마디
M.cube("hi_head", "hair_top", (-5.75, 70, -5.5), (11.5, 3, 11.5), HAIR)
M.cube("hi_head", "hair_crown", (-4.5, 73, -4), (9, 1.5, 9), {"*": strands(3), "up": strands(4)})
for s, sd in (("l", -1), ("r", 1)):
    x0 = 5 if sd > 0 else -6.5
    M.cube("hi_head", f"hair_side_{s}", (x0, 61, -3.5), (1.5, 10, 9.5), {"*": strands(1 + sd), "down": solid("hair_dd")})
    M.cube("hi_head", f"hair_temple_{s}", (x0 + (-0.25 if sd > 0 else 0.25), 63, -5.5), (1.5, 7, 2.5), {"*": strands(4)})
    M.bone(f"lock_{s}", (6 * sd, 62, -1), (4, 0, 5 * sd), parent="hi_head")
    M.cube(f"lock_{s}", f"lock_{s}a", (6 * sd - 1.5, 54, -2.5), (3, 8, 4), {"*": strands(2 + sd, 1.0), "down": solid("hair_dd")})
    M.cube(f"lock_{s}", f"lock_{s}b", (6 * sd - 1, 51.5, -3), (2.5, 3, 3), {"*": strands(5), "down": solid("hair_dd")})
M.cube("hi_head", "hair_back", (-5.5, 60, 4.5), (11, 11, 2.5), {"*": strands(1), "down": solid("hair_dd")})
M.bone("hair2", (0, 61, 6), (6, 0, 0), parent="hi_head")
M.cube("hair2", "hair2", (-6, 50, 5), (12, 11, 3), {"*": strands(3), "down": solid("hair_dd")})
M.bone("hair3", (0, 50, 6.5), (4, 0, 0), parent="hair2")
M.cube("hair3", "hair3", (-4.5, 44, 5.5), (9, 6, 2.5), {"*": strands(0), "down": solid("hair_dd")})
# 수염: 턱을 감싼 첫 겹, 가슴까지 늘어지는 두 마디, 콧수염
M.bone("beard", (0, 62, -4.5), parent="hi_head")
M.cube("beard", "beard_jaw", (-5.5, 58.5, -6), (11, 4.5, 6), {"*": strands(2), "up": strands(0), "down": solid("hair_dd")})
M.cube("beard", "beard_1", (-4.5, 54.5, -7.5), (9, 6.5, 4.5), {"*": strands(5), "up": strands(1), "down": solid("hair_dd")})
M.bone("beard2", (0, 55, -5.5), (-4, 0, 0), parent="beard")
M.cube("beard2", "beard_2", (-3.5, 50, -8), (7, 6, 4), {"*": strands(1), "down": solid("hair_dd")})
M.cube("beard2", "beard_3", (-2.25, 46.5, -7.75), (4.5, 4, 3), {"*": strands(3), "down": solid("hair_dd")})
M.cube("beard2", "beard_4", (-1, 44.5, -7.25), (2, 2.5, 2), {"*": strands(0), "down": solid("hair_dd")})
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"mus_{s}", (0.5 * sd, 62.5, -6.5), (0, 0, -18 * sd), parent="hi_head")
    M.cube(f"mus_{s}", f"mus_{s}", (0.25 if sd > 0 else -5.25, 61.5, -7.25), (5, 1.75, 2), {"*": lambda x, y, w, h: "hair_hi" if y == 0 else "hair", "down": solid("hair_d")})
# 월계관: 이마 띠와 양옆으로 누운 잎
M.cube("hi_head", "wreath", (-6, 68.5, -6), (12, 1.25, 12), {"*": solid("gold_d"), "up": solid("gold")})
LEAF = {"*": lambda x, y, w, h: "gold_hi" if y == 0 else "gold", "down": solid("gold_d")}
for s, sd in (("l", -1), ("r", 1)):
    for k in range(4):                                    # 앞에서 뒤로 돌아가며 위아래 두 장씩
        px, pz, yaw = ((2.2, -6.4, 0), (5, -6.2, 0), (6.4, -3, 90), (6.4, 1, 90))[k]
        for v, tilt in ((0, 28), (1, -22)):
            n = f"leaf_{s}{k}{v}"
            if yaw:
                M.bone(n, (px * sd, 69, pz), (-tilt, 0, 0), parent="hi_head")
                M.cube(n, n, (px * sd - 0.5, 68.25 + (0.75 if v == 0 else -0.75), pz), (1, 1.75, 4), LEAF)
            else:
                M.bone(n, (px * sd, 69, pz), (0, 0, tilt * sd), parent="hi_head")
                M.cube(n, n, (px * sd - (0 if sd > 0 else 3.5), 68.25 + (0.75 if v == 0 else -0.75), pz - 0.5), (3.5, 1.75, 1), LEAF)
M.cube("hi_head", "wreath_gem", (-1.25, 68, -7.25), (2.5, 3, 1.25), {"*": solid("gold_hi"), "north": lambda x, y, w, h: "sky" if y else "bolt_w"})


# ---------------------------------------------------------------- 번개 모양 쌓기
BOLT = {"*": lambda x, y, w, h: "bolt_w" if 0 < x < w - 1 or w < 3 and x == 0 else "bolt", "up": solid("bolt_w"), "down": solid("bolt_d")}
BOLT_E = {"*": solid("bolt"), "up": solid("bolt_w"), "down": solid("bolt_d")}


def zigzag(bone, name, x0, y0, z0, up, n, width, slope=1.0, run=4, lean=0.0, step=2.0):
    """지그재그 번개: step 칸씩 쌓으며 run 층마다 방향을 바꾼다. 끝으로 갈수록 가늘다. up: 1 위로 / -1 아래로"""
    x, d = x0, 1
    for i in range(n):
        w = max(1.0, snap(width * (1 - i / (n + 1.5))))
        if i and i % run == 0:
            d = -d
            x -= d * 0.5
            M.cube(bone, f"{name}{i}j", (snap(x - w / 2 - 1), y0 + (i * step if up > 0 else -(i + 0.5) * step), z0 - w / 2 + 0.25), (w + 2, step / 2, max(0.5, w - 0.5)), BOLT_E)
        y = y0 + (i * step if up > 0 else -(i + 1) * step)
        M.cube(bone, f"{name}{i}", (snap(x - w / 2), y, z0 - w / 2), (w, step, w), BOLT if i < n - 2 else BOLT_E)
        x += d * slope * (1 - i / (n * 1.6)) + lean


# 머리 뒤로 솟은 번개 관 다섯 갈래
for k, (a, n) in enumerate(((-52, 4), (-26, 5), (0, 7), (26, 5), (52, 4))):
    M.bone(f"ray{k}", (0, 68, 3), (0, 0, -a), parent="hi_head")
    zigzag(f"ray{k}", f"ray{k}_", 0, 74, 3, 1, n, 2, 0.8, 2)

# ---------------------------------------------------------------- 등 뒤 고리와 번개 빛살
HY, HZ = 52, 12
M.bone("halo", (0, HY, HZ), parent="body")


def halo_ring(x, y, front):
    d = math.hypot(x, y - HY)
    if not 19 <= d < 26:
        return CLEAR
    if d < 20 or d >= 25:
        return "gold_hi" if (y - HY - x) > 0 else "gold_d"
    a = (math.atan2(y - HY, x) / (2 * math.pi)) % 1
    return key(int(a * 24 * 6), int(d - 20), "gold", "navy_d")


for k, dz in enumerate((-0.5, 0.5)):
    M.cube("halo", f"halo{k}", (-26, HY - 26, HZ + dz), (52, 52, 0), plane_front(-26, HY + 26, halo_ring))
for k in range(8):
    M.bone(f"beam{k}", (0, HY, HZ), (0, 0, k * 45), parent="halo")
    big = k % 2 == 0
    zigzag(f"beam{k}", f"beam{k}_", 0, HY + 26, HZ, 1, 6 if big else 4, 3 if big else 2.5, 1.2, 2)
    M.cube(f"beam{k}", f"beam{k}n", (-2, HY + 23.5, HZ - 1.25), (4, 3, 2.5), GOLD)

# ---------------------------------------------------------------- 번개 창 (오른손에 세워 쥠)
GX, GY = 13.5, 25
M.bone("bolt", (GX, GY, -1), parent="hand_r")
M.cube("bolt", "grip", (GX - 1.25, GY - 6, -2.25), (2.5, 12, 2.5), {"*": lambda x, y, w, h: "gold_dd" if (x + y) % 3 == 0 else "gold", "up": solid("gold_hi")})
for k, y in enumerate((GY - 7.5, GY + 6)):
    M.cube("bolt", f"guard{k}", (GX - 2.5, y, -3.5), (5, 1.5, 5), GOLD)
    M.cube("bolt", f"guard{k}g", (GX - 1, y + 0.25, -4), (2, 1, 0.5), {"*": solid("sky")})
for up, nm, y0 in ((1, "u", GY + 7.5), (-1, "d", GY - 7.5)):
    zigzag("bolt", f"main_{nm}", GX, y0, -1, up, 15 if up > 0 else 9, 4, 1.4, 3, step=2.5)
    for s, sd in (("l", -1), ("r", 1)):                   # 양옆 갈래: 벌어졌다가 안으로 휜다
        M.bone(f"fork_{nm}{s}", (GX, y0, -1), (0, 0, -34 * sd * up), parent="bolt")
        zigzag(f"fork_{nm}{s}", f"fork_{nm}{s}_", GX, y0, -1, up, 7 if up > 0 else 4, 2.5, 1.0 * -sd, 3, step=2)

M.hitbox("b_body", "body", (-12, 2, -12), (24, 70, 24))


# ---------------------------------------------------------------- 애니메이션
def drift(L, amp, steps=12, k=1, base=4):
    """망토(세 마디가 차례로 늦게)와 옷자락, 가죽 술, 머리카락과 수염이 바람에 날린다."""
    out = {
        ("cape", "rotation"): wave(L, lambda p: rx(-base - amp * 0.4 * S(p, 0, k)), steps),
        ("cape2", "rotation"): wave(L, lambda p: rx(-base * 0.8 - amp * 0.7 * S(p, 0.12, k)), steps),
        ("cape3", "rotation"): wave(L, lambda p: rx(-base * 0.6 - amp * S(p, 0.24, k)), steps),
        ("skirt_n", "rotation"): wave(L, lambda p: rx(amp * 0.25 * S(p, 0.1, k)), steps),
        ("skirt_s", "rotation"): wave(L, lambda p: rx(-abs(amp) * 0.15 - amp * 0.25 * S(p, 0.1, k)), steps),
        ("beard2", "rotation"): wave(L, lambda p: rx(amp * 0.4 * S(p, 0.2, k)), steps),
        ("hair2", "rotation"): wave(L, lambda p: rx(-amp * 0.3 * S(p, 0.15, k)), steps),
        ("hair3", "rotation"): wave(L, lambda p: rx(-amp * 0.5 * S(p, 0.3, k)), steps),
    }
    for i in range(5):
        out[(f"tab{i}", "rotation")] = wave(L, lambda p, i=i: rx(amp * 0.35 * S(p, 0.05 * i, k)), steps)
    return out


def halo(L, turns, steps=12):
    """등 뒤 고리가 천천히 돈다. 번개 빛살이 45도마다 있어 1/8 바퀴씩만 돌아도 이어진다."""
    return {("halo", "rotation"): [(L * i / steps, rz(360 * turns * i / steps)) for i in range(steps + 1)]}


def clouds(L, amp=0.6, steps=12, k=1):
    """어깨 구름이 숨 쉬듯 부풀며 떠오른다."""
    return {("cloud_l", "position"): wave(L, lambda p: py(amp + amp * S(p, 0, k)), steps),
            ("cloud_r", "position"): wave(L, lambda p: py(amp + amp * S(p, 0.3, k)), steps)}


def flap(T, vals):
    """독수리 날개 벌리기: vals = 각 시점의 각도"""
    return {("eg_wing_l", "rotation"): keys(T, [rz(-v) for v in vals]), ("eg_wing_r", "rotation"): keys(T, [rz(v) for v in vals])}


ARM, FORE = (22, 0, 8), rx(42)          # 번개 창을 세워 쥔 자세
HOLD = (-64, 0, -8)                     # 창이 곧게 서도록 손목이 받쳐 준다
LARM, LFORE = (-6, 0, -9), rx(18)

# idle: 창을 짚고 서서 숨 쉬듯, 고리가 천천히 돌고 독수리가 고개를 돌린다
L = 6.0
M.anim("idle", L, "loop", {
    **drift(L, 5, 16, 2), **halo(L, 1 / 8, 4), **clouds(L, 0.6, 16, 2),
    ("body", "rotation"): wave(L, lambda p: (1.2 * S(p, 0, 2), 2 * S(p, 0.1), 0), 16),
    ("hi_head", "rotation"): wave(L, lambda p: (-1 + 1.5 * S(p, 0.2, 2), 5 * S(p, 0.3), 0), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (ARM[0] + 1.2 * S(p, 0, 2), 0, ARM[2]), 16),
    ("arm_r2", "rotation"): wave(L, lambda p: FORE, 4),
    ("bolt", "rotation"): wave(L, lambda p: (HOLD[0] - 1.2 * S(p, 0, 2), 0, HOLD[2]), 16),
    ("arm_l", "rotation"): wave(L, lambda p: (LARM[0] + 2 * S(p, 0.1, 2), 0, LARM[2]), 16),
    ("arm_l2", "rotation"): wave(L, lambda p: rx(LFORE[0] + 2 * S(p, 0.2, 2)), 16),
    ("eg_head", "rotation"): keys([0, 1.5, 1.8, 3.2, 3.5, 6.0], [Z, Z, ry(40), ry(40), ry(-10), Z]),
    **flap([0, 3.5, 3.8, 4.1, 6.0], [0, 0, 22, 0, 0]),
}, "catmullrom")

# walk: 묵직하게 성큼성큼 걷는다
L = 1.6
STEP = 24
M.anim("walk", L, "loop", {
    **drift(L, 10, 8, 2, 12), **halo(L, 1 / 8, 4), **clouds(L, 0.8, 8, 2),
    ("root", "position"): wave(L, lambda p: py(0.7 - 0.7 * S(p, 0.125, 2)), 8),
    ("body", "rotation"): wave(L, lambda p: (-6, 6 * S(p), 1.5 * S(p, 0.25)), 8),
    ("hi_head", "rotation"): wave(L, lambda p: (5, -5 * S(p), 0), 8),
    ("leg_r", "rotation"): wave(L, lambda p: rx(STEP * S(p)), 8),
    ("leg_l", "rotation"): wave(L, lambda p: rx(-STEP * S(p)), 8),
    ("shin_r", "rotation"): wave(L, lambda p: rx(-16 + 16 * S(p, 0.25)), 8),
    ("shin_l", "rotation"): wave(L, lambda p: rx(-16 - 16 * S(p, 0.25)), 8),
    ("foot_r", "rotation"): wave(L, lambda p: rx(6 * S(p, 0.2)), 8),
    ("foot_l", "rotation"): wave(L, lambda p: rx(-6 * S(p, 0.2)), 8),
    ("skirt_n", "rotation"): wave(L, lambda p: rx(20 + 6 * S(p, 0.1, 2)), 8),
    ("skirt_s", "rotation"): wave(L, lambda p: rx(-20 + 6 * S(p, 0.1, 2)), 8),
    ("arm_r", "rotation"): wave(L, lambda p: (ARM[0] - 8 * S(p), 0, ARM[2]), 8),
    ("arm_r2", "rotation"): wave(L, lambda p: FORE, 4),
    ("bolt", "rotation"): wave(L, lambda p: (HOLD[0] + 5 * S(p), 0, HOLD[2]), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (20 * S(p), 0, LARM[2]), 8),
    ("arm_l2", "rotation"): wave(L, lambda p: rx(26 + 8 * S(p, 0.1)), 8),
}, "catmullrom")


def pose(T, arm_r, fore_r, bolt, arm_l, fore_l, body, head, **more):
    """한 번짜리 동작: 앞뒤 끝은 창을 짚은 자세로 이어진다."""
    out = {("arm_r", "rotation"): keys(T, [ARM, *arm_r, ARM]), ("arm_r2", "rotation"): keys(T, [FORE, *map(rx, fore_r), FORE]),
           ("bolt", "rotation"): keys(T, [HOLD, *bolt, HOLD]), ("arm_l", "rotation"): keys(T, [LARM, *arm_l, LARM]),
           ("arm_l2", "rotation"): keys(T, [LFORE, *map(rx, fore_l), LFORE]),
           ("body", "rotation"): keys(T, [Z, *body, Z]), ("hi_head", "rotation"): keys(T, [Z, *head, Z]),
           ("beard", "rotation"): keys(T, [Z, *(rx(-0.8 * h[0]) for h in head), Z])}      # 고개를 들어도 수염은 아래로 드리운다
    for k, v in more.items():
        bone, ch = k.rsplit("_", 1)
        out[(bone, {"rot": "rotation", "pos": "position"}[ch])] = keys(T, [Z, *v, Z])
    return out


# attack: 창을 뒤로 당겼다가(0.3초) 0.4초에 한 발 내디디며 앞으로 내지른다
T = [0, 0.28, 0.4, 0.6, 1.0]
M.anim("attack", 1.0, "once", {
    **drift(1.0, 12, 6, 1, 10), **halo(1.0, 1 / 8, 4),
    **pose(T, [(-20, 0, 30), (78, 0, -6), (72, 0, -4)], [95, 8, 12], [(-150, 0, -20), (-172, 0, 6), (-170, 0, 4)],
           [(40, 0, -20), (-30, 0, -25), (-22, 0, -20)], [30, 25, 25],
           [(2, -38, 0), (-12, 32, 0), (-10, 26, 0)], [(0, 28, 0), (4, -26, 0), (4, -20, 0)],
           root_pos=[(0, 0, 3), (0, -1.5, -6), (0, -1, -5)], leg_l_rot=[rx(6), rx(30), rx(26)], shin_l_rot=[rx(-10), rx(-18), rx(-16)],
           leg_r_rot=[rx(-8), rx(-24), rx(-20)], skirt_n_rot=[rx(6), rx(26), rx(18)], skirt_s_rot=[rx(-6), rx(-22), rx(-14)]),
}, "catmullrom")

# throw: 창을 어깨 위로 치켜 겨누고(0.5초) 0.65초에 번개를 던진다
T = [0, 0.35, 0.55, 0.65, 0.85, 1.2]
M.anim("throw", 1.2, "once", {
    **drift(1.2, 12, 6, 1, 8), **halo(1.2, 1 / 4, 4),
    **pose(T, [(150, 0, 28), (158, 0, 30), (70, 0, -12), (48, 0, -14)], [70, 80, 5, 10], [(-296, 0, -10), (-306, 0, -10), (-160, 0, 0), (-120, 0, 0)],
           [(80, 0, -14), (88, 0, -10), (-20, 0, -30), (-24, 0, -26)], [5, 0, 30, 30],
           [(4, -34, 0), (8, -40, 0), (-14, 34, 0), (-12, 30, 0)], [(0, 28, 0), (-4, 34, 0), (6, -28, 0), (4, -22, 0)],
           root_pos=[(0, 0, 2), (0, 0, 3), (0, -1, -4), (0, -1, -3)], leg_l_rot=[rx(12), rx(18), rx(24), rx(20)], leg_r_rot=[rx(-8), rx(-10), rx(-20), rx(-16)],
           skirt_n_rot=[rx(10), rx(14), rx(22), rx(16)], skirt_s_rot=[rx(-6), rx(-8), rx(-18), rx(-12)]),
}, "catmullrom")

# judgment: 창을 하늘로 곧게 치켜들어 번개를 부르고(0.6초) 1.8초에 내리찍듯 땅을 짚는다
T = [0, 0.5, 0.7, 1.6, 1.8, 2.0, 2.4]
M.anim("judgment", 2.4, "once", {
    **drift(2.4, 14, 12, 3, 8), **halo(2.4, 1 / 2, 8), **clouds(2.4, 1.5, 12, 3),
    **pose(T, [(172, 0, 14), (178, 0, 16), (178, 0, 14), (40, 0, 4), (34, 0, 6)], [6, 0, 4, 30, 36], [(-178, 0, -14), (-180, 0, -16), (-182, 0, -14), (-72, 0, -4), (-70, 0, -6)],
           [(10, 0, -46), (14, 0, -58), (12, 0, -52), (0, 0, -20), (0, 0, -16)], [30, 40, 36, 20, 20],
           [(8, -8, 0), (12, -10, 0), (12, -8, 0), (-12, 4, 0), (-8, 2, 0)], [rx(20), rx(28), rx(26), rx(4), rx(2)]),
}, "catmullrom")

# nova: 두 손으로 창을 머리 위까지 들었다가(0.8초) 1초에 땅에 꽂아 천둥 고리를 퍼뜨린다
T = [0, 0.6, 0.85, 1.0, 1.7, 2.2]
M.anim("nova", 2.2, "once", {
    **drift(2.2, 16, 12, 3, 12), **halo(2.2, 1 / 2, 8),
    **pose(T, [(134, 0, -8), (140, 0, -10), (62, 0, -14), (58, 0, -14)], [30, 34, 14, 18], [(-164, 0, 8), (-174, 0, 10), (-62, 0, 14), (-62, 0, 14)],
           [(132, 0, 16), (138, 0, 18), (60, 0, 20), (56, 0, 18)], [34, 38, 18, 22],
           [(12, 0, 0), (16, 0, 0), (-20, 0, 0), (-17, 0, 0)], [rx(14), rx(18), rx(-4), rx(2)],
           root_pos=[py(1), py(2), py(-4), py(-3.5)], leg_l_rot=[Z, Z, (26, 0, -4), (24, 0, -4)], leg_r_rot=[Z, Z, (26, 0, 4), (24, 0, 4)],
           shin_l_rot=[Z, Z, rx(-44), rx(-40)], shin_r_rot=[Z, Z, rx(-44), rx(-40)], foot_l_rot=[Z, Z, rx(18), rx(16)], foot_r_rot=[Z, Z, rx(18), rx(16)],
           skirt_n_rot=[Z, rx(-4), rx(26), rx(22)], skirt_s_rot=[Z, rx(-6), rx(-10), rx(-8)]),
}, "catmullrom")

SKY = 190                                # 하늘로 솟는 높이 (약 12블록)
# ascend: 몸을 낮췄다가(0.4초) 번개가 되어 하늘로 솟구친다. 끝까지 하늘에 머문다
T = [0, 0.4, 0.7, 2.4, 2.41]
M.anim("ascend", 2.41, "once", {
    **drift(2.41, 10, 8, 3, 0),
    **pose(T, [(10, 0, 20), (178, 0, 8), (178, 0, 8)], [50, 0, 0], [(-60, 0, -20), (-180, 0, -8), (-180, 0, -8)],
           [(-30, 0, -26), (-10, 0, -8), (-10, 0, -8)], [40, 5, 5], [(-22, 0, 0), (6, 0, 0), (6, 0, 0)], [rx(24), rx(20), rx(20)],
           root_pos=[py(-5), py(SKY), py(SKY)], leg_l_rot=[rx(34), rx(-6), rx(-6)], leg_r_rot=[rx(34), rx(6), rx(6)],
           shin_l_rot=[rx(-58), rx(-4), rx(-4)], shin_r_rot=[rx(-58), rx(-20), rx(-20)], foot_l_rot=[rx(24), rx(-30), rx(-30)], foot_r_rot=[rx(24), rx(-30), rx(-30)],
           skirt_n_rot=[rx(30), rx(-4), rx(-4)]),
})

# descend: 하늘에서 창을 앞세워 내리꽂힌다 (0.35초에 땅에 닿음). 무릎 꿇듯 착지했다가 일어선다
T = [0, 0.35, 0.8, 1.4]
M.anim("descend", 1.4, "once", {
    ("root", "position"): keys(T, [py(SKY), py(-7), py(-6), Z]),
    ("body", "rotation"): keys(T, [rx(-24), rx(-28), rx(-22), Z]),
    ("hi_head", "rotation"): keys(T, [rx(-10), rx(6), rx(18), Z]),
    ("arm_r", "rotation"): keys(T, [(150, 0, 0), (58, 0, 0), (54, 0, 0), ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(20), rx(14), rx(18), FORE]),
    ("bolt", "rotation"): keys(T, [(-160, 0, 0), (-44, 0, 0), (-50, 0, 0), HOLD]),
    ("arm_l", "rotation"): keys(T, [(-40, 0, -50), (-50, 0, -40), (-30, 0, -26), LARM]),
    ("arm_l2", "rotation"): keys(T, [rx(10), rx(20), rx(20), LFORE]),
    ("leg_l", "rotation"): keys(T, [rx(20), rx(66), rx(60), Z]), ("shin_l", "rotation"): keys(T, [rx(-30), rx(-74), rx(-68), Z]),
    ("leg_r", "rotation"): keys(T, [rx(-10), rx(-4), rx(-4), Z]), ("shin_r", "rotation"): keys(T, [rx(-20), rx(-62), rx(-58), Z]),
    ("foot_r", "rotation"): keys(T, [rx(-20), rx(-10), rx(-10), Z]),
    ("skirt_n", "rotation"): keys(T, [rx(20), rx(62), rx(54), Z]), ("skirt_s", "rotation"): keys(T, [rx(-10), rx(-30), rx(-26), Z]),
    ("cape", "rotation"): keys(T, [rx(-60), rx(-60), rx(-10), rx(-4)]), ("cape2", "rotation"): keys(T, [rx(-20), rx(-34), rx(-8), rx(-3)]),
    ("cape3", "rotation"): keys(T, [rx(-10), rx(-40), rx(-6), rx(-2.4)]),
    **halo(1.4, 1 / 4, 4),
}, "catmullrom")

# aegis: 등 뒤의 황금 고리를 앞으로 돌려 방패로 세운다 (4초). 때리면 감전된다
T = [0, 0.4, 0.6, 3.6, 4.0]
M.anim("aegis", 4.0, "once", {
    **drift(4.0, 6, 16, 3, 4), **halo(4.0, 1, 16),
    **pose(T, [(10, 0, 24), (6, 0, 26), (6, 0, 26)], [40, 44, 44], [(-50, 0, -24), (-50, 0, -26), (-50, 0, -26)],
           [(70, 0, 14), (82, 0, 20), (82, 0, 20)], [20, 12, 12], [(4, 8, 0), (-4, 10, 0), (-4, 10, 0)], [(-2, -8, 0), (4, -10, 0), (4, -10, 0)]),
    ("halo", "position"): keys([0, 0.2, 0.45, 3.6, 3.8, 4.0], [Z, (0, 34, -8), (0, -12, -44), (0, -12, -44), (0, 34, -8), Z]),
})

# call: 왼손을 들어 독수리를 날려 보낸다
T = [0, 0.5, 0.8, 1.5, 2.0]
M.anim("call", 2.0, "once", {
    **drift(2.0, 8, 10, 2), **halo(2.0, 1 / 4, 8),
    **pose(T, [ARM, ARM, ARM], [42, 42, 42], [HOLD, HOLD, HOLD], [(140, 0, -30), (158, 0, -36), (150, 0, -34)], [20, 4, 8],
           [(2, 10, 0), (6, 14, 0), (4, 10, 0)], [(10, 14, 0), (20, 18, 0), (14, 14, 0)]),
    ("eagle", "position"): keys(T, [Z, py(3), (0, 16, -6), (-6, 20, -10), Z]),
    **flap([0, 0.3, 0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.7, 2.0], [0, 95, 40, 105, 35, 105, 35, 105, 50, 0]),
}, "catmullrom")

# verdict: 번개 창을 두 손으로 하늘에 바치고 떠올라 힘을 모으다가(4초) 4.2초에 온 하늘의 번개를 떨어뜨린다
T = [0, 0.8, 1.4, 3.9, 4.2, 4.6, 5.2]
M.anim("verdict", 5.2, "once", {
    **drift(5.2, 18, 20, 7, 14), **halo(5.2, 3, 24), **clouds(5.2, 2, 20, 6),
    **pose(T, [(150, 0, 30), (168, 0, 34), (172, 0, 36), (50, 0, 40), (44, 0, 34)], [10, 0, 0, 10, 14], [(-160, 0, -30), (-168, 0, -34), (-172, 0, -36), (-60, 0, -40), (-58, 0, -34)],
           [(150, 0, -30), (168, 0, -34), (172, 0, -36), (50, 0, -40), (44, 0, -34)], [10, 0, 0, 10, 14],
           [rx(10), rx(14), rx(16), rx(-16), rx(-12)], [rx(24), rx(32), rx(34), rx(0), rx(0)],
           root_pos=[py(8), py(22), py(26), py(4), py(1)], leg_l_rot=[rx(4), rx(8), rx(8), rx(16), rx(10)], leg_r_rot=[rx(-4), rx(-8), rx(-8), rx(4), rx(2)],
           shin_l_rot=[rx(-10), rx(-24), rx(-26), rx(-30), rx(-20)], shin_r_rot=[rx(-6), rx(-12), rx(-14), rx(-20), rx(-10)],
           foot_l_rot=[rx(-20), rx(-32), rx(-32), rx(0), Z], foot_r_rot=[rx(-20), rx(-32), rx(-32), rx(0), Z]),
}, "catmullrom")

# awaken: 두 팔을 벌리고 고개를 젖혀 폭풍을 부른다. 고리와 번개 관이 크게 펼쳐진다 (3초)
T = [0, 0.8, 1.6, 2.4, 3.0]
M.anim("awaken", 3.0, "once", {
    **drift(3.0, 18, 12, 4, 12), **halo(3.0, 2, 16), **clouds(3.0, 2, 12, 4),
    **pose(T, [(20, 0, 80), (30, 0, 96), (26, 0, 88)], [20, 10, 14], [(-30, 0, -80), (-30, 0, -96), (-30, 0, -88)],
           [(20, 0, -80), (30, 0, -96), (26, 0, -88)], [20, 10, 14], [rx(10), rx(16), rx(12)], [rx(24), rx(34), rx(28)],
           root_pos=[py(6), py(12), py(9)], halo_pos=[(0, 3, 3), (0, 6, 5), (0, 4, 4)], ray0_pos=[py(1), py(3), py(2)], ray1_pos=[py(1), py(4), py(2)],
           ray2_pos=[py(2), py(5), py(3)], ray3_pos=[py(1), py(4), py(2)], ray4_pos=[py(1), py(3), py(2)],
           leg_l_rot=[rx(4), rx(8), rx(6)], shin_l_rot=[rx(-10), rx(-22), rx(-14)], foot_l_rot=[rx(-14), rx(-26), rx(-18)], foot_r_rot=[rx(-14), rx(-26), rx(-18)]),
    **flap(T, [0, 70, 95, 70, 0]),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rx(6), rx(-2), Z]), ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-3), Z]),
    **{(b, "rotation"): [(0, v), (0.4, v)] for b, v in (("arm_r", ARM), ("arm_r2", FORE), ("bolt", HOLD), ("arm_l", LARM), ("arm_l2", LFORE))},
    ("beard2", "rotation"): keys(T, [Z, rx(-10), rx(4), Z]), ("cape3", "rotation"): keys(T, [Z, rx(-5), rx(-10), Z]),
})

# appear: 구름을 딛고 하늘에서 천천히 내려와 땅을 밟고 창을 짚는다 (4초)
T = [0, 2.2, 3.0, 3.4, 4.0]
M.anim("appear", 4.0, "once", {
    **drift(4.0, 14, 16, 4, 10), **halo(4.0, 1, 16), **clouds(4.0, 1, 16, 3),
    ("root", "position"): keys(T, [py(SKY), py(24), py(0), py(-1.5), Z]),
    ("body", "rotation"): keys(T, [rx(8), rx(8), rx(-6), rx(-8), Z]),
    ("hi_head", "rotation"): keys(T, [rx(-16), rx(-16), rx(-6), rx(-2), Z]),
    ("arm_r", "rotation"): keys(T, [(20, 0, 60), (24, 0, 66), (60, 0, 20), (30, 0, 8), ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(20), rx(20), rx(50), rx(40), FORE]),
    ("bolt", "rotation"): keys(T, [(-40, 0, -60), (-44, 0, -66), (-110, 0, -20), (-70, 0, -8), HOLD]),
    ("arm_l", "rotation"): keys(T, [(20, 0, -60), (24, 0, -66), (10, 0, -30), LARM, LARM]),
    ("arm_l2", "rotation"): keys(T, [rx(20), rx(20), rx(24), LFORE, LFORE]),
    ("leg_l", "rotation"): keys(T, [rx(10), rx(10), rx(14), rx(10), Z]), ("shin_l", "rotation"): keys(T, [rx(-26), rx(-26), rx(-20), rx(-16), Z]),
    ("shin_r", "rotation"): keys(T, [rx(-10), rx(-10), rx(-4), rx(-8), Z]),
    ("foot_l", "rotation"): keys(T, [rx(-30), rx(-30), rx(-4), Z, Z]), ("foot_r", "rotation"): keys(T, [rx(-30), rx(-30), rx(-4), Z, Z]),
    **flap([0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 4.0], [100, 40, 100, 40, 100, 40, 90, 0, 0]),
}, "catmullrom")

# death: 무릎을 꿇고 창에 기대어 버티다가, 고개를 떨구고 번개가 되어 하늘로 돌아간다 (마지막 자세 유지)
T = [0, 0.5, 1.2, 2.6, 3.0, 3.6]
M.anim("death", 3.6, "hold", {
    ("root", "position"): keys(T, [Z, py(-4), py(-12), py(-12.5), py(20), py(SKY * 1.6)]),
    ("body", "rotation"): keys(T, [Z, rx(12), rx(-18), rx(-26), rx(8), rx(10)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(16), rx(-20), rx(-34), rx(24), rx(30)]),
    ("beard", "rotation"): keys(T, [Z, rx(-12), rx(24), rx(34), rx(-18), rx(-22)]),
    ("arm_r", "rotation"): keys(T, [ARM, (40, 0, 10), (70, 0, 4), (72, 0, 4), (160, 0, 10), (178, 0, 8)]),
    ("arm_r2", "rotation"): keys(T, [FORE, rx(40), rx(40), rx(40), rx(10), Z]),
    ("bolt", "rotation"): keys(T, [HOLD, (-90, 0, -10), (-92, 0, -4), (-84, 0, -4), (-170, 0, -10), (-178, 0, -8)]),
    ("arm_l", "rotation"): keys(T, [LARM, (20, 0, -30), (-6, 0, -10), (-8, 0, -8), (-10, 0, -10), (-10, 0, -8)]),
    ("arm_l2", "rotation"): keys(T, [LFORE, rx(30), rx(16), rx(12), rx(5), rx(5)]),
    ("leg_l", "rotation"): keys(T, [Z, rx(16), rx(84), rx(84), rx(4), Z]), ("shin_l", "rotation"): keys(T, [Z, rx(-24), rx(-82), rx(-82), rx(-10), Z]),
    ("leg_r", "rotation"): keys(T, [Z, rx(4), rx(2), rx(2), rx(-2), Z]), ("shin_r", "rotation"): keys(T, [Z, rx(-20), rx(-88), rx(-88), rx(-14), Z]),
    ("skirt_n", "rotation"): keys(T, [Z, rx(14), rx(76), rx(76), rx(6), Z]), ("skirt_s", "rotation"): keys(T, [Z, rx(-6), rx(-24), rx(-24), rx(-4), Z]),
    ("halo", "rotation"): keys(T, [Z, rz(-12), rz(-24), rz(-28), rz(60), rz(180)]),
    ("halo", "position"): keys(T, [Z, py(-2), (0, -8, 2), (0, -12, 3), Z, Z]),
    ("cape", "rotation"): keys(T, [rx(-4), rx(-10), rx(10), rx(14), rx(0), Z]),
})

M.save(OUT, visible_box=(4, 6, 1.5))
