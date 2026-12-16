"""천상의 수호자 모델 생성: python3 mythicmobs-tools/seraph.py
결과: mythicmobs-seraph/seraph.bbmodel, seraph.png
천국을 지키는 날개 달린 기사. 키 약 3.3블록 (후광 포함), 땅에서 살짝 떠 있다.
- 갑옷: 은빛 판금에 금 테두리. 가슴판(금빛 날개 문양과 파란 보석), 잘록한 허리 마디 갑옷,
  세 겹 어깨 갑옷, 팔꿈치/무릎 덮개, 허벅지 덮개, 뾰족한 철 장화.
- 앞: 아래 끝이 뾰족한 흰 천 (파란 테두리, 금빛 검 문양). 뒤: 금빛 아랫단 파란 망토.
- 투구: 얼굴판에 T자 틈만 있고 눈은 보이지 않는다 (빛나지 않음). 양옆 작은 날개 장식,
  금 볏과 눈썹 능선, 등 뒤로 길게 흘러내리는 흰 깃털 장식.
- 머리 위 둥근 금빛 후광.
- 등 날개: 머리 위까지 둥글게 솟았다가 끝이 아래로 내려오는 큰 날개. 세 마디이고,
  덮깃(금빛 앞가장자리, 앞가장자리를 따라 휘는 줄, 물결 모양 아래 끝)과
  칼깃(끝이 둥글게 갈라지고 바깥쪽은 부채처럼 벌어짐) 겹.
- 오른손에 날개 모양 날밑과 나뭇잎 모양 창날, 파란 리본이 달린 금빛 창.
  왼팔에 금 테두리 연 모양 방패.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-seraph")

M = Model("seraph", (256, 256), {
    "steel_hi":  (246, 248, 252),
    "steel":     (220, 224, 232),
    "steel_m":   (192, 198, 210),
    "steel_d":   (150, 156, 172),
    "steel_dd":  (106, 112, 130),
    "gold_hi":   (255, 236, 156),
    "gold":      (236, 194, 86),
    "gold_d":    (186, 138, 50),
    "cloth":     (250, 248, 240),
    "cloth_d":   (222, 218, 206),
    "blue":      (104, 150, 218),
    "blue_d":    (68, 106, 176),
    "gem":       (120, 190, 255),
    "visor":     (28, 30, 42),
    "feather":   (253, 253, 255),
    "feather_m": (234, 238, 246),
    "feather_d": (204, 212, 228),
    "feather_dd": (172, 182, 206),
    "shaft":     (210, 170, 80),
}, seed=419)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판 (북쪽/남쪽 면): 텍스처 칸 -> 모델 좌표 (x, y). 북쪽 면은 x 0 = +X 쪽.
    shape(x, y, front): front 는 북쪽(앞) 면인지."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


def plane_side(cz0, cy1, shape):
    """옆으로 선 판 (서쪽/동쪽 면): 텍스처 칸 -> 모델 좌표 (z, y). 서쪽 면은 x 0 = 앞(-Z)."""
    def west(x, y, w, h):
        return shape(cz0 + x + 0.5, cy1 - y - 0.5)

    def east(x, y, w, h):
        return shape(cz0 + (w - 1 - x) + 0.5, cy1 - y - 0.5)
    return {"*": solid(CLEAR), "west": west, "east": east}


# ---------------------------------------------------------------- 칠하기 규칙
def armor(x, y, w, h):
    """갑옷 판: 위 가장자리 밝고 아래 가장자리 어둡다."""
    if y == 0:
        return "steel_hi"
    if y == h - 1:
        return "steel_d"
    return "steel"


def armor_trim(x, y, w, h):
    """금 테두리를 두른 갑옷 판."""
    if y in (0, h - 1) or x in (0, w - 1):
        return "gold"
    return "steel_hi" if y == 1 else "steel"


def lames(x, y, w, h):
    """겹친 마디 갑옷: 두 줄마다 아래 그림자 줄."""
    if y % 2 == 1:
        return "steel_m"
    return "steel_hi" if y == 0 else "steel"


def mail(x, y, w, h):
    """갑옷 사이 안쪽 판: 한 톤 어둡고 아래 가장자리만 짙다."""
    return "steel_d" if y == h - 1 else "steel_m"


def breast(x, y, w, h):
    """가슴판: 가운데 파란 보석에서 양쪽 위로 V자로 펼쳐지는 금빛 날개 문양."""
    c = (w - 1) / 2
    d = abs(x - c)
    if y == h - 1:
        return "steel_d"
    if d < 1 and y in (3, 4):
        return "gem"
    if d >= 1:
        yw = 4 - int(d)                                     # 바깥쪽일수록 높이 올라가는 날개 줄
        if y == yw:
            return "gold"
        if y == yw + 1 and d < 4:
            return "gold_d"
    return "steel_hi" if y == 0 else "steel"


def greave(x, y, w, h):
    if y == 0:
        return "gold"
    if y == h - 1:
        return "steel_d"
    return "steel_hi" if x in (1, 2) and y < h - 2 else "steel"


def cloth(emblem):
    """흰 천: 파란 테두리, 세로 주름 두 줄, (emblem) 금빛 검 문양."""
    def fn(x, y, w, h):
        c = (w - 1) / 2
        if y == h - 1 or x in (0, w - 1):
            return "blue"
        if y == h - 2:
            return "blue_d"
        if y == 0:
            return "gold"
        if emblem:
            if abs(x - c) < 0.6 and 1 <= y <= h - 3:
                return "gold"                               # 검 몸 (아래로 향한 검)
            if y == 2 and abs(x - c) < 2:
                return "gold"                               # 검 날밑
        return "cloth_d" if x in (2, w - 3) else "cloth"
    return fn


def helm_face(x, y, w, h):
    """투구 얼굴판: T자 틈 (가로 눈틈 + 세로 숨구멍), 이마 금 띠, 가운데 콧날."""
    c = (w - 1) / 2
    if y == 0:
        return "gold"
    if y == 2 and 1 <= x <= w - 2 and abs(x - c) > 0.6:
        return "visor"                                      # 가로 눈틈 (빛나지 않음)
    if 3 <= y <= 5 and abs(x - c) < 0.6:
        return "visor"                                      # 세로 숨구멍
    if y == 1 and abs(x - c) < 0.6:
        return "gold"                                       # 콧날
    if y == 2 and abs(x - c) < 0.6:
        return "gold_d"
    if y == h - 1:
        return "steel_d"
    return "steel_hi" if x in (1, w - 2) else "steel"


def helm_side(x, y, w, h):
    if y == 2:
        return "gold"
    if y == h - 1:
        return "steel_d"
    return "steel_hi" if y < 2 else "steel"


ARMOR = {"*": armor, "up": solid("steel_hi"), "down": solid("steel_d")}
TRIM = {"*": armor_trim, "up": solid("gold"), "down": solid("steel_d")}
LAMES = {"*": lames, "up": solid("steel_hi"), "down": solid("steel_d")}
MAIL = {"*": mail, "up": solid("steel_m"), "down": solid("steel_d")}
GOLD = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}
BLUE = {"*": lambda x, y, w, h: "blue" if y % 2 == 0 else "blue_d", "up": solid("blue"), "down": solid("blue_d")}

# ---------------------------------------------------------------- 몸통 (땅에서 3칸 떠 있다)
M.bone("root", (0, 0, 0))
M.bone("body", (0, 22, 0), parent="root")
M.cube("body", "abdomen", (-4, 22, -2.25), (8, 5, 4.5), LAMES)
M.cube("body", "chest", (-6, 27, -3), (12, 7, 6), ARMOR)
M.cube("body", "breastplate", (-5, 27.5, -3.5), (10, 6, 0.5), {**ARMOR, "north": breast})
M.cube("body", "backplate", (-5, 27, 3), (10, 6, 0.5), {**TRIM, "south": armor_trim})
M.cube("body", "belt", (-4.75, 21.25, -2.75), (9.5, 1.5, 5.5), GOLD)
M.cube("body", "buckle", (-1, 21, -3.25), (2, 2.5, 0.5), {"*": solid("gold_d"), "north": lambda x, y, w, h: "gem" if y == 1 else "gold"})
M.cube("body", "gorget", (-4, 33, -3), (8, 2, 6), TRIM)
M.cube("body", "neck", (-2, 34.5, -2), (4, 1, 4), {"*": solid("steel_m")})

# 앞 천: 두 마디로 늘어져 흔들리고 아래 끝이 뾰족하다. 위에서 아래로 향한 금빛 검 문양
def tabard_top(x, y, front):
    ax = abs(x)
    if ax > 3.5:
        return CLEAR
    if not front:
        return "cloth_d"
    if ax > 2.6:
        return "blue"
    if y > 20.5:
        return "gold"
    if ax < 0.5 and y < 19.5:
        return "gold"                                       # 검 몸
    if 17.5 < y < 18.5 and ax < 1.6:
        return "gold"                                       # 검 날밑
    return "cloth"


def tabard_bot(x, y, front):
    ax = abs(x)
    yb = 6.5 + ax * 1.1                                     # 아래 끝 V자
    if ax > 3.5 or y < yb:
        return CLEAR
    if not front:
        return "cloth_d"
    if ax > 2.6 or y < yb + 1.2:
        return "blue"
    if ax < 0.5 and y > 10:
        return "gold"                                       # 검 끝
    return "cloth"


M.bone("skirt_f", (0, 21.5, -3), parent="body")
M.cube("skirt_f", "skirt_f", (-3.5, 15, -3.25), (7, 6.5, 0), plane_front(-3.5, 21.5, tabard_top))
M.bone("skirt_f2", (0, 15, -3.25), parent="skirt_f")
M.cube("skirt_f2", "skirt_f2", (-3.5, 6, -3.25), (7, 9, 0), plane_front(-3.5, 15, tabard_bot))


# 망토: 어깨 뒤에서 두 마디로 늘어진다 (날개 사이). 바깥은 파랑, 금빛 아랫단, 세로 주름 줄
def cape_top(x, y, front):
    ax = abs(x)
    if ax > 4.5 + (33 - y) * 0.06:
        return CLEAR
    if front:
        return "blue_d"
    if y > 32:
        return "gold"
    return "blue_d" if 2 < ax < 2.8 else "blue"


def cape_bot(x, y, front):
    ax = abs(x)
    if ax > 5.4 + (19 - y) * 0.08:
        return CLEAR
    if front:
        return "blue_d"
    if y < 5.2:
        return "gold"                                       # 금빛 아랫단
    if y < 6.2:
        return "blue_d"
    return "blue_d" if 2 < ax < 2.8 else "blue"


M.bone("skirt_b", (0, 33, 3.6), parent="body")              # 망토 윗마디 (이름은 예전 뒤 천 그대로)
M.cube("skirt_b", "cape", (-5.5, 19, 3.6), (11, 14, 0), plane_front(-5.5, 33, cape_top))
M.bone("skirt_b2", (0, 19, 3.6), parent="skirt_b")
M.cube("skirt_b2", "cape2", (-7, 4, 3.6), (14, 15, 0), plane_front(-7, 19, cape_bot))

# 다리: 허벅지(+허벅지 덮개) / 정강이(+무릎 덮개) / 뾰족한 장화
for s, sd in (("l", -1), ("r", 1)):
    x0 = -5 if sd < 0 else 1
    M.bone(f"leg_{s}", (x0 + 2, 21, 0), parent="body")
    M.cube(f"leg_{s}", f"thigh_{s}", (x0 + 0.25, 13, -1.75), (3.5, 8.5, 3.5), MAIL)
    M.cube(f"leg_{s}", f"tasset_{s}", (x0 - 0.25, 16.5, -2.25), (4.5, 5, 4.5),
           {**ARMOR, "*": lambda x, y, w, h: "gold" if y == h - 1 else ("steel_hi" if y == 0 else "steel")})
    M.bone(f"leg_{s}2", (x0 + 2, 13, 0), parent=f"leg_{s}")
    M.cube(f"leg_{s}2", f"shin_{s}", (x0, 3, -2), (4, 10, 4), {**ARMOR, "*": greave})
    M.cube(f"leg_{s}2", f"knee_{s}", (x0 + 0.25, 11.5, -2.75), (3.5, 2.5, 1),
           {"*": lambda x, y, w, h: "gold" if y == 0 else "steel_hi", "up": solid("gold"), "down": solid("steel_d")})
    M.cube(f"leg_{s}2", f"kneefan_{s}", (x0 + (-0.5 if sd < 0 else 4), 11, -2), (0.5, 3, 3),
           {"*": lambda x, y, w, h: "gold" if y == 0 else "steel_m"})
    M.cube(f"leg_{s}2", f"boot_{s}", (x0 - 0.25, 1, -3), (4.5, 2, 5.25), {**ARMOR, "north": solid("steel_hi")})
    M.cube(f"leg_{s}2", f"toe_{s}", (x0 + 0.75, 1, -4.25), (2.5, 1.25, 1.25), {"*": solid("steel_m"), "up": solid("gold")})
    M.cube(f"leg_{s}2", f"cuff_{s}", (x0 - 0.25, 3, -2.25), (4.5, 1, 4.5), GOLD)

# 팔: 세 겹 어깨 갑옷 / 위팔 / 팔꿈치 덮개 / 금 테 건틀릿
for s, sd in (("l", -1), ("r", 1)):
    ax = 8 * sd
    x0 = ax - 2
    cx = ax + sd * 0.5
    M.bone(f"arm_{s}", (ax, 32, 0), parent="body")
    M.cube(f"arm_{s}", f"pauldron_{s}", (cx - 2.5, 31, -3), (5, 3.5, 6), TRIM)
    M.cube(f"arm_{s}", f"pauldron_{s}2", (cx - 2.5 + sd * 0.25, 29.5, -2.75), (5, 1.5, 5.5), ARMOR)
    M.cube(f"arm_{s}", f"pauldron_{s}3", (cx - 2.25 + sd * 0.5, 28.25, -2.5), (4.5, 1.25, 5),
           {**ARMOR, "*": lambda x, y, w, h: "gold" if y == h - 1 else "steel"})
    M.cube(f"arm_{s}", f"pauldron_{s}fin", (cx - 0.5 + sd * 0.75, 34.5, -2), (1, 1.25, 4), GOLD)
    M.cube(f"arm_{s}", f"upper_{s}", (x0 + 0.25, 24, -1.75), (3.5, 5, 3.5), MAIL)
    M.bone(f"arm_{s}2", (ax, 24, 0), parent=f"arm_{s}")
    M.cube(f"arm_{s}2", f"elbow_{s}", (x0 - 0.25, 22.5, -2.25), (4.5, 1.75, 4.5),
           {"*": lambda x, y, w, h: "gold" if y == h - 1 else "steel_hi", "up": solid("steel_hi"), "down": solid("gold_d")})
    M.cube(f"arm_{s}2", f"fore_{s}", (x0, 18.5, -2), (4, 4, 4), TRIM)
    M.cube(f"arm_{s}2", f"cufflare_{s}", (x0 - 0.5, 17.5, -2.5), (5, 1.25, 5), GOLD)
    M.cube(f"arm_{s}2", f"hand_{s}", (x0 + 0.5, 15, -1.5), (3, 2.5, 3), ARMOR)


# 방패: 왼팔 바깥쪽 연 모양 (위는 넓고 아래로 뾰족)
def kite(z, y):
    zz, yy = z - 0, y - 13.5                               # 방패 가운데 기준
    half = 3.6 if yy > -1 else 3.6 * (1 - (-1 - yy) / 6.5)
    if yy > 4.5 or yy < -7.5 or abs(zz) > half:
        return CLEAR
    edge = abs(zz) > half - 1 or yy > 3.5
    if edge:
        return "gold"
    if abs(zz) < 0.6 or abs(yy - 1) < 0.5:
        return "blue"                                       # 파란 십자 띠
    return "cloth" if yy > -2 else "cloth_d"


M.bone("shield", (-10.5, 20, 0), parent="arm_l2")
def kite_back(z, y):
    c = kite(z, y)
    if c == CLEAR or c == "gold":
        return c
    return "steel_d" if abs(y - 12) < 0.5 or abs(y - 15) < 0.5 else "steel_m"   # 뒷면: 철판과 손잡이 띠


SH = plane_side(-4, 18.5, kite)
SH["east"] = plane_side(-4, 18.5, kite_back)["east"]
M.cube("shield", "shield", (-10.75, 6, -4), (0, 12.5, 8), SH)
M.cube("shield", "shield_boss", (-11.5, 13, -1), (0.75, 2, 2), GOLD)

# ---------------------------------------------------------------- 창
M.bone("spear", (8, 17, 0), parent="arm_r2")
M.cube("spear", "shaft", (7.5, 4, -0.5), (1, 38, 1),
       {"*": lambda x, y, w, h: "gold" if y % 9 == 0 else ("shaft" if x % 2 == 0 else "gold_d"),
        "up": solid("shaft"), "down": solid("gold_d")})
M.cube("spear", "grip", (7.25, 13, -0.75), (1.5, 7, 1.5), BLUE)
M.cube("spear", "butt", (7, 2, -1), (2, 2, 2), GOLD)
M.cube("spear", "butt_tip", (7.5, 0.5, -0.5), (1, 1.5, 1), {"*": solid("gold_d")})
M.cube("spear", "collar", (7, 40.5, -1), (2, 1.5, 2), GOLD)
M.cube("spear", "guard", (5, 42, -0.75), (6, 1.5, 1.5), GOLD)
M.cube("spear", "guard_gem", (7.25, 42, -1), (1.5, 1.5, 2), {"*": solid("gem"), "up": solid("gold")})


def guard_wing(x, y, front):
    """날밑 양쪽 작은 날개: 바깥쪽 위로 휘어 오른다."""
    u, v = abs(x - 8) - 3, y - 43.5
    if u < 0 or u > 4.5 or v < 0 or v > 0.8 + u * 0.9 or v < u * 0.5 - 0.6:
        return CLEAR
    return "gold_hi" if v > u * 0.9 - 0.4 else "gold"


M.cube("spear", "guard_wings", (3.5, 43.5, 0), (9, 5, 0), plane_front(3.5, 48.5, guard_wing))
M.cube("spear", "blade1", (7, 43.5, -0.5), (2, 2, 1), GOLD)
M.cube("spear", "blade2", (6.5, 45.5, -0.5), (3, 3, 1),
       {"*": lambda x, y, w, h: "gold_hi" if x == 1 else "gold", "up": solid("gold_hi"), "down": solid("gold_d")})
M.cube("spear", "blade3", (7, 48.5, -0.5), (2, 3, 1),
       {"*": lambda x, y, w, h: "gold_hi" if x == 0 else "gold", "up": solid("gold_hi"), "down": solid("gold_d")})
M.cube("spear", "blade_tip", (7.5, 51.5, -0.5), (1, 2.5, 1), {"*": solid("gold_hi")})
# 날밑에 매단 파란 리본 두 가닥 (흔들린다)
M.bone("ribbon", (8, 42, 0), parent="spear")
M.cube("ribbon", "ribbon", (9, 36, -1), (0, 6, 2), {**plane_side(-1, 42, lambda z, y: "blue" if y > 37 else "blue_d")})
M.bone("ribbon2", (9, 36, 0), parent="ribbon")
M.cube("ribbon2", "ribbon2", (9, 31, -1), (0, 5, 2),
       {**plane_side(-1, 36, lambda z, y: CLEAR if y < 31.5 + abs(z) * 1.5 else ("gold" if y < 32.5 + abs(z) * 1.5 else "blue_d"))})

# ---------------------------------------------------------------- 머리
M.bone("hi_head", (0, 34, 0), parent="body")
M.cube("hi_head", "helm", (-4, 35, -4), (8, 8, 8),
       {"*": helm_side, "up": solid("steel_hi"), "down": solid("steel_d")})
M.cube("hi_head", "dome", (-3, 43, -3), (6, 1, 6), {"*": solid("steel"), "up": solid("steel_hi")})
M.cube("hi_head", "face", (-3.5, 35.5, -4.5), (7, 6.5, 0.5), {"*": solid("steel_m"), "north": helm_face})
for s, sd in (("l", -1), ("r", 1)):
    xc = -4.5 if sd < 0 else 4
    M.cube("hi_head", f"cheek_{s}", (xc, 35, -4), (0.5, 4.5, 5), {"*": armor_trim})
M.cube("hi_head", "crest", (-0.5, 43, -4.5), (1, 2.5, 9.5), GOLD)
M.cube("hi_head", "brow", (-3.75, 40.75, -5), (7.5, 0.75, 0.5), GOLD)


def helm_wing(z, y):
    """투구 옆 작은 날개: 깃 세 개가 뒤 위쪽으로 뻗는다."""
    u, v = z + 1, y - 38                                  # u: 뒤로, v: 위로
    if u < 0 or v < 0:
        return CLEAR
    for k, (ln, ang) in enumerate(((7, 0.95), (6, 0.55), (4.5, 0.18))):
        along = u * 0.8 + v * 0.6
        if along > ln:
            continue
        line = v - u * ang
        if abs(line) < 0.9 - along * 0.06:
            return "gold_hi" if k == 0 else "gold"
    return CLEAR


for s, sd in (("l", -1), ("r", 1)):
    b = f"helmwing_{s}"
    xc = -4.75 if sd < 0 else 4.75
    M.bone(b, (xc, 38, -1), rz(-12 * sd), parent="hi_head")
    M.cube(b, b, (xc, 37, -1.5), (0, 7, 8), plane_side(-1.5, 44, helm_wing))

# 깃털 장식: 볏 위에서 뒤로 흘러내린다 (두 마디)
M.bone("plume", (0, 45.5, 1), parent="hi_head")
M.cube("plume", "plume", (-0.75, 45, -3), (1.5, 2.5, 8),
       {"*": lambda x, y, w, h: "feather" if y == 0 else "feather_m", "up": solid("feather"), "down": solid("feather_d")})
M.bone("plume2", (0, 46.5, 5), parent="plume")
M.cube("plume2", "plume2", (-0.75, 36, 5), (1.5, 10.5, 2.5),
       {"*": lambda x, y, w, h: "feather_d" if y > h - 2 else ("feather_m" if x % 2 else "feather"),
        "up": solid("feather"), "down": solid("feather_d")})

# 후광: 머리 위에 떠 있는 둥근 금빛 고리 (천천히 돈다)
M.bone("halo", (0, 50, 0), parent="hi_head")
HALO = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}
R_IN, R_OUT = 4.6, 6.3
for zi in range(-7, 7):
    run = None
    for xi in range(-7, 8):
        d = math.hypot(xi + 0.5, zi + 0.5)
        on = R_IN <= d <= R_OUT and xi < 7
        if on and run is None:
            run = xi
        if (not on) and run is not None:
            M.cube("halo", f"halo_{zi}_{run}", (run, 50, zi), (xi - run, 0.75, 1), HALO)
            run = None

# ---------------------------------------------------------------- 날개
# 날개 좌표: u = 어깨에서 바깥쪽 거리 (0 ~ 31), y = 높이.
# 앞가장자리는 어깨(31)에서 솟아 u 13 에서 가장 높고(41) 끝으로 갈수록 내려온다.
# 칼깃 끝은 몸 쪽이 짧고(21) 바깥쪽으로 길어지다가(u 27 에서 8) 날개 끝에서 다시 올라와 닫힌다.
WU = 33.0


def w_top(u):
    if u <= 12:
        return 31 + 20 * math.sin(math.pi / 2 * u / 12)
    return 51 - 15 * ((u - 12) / 21) ** 1.3


def w_bot(u):
    if u <= 28:
        return 22 - 12 * (u / 28) ** 1.1
    return 10 + (u - 28) * 5.2


def w_slope(u):
    return (w_top(min(u + 0.25, WU)) - w_top(max(u - 0.25, 0))) / 0.5


def w_rr(u, y):
    """앞가장자리에서 수직 거리 (가파른 곳에서도 줄 두께가 같게)."""
    return (w_top(u) - y) / math.sqrt(1 + w_slope(u) ** 2)


FW = 3                                                  # 깃 하나 폭


def flight(x, y, front):
    """뒤 겹: 긴 칼깃. 바깥 칼깃은 아래로 갈수록 바깥으로 벌어지고(부채꼴),
    깃 끝이 둥글게 갈라진다. 깃마다 그림자 줄과 밝은 줄, 바깥 칼깃은 끝이 짙다."""
    u = abs(x) - 3
    if u < 0 or u > WU:
        return CLEAR
    top = w_top(u)
    if y > top - 1 or y < w_bot(u):
        return CLEAR
    # 깃 방향을 따라가는 좌표: 바깥 칼깃(u 21 부터)은 4칸 내려갈 때마다 1칸씩 바깥으로 벌어진다.
    # 고정된 높이(51)를 기준으로 재야 줄이 들쭉날쭉하지 않고 곧은 사선이 된다.
    sl = u if u < 21 else 21 + (u - 21) - (51 - y) * 0.25
    i = math.floor(sl / FW)
    p = sl - i * FW
    edge = p < 1 or p > FW - 1
    bf = w_bot(u) + (1 if edge else 0)
    if y < bf:
        return CLEAR
    d = y - bf
    outer = u > 18
    if d < 1:
        return "feather_dd" if outer else "feather_d"
    if outer and d < 3.5:
        return "feather_d"
    if p < 1:
        return "feather_d" if front else "feather_m"        # 깃 사이 그림자 (겹친 깃 아래)
    if p > FW - 1:
        return "feather_m" if front else "feather"          # 깃 가장자리 밝은 줄
    return "feather_m" if front else ("feather" if d > 6 else "feather_m")


def covert(x, y, front):
    """앞 겹: 덮깃. 금빛 앞가장자리 아래 물결 모양으로 겹친 짧은 깃 줄."""
    u = abs(x) - 3
    if u < 0 or u > WU:
        return CLEAR
    rr = w_rr(u, y)
    q = u % 4
    scallop = 0.8 if (q < 1 or q > 3) else 0
    length = 11 - 4 * (u / WU) - scallop
    if rr < 0 or rr > length or y < w_bot(u) + 1:
        return CLEAR
    if rr < 1.1:
        return "gold"
    if rr < 2.1:
        return "gold_hi" if u < 6 else "feather"
    if 5 <= rr < 6:
        return "feather_d" if front else "feather_m"        # 작은 덮깃과 큰 덮깃 사이 줄 (앞가장자리를 따라 휨)
    if rr > length - 1:
        return "feather_d" if front else "feather_m"        # 덮깃 아래 끝 (물결 모양)
    return "feather_m" if front else "feather"


SPLIT = (0, 11, 22, WU)
for s, sd in (("l", -1), ("r", 1)):
    for k in range(3):
        b = f"wing_{s}{k + 1}"
        u0, u1 = SPLIT[k], SPLIT[k + 1]
        us = [u0 + 0.5 * j for j in range(int((u1 - u0) * 2) + 1)]
        ylo = math.floor(min(w_bot(u) for u in us)) - 1
        yhi = math.ceil(max(w_top(u) for u in us)) + 1
        piv = (sd * (3 + u0), w_top(u0) - 1, 4)
        if k == 0:
            M.bone(b, piv, (0, 28 * -sd, 0), parent="body")
        else:
            M.bone(b, piv, parent=f"wing_{s}{k}")
        xa = 3 + u0 if sd > 0 else -(3 + u1)
        w = u1 - u0
        M.cube(b, f"{b}_flight", (xa, ylo, 4.5), (w, yhi - ylo, 0), plane_front(xa, yhi, flight))
        M.cube(b, f"{b}_covert", (xa, ylo, 3.75), (w, yhi - ylo, 0), plane_front(xa, yhi, covert))
        M.cube(b, f"{b}_covert2", (xa, ylo, 5.25), (w, yhi - ylo, 0), plane_front(xa, yhi, covert))
    # 날개 뿌리 (등에 붙는 곳)
    M.cube(f"wing_{s}1", f"wing_{s}root", ((3 if sd > 0 else -6), 28, 3.25), (3, 4, 1.5),
           {"*": solid("feather_m"), "up": solid("gold"), "south": solid("feather")})

M.hitbox("b_body", "body", (-8, 2, -8), (16, 46, 16))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    return rz(a * side)


WINGS = (("l", -1), ("r", 1))


def wing_beat(L, amp, base=0, steps=12, lag=0.12, k=1):
    """날갯짓: 안쪽 -> 가운데 -> 바깥쪽 순서로 조금씩 늦게. k: 한 주기 안 날갯짓 횟수."""
    tr = {}
    for s, sd in WINGS:
        tr[(f"wing_{s}1", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, base + amp * S(p, 0, k)))(sd), steps)
        tr[(f"wing_{s}2", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, amp * 0.6 * S(p, lag, k)))(sd), steps)
        tr[(f"wing_{s}3", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, amp * 0.5 * S(p, 2 * lag, k)))(sd), steps)
    return tr


def halo_spin(L, turns=1, steps=8):
    return {("halo", "rotation"): [(L * i / steps, ry(360 * turns * i / steps)) for i in range(steps + 1)]}


def dangle(L, amp, steps=12):
    """떠 있는 다리: 걷지 않고 살짝 흔들린다."""
    return {("leg_l", "rotation"): wave(L, lambda p: rx(amp * S(p)), steps),
            ("leg_r", "rotation"): wave(L, lambda p: rx(-amp * S(p)), steps),
            ("leg_l2", "rotation"): wave(L, lambda p: rx(amp * 0.6 + amp * 0.4 * S(p, 0.2)), steps),
            ("leg_r2", "rotation"): wave(L, lambda p: rx(amp * 0.6 - amp * 0.4 * S(p, 0.2)), steps),
            ("skirt_f", "rotation"): wave(L, lambda p: rx(amp * 0.4 * S(p, 0.1)), steps),
            ("skirt_b", "rotation"): wave(L, lambda p: rx(-amp * 0.4 - amp * 0.3 * S(p, 0.1)), steps),
            ("skirt_f2", "rotation"): wave(L, lambda p: rx(amp * 0.3 * S(p, 0.3)), steps),
            ("skirt_b2", "rotation"): wave(L, lambda p: rx(-amp * 0.4 - amp * 0.3 * S(p, 0.3)), steps),
            ("ribbon", "rotation"): wave(L, lambda p: (amp * 0.8 * S(p, 0.1), 0, 6 + amp * 0.5 * S(p, 0.25)), steps),
            ("ribbon2", "rotation"): wave(L, lambda p: (amp * 1.0 * S(p, 0.3), 0, amp * 0.6 * S(p, 0.4)), steps),
            ("plume2", "rotation"): wave(L, lambda p: rx(-amp * 0.4 * S(p, 0.2)), steps)}


# idle: 둥실 떠서 날개를 천천히 움직이고, 후광이 돈다
L = 6.0
M.anim("idle", L, "loop", {
    **wing_beat(L, 6, 2, steps=16, k=2),
    **halo_spin(L),
    **dangle(L, 4),
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25, 2)), 16),
    ("arm_l", "rotation"): wave(L, lambda p: (3 * S(p, 0, 2), 0, -4), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (-3 * S(p, 0, 2), 0, 4), 16),
    ("plume", "rotation"): wave(L, lambda p: rx(4 * S(p, 0.3, 2)), 16),
}, "catmullrom")

# walk: 몸을 앞으로 기울이고 날갯짓하며 떠서 나아간다
L = 1.6
M.anim("walk", L, "loop", {
    **wing_beat(L, 14, 4),
    **halo_spin(L, 0.5),
    **dangle(L, 10),
    ("body", "rotation"): wave(L, lambda p: rx(-8 + 1.5 * S(p)), 8),
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25)), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (10 * S(p), 0, -5), 8),
}, "catmullrom")

# run: 크게 기울여 빠르게 날아간다
L = 0.8
M.anim("run", L, "loop", {
    **wing_beat(L, 24, 8, steps=8),
    **dangle(L, 6, steps=8),
    ("body", "rotation"): wave(L, lambda p: rx(-20), 4),
    ("leg_l", "rotation"): wave(L, lambda p: rx(-25 + 5 * S(p)), 8),
    ("leg_r", "rotation"): wave(L, lambda p: rx(-15 - 5 * S(p)), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (-20, 0, -10), 4),
}, "catmullrom")

# attack: 창을 손 안에서 돌려 잡고 0.4초에 앞으로 찌른다
T = [0, 0.25, 0.4, 0.55, 0.8]
M.anim("attack", 0.8, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (40, -10, 0), (88, 0, 0), (85, 0, 0), Z]),
    ("arm_r2", "rotation"): keys(T, [Z, rx(30), rx(2), rx(4), Z]),
    ("spear", "rotation"): keys(T, [Z, rx(-150), rx(-180), rx(-180), Z]),
    ("body", "rotation"): keys(T, [Z, ry(-15), ry(12), ry(10), Z]),
    ("root", "position"): keys(T, [Z, (0, 0, 2), (0, 0, -6), (0, 0, -5), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -8), lift(sd, -5), Z]) for s, sd in WINGS},
})

# throw: 창을 머리 위로 들어 0.7초에 빛의 창을 던진다
T = [0, 0.4, 0.7, 0.9, 1.4]
M.anim("throw", 1.4, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (165, 0, -10), (60, 0, 0), (40, 0, 0), Z]),
    ("arm_r2", "rotation"): keys(T, [Z, rx(20), rx(0), rx(10), Z]),
    ("spear", "rotation"): keys(T, [Z, rx(-160), rx(-180), rx(-180), Z]),
    ("body", "rotation"): keys(T, [Z, (8, -20, 0), (-12, 15, 0), (-8, 10, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (60, 0, -15), (20, 0, -10), (10, 0, -5), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 30), lift(sd, -10), lift(sd, 0), Z]) for s, sd in WINGS},
}, "catmullrom")

# judgment: 창을 하늘로 치켜들고 날개를 활짝 펴서 심판의 빛을 부른다 (1.2초)
T = [0, 0.5, 0.9, 1.2, 1.8, 2.4]
JUDGE = {
    ("arm_r", "rotation"): keys(T, [Z, (170, 0, -5), (175, 0, -5), (175, 0, -5), (170, 0, -5), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (120, 0, 20), (130, 0, 25), (130, 0, 25), (120, 0, 20), Z]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(14), rx(14), rx(10), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(28), rx(28), rx(20), Z]),
    ("root", "position"): keys(T, [Z, py(4), py(8), py(8), py(5), Z]),
    ("halo", "rotation"): [(t, ry(v)) for t, v in zip(T, [0, 180, 540, 900, 1260, 1440])],
}
for s, sd in WINGS:
    JUDGE[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 45), lift(sd, 55), lift(sd, 55), lift(sd, 40), Z])
    JUDGE[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 15), lift(sd, 20), lift(sd, 20), lift(sd, 15), Z])
M.anim("judgment", 2.4, "once", JUDGE, "catmullrom")

# gust: 날개를 높이 들었다가 0.6초에 앞으로 힘껏 내리쳐 돌풍
T = [0, 0.4, 0.6, 0.8, 1.2]
GUST = {("body", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(-6), Z]),
        ("root", "position"): keys(T, [Z, py(3), py(-1), Z, Z])}
for s, sd in WINGS:
    GUST[(f"wing_{s}1", "rotation")] = keys(T, [Z, (0, 0, 55 * sd), (0, -45 * sd, -10 * sd), (0, -30 * sd, -5 * sd), Z])
    GUST[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 20), lift(sd, -20), lift(sd, -10), Z])
    GUST[(f"wing_{s}3", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -25), lift(sd, -10), Z])
M.anim("gust", 1.2, "once", GUST, "catmullrom")

# bless: 창을 세우고 왼손을 가슴에 대고 기도하듯 날개로 몸을 감싼다 (스스로 치유)
T = [0, 0.5, 1.5, 2.0]
BLESS = {("arm_l", "rotation"): keys(T, [Z, (70, 0, 40), (70, 0, 40), Z]),
         ("arm_l2", "rotation"): keys(T, [Z, rx(40), rx(40), Z]),
         ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(-15), Z]),
         **halo_spin(2.0, 2)}
for s, sd in WINGS:
    BLESS[(f"wing_{s}1", "rotation")] = keys(T, [Z, (0, -60 * sd, 5 * sd), (0, -60 * sd, 5 * sd), Z])
    BLESS[(f"wing_{s}2", "rotation")] = keys(T, [Z, (0, -30 * sd, 0), (0, -30 * sd, 0), Z])
M.anim("bless", 2.0, "once", BLESS, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -5), Z]) for s, sd in WINGS},
})

# appear: 하늘에서 날개를 펴고 천천히 내려와 자리를 잡는다
T = [0, 0.6, 1.2, 1.7, 2.2]
APPEAR = {("root", "position"): keys(T, [py(60), py(30), py(8), py(1), Z]),
          ("arm_r", "rotation"): keys(T, [Z, Z, (20, 0, 0), Z, Z]),
          **halo_spin(2.2, 2)}
for s, sd in WINGS:
    APPEAR[(f"wing_{s}1", "rotation")] = keys(T, [lift(sd, 50), lift(sd, 10), lift(sd, 45), lift(sd, 5), Z])
    APPEAR[(f"wing_{s}2", "rotation")] = keys(T, [lift(sd, 20), lift(sd, -5), lift(sd, 20), Z, Z])
M.anim("appear", 2.2, "once", APPEAR, "catmullrom")

# death: 무릎을 꿇고 앞으로 쓰러지며 날개가 늘어진다. 후광이 떨어진다 (마지막 자세 유지)
T = [0, 0.4, 1.0, 1.6, 2.4]
DEATH = {("root", "position"): keys(T, [Z, Z, py(-6), py(-10), py(-10)]),
         ("leg_l", "rotation"): keys(T, [Z, rx(30), rx(80), rx(85), rx(85)]),
         ("leg_r", "rotation"): keys(T, [Z, rx(20), rx(70), rx(80), rx(80)]),
         ("leg_l2", "rotation"): keys(T, [Z, rx(-30), rx(-95), rx(-100), rx(-100)]),
         ("leg_r2", "rotation"): keys(T, [Z, rx(-20), rx(-90), rx(-95), rx(-95)]),
         ("body", "rotation"): keys(T, [Z, rx(10), rx(25), rx(60), rx(70)]),
         ("arm_r", "rotation"): keys(T, [Z, rx(20), rx(40), rx(60), rx(60)]),
         ("arm_l", "rotation"): keys(T, [Z, rx(20), rx(40), rx(70), rx(70)]),
         ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(30), rx(20), rx(20)]),
         ("halo", "position"): keys(T, [Z, py(2), py(-4), py(-14), py(-14)]),
         ("halo", "rotation"): keys(T, [Z, ry(90), (20, 180, 0), (60, 200, 0), (60, 200, 0)])}
for s, sd in WINGS:
    DEATH[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -25), lift(sd, -40), lift(sd, -40)])
    DEATH[(f"wing_{s}2", "rotation")] = keys(T, [Z, Z, lift(sd, -10), lift(sd, -20), lift(sd, -20)])
M.anim("death", 2.4, "hold", DEATH)

M.save(OUT, visible_box=(4, 4, 1))
