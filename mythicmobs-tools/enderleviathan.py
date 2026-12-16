"""엔더 레비아탄 모델 생성: python3 mythicmobs-tools/enderleviathan.py
결과: mythicmobs-enderleviathan/enderleviathan.bbmodel, enderleviathan.png
엔드의 하늘을 헤엄치는 거대한 뱀 모양 괴수. 길이 약 12블록.

- 몸: 마디 18개. 마디마다 몸통 + 등 갑판 + 배 용골 세 겹이라 단면이 둥글다.
  등은 벽돌처럼 엇갈린 검보라 비늘판, 옆구리에 보라색 옆줄, 배는 엔드 돌 색 비늘판.
- 등 돛: 마디마다 뒤로 휜 가시 하나와 그 앞으로 이어진 보라색 막. 이어 붙이면 톱니 모양 돛이 된다.
- 머리: 두개골 + 주둥이 + 코끝, 따로 붙인 이빨과 송곳니, 튀어나온 눈두덩,
  세 마디로 휘어 올라간 엔드 돌 색 뿔, 볼 가시, 머리 뒤 양옆의 부채꼴 목깃, 세 마디 수염.
- 지느러미: 두 마디로 접히는 큰 앞 지느러미 한 쌍, 몸 가운데 작은 지느러미 한 쌍.
- 꼬리: 초승달 꼬리지느러미 + 위아래로 솟은 꼬리 돛.
- 눈은 빛나지 않는 짙은 보라색.

각 마디를 조금씩 늦게 돌려서 머리에서 꼬리로 물결치며 하늘을 헤엄친다.
점 무늬 대신 줄과 판 모양 무늬만 쓴다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-enderleviathan")

M = Model("enderleviathan", (512, 256), {
    "scale_dd":  (18, 11, 26),
    "scale_d":   (28, 18, 40),
    "scale":     (40, 26, 56),
    "scale_m":   (52, 34, 72),
    "scale_hi":  (68, 46, 92),
    "violet_d":  (84, 44, 116),
    "violet":    (120, 68, 162),
    "violet_hi": (164, 112, 204),
    "belly_hi":  (236, 234, 186),
    "belly":     (220, 217, 158),
    "belly_d":   (196, 192, 132),
    "belly_lo":  (164, 158, 104),
    "spine":     (196, 168, 210),
    "spine_tip": (236, 222, 240),
    "horn_hi":   (246, 244, 214),
    "horn":      (224, 220, 166),
    "horn_d":    (184, 178, 124),
    "horn_dd":   (148, 140, 96),
    "mem_d":     (70, 38, 98),
    "mem":       (94, 54, 128),
    "mem_mid":   (118, 74, 160),
    "mem_edge":  (156, 108, 198),
    "eye":       (30, 12, 42),
    "eye_ring":  (92, 44, 120),
    "mouth":     (104, 34, 80),
    "mouth_d":   (64, 18, 50),
    "tooth":     (242, 238, 218),
    "tooth_d":   (204, 198, 172),
}, seed=211)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


def plane_up(cx0, cz0, shape):
    """가로로 누운 판 (윗면/아랫면): 텍스처 칸 -> 모델 좌표 (x, z) 로 바꿔 shape 에 넘긴다.
    윗면은 y 0 = 앞, 아랫면은 y 0 = 뒤."""
    def up(x, y, w, h):
        return shape(cx0 + x + 0.5, cz0 + y + 0.5)

    def down(x, y, w, h):
        return shape(cx0 + x + 0.5, cz0 + (h - 1 - y) + 0.5)
    return {"*": solid(CLEAR), "up": up, "down": down}


def plane_side(cy1, cz0, shape):
    """세로로 선 판 (서쪽/동쪽 면): 텍스처 칸 -> 모델 좌표 (z, 위에서부터 내려온 거리). 서쪽은 x 0 = 앞."""
    def west(x, y, w, h):
        return shape(cz0 + x + 0.5, y + 0.5)

    def east(x, y, w, h):
        return shape(cz0 + (w - 1 - x) + 0.5, y + 0.5)
    return {"*": solid(CLEAR), "west": west, "east": east}


# ---------------------------------------------------------------- 몸 마디
N = 18
WIDTH = [14, 16, 16, 16, 16, 16, 14, 14, 14, 12, 12, 10, 10, 8, 8, 6, 6, 4]
HEIGHT = [12, 14, 14, 14, 14, 14, 12, 12, 12, 10, 10, 10, 8, 8, 6, 6, 4, 4]
SAIL = [6, 8, 9, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 0, 0]
LEN = 8
Z0 = -8                                   # seg0 앞쪽 z (머리 뒤쪽)
CY = 10                                   # 몸 가운데 높이
SEG = [f"seg{i}" for i in range(N)]


def zs(i):
    return Z0 + LEN * i


def scales(g, y, line):
    """벽돌처럼 엇갈린 비늘판: 판마다 윗줄은 밝고 아랫줄은 어둡다 (점 없이 줄로만)."""
    row = y // 3
    k = (g + (row % 2) * 2) % 4
    if y % 3 == 2:
        return "scale_d"
    if y % 3 == 0 and k != 3:
        return "scale_m"
    return "scale"


def side(i, front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        g = i * LEN + xx                                   # 몸 전체 기준 앞뒤 위치
        line = round(h * 0.58)
        if y == 0:
            return "violet"
        if y < line - 1:
            return scales(g, y - 1, line)
        if y == line - 1:
            return "violet_hi" if g % 8 < 5 else "violet_d"   # 옆줄: 길게 끊어진 띠
        if y == h - 1:
            return "belly_lo"
        k = g % 3                                          # 배 비늘판 (세로 띠)
        return "belly_hi" if k == 0 else ("belly_d" if k == 2 else "belly")
    return fn


def top(x, y, w, h):
    """몸통 윗면: 갑판 양옆으로 보이는 부분. 가장자리에 보라색 줄."""
    if x in (1, w - 2):
        return "violet"
    if x in (0, w - 1):
        return "scale_d"
    return "scale_m" if y % 4 == 0 else "scale"


def deck(x, y, w, h):
    """등 갑판: 가운데로 갈수록 밝은 판, 앞뒤 끝은 어둡다."""
    if y in (0, h - 1) or x in (0, w - 1):
        return "scale_d"
    return "scale_hi" if abs(x - (w - 1) / 2) < w / 4 else "scale_m"


def deck_side(x, y, w, h):
    return "scale_m"


def belly_down(x, y, w, h):
    if x in (0, w - 1):
        return "belly_lo"
    k = y % 3                                              # 가로로 놓인 배 비늘판
    return "belly_hi" if k == 2 else ("belly_d" if k == 0 else "belly")


def cap(x, y, w, h):
    line = round(h * 0.58)
    if y >= line:
        return "belly_lo" if y == h - 1 else "belly"
    return "violet" if y == line - 1 else "scale"


def sail_shape(i):
    """등 돛: 마디 뒤쪽에 가시 하나, 그 앞으로 낮게 시작해 가시 끝까지 올라가는 막."""
    hs = SAIL[i]
    ray = LEN - 2.5

    def shape(zm, d):                                     # d: 돛 맨 위에서 내려온 거리
        zz = zm - zs(i)
        hgt = hs - d                                       # 등에서부터 높이
        if abs(zz - ray) < 0.75:
            return "spine_tip" if hgt > hs - 1.5 else "spine"
        if zz > ray:
            return CLEAR
        t = max(0.0, zz / ray)
        top_h = hs * (0.3 + 0.7 * t ** 1.6)
        if hgt > top_h:
            return CLEAR
        if hgt > top_h - 1:
            return "mem_edge"
        return "mem_mid" if hgt > hs * 0.5 else "mem"
    return shape


M.bone("root", (0, CY, 60))                         # 몸 가운데: 등장, 쓰러질 때 회전축
for i in range(N):
    w, h = WIDTH[i], HEIGHT[i]
    z0 = zs(i)
    y0 = CY - h / 2
    M.bone(SEG[i], (0, CY, z0), parent="root" if i == 0 else SEG[i - 1])
    M.cube(SEG[i], SEG[i], (-w / 2, y0, z0), (w, h, LEN),
           {"*": cap, "up": top, "down": belly_down, "west": side(i, True), "east": side(i, False)})
    if w >= 8:
        M.cube(SEG[i], f"{SEG[i]}_deck", (-(w - 6) / 2, y0 + h, z0 + 1), (w - 6, 1, LEN - 2),
               {"*": deck_side, "up": deck})
        M.cube(SEG[i], f"{SEG[i]}_keel", (-(w - 6) / 2, y0 - 1, z0), (w - 6, 1, LEN),
               {"*": solid("belly_d"), "down": belly_down})
    if SAIL[i]:
        base = y0 + h + (1 if w >= 8 else 0)
        M.cube(SEG[i], f"{SEG[i]}_sail", (0, base, z0), (0, SAIL[i], LEN),
               plane_side(base + SAIL[i], z0, sail_shape(i)))

# ---------------------------------------------------------------- 머리
HZ = Z0                                              # 머리 뒤쪽 = seg0 앞쪽


def skull_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if xx in (4, 5) and y in (3, 4):
            return "eye"                                   # 빛나지 않는 짙은 눈
        if 3 <= xx <= 6 and 2 <= y <= 5:
            return "eye_ring"
        if y == h - 1:
            return "scale_dd"                              # 입술 선
        if y == h - 2:
            return "violet_d" if xx < 15 else "scale_d"
        if xx >= 12 and y >= 2 and (xx - y) % 3 == 0:
            return "scale_d"                               # 뒤쪽 주름 (비스듬한 줄)
        return scales(xx, y, h)
    return fn


def skull_top(x, y, w, h):
    if x in (3, w - 4):
        return "violet"                                    # 등 줄이 머리 위까지 이어진다
    if x in (2, w - 3):
        return "violet_d"
    if y % 4 == 3:
        return "scale_d"
    return "scale_hi" if 5 <= x <= w - 6 else "scale_m"


def snout_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == h - 1:
            return "scale_dd"
        if y == h - 2:
            return "violet_d"
        return "scale_m" if y == 0 else "scale"
    return fn


def nose_front(x, y, w, h):
    if y == 1 and x in (1, 2, w - 3, w - 2):
        return "scale_dd"                                  # 콧구멍 (가로로 긴 틈)
    if y == h - 1:
        return "scale_dd"
    return "scale_m" if y == 0 else "scale"


def nose_top(x, y, w, h):
    if x in (1, w - 2):
        return "violet"
    return "scale_hi"


def mouth_roof(x, y, w, h):
    if x in (w // 2 - 1, w // 2):
        return "mouth_d"                                   # 입천장 가운데 골
    return "mouth" if 0 < x < w - 1 else "scale_d"


M.bone("hi_head", (0, CY, HZ), parent="seg0")
M.cube("hi_head", "skull", (-8, 8, HZ - 20), (16, 9, 20),
       {"*": solid("scale"), "west": skull_side(True), "east": skull_side(False), "up": skull_top,
        "down": mouth_roof})
M.cube("hi_head", "snout", (-6, 8, HZ - 30), (12, 6, 10),
       {"*": solid("scale"), "west": snout_side(True), "east": snout_side(False), "up": skull_top,
        "down": mouth_roof, "north": nose_front})
M.cube("hi_head", "nose", (-4, 8, HZ - 32), (8, 4, 2),
       {"*": solid("scale"), "north": nose_front, "up": nose_top, "down": mouth_roof})
# 눈두덩: 눈 위로 튀어나와 그늘을 만든다
BROW = {"*": solid("scale_m"), "up": solid("scale_hi"), "down": solid("scale_dd"), "north": solid("scale_hi")}
M.cube("hi_head", "brow_l", (-9, 15, HZ - 17), (3, 2, 8), BROW)
M.cube("hi_head", "brow_r", (6, 15, HZ - 17), (3, 2, 8), BROW)
# 정수리 가운데 낮은 볏
M.cube("hi_head", "crest", (-1, 17, HZ - 16), (2, 1, 14),
       {"*": solid("violet"), "up": solid("violet_hi")})


# 이빨: 위턱 가장자리를 따라 아래로, 아래턱 가장자리를 따라 위로. 앞에 큰 송곳니 두 개
def tooth(x, y, w, h):
    return "tooth_d" if y == 0 else "tooth"


def tooth_up(x, y, w, h):
    return "tooth_d" if y == h - 1 else "tooth"


for k, z in enumerate((HZ - 28, HZ - 25, HZ - 22, HZ - 18, HZ - 14, HZ - 10)):
    xl, xr = (-6, 5) if z < HZ - 20 else (-7, 6)        # 위턱 뒤쪽 이빨은 다물면 아래턱 안에 숨는다
    M.cube("hi_head", f"tooth_l{k}", (xl, 6, z), (1, 2, 1), {"*": tooth})
    M.cube("hi_head", f"tooth_r{k}", (xr, 6, z), (1, 2, 1), {"*": tooth})
M.cube("hi_head", "fang_l", (-4, 4, HZ - 31), (1, 4, 1), {"*": tooth})
M.cube("hi_head", "fang_r", (3, 4, HZ - 31), (1, 4, 1), {"*": tooth})


def jaw_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 0:
            return "scale_dd"
        if y == 1:
            return "violet"
        if y == h - 1:
            return "belly_d"
        return "scale" if xx % 4 else "scale_d"
    return fn


def jaw_top(x, y, w, h):
    if x in (0, w - 1):
        return "scale_d"
    return "mouth_d" if x in (w // 2 - 1, w // 2) else "mouth"   # 혀처럼 가운데 어두운 줄


def jaw_down(x, y, w, h):
    if x in (0, w - 1):
        return "belly_lo"
    k = y % 3
    return "belly_hi" if k == 2 else ("belly_d" if k == 0 else "belly")


JAW = {"*": solid("scale"), "west": jaw_side(True), "east": jaw_side(False), "up": jaw_top,
       "down": jaw_down, "north": jaw_side(True)}
M.bone("jaw", (0, 8, HZ - 2), parent="hi_head")
M.cube("jaw", "jaw", (-7, 4, HZ - 24), (14, 4, 22), JAW)
M.cube("jaw", "jaw_tip", (-5, 5, HZ - 32), (10, 3, 8), JAW)
for k, z in enumerate((HZ - 30, HZ - 27, HZ - 21, HZ - 16, HZ - 11)):
    xl, xr = (-5, 4) if z < HZ - 24 else (-7, 6)
    M.cube("jaw", f"ltooth_l{k}", (xl, 8, z), (1, 2, 1), {"*": tooth_up})
    M.cube("jaw", f"ltooth_r{k}", (xr, 8, z), (1, 2, 1), {"*": tooth_up})
# 턱 밑 엔드 돌 색 가시 두 개
CHIN = {"*": lambda x, y, w, h: "horn_d" if y == h - 1 else "horn"}
M.cube("jaw", "chin_l", (-4, 3, HZ - 22), (2, 1, 5), CHIN)
M.cube("jaw", "chin_r", (2, 3, HZ - 22), (2, 1, 5), CHIN)

# 턱 아래로 늘어진 수염 (세 마디, 끝으로 갈수록 연하다)
TENDRIL = ("violet", "violet_hi", "spine_tip")
for s, xs in (("l", -6), ("r", 5)):
    prev, y_top = "jaw", 5
    for k in range(3):
        b = f"tendril_{s}{k + 1}"
        M.bone(b, (xs + 0.5, y_top, HZ - 27), rx(-45) if k == 0 else rx(-12), parent=prev)
        M.cube(b, b, (xs, y_top - 4, HZ - 27.5), (1, 4, 1), {"*": solid(TENDRIL[k])})
        prev, y_top = b, y_top - 4


# 뿔: 세 마디로 뒤쪽 위로 휘어 올라가는 엔드 돌 색 뿔 (마디마다 테두리 줄)
def horn_paint(x, y, w, h):
    if h > 1 and y == h - 1:
        return "horn_dd"
    if y == 0:
        return "horn_hi"
    return "horn_d" if x in (0, w - 1) and w > 2 else "horn"


def horn_ring(x, y, w, h):
    return "horn_dd" if y in (0, h - 1) else "horn"


for s, sx in (("l", -1), ("r", 1)):
    px = sx * 5
    M.bone(f"horn_{s}1", (px, 17, HZ - 8), (-22, 14 * sx, 0), parent="hi_head")
    M.cube(f"horn_{s}1", f"horn_{s}1", (px - 1.5, 15.5, HZ - 9), (3, 3, 8), {"*": horn_paint, "north": horn_ring})
    M.bone(f"horn_{s}2", (px, 17, HZ - 1), (-18, 4 * sx, 0), parent=f"horn_{s}1")
    M.cube(f"horn_{s}2", f"horn_{s}2", (px - 1, 16, HZ - 1), (2, 2, 7), {"*": horn_paint, "north": horn_ring})
    M.bone(f"horn_{s}3", (px, 17, HZ + 6), rx(-22), parent=f"horn_{s}2")
    M.cube(f"horn_{s}3", f"horn_{s}3", (px - 0.5, 16.5, HZ + 6), (1, 1, 6),
           {"*": lambda x, y, w, h: "horn_hi"})
    # 볼 가시: 머리 뒤 양옆으로 뻗은 작은 가시 둘
    ox = -8 if sx < 0 else 8
    M.cube("hi_head", f"cheek_{s}1", (ox - (2 if sx < 0 else 0), 10, HZ - 7), (2, 2, 5), {"*": horn_paint})
    M.cube("hi_head", f"cheek_{s}2", (ox - (3 if sx < 0 else -1), 10.5, HZ - 3), (2, 1, 4), {"*": horn_paint})


# 목깃: 머리 뒤 양옆에 펼쳐진 부채꼴 막 (가시 세 개 사이로 막이 둥글게 패여 있다)
def frill_shape(root_x, sx, z_root):
    def shape(xm, zm):
        s = (xm - root_x) * sx                         # 뿌리에서 바깥으로
        zz = zm - z_root
        if s < 0:
            return CLEAR
        sl = s * 0.45
        for c in (1.5, 5.5, 9.5):                      # 가시: 바깥으로 갈수록 뒤로 기운다
            if abs(zz - (c + sl)) < 0.65 and s < 15.5:
                return "spine_tip" if s > 11 else "spine"
        rim = 10.0 + 2.2 * math.cos(2 * math.pi * (zz - sl - 1.5) / 4.0)
        if s > rim or zz < sl or zz > 10.5 + sl:
            return CLEAR
        if s > rim - 1.2:
            return "mem_edge"
        return "mem_mid" if s > 4.5 else "mem"
    return shape


for s, sx in (("l", -1), ("r", 1)):
    rxp = sx * 8
    b = f"frill_{s}"
    M.bone(b, (rxp, 13, HZ - 8), (0, 20 * -sx, 50 * sx), parent="hi_head")
    x0 = rxp - 16 if sx < 0 else rxp
    M.cube(b, b, (x0, 13, HZ - 10), (16, 0, 19), plane_up(x0, HZ - 10, frill_shape(rxp, sx, HZ - 10)))


# ---------------------------------------------------------------- 지느러미
def fin_shape(root_x, sx, z_root, span, chord, sweep, notch, spar_end):
    """막 지느러미 (모델 좌표). 뿌리에서 끝으로 갈수록 뒤로 밀리고 좁아진다.
    앞가장자리는 굵은 뼈대, 막 안에 가는 뼈대 두 줄, 뒷가장자리는 뼈대 사이가 둥글게 패여 있다."""
    def shape(xm, zm):
        s = (xm - root_x) * sx
        r = s / span
        zz = zm - z_root
        if r < 0 or r > 1:
            return CLEAR
        lead = sweep * r ** 1.4
        c = chord * (1 - r)
        trail_raw = lead + c
        trail = trail_raw - notch * abs(math.sin(math.pi * r * 3)) * min(1.0, r * 5)
        if zz < lead - 0.3 or zz > trail + 0.5 or c < 0.8:
            return CLEAR
        if zz < lead + 1.2:
            return "scale_hi" if r < 0.6 else "scale_m"     # 앞가장자리 뼈대
        for f in (0.38, 0.72):
            if abs(zz - (lead + c * f)) < 0.55 and r < spar_end:
                return "scale_m"                             # 가는 뼈대
        if zz > trail - 0.6:
            return "mem_edge"
        return "mem" if r < 0.3 else ("mem_mid" if r < 0.7 else "mem_edge")
    return shape


# 큰 앞 지느러미: 안쪽(fin_l1)과 바깥쪽(fin_l2) 두 마디로 접힌다 (seg2)
PZ = zs(2) - 4
for s, sx in (("l", -1), ("r", 1)):
    rx0 = sx * WIDTH[2] / 2
    shape = fin_shape(rx0, sx, PZ, 32, 22, 12, 2.5, 0.9)
    b1, b2 = f"fin_{s}1", f"fin_{s}2"
    M.bone(b1, (rx0, CY + 1, PZ + 3), rz(-8 * sx), parent="seg2")
    x0 = rx0 - 17 if sx < 0 else rx0
    M.cube(b1, b1, (x0, CY + 1, PZ), (17, 0, 23), plane_up(x0, PZ, shape))
    j = rx0 + sx * 17
    M.bone(b2, (j, CY + 1, PZ + 6), rz(-6 * sx), parent=b1)
    x0 = j - 15 if sx < 0 else j
    M.cube(b2, b2, (x0, CY + 1, PZ + 4), (15, 0, 16), plane_up(x0, PZ + 4, shape))

# 몸 가운데 작은 지느러미 (seg9)
QZ = zs(9) - 1
for s, sx in (("l", -1), ("r", 1)):
    rx0 = sx * WIDTH[9] / 2
    b = f"fin2_{s}"
    M.bone(b, (rx0, CY, QZ + 2), rz(-5 * sx), parent="seg9")
    x0 = rx0 - 14 if sx < 0 else rx0
    M.cube(b, b, (x0, CY, QZ), (14, 0, 13), plane_up(x0, QZ, fin_shape(rx0, sx, QZ, 14, 11, 5, 1.5, 0.8)))

# ---------------------------------------------------------------- 꼬리
TZ = zs(N)


def fluke_shape(sx):
    """초승달 꼬리지느러미 한쪽: 뒤로 크게 젖혀지고 가운데에 보라색 뼈대."""
    def shape(xm, zm):
        s = xm * sx
        zz = zm - (TZ - 3)
        r = s / 18
        if r < 0 or r > 1:
            return CLEAR
        lead = 11 * r ** 1.3
        trail = 5 + 9 * r ** 0.8 - 2.5 * math.sin(math.pi * r)
        if zz < lead or zz > trail + 0.5:
            return CLEAR
        if zz < lead + 1:
            return "scale_m"
        mid = (lead + trail) / 2
        if abs(zz - mid) < 0.55 and r < 0.9:
            return "violet"
        if zz > trail - 0.5:
            return "mem_edge"
        return "mem" if r < 0.4 else "mem_mid"
    return shape


def tail_sail(zm, d):
    """꼬리 위아래 돛: 꼬리 끝으로 갈수록 높아졌다가 끝에서 날카롭게 끝난다."""
    zz = zm - (TZ - 2)
    hgt = 7 - d
    top_h = 7 * min(1.0, max(0.0, zz / 9)) ** 0.8 if zz <= 9 else 7 - (zz - 9) * 2.4
    if hgt > top_h or zz < 0:
        return CLEAR
    if hgt > top_h - 1:
        return "spine_tip" if zz > 7 else "mem_edge"
    return "mem_mid" if hgt > 3 else "mem"


M.bone("tail", (0, CY, TZ), parent=SEG[-1])
M.cube("tail", "fluke_l", (-18, CY, TZ - 3), (18, 0, 15), plane_up(-18, TZ - 3, fluke_shape(-1)))
M.cube("tail", "fluke_r", (0, CY, TZ - 3), (18, 0, 15), plane_up(0, TZ - 3, fluke_shape(1)))
M.cube("tail", "tail_sail_up", (0, CY + 2, TZ - 2), (0, 7, 13), plane_side(CY + 9, TZ - 2, tail_sail))
M.cube("tail", "tail_sail_down", (0, CY - 9, TZ - 2), (0, 7, 13),
       plane_side(CY - 2, TZ - 2, lambda zm, d: tail_sail(zm, 7 - d)))
M.cube("tail", "tail_end", (-1, CY - 1, TZ), (2, 2, 6), {"*": solid("scale_m"), "up": solid("violet")})

# 히트박스: 머리, 앞 몸통, 가운데 두 곳, 꼬리 쪽
M.hitbox("b_head", "hi_head", (-10, 2, HZ - 28), (20, 18, 20))
M.hitbox("b_front", "seg2", (-10, 1, zs(2) - 6), (20, 18, 20))
M.hitbox("b_mid", "seg6", (-9, 2, zs(6) - 5), (18, 16, 18))
M.hitbox("b_back", "seg10", (-8, 3, zs(10) - 4), (16, 14, 16))
M.hitbox("b_tail", "seg14", (-6, 4, zs(14) - 2), (12, 12, 12))


# ---------------------------------------------------------------- 애니메이션
FINS1 = (("fin_l1", "fin_l2", -1), ("fin_r1", "fin_r2", 1))


def lift(side, a):
    return rz(a * side)


def swim(L, yaw, pitch, fin_amp, steps=12, phase=0.055, extra=None):
    """물결 헤엄: 머리 쪽에서 꼬리 쪽으로 파도가 지나간다. 꼬리로 갈수록 크게.
    앞 지느러미는 안쪽이 먼저, 바깥쪽이 조금 늦게 따라 쳐서 날갯짓처럼 휜다."""
    tr = {}
    for i in range(N):
        g = 0.5 + 0.5 * i / (N - 1)
        tr[(SEG[i], "rotation")] = wave(
            L, (lambda g, sh: lambda p: (pitch * g * S(p, sh + 0.25), yaw * g * S(p, sh), 0))(g, i * phase), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: (-pitch * 0.8 * S(p, 0.25), -yaw * 0.8 * S(p, 0), 0), steps)
    tr[("tail", "rotation")] = wave(L, lambda p: (pitch * 2 * S(p, 1.25), yaw * 2 * S(p, 1.0), 0), steps)
    for b1, b2, sd in FINS1:
        tr[(b1, "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, fin_amp * S(p, 0.1)))(sd), steps)
        tr[(b2, "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, fin_amp * 0.7 * S(p, 0.22)))(sd), steps)
    for s, sd in (("l", -1), ("r", 1)):
        tr[(f"fin2_{s}", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, fin_amp * 0.6 * S(p, 0.5)))(sd), steps)
        tr[(f"frill_{s}", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, 4 * S(p, 0.3)))(sd), steps)
        for k in range(3):
            tr[(f"tendril_{s}{k + 1}", "rotation")] = wave(
                L, (lambda k: lambda p: rx(-(5 + 3 * k) * S(p, 0.3 + 0.12 * k)))(k), steps)
    tr.update(extra or {})
    return tr


def both_fins(T, a1, a2=None):
    """앞 지느러미 두 쪽에 같은 값 (a1: 안쪽, a2: 바깥쪽).
    숫자는 들어올리는 각도, ("sweep", 각도) 는 뒤로 젖히는 각도 (좌우 대칭으로 바꿔 준다)."""
    a2 = a2 or a1

    def conv(v, sd):
        return ry(-v[1] * sd) if isinstance(v, tuple) else lift(sd, v)
    out = {}
    for b1, b2, sd in FINS1:
        out[(b1, "rotation")] = keys(T, [conv(v, sd) for v in a1])
        out[(b2, "rotation")] = keys(T, [conv(v, sd) for v in a2])
    return out


def both_frills(T, a):
    return {(f"frill_{s}", "rotation"): keys(T, [lift(sd, v) for v in a]) for s, sd in (("l", -1), ("r", 1))}


L = 4.0
M.anim("idle", L, "loop", swim(L, 2, 1.6, 8, extra={
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25)), 12),
    ("jaw", "rotation"): wave(L, lambda p: rx(-2 - 2 * S(p, 0.2)), 12),
}), "catmullrom")

L = 2.0
M.anim("walk", L, "loop", swim(L, 4, 1.8, 20, extra={
    ("root", "position"): wave(L, lambda p: py(1 * S(p, 0.25)), 12),
}), "catmullrom")

L = 1.0
run = swim(L, 6, 2.4, 26, steps=10)
for b1, b2, sd in FINS1:
    run[(b1, "rotation")] = wave(L, (lambda sd: lambda p: (0, -25 * sd, -20 * sd * S(p, 0.1)))(sd), 10)
    run[(b2, "rotation")] = wave(L, (lambda sd: lambda p: (0, -10 * sd, -15 * sd * S(p, 0.25)))(sd), 10)
M.anim("run", L, "loop", run, "catmullrom")

# attack: 고개를 들며 입을 쩍 벌렸다가 0.35초에 덥석
T = [0, 0.2, 0.35, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-6), rx(-3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-42), Z, Z, Z]),
    ("seg0", "rotation"): keys(T, [Z, rx(6), rx(-4), rx(-2), Z]),
    ("seg1", "rotation"): keys(T, [Z, rx(3), rx(-2), rx(-1), Z]),
    ("root", "position"): keys(T, [Z, (0, 0, 2), (0, 0, -8), (0, 0, -7), Z]),
    **both_frills(T, [0, 25, 10, 5, 0]),
})

# breath: 고개를 쳐들고 입을 벌린 채 좌우로 훑으며 공허의 숨결 (0.7~2.0초)
T = [0, 0.4, 0.7, 1.15, 1.6, 2.0, 2.4]
M.anim("breath", 2.4, "once", {
    ("seg0", "rotation"): keys(T, [Z, rx(12), rx(-4), rx(-4), rx(-4), rx(2), Z]),
    ("seg1", "rotation"): keys(T, [Z, rx(8), rx(-2), rx(-2), rx(-2), Z, Z]),
    ("seg2", "rotation"): keys(T, [Z, rx(4), Z, Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(22), (4, 22, 0), (4, 0, 0), (4, -22, 0), rx(8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-14), rx(-44), rx(-44), rx(-44), rx(-18), Z]),
    **both_fins(T, [0, 25, 30, 30, 30, 10, 0], [0, 10, 15, 15, 15, 5, 0]),
    **both_frills(T, [0, 35, 45, 45, 45, 15, 0]),
}, "catmullrom")

# dive: 몸을 S자로 움츠렸다가 0.7초에 앞으로 쏘아 들이받는다
T = [0, 0.4, 0.7, 0.9, 1.4]
DIVE = {("root", "position"): keys(T, [Z, (0, 2, 6), (0, -2, -24), (0, -1, -22), Z]),
        ("hi_head", "rotation"): keys(T, [Z, rx(-12), rx(6), rx(4), Z]),
        ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-36), rx(-10), Z]),
        **both_fins(T, [0, 30, ("sweep", 35), ("sweep", 30), 0], [0, 20, ("sweep", 15), ("sweep", 10), 0]),
        **both_frills(T, [0, -15, -25, -15, 0])}
for i in range(N):
    a = 9 * math.sin(i * math.pi / 3)
    DIVE[(SEG[i], "rotation")] = keys(T, [Z, rx(a), rx(-a * 0.15), Z, Z])
M.anim("dive", 1.4, "once", DIVE)

# tailsweep: 몸을 옆으로 감았다가 0.8초에 꼬리를 크게 휘둘러 쓸어 버린다
T = [0, 0.5, 0.8, 1.0, 1.6]
SWEEP = {("tail", "rotation"): keys(T, [Z, ry(25), ry(-35), ry(-15), Z]),
         ("hi_head", "rotation"): keys(T, [Z, ry(15), ry(-10), ry(-5), Z])}
for i in range(N):
    if i < 5:
        SWEEP[(SEG[i], "rotation")] = keys(T, [Z, ry(-4), ry(4), ry(2), Z])
    else:
        SWEEP[(SEG[i], "rotation")] = keys(T, [Z, ry(8), ry(-11), ry(-5), Z])
M.anim("tailsweep", 1.6, "once", SWEEP, "catmullrom")

# roar: 앞몸을 세우고 지느러미와 목깃을 활짝 펴며 포효 (0.8초), 머리를 부르르 떤다
T = [0, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4]
ROAR = {
    ("seg0", "rotation"): keys(T, [Z, rx(20), rx(26), rx(26), rx(26), rx(26), rx(24), rx(8), Z]),
    ("seg1", "rotation"): keys(T, [Z, rx(12), rx(14), rx(14), rx(14), rx(14), rx(12), rx(4), Z]),
    ("seg2", "rotation"): keys(T, [Z, rx(6), rx(8), rx(8), rx(8), rx(8), rx(6), rx(2), Z]),
    ("seg3", "rotation"): keys(T, [Z, rx(3), rx(4), rx(4), rx(4), rx(4), rx(3), rx(1), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), (-12, 0, 6), (-12, 0, -6), (-12, 0, 6), (-12, 0, -6), rx(-8), rx(4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-12), rx(-50), rx(-48), rx(-50), rx(-48), rx(-42), rx(-10), Z]),
    **both_fins(T, [0, 35, 48, 45, 48, 45, 40, 10, 0], [0, 20, 30, 25, 30, 25, 20, 5, 0]),
    **both_frills(T, [0, 40, 60, 55, 60, 55, 50, 15, 0]),
}
for s in ("l", "r"):
    ROAR[(f"tendril_{s}1", "rotation")] = keys(T, [Z, rx(-15), rx(-35), rx(-30), rx(-35), rx(-30), rx(-25), rx(-5), Z])
M.anim("roar", 2.4, "once", ROAR, "catmullrom")

# coil: 평화로울 때 몸을 둥글게 말았다가 푼다
T = [0, 1.2, 2.5, 3.8, 5.0]
COIL = {("hi_head", "rotation"): keys(T, [Z, (6, 20, 0), (10, 10, 0), (6, 20, 0), Z]),
        ("tail", "rotation"): keys(T, [Z, ry(-25), ry(-30), ry(-25), Z]),
        ("jaw", "rotation"): keys(T, [Z, rx(-4), rx(-8), rx(-4), Z])}
for i in range(N):
    COIL[(SEG[i], "rotation")] = keys(T, [Z, ry(-17), (1.2, -18.5, 0), ry(-17), Z])
M.anim("coil", 5.0, "once", COIL, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("seg0", "rotation"): keys(T, [Z, rz(-8), rz(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-3), Z]),
    ("seg8", "rotation"): keys(T, [Z, ry(8), ry(-3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-18), Z, Z]),
    **both_frills(T, [0, 30, 10, 0]),
})

# appear: 아래 공허에서 머리부터 솟아오르며 몸을 편다
T = [0, 0.5, 1.0, 1.5, 2.0]
APPEAR = {("root", "position"): keys(T, [py(-80), py(-46), py(-16), py(-3), Z]),
          ("root", "rotation"): keys(T, [rx(70), rx(55), rx(30), rx(8), Z]),
          ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-32), rx(-10), Z]),
          **both_fins(T, [-30, -10, 30, 10, 0], [-20, -10, 20, 5, 0]),
          **both_frills(T, [-20, 0, 50, 20, 0])}
for i in range(N):
    a = 6 * math.sin(i * 0.8)
    APPEAR[(SEG[i], "rotation")] = keys(T, [ry(a), ry(-a), ry(a * 0.6), ry(-a * 0.2), Z])
M.anim("appear", 2.0, "once", APPEAR, "catmullrom")

# death: 힘이 빠져 옆으로 쓰러지고 몸이 물결 모양으로 늘어진다 (마지막 자세 유지)
T = [0, 0.3, 1.0, 1.8, 2.5]
DEATH = {("root", "rotation"): keys(T, [Z, rz(15), rz(55), rz(88), rz(90)]),
         ("root", "position"): keys(T, [Z, py(2), py(-2), py(-6), py(-6)]),
         ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(-5), rx(-12), rx(-12)]),
         ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-25), rx(-20), rx(-20)]),
         **both_fins(T, [0, 30, -10, -20, -20], [0, 15, -15, -25, -25]),
         **both_frills(T, [0, 30, -10, -25, -25])}
for i in range(N):
    a = 9 * math.sin(i * 0.55 + 0.5)
    DEATH[(SEG[i], "rotation")] = keys(T, [Z, ry(-a * 0.5), ry(a * 0.6), ry(a), ry(a)])
M.anim("death", 2.5, "hold", DEATH)

M.save(OUT, visible_box=(13, 5, 1))
