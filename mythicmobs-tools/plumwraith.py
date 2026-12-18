"""매화 검령 모델 생성: python3 mythicmobs-tools/plumwraith.py
결과: mythicmobs-plumwraith/plumwraith.bbmodel, plumwraith.png
벚꽃 신사의 금 거울에 잠들어 있던 검객의 넋 (보스). 키 약 2.7블록 (삿갓 포함).
- 넓은 삿갓에서 가는 띠 발이 드리워 얼굴을 가린다. 그 안은 그림자뿐이고 눈은 없다 (빛나지 않음).
- 짙은 자두색 겉옷: 흰 속깃이 V자로 겹치고, 분홍 허리띠와 매듭, 넓은 소매 끝에 분홍 띠.
- 허리 아래로 앞이 갈라진 겉옷 자락과 등 뒤 긴 자락 (아래 끝이 해져 들쭉날쭉). 등에 금빛 매화 문양.
- 넓은 바지(주름 줄)와 흰 버선, 끈 달린 짚신.
- 목 뒤에서 길게 흩날리는 분홍 목도리 두 가닥.
- 오른손에 긴 칼: 금빛 매화 모양 코등이, 붉은 끈을 감은 손잡이, 칼날에 분홍 물결 줄.
  왼쪽 허리에 빈 칼집. 손과 손목은 붕대를 감은 창백한 넋의 손.
무늬는 점 대신 줄과 판 모양만 쓴다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-plumwraith")

M = Model("plumwraith", (256, 256), {
    "plum_hi":  (134, 66, 110),
    "plum":     (100, 44, 80),
    "plum_d":   (72, 30, 58),
    "plum_dd":  (50, 20, 42),
    "pink_hi":  (255, 216, 230),
    "pink":     (240, 166, 196),
    "pink_d":   (204, 118, 158),
    "inner":    (238, 232, 238),
    "inner_d":  (204, 196, 210),
    "slate_hi": (84, 84, 104),
    "slate":    (60, 60, 78),
    "slate_d":  (42, 42, 56),
    "straw_hi": (222, 194, 140),
    "straw":    (196, 164, 112),
    "straw_d":  (160, 128, 82),
    "straw_dd": (120, 92, 58),
    "pale":     (200, 208, 224),
    "pale_d":   (156, 166, 188),
    "void":     (22, 16, 30),
    "void_m":   (40, 30, 52),
    "gold_hi":  (255, 228, 140),
    "gold":     (222, 180, 78),
    "gold_d":   (170, 128, 50),
    "blade_hi": (250, 252, 255),
    "blade":    (220, 226, 238),
    "blade_d":  (168, 176, 196),
    "wrap":     (136, 32, 48),
    "wrap_d":   (90, 20, 34),
    "wood":     (52, 30, 34),
    "wood_d":   (34, 20, 24),
}, seed=731)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판: 텍스처 칸 -> 모델 좌표 (x, y). shape(x, y, front)."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


def plane_side(cz0, cy1, shape):
    """옆으로 선 판: 텍스처 칸 -> 모델 좌표 (z, y). shape(z, y, west)."""
    def west(x, y, w, h):
        return shape(cz0 + x + 0.5, cy1 - y - 0.5, True)

    def east(x, y, w, h):
        return shape(cz0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "west": west, "east": east}


def shade(top, mid, bot):
    """판: 위 가장자리 밝고 아래 가장자리 어둡다."""
    def fn(x, y, w, h):
        if y == 0:
            return top
        if y == h - 1:
            return bot
        return mid
    return fn


ROBE = {"*": shade("plum_hi", "plum", "plum_d"), "up": solid("plum_hi"), "down": solid("plum_d")}
PINK = {"*": shade("pink_hi", "pink", "pink_d"), "up": solid("pink_hi"), "down": solid("pink_d")}
GOLD = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}
PALE = {"*": lambda x, y, w, h: "pale_d" if y % 3 == 2 else "pale", "up": solid("pale"), "down": solid("pale_d")}


def blossom(px, py_, cx, cy, r, width=0.55):
    """매화 문양 (선): 다섯 잎 테두리와 가운데 작은 고리. 선 위면 True."""
    dx, dy = px - cx, py_ - cy
    d = math.hypot(dx, dy)
    if d < 0.01:
        return False
    a = math.atan2(dy, dx) + math.pi / 2
    rr = r * (0.62 + 0.38 * abs(math.cos(2.5 * a)))
    if abs(d - rr) < width:
        return True
    return abs(d - r * 0.22) < width * 0.8


# ---------------------------------------------------------------- 몸통
M.bone("root", (0, 0, 0))
M.bone("body", (0, 16, 0), parent="root")


def torso_front(x, y, w, h):
    """겉옷 앞: 흰 속깃이 목 양옆에서 허리 가운데로 V자로 모이고, 깃 바깥에 분홍 줄."""
    c = (w - 1) / 2
    d = 3.2 * (1 - y / (h - 1)) + 0.3
    ax = abs(x - c)
    if abs(ax - d) < 0.9:
        return "inner"
    if abs(ax - d - 1.2) < 0.45:
        return "pink_d"
    if ax < d - 0.9:
        return "inner_d"
    if y == h - 1:
        return "plum_d"
    return "plum_hi" if x in (0, w - 1) else "plum"


def torso_back(x, y, w, h):
    if blossom(x, y, (w - 1) / 2, 4.5, 3.4):
        return "gold"
    return "plum_d" if y == h - 1 else "plum"


M.cube("body", "torso", (-5.5, 18, -3), (11, 12, 6),
       {**ROBE, "north": torso_front, "south": torso_back})
M.cube("body", "collar", (-3.5, 29.5, -3.25), (7, 1.25, 6.5),
       {"*": solid("inner"), "up": solid("inner"), "down": solid("inner_d")})


def obi(x, y, w, h):
    if y == 1:
        return "gold"
    return "pink_hi" if y == 0 else ("pink_d" if y == h - 1 else "pink")


M.cube("body", "obi", (-5.75, 15, -3.25), (11.5, 3.5, 6.5), {"*": obi, "up": solid("pink_hi"), "down": solid("pink_d")})
M.cube("body", "knot", (-4.25, 14.25, -4), (3, 3, 1), PINK)
M.cube("body", "knot_tail", (-3.75, 10.5, -4), (1, 3.75, 0.75), PINK)
M.cube("body", "knot_tail2", (-2.25, 11.5, -4), (1, 2.75, 0.75), PINK)


def tatter(base, x, k=3.0, amp=2.2):
    """해진 아래 끝: 칸마다 길이가 다른 톱니 (줄 모양)."""
    i = math.floor(x / k)
    return base + amp * ((i * 7) % 3) / 2 + (abs(((x / k) % 1) - 0.5)) * 1.6


def coat_panel(side):
    """허리 아래 앞자락 (왼쪽/오른쪽): 안쪽 가장자리에 분홍 줄, 아래 끝은 해져 들쭉날쭉."""
    def fn(x, y, front):
        ax = abs(x)
        if ax < 1.5 or ax > 6.5:
            return CLEAR
        if y < tatter(4.0, x + 10):
            return CLEAR
        if not front:
            return "plum_dd"
        if ax < 2.4:
            return "pink_d"
        if y < tatter(4.0, x + 10) + 1:
            return "plum_dd"
        return "plum_d" if ax > 5.7 else "plum"
    return fn


for s, sd in (("l", -1), ("r", 1)):
    x0 = -6.5 if sd < 0 else 1.5
    M.bone(f"coat_f{s}", (sd * 4, 15.5, -3.75), parent="body")
    M.cube(f"coat_f{s}", f"coat_f{s}", (x0, 3, -3.75), (5, 12.5, 0), plane_front(x0, 15.5, coat_panel(sd)))


def coat_back(x, y, front):
    if abs(x) > 6.5 + (16 - y) * 0.06 or y < tatter(2.0, x + 10, 2.6, 2.6):
        return CLEAR
    if front:
        return "plum_dd"
    if y < tatter(2.0, x + 10, 2.6, 2.6) + 1:
        return "plum_dd"
    if blossom(x, y, 0, 10, 3.6):
        return "gold"
    if abs(abs(x) - 4.5) < 0.4:
        return "plum_d"                                   # 세로 주름 줄
    return "plum"


M.bone("coat_b", (0, 16, 3.75), parent="body")
M.cube("coat_b", "coat_b", (-7.5, 1, 3.75), (15, 15, 0), plane_front(-7.5, 16, coat_back))

# 목도리: 목 뒤에서 두 가닥이 길게 늘어져 흩날린다 (두 마디)
def scarf_top(x, y, front):
    if not (-3.5 < x < -0.5 or 0.5 < x < 3.0):
        return CLEAR
    if front:
        return "pink_d"
    edge = min(abs(x + 3.5), abs(x + 0.5), abs(x - 0.5), abs(x - 3.0))
    return "pink_d" if edge < 0.6 else ("pink_hi" if y > 26 else "pink")


def scarf_bot(x, y, front):
    if -3.5 < x < -0.5:
        if y < 6.5 + abs(x + 2) * 0.8:
            return CLEAR
    elif 0.5 < x < 3.0:
        if y < 9 + abs(x - 1.75) * 0.8:
            return CLEAR
    else:
        return CLEAR
    if front:
        return "pink_d"
    edge = min(abs(x + 3.5), abs(x + 0.5), abs(x - 0.5), abs(x - 3.0))
    if edge < 0.6:
        return "pink_d"
    return "wrap" if 11 < y < 12.2 or 8 < y < 9 else "pink"   # 끝 가까이 붉은 줄


M.bone("scarf", (0, 29.5, 3.4), parent="body")
M.cube("scarf", "scarf", (-3.5, 19, 4.1), (6.5, 10.5, 0), plane_front(-3.5, 29.5, scarf_top))
M.bone("scarf2", (0, 19, 4.1), parent="scarf")
M.cube("scarf2", "scarf2", (-3.5, 5, 4.1), (6.5, 14, 0), plane_front(-3.5, 19, scarf_bot))
M.cube("scarf", "scarf_wrap", (-3.75, 28.5, -3.5), (7.5, 2, 7), PINK)

# 칼집: 왼쪽 허리에서 뒤로 비스듬히 (칼은 뽑혀 있다)
M.bone("saya", (-6, 15.5, -1), (18, 0, 0), parent="body")
M.cube("saya", "saya", (-6.75, 15, -3), (1.5, 1.5, 17),
       {"*": lambda x, y, w, h: "gold" if x in (0, 1, w - 2) else "wood", "up": solid("wood"), "down": solid("wood_d")})
M.cube("saya", "saya_mouth", (-7, 14.75, -3.5), (2, 2, 1), GOLD)
M.cube("saya", "saya_cord", (-7.25, 13.5, -1.5), (0.5, 2, 1.5), {"*": solid("wrap")})


# ---------------------------------------------------------------- 다리: 넓은 바지 + 버선 + 짚신
def hakama(x, y, w, h):
    if y == h - 1:
        return "slate_d"
    if y == 0:
        return "slate_hi"
    return "slate_d" if x % 2 == 1 else "slate"            # 세로 주름 줄


for s, sd in (("l", -1), ("r", 1)):
    x0 = -6 if sd < 0 else 0
    M.bone(f"leg_{s}", (sd * 3, 16, 0), parent="body")
    M.cube(f"leg_{s}", f"hakama_{s}", (x0, 3, -3.5), (6, 13, 7),
           {"*": hakama, "up": solid("slate"), "down": solid("slate_d")})
    M.bone(f"foot_{s}", (sd * 3, 3, 0), parent=f"leg_{s}")
    M.cube(f"foot_{s}", f"tabi_{s}", (x0 + 1.5, 1.25, -2.25), (3, 2, 3.5),
           {"*": solid("inner"), "up": solid("inner"), "down": solid("inner_d")})
    M.cube(f"foot_{s}", f"zori_{s}", (x0 + 1.25, 0, -3), (3.5, 1.25, 5),
           {"*": solid("straw_d"), "up": solid("straw"), "down": solid("straw_dd")})
    M.cube(f"foot_{s}", f"strap_{s}", (x0 + 2.5, 1.25, -2.75), (1, 1.5, 1), {"*": solid("wrap")})

# ---------------------------------------------------------------- 팔: 넓은 소매 + 붕대 감은 손
for s, sd in (("l", -1), ("r", 1)):
    ax = 7.75 * sd
    x0 = ax - 2.25
    M.bone(f"arm_{s}", (ax, 29, 0), parent="body")
    M.cube(f"arm_{s}", f"sleeve_{s}", (x0, 21, -3), (4.5, 9, 6), ROBE)
    M.bone(f"arm_{s}2", (ax, 21.5, 0), parent=f"arm_{s}")

    def cuff(x, y, w, h):
        if y >= h - 2:
            return "pink" if y == h - 2 else "pink_d"
        return "plum_hi" if y == 0 else "plum"
    M.cube(f"arm_{s}2", f"cuff_{s}", (x0 - 0.25, 16.5, -3.25), (5, 5, 6.5),
           {"*": cuff, "up": solid("plum"), "down": solid("plum_dd")})
    M.cube(f"arm_{s}2", f"wrist_{s}", (x0 + 0.75, 15, -1.25), (2.5, 2, 2.5), PALE)
    M.cube(f"arm_{s}2", f"hand_{s}", (x0 + 0.5, 12.75, -1.5), (3, 2.5, 3), PALE)

# ---------------------------------------------------------------- 칼 (오른손, 앞 -Z 쪽으로 뻗는다)
HX, HY = 7.75, 14                                         # 손 가운데
M.bone("sword", (HX, HY, 0), parent="arm_r2")


def grip(x, y, w, h):
    return "wrap_d" if (x + y) % 3 == 0 else "wrap"         # 비스듬히 감은 끈 줄


M.cube("sword", "grip", (HX - 0.5, HY - 0.5, -4), (1, 1, 7.5), {"*": grip, "up": solid("wrap"), "down": solid("wrap_d")})
M.cube("sword", "pommel", (HX - 0.75, HY - 0.75, 3.5), (1.5, 1.5, 1), GOLD)


def tsuba(x, y, w, h):
    c = (w - 1) / 2
    if math.hypot(x - c, y - c) > c + 0.3:
        return CLEAR
    if blossom(x, y, c, c, c + 0.2, 0.5):
        return "gold_d"
    return "gold"


M.cube("sword", "tsuba", (HX - 2, HY - 2, -4.75), (4, 4, 0.75),
       {"*": solid("gold_d"), "north": tsuba, "south": tsuba})
M.cube("sword", "habaki", (HX - 0.5, HY - 0.75, -5.5), (1, 1.5, 0.75), GOLD)


def blade_side(x, y, w, h):
    """칼날 옆면: 위는 칼등, 아래 가장자리는 날, 그 위로 분홍 물결 줄."""
    if y == 0:
        return "blade_d"
    if y == h - 1:
        return "blade_hi"
    return "pink" if (x // 3) % 2 == (y - 1) % 2 else "blade"


M.cube("sword", "blade", (HX - 0.25, HY - 0.75, -31), (0.5, 2, 25.5),
       {"*": blade_side, "up": solid("blade_d"), "down": solid("blade_hi"),
        "north": solid("blade"), "south": solid("blade_d")})
M.cube("sword", "kissaki", (HX - 0.25, HY - 0.25, -33), (0.5, 1.25, 2),
       {"*": lambda x, y, w, h: "blade_hi" if y == h - 1 else "blade", "down": solid("blade_hi")})

# ---------------------------------------------------------------- 머리: 그림자 얼굴 + 삿갓 + 띠 발
M.bone("hi_head", (0, 30, 0), parent="body")
M.cube("hi_head", "neck", (-1.5, 30, -1.5), (3, 1.5, 3), {"*": solid("pale_d")})
M.cube("hi_head", "head", (-3, 31, -3), (6, 6.5, 6),
       {"*": lambda x, y, w, h: "void_m" if y == h - 1 else "void", "up": solid("void")})

M.bone("hat", (0, 37, 0), parent="hi_head")
HAT = [(9.5, 37.0, 0.75), (7.5, 37.75, 1.0), (5.5, 38.75, 1.0), (3.5, 39.75, 1.0), (1.75, 40.75, 1.0)]
for li, (r, y0, t) in enumerate(HAT):
    n = int(math.ceil(r))
    for zi in range(-n, n):
        zc = zi + 0.5
        if abs(zc) > r:
            continue
        half = math.sqrt(max(r * r - zc * zc, 0))
        x0 = -round(half * 2) / 2
        w = -2 * x0
        if w <= 0:
            continue
        top = "straw_hi" if li % 2 == 0 else "straw"         # 층마다 색이 바뀌는 동심 줄
        M.cube("hat", f"hat{li}_{zi}", (x0, y0, zi), (w, t, 1),
               {"*": solid("straw_d"), "up": solid(top), "down": solid("straw_dd")})
M.cube("hat", "hat_knob", (-0.75, 41.75, -0.75), (1.5, 1, 1.5), {"*": solid("wrap"), "up": solid("wrap")})
M.cube("hat", "hat_band", (-3.75, 37.75, -3.75), (7.5, 0.75, 7.5), {"*": solid("wrap"), "up": solid("wrap")})

# 띠 발: 삿갓 둘레에서 가는 띠가 드리운다 (사이로 그림자 얼굴이 비친다)
VR = 6.25


def veil(u, y, front=True):
    """u: 판을 따라가는 좌표. 띠 2칸, 틈 1칸. 띠마다 길이가 달라 아래 끝이 물결진다."""
    i = math.floor(u + 20)
    if i % 3 == 2:
        return CLEAR
    k = (i // 3) % 4
    bottom = 28.5 + (0, 1.5, 0.5, 2.0)[k]
    if y < bottom:
        return CLEAR
    if y < bottom + 1:
        return "pink"                                       # 띠 끝 분홍
    return "inner" if i % 3 == 0 else "inner_d"


M.bone("veil", (0, 37, 0), parent="hat")
M.cube("veil", "veil_n", (-VR, 28, -VR), (2 * VR, 9, 0), plane_front(-VR, 37, lambda x, y, f: veil(x, y)))
M.cube("veil", "veil_s", (-VR, 28, VR), (2 * VR, 9, 0), plane_front(-VR, 37, lambda x, y, f: veil(x, y)))
M.cube("veil", "veil_w", (-VR, 28, -VR), (0, 9, 2 * VR), plane_side(-VR, 37, lambda z, y, w: veil(z, y)))
M.cube("veil", "veil_e", (VR, 28, -VR), (0, 9, 2 * VR), plane_side(-VR, 37, lambda z, y, w: veil(z, y)))

M.hitbox("b_body", "body", (-7, 0, -7), (14, 42, 14))


# ---------------------------------------------------------------- 애니메이션
def flutter(L, amp, steps=12, k=1):
    """옷자락, 목도리, 띠 발이 바람에 흩날린다."""
    return {
        ("scarf", "rotation"): wave(L, lambda p: rx(-12 - amp * S(p, 0, k)), steps),
        ("scarf2", "rotation"): wave(L, lambda p: rx(-8 - amp * 1.3 * S(p, 0.2, k)), steps),
        ("coat_b", "rotation"): wave(L, lambda p: rx(-4 - amp * 0.6 * S(p, 0.1, k)), steps),
        ("coat_fl", "rotation"): wave(L, lambda p: rx(amp * 0.3 * S(p, 0.15, k)), steps),
        ("coat_fr", "rotation"): wave(L, lambda p: rx(amp * 0.3 * S(p, 0.35, k)), steps),
        ("veil", "rotation"): wave(L, lambda p: rx(amp * 0.25 * S(p, 0.3, k)), steps),
    }


GUARD_ARM = (22, 0, 4)                                      # 낮은 겨눔 자세: 칼끝이 앞 조금 아래
GUARD_SWORD = rx(-30)

# idle: 칼을 낮게 겨누고 숨 쉬듯 흔들린다
L = 4.0
M.anim("idle", L, "loop", {
    **flutter(L, 6, 16, 2),
    ("root", "position"): wave(L, lambda p: py(0.5 * S(p, 0.25, 2)), 16),
    ("body", "rotation"): wave(L, lambda p: (2 * S(p, 0, 2), -8, 0), 16),
    ("hi_head", "rotation"): wave(L, lambda p: (-3 + 2 * S(p, 0.2, 2), 8, 0), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 2 * S(p, 0, 2), 0, GUARD_ARM[2]), 16),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(12), 4),
    ("sword", "rotation"): wave(L, lambda p: GUARD_SWORD, 4),
    ("arm_l", "rotation"): wave(L, lambda p: (-4 + 2 * S(p, 0.1, 2), 0, -6), 16),
    ("leg_l", "rotation"): wave(L, lambda p: (-6, 0, -2), 4),
    ("leg_r", "rotation"): wave(L, lambda p: (8, 0, 2), 4),
}, "catmullrom")

# walk: 미끄러지듯 성큼성큼, 옷자락이 크게 날린다
L = 1.2
M.anim("walk", L, "loop", {
    **flutter(L, 14, 8),
    ("leg_l", "rotation"): wave(L, lambda p: rx(22 * S(p)), 8),
    ("leg_r", "rotation"): wave(L, lambda p: rx(-22 * S(p)), 8),
    ("foot_l", "rotation"): wave(L, lambda p: rx(-10 * max(0, S(p, 0.25))), 8),
    ("foot_r", "rotation"): wave(L, lambda p: rx(-10 * max(0, S(p, 0.75))), 8),
    ("body", "rotation"): wave(L, lambda p: (-6, 4 * S(p), 0), 8),
    ("root", "position"): wave(L, lambda p: py(0.6 * S(p, 0.25, 2)), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (-18 * S(p), 0, -6), 8),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 6 * S(p), 0, GUARD_ARM[2]), 8),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(12), 4),
    ("sword", "rotation"): wave(L, lambda p: GUARD_SWORD, 4),
}, "catmullrom")

# attack: 칼을 오른쪽 위로 치켜들었다가 0.35초에 왼쪽 아래로 비스듬히 벤다
T = [0, 0.2, 0.35, 0.5, 0.7]
M.anim("attack", 0.7, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (150, 0, 30), (40, -30, -10), (30, -20, -5), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(12), rx(20), rx(0), rx(5), rx(12)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, (-10, 0, 30), (-40, 0, -20), (-35, 0, -10), GUARD_SWORD]),
    ("body", "rotation"): keys(T, [(0, -8, 0), (0, -35, 0), (6, 30, 0), (4, 22, 0), (0, -8, 0)]),
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -20), (-10, 0, -15), (-5, 0, -10), Z]),
    ("root", "position"): keys(T, [Z, (0, 0, 1), (0, 0, -3), (0, 0, -2), Z]),
    ("scarf", "rotation"): keys(T, [rx(-12), rx(-20), rx(-40), rx(-30), rx(-12)]),
}, "catmullrom")

# dash: 몸을 낮추고 칼을 허리 뒤로 당겼다가(0.5초) 앞으로 쏘아 나가며 가로로 벤다
T = [0, 0.5, 0.62, 0.8, 1.2]
M.anim("dash", 1.2, "once", {
    ("root", "position"): keys(T, [Z, (0, -3, 3), (0, -1, -10), (0, -1, -8), Z]),
    ("body", "rotation"): keys(T, [Z, (-25, 40, 0), (-20, -45, 0), (-15, -35, 0), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (10, 0, 50), (85, 0, -20), (80, 0, -15), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(12), rx(10), rx(0), rx(0), rx(12)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, (0, 70, 0), (0, -40, 0), (0, -30, 0), GUARD_SWORD]),
    ("leg_l", "rotation"): keys(T, [Z, rx(35), rx(40), rx(30), Z]),
    ("leg_r", "rotation"): keys(T, [Z, rx(-30), rx(-35), rx(-25), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (-30, 0, -20), (-40, 0, -30), (-30, 0, -20), Z]),
    ("scarf", "rotation"): keys(T, [rx(-12), rx(-20), rx(-75), rx(-60), rx(-12)]),
    ("scarf2", "rotation"): keys(T, [rx(-8), rx(-10), rx(-30), rx(-25), rx(-8)]),
    ("coat_b", "rotation"): keys(T, [rx(-4), rx(-10), rx(-45), rx(-35), rx(-4)]),
}, "catmullrom")

# whirl: 칼을 옆으로 뻗고 두 바퀴 돈다 (매화 회오리)
T = [0, 0.25, 0.6, 0.95, 1.2]
M.anim("whirl", 1.2, "once", {
    ("root", "rotation"): keys(T, [Z, ry(-20), ry(-380), ry(-720), ry(-720)]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (0, 0, 85), (0, 0, 88), (0, 0, 85), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(12), Z, Z, Z, rx(12)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, rx(-90), rx(-90), rx(-90), GUARD_SWORD]),   # 팔을 따라 바깥으로
    ("arm_l", "rotation"): keys(T, [Z, (0, 0, -70), (0, 0, -75), (0, 0, -70), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-10), rx(-12), rx(-10), Z]),
    ("scarf", "rotation"): keys(T, [rx(-12), rx(-40), (-80, 0, 30), (-80, 0, 30), rx(-12)]),
    ("coat_b", "rotation"): keys(T, [rx(-4), rx(-20), rx(-50), rx(-50), rx(-4)]),
    ("coat_fl", "rotation"): keys(T, [Z, rx(20), rx(35), rx(35), Z]),
    ("coat_fr", "rotation"): keys(T, [Z, rx(20), rx(35), rx(35), Z]),
}, "catmullrom")

# rain: 칼을 하늘로 곧게 치켜들고 (0.6~1.4초) 꽃잎 칼비를 부른다
T = [0, 0.5, 0.9, 1.4, 2.0]
UP_ARM, UP_SWORD = (172, 0, -6), rx(-82)
M.anim("rain", 2.0, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, UP_ARM, UP_ARM, UP_ARM, GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(12), Z, Z, Z, rx(12)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, UP_SWORD, UP_SWORD, UP_SWORD, GUARD_SWORD]),
    ("arm_l", "rotation"): keys(T, [Z, (40, 0, -35), (45, 0, -40), (40, 0, -35), Z]),
    ("body", "rotation"): keys(T, [Z, rx(8), rx(10), rx(8), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(18), rx(22), rx(18), Z]),
    ("root", "position"): keys(T, [Z, py(2), py(4), py(3), Z]),
    **{k: v for k, v in flutter(2.0, 18, 8, 2).items()},
}, "catmullrom")

# clone: 칼을 얼굴 앞에 세워 잡고 (넋을 나눈다) 분신을 부른다
T = [0, 0.4, 1.0, 1.6]
M.anim("clone", 1.6, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (70, 0, -25), (70, 0, -25), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(12), rx(25), rx(25), rx(12)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, (-5, 0, 0), (-5, 0, 0), GUARD_SWORD]),
    ("arm_l", "rotation"): keys(T, [Z, (60, 0, 30), (60, 0, 30), Z]),
    ("arm_l2", "rotation"): keys(T, [Z, rx(30), rx(30), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(-15), Z]),
    ("root", "position"): keys(T, [Z, py(3), py(3), Z]),
    ("veil", "rotation"): keys(T, [Z, rx(10), rx(-8), Z]),
    ("scarf", "rotation"): keys(T, [rx(-12), rx(-45), rx(-50), rx(-12)]),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [(0, -8, 0), (12, -8, 0), (-3, -8, 0), (0, -8, 0)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-4), Z]),
    ("veil", "rotation"): keys(T, [Z, rx(-15), rx(8), Z]),
})

# appear: 꽃잎 속에서 땅 밑으로부터 솟아올라 칼을 뽑아 겨눈다
T = [0, 0.8, 1.4, 1.9, 2.5]
M.anim("appear", 2.5, "once", {
    ("root", "position"): keys(T, [py(-44), py(-16), py(1), Z, Z]),
    ("body", "rotation"): keys(T, [rx(25), rx(15), rx(-5), Z, (0, -8, 0)]),
    ("arm_r", "rotation"): keys(T, [Z, Z, (60, 0, -30), (110, 0, 20), GUARD_ARM]),
    ("sword", "rotation"): keys(T, [rx(-90), rx(-90), rx(-60), (-30, 0, 30), GUARD_SWORD]),
    ("arm_l", "rotation"): keys(T, [Z, (30, 0, -20), (20, 0, -30), Z, Z]),
    ("hi_head", "rotation"): keys(T, [rx(30), rx(20), rx(-10), Z, Z]),
    ("scarf", "rotation"): keys(T, [rx(20), rx(-10), rx(-60), rx(-30), rx(-12)]),
}, "catmullrom")

# death: 무릎을 꿇고 칼을 땅에 꽂은 채 고개를 숙이고 땅속으로 가라앉는다 (마지막 자세 유지)
T = [0, 0.5, 1.1, 1.8, 2.8]
M.anim("death", 2.8, "hold", {
    ("root", "position"): keys(T, [Z, py(-2), py(-6), py(-7), py(-40)]),
    ("leg_l", "rotation"): keys(T, [Z, rx(30), rx(80), rx(85), rx(85)]),
    ("leg_r", "rotation"): keys(T, [Z, rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("foot_l", "rotation"): keys(T, [Z, rx(-20), rx(-80), rx(-85), rx(-85)]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(20), rx(28), rx(28)]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (40, 0, 0), (60, 0, 5), (55, 0, 5), (55, 0, 5)]),
    ("sword", "rotation"): keys(T, [GUARD_SWORD, rx(-80), rx(-140), rx(-145), rx(-145)]),
    ("arm_l", "rotation"): keys(T, [Z, (30, 0, -10), (55, 0, -5), (50, 0, -5), (50, 0, -5)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(35), rx(40), rx(40)]),
    ("scarf", "rotation"): keys(T, [rx(-12), rx(-5), rx(5), rx(8), rx(8)]),
})

M.save(OUT, visible_box=(2, 3, 1))
