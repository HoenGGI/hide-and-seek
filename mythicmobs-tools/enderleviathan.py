"""엔더 레비아탄 모델 생성: python3 mythicmobs-tools/enderleviathan.py
결과: mythicmobs-enderleviathan/enderleviathan.bbmodel, enderleviathan.png
엔드의 하늘을 헤엄치는 거대한 뱀 모양 괴수. 길이 약 8블록.
흑요석처럼 검보라색 비늘 등, 엔드 돌 색 배 비늘판, 등을 따라 이어진 보라색 줄.
등에는 뒤로 휜 코러스 가시, 머리에는 뒤로 뻗은 엔드 돌 뿔 두 개와 턱 아래로 늘어진 수염 두 가닥.
앞쪽에 큰 막 지느러미 한 쌍, 몸 뒤쪽에 작은 지느러미 한 쌍, 꼬리 끝에 초승달 꼬리지느러미.
눈은 빛나지 않는 짙은 보라색.

몸은 마디 10개(seg0~seg9)가 머리 뒤에서부터 꼬리 쪽으로 이어진다.
각 마디를 조금씩 늦게 돌려서 물결치며 하늘을 헤엄친다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-enderleviathan")

M = Model("enderleviathan", (256, 128), {
    "scale":     [(40, 26, 56), (44, 29, 61), (37, 24, 52)],
    "scale_hi":  (62, 42, 82),
    "scale_lo":  (24, 15, 34),
    "violet":    (118, 66, 158),
    "violet_hi": (160, 104, 198),
    "belly":     [(222, 219, 160), (216, 213, 152)],
    "belly_d":   (192, 188, 128),
    "belly_lo":  (164, 158, 104),
    "spine":     (128, 84, 144),
    "spine_d":   (96, 60, 112),
    "spine_tip": (226, 204, 232),
    "horn":      (226, 222, 170),
    "horn_d":    (186, 180, 126),
    "horn_tip":  (246, 244, 216),
    "mem":       (92, 52, 124),
    "mem_mid":   (116, 72, 156),
    "mem_edge":  (150, 102, 192),
    "eye":       (34, 14, 46),
    "eye_ring":  (86, 40, 110),
    "mouth":     (92, 30, 72),
    "mouth_d":   (62, 18, 48),
    "tooth":     (240, 236, 214),
}, seed=211)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


# ---------------------------------------------------------------- 몸 마디
N = 10
WIDTH = [14, 16, 16, 14, 14, 12, 10, 8, 6, 4]
HEIGHT = [12, 14, 14, 12, 12, 10, 8, 8, 6, 4]
LEN = 10
Z0 = -8                                   # seg0 앞쪽 z (머리 뒤쪽)
CY = 9                                    # 몸 가운데 높이
SEG = [f"seg{i}" for i in range(N)]


def zs(i):
    return Z0 + LEN * i


def back_top(i):
    """등: 비늘판이 겹친 가로 줄, 양옆을 따라 꼬리까지 이어진 보라색 줄. 윗면은 y 0 = 앞."""
    def fn(x, y, w, h):
        if x in (1, w - 2) and w >= 6:
            return "violet"
        if x in (0, w - 1):
            return "scale_lo"
        if y == 0:
            return "scale_lo"                              # 앞 마디와 겹치는 곳
        if y % 5 == 4:
            return "scale_hi"                              # 비늘판 끝
        return "scale"
    return fn


def side(i, front_left):
    """옆: 위는 검보라 비늘, 보라색 옆줄, 아래는 엔드 돌 색 배 비늘판."""
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        g = i * LEN + xx                                   # 몸 전체 기준 앞뒤 위치
        line = round(h * 0.58)
        if y == 0:
            return "violet" if w >= 6 else "scale_lo"
        if y < line - 1:
            return "scale_hi" if xx % 5 == 4 else "scale"
        if y == line - 1:
            return "violet_hi" if g % 10 < 5 else "violet"  # 옆줄 (길게 끊어진 띠)
        if y == h - 1:
            return "belly_lo"
        return "belly_d" if g % 3 == 0 else "belly"
    return fn


def belly_down(x, y, w, h):
    """배: 가로로 놓인 판. 아랫면은 y 0 = 뒤."""
    if x in (0, w - 1):
        return "belly_lo"
    return "belly_d" if y % 3 == 0 else "belly"


def cap(x, y, w, h):
    """마디 앞뒤 면 (가늘어지는 부분이 보인다)."""
    if y >= round(h * 0.58):
        return "belly_lo" if y == h - 1 else "belly"
    return "violet" if y == round(h * 0.58) - 1 else "scale"


M.bone("root", (0, CY, 40))                         # 몸 가운데: 등장, 쓰러질 때 회전축
for i in range(N):
    w, h = WIDTH[i], HEIGHT[i]
    parent = "root" if i == 0 else SEG[i - 1]
    M.bone(SEG[i], (0, CY, zs(i)), parent=parent)
    M.cube(SEG[i], SEG[i], (-w / 2, CY - h / 2, zs(i)), (w, h, LEN),
           {"*": cap, "up": back_top(i), "down": belly_down,
            "west": side(i, True), "east": side(i, False)})

# 등 가시: 코러스 줄기처럼 보라색, 뒤로 휘어 있다 (아래 덩어리 + 뒤로 밀린 윗 덩어리)
SPINE_H = [5, 7, 7, 6, 5, 4, 3, 2]


def spine_lo(x, y, w, h):
    return "spine_d" if y == h - 1 else "spine"


def spine_hi(x, y, w, h):
    return "spine_tip" if y == 0 else "spine"


for i, hs in enumerate(SPINE_H):
    top = CY + HEIGHT[i] / 2
    lo = math.ceil(hs * 0.6)
    M.cube(SEG[i], f"spine{i}a", (-1, top, zs(i) + 2), (2, lo, 5), {"*": spine_lo, "up": solid("spine")})
    M.cube(SEG[i], f"spine{i}b", (-0.5, top + lo, zs(i) + 5), (1, hs - lo, 2),
           {"*": spine_hi, "up": solid("spine_tip")})

# ---------------------------------------------------------------- 머리
HZ = Z0                                              # 머리 뒤쪽 = seg0 앞쪽


def skull_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if xx in (4, 5) and y in (2, 3):
            return "eye"                                   # 빛나지 않는 짙은 눈
        if (xx in (3, 6) and y in (2, 3)) or (xx in (4, 5) and y in (1, 4)):
            return "eye_ring"
        if y == 1 and 2 <= xx <= 8:
            return "scale_lo"                              # 눈두덩
        if xx in (13, 15) and 3 <= y <= 6:
            return "scale_lo"                              # 아가미 같은 주름
        if y == h - 1 and xx < 13:
            return "tooth" if xx % 2 == 0 else "mouth"     # 위턱 이빨
        if y == h - 1:
            return "mouth"
        if y == h - 2:
            return "violet"
        return "scale_hi" if y == 0 else "scale"
    return fn


def skull_top(x, y, w, h):
    if x in (2, w - 3):
        return "violet"                                    # 등 줄이 머리 위까지 이어진다
    if y % 6 == 5:
        return "scale_hi"
    return "scale"


def mouth_roof(x, y, w, h):
    if x in (0, w - 1):
        return "tooth" if y % 2 == 0 else "mouth"
    return "mouth_d" if x in (w // 2 - 1, w // 2) else "mouth"


def snout_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == h - 1:
            return "tooth" if xx % 2 == 1 else "mouth"
        if y == 1 and xx == 1:
            return "scale_lo"                              # 콧구멍
        return "scale_hi" if y == 0 else "scale"
    return fn


def snout_front(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "mouth"
    if y == 1 and x in (2, w - 3):
        return "scale_lo"
    return "scale"


M.bone("hi_head", (0, CY, HZ), parent="seg0")
M.cube("hi_head", "skull", (-7, 8, HZ - 18), (14, 8, 18),
       {"*": solid("scale"), "west": skull_side(True), "east": skull_side(False), "up": skull_top,
        "down": mouth_roof, "north": snout_front})
M.cube("hi_head", "snout", (-5, 8, HZ - 24), (10, 5, 6),
       {"*": solid("scale"), "west": snout_side(True), "east": snout_side(False), "up": skull_top,
        "down": mouth_roof, "north": snout_front})
M.cube("hi_head", "fang_l", (-4, 5, HZ - 24), (1, 3, 1), {"*": solid("tooth")})
M.cube("hi_head", "fang_r", (3, 5, HZ - 24), (1, 3, 1), {"*": solid("tooth")})
# 눈 위로 튀어나온 눈두덩, 머리 뒤 양옆으로 뻗은 엔드 돌 색 볼 가시
BROW = {"*": solid("scale_hi"), "down": solid("scale_lo")}
M.cube("hi_head", "brow_l", (-8, 14, HZ - 16), (2, 2, 7), BROW)
M.cube("hi_head", "brow_r", (6, 14, HZ - 16), (2, 2, 7), BROW)
CHEEK = {"*": lambda x, y, w, h: "horn_d" if y == h - 1 else "horn"}
M.cube("hi_head", "cheek_l", (-9, 9, HZ - 6), (2, 3, 5), CHEEK)
M.cube("hi_head", "cheek_l2", (-10, 10, HZ - 2), (2, 1, 4), CHEEK)
M.cube("hi_head", "cheek_r", (7, 9, HZ - 6), (2, 3, 5), CHEEK)
M.cube("hi_head", "cheek_r2", (8, 10, HZ - 2), (2, 1, 4), CHEEK)
# 머리 위 작은 가시 두 개
M.cube("hi_head", "crest0", (-1, 16, HZ - 12), (2, 2, 3), {"*": spine_lo, "up": solid("spine")})
M.cube("hi_head", "crest1", (-1, 16, HZ - 6), (2, 3, 3), {"*": spine_lo, "up": solid("spine_tip")})


def jaw_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 0:
            return "tooth" if xx % 2 == 0 and xx < 16 else "mouth"
        if y == 1:
            return "violet"
        return "belly_d" if y == h - 1 else "scale"
    return fn


def jaw_top(x, y, w, h):
    if x in (0, w - 1):
        return "tooth" if y % 2 == 1 else "mouth"
    return "mouth_d" if x in (w // 2 - 1, w // 2) else "mouth"   # 혀처럼 가운데 어두운 줄


def jaw_down(x, y, w, h):
    return "belly_d" if y % 3 == 0 else "belly"


M.bone("jaw", (0, 8, HZ - 2), parent="hi_head")
M.cube("jaw", "jaw", (-6, 4, HZ - 23), (12, 4, 21),
       {"*": solid("scale"), "west": jaw_side(True), "east": jaw_side(False), "up": jaw_top,
        "down": jaw_down, "north": jaw_side(True)})

# 턱 아래로 늘어진 수염 두 가닥 (두 마디씩, 끝은 연한 색)
for s, xs in (("l", -7), ("r", 6)):
    M.bone(f"tendril_{s}1", (xs + 0.5, 5, HZ - 18), rx(-50), parent="jaw")
    M.cube(f"tendril_{s}1", f"tendril_{s}1", (xs, 1, HZ - 19), (1, 4, 1), {"*": solid("violet")})
    M.bone(f"tendril_{s}2", (xs + 0.5, 1, HZ - 18), rx(-20), parent=f"tendril_{s}1")
    M.cube(f"tendril_{s}2", f"tendril_{s}2", (xs, -3, HZ - 19), (1, 4, 1),
           {"*": lambda x, y, w, h: "violet_hi" if y < 2 else "spine_tip"})


# 뿔: 머리 뒤에서 뒤로, 위로 휘어 뻗은 엔드 돌 색 뿔 (세 덩어리로 가늘어진다)
def horn(x, y, w, h):
    return "horn_d" if y == h - 1 or x in (0, w - 1) and h > 1 else "horn"


for s, sx, yaw in (("l", -1, 14), ("r", 1, -14)):
    b = f"horn_{s}"
    M.bone(b, (sx * 5, 14, HZ - 6), (-28, yaw, 0), parent="hi_head")
    x0 = sx * 5 - 1.5
    M.cube(b, f"{b}0", (x0, 13, HZ - 8), (3, 3, 7), {"*": horn})
    M.cube(b, f"{b}1", (x0 + 0.5, 13.5, HZ - 1), (2, 2, 6), {"*": horn})
    M.cube(b, f"{b}2", (x0 + 1, 14, HZ + 5), (1, 1, 5),
           {"*": lambda x, y, w, h: "horn_tip" if y == 0 or w == 1 else "horn"})


# ---------------------------------------------------------------- 지느러미
def fin_painter(span, chord, sweep, notch, left, flip):
    """막 지느러미 (윗면/아랫면). 뿌리에서 끝으로 갈수록 뒤로 밀리고 좁아진다.
    앞가장자리는 굵은 뼈대, 가운데 뼈대 한 줄, 뒷가장자리는 뼈대 사이가 둥글게 패여 있다.
    left: 끝이 x 0 쪽. flip: 아랫면 (y 0 = 뒤)."""
    def fn(x, y, w, h):
        r = (w - 1 - x) / (w - 1) if left else x / (w - 1)          # 0 뿌리 ~ 1 끝
        yy = h - 1 - y if flip else y                                # 0 = 앞
        lead = sweep * r ** 1.4
        c = (chord - 1) * (1 - 0.7 * r)
        trail = lead + c - notch * abs(math.sin(math.pi * r * 2.5)) * min(1, r * 4)
        if yy < lead - 0.5 or yy > trail + 0.5:
            return CLEAR
        if yy < lead + 1.0:
            return "scale_hi"                                        # 앞가장자리 뼈대
        if abs(yy - (lead + c * 0.45)) < 0.55 and r < 0.85:
            return "scale"                                           # 가운데 뼈대
        if yy > trail - 0.5:
            return "mem_edge"
        return "mem" if r < 0.35 else ("mem_mid" if r < 0.75 else "mem_edge")
    return fn


def fin(bone, name, frm, size, left, sweep, notch):
    span, _, chord = size
    M.cube(bone, name, frm, size,
           {"*": solid(CLEAR), "up": fin_painter(span, chord, sweep, notch, left, False),
            "down": fin_painter(span, chord, sweep, notch, left, True)})


# 큰 앞 지느러미 (seg1), 작은 뒷 지느러미 (seg5)
M.bone("fin_l", (-8, 10, zs(1) + 2), rz(-8), parent="seg1")
fin("fin_l", "fin_l", (-32, 10, zs(1) - 4), (24, 1, 17), True, 8, 2.5)
M.bone("fin_r", (8, 10, zs(1) + 2), rz(8), parent="seg1")
fin("fin_r", "fin_r", (8, 10, zs(1) - 4), (24, 1, 17), False, 8, 2.5)
M.bone("fin2_l", (-6, 9, zs(5) + 2), rz(-5), parent="seg5")
fin("fin2_l", "fin2_l", (-18, 9, zs(5)), (12, 1, 10), True, 4, 1.5)
M.bone("fin2_r", (6, 9, zs(5) + 2), rz(5), parent="seg5")
fin("fin2_r", "fin2_r", (6, 9, zs(5)), (12, 1, 10), False, 4, 1.5)

# 꼬리지느러미: 뒤로 젖혀진 초승달 두 장 + 가운데 가시
TZ = zs(N)


def fluke(left, flip):
    def fn(x, y, w, h):
        r = (w - 1 - x) / (w - 1) if left else x / (w - 1)
        yy = h - 1 - y if flip else y
        lead = round(r * 7)
        trail = min(h - 1, round(3 + r * 8.5))
        if yy < lead or yy > trail:
            return CLEAR
        if yy == lead:
            return "mem_edge"
        return "violet" if abs(yy - (lead + trail) / 2) < 0.6 else "mem"
    return fn


M.bone("tail", (0, CY, TZ), parent=SEG[-1])
M.cube("tail", "fluke_l", (-12, CY, TZ - 2), (11, 1, 11),
       {"*": solid(CLEAR), "up": fluke(True, False), "down": fluke(True, True)})
M.cube("tail", "fluke_r", (1, CY, TZ - 2), (11, 1, 11),
       {"*": solid(CLEAR), "up": fluke(False, False), "down": fluke(False, True)})
M.cube("tail", "tail_spike", (-1, CY - 1, TZ), (2, 2, 5), {"*": solid("spine"), "up": solid("spine_tip")})
M.cube("tail", "tail_tip", (-0.5, CY - 0.5, TZ + 5), (1, 1, 3), {"*": solid("spine_tip")})

# 히트박스: 머리, 앞 몸통, 가운데, 꼬리 쪽
M.hitbox("b_head", "hi_head", (-9, 2, HZ - 22), (18, 16, 18))
M.hitbox("b_front", "seg1", (-9, 1, zs(1) - 3), (18, 16, 18))
M.hitbox("b_mid", "seg4", (-8, 2, zs(4) - 2), (16, 14, 16))
M.hitbox("b_tail", "seg7", (-6, 3, zs(7)), (12, 12, 12))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    return rz(a * side)


def swim(L, yaw, pitch, fin_amp, steps=12, phase=0.1, extra=None):
    """물결 헤엄: 머리 쪽에서 꼬리 쪽으로 파도가 지나간다. 꼬리로 갈수록 크게."""
    tr = {}
    for i in range(N):
        g = 0.55 + 0.45 * i / (N - 1)
        tr[(SEG[i], "rotation")] = wave(
            L, (lambda g, sh: lambda p: (pitch * g * S(p, sh + 0.25), yaw * g * S(p, sh), 0))(g, i * phase), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: (-pitch * 0.5 * S(p, 0.25), -yaw * 0.6 * S(p, 0), 0), steps)
    tr[("tail", "rotation")] = wave(L, lambda p: (pitch * 1.5 * S(p, 1.25), yaw * 1.2 * S(p, 1.0), 0), steps)
    for s, side in (("l", -1), ("r", 1)):
        tr[(f"fin_{s}", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, fin_amp * S(p, 0.1)))(side), steps)
        tr[(f"fin2_{s}", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, fin_amp * 0.6 * S(p, 0.5)))(side), steps)
        tr[(f"tendril_{s}1", "rotation")] = wave(L, lambda p: rx(-8 - 6 * S(p, 0.3)), steps)
        tr[(f"tendril_{s}2", "rotation")] = wave(L, lambda p: rx(-6 * S(p, 0.5)), steps)
    tr.update(extra or {})
    return tr


L = 4.0
M.anim("idle", L, "loop", swim(L, 3, 2.5, 8, extra={
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25)), 12),
    ("jaw", "rotation"): wave(L, lambda p: rx(-2 - 2 * S(p, 0.2)), 12),
}), "catmullrom")

L = 2.0
M.anim("walk", L, "loop", swim(L, 7, 3, 18, extra={
    ("root", "position"): wave(L, lambda p: py(1 * S(p, 0.25)), 12),
}), "catmullrom")

L = 1.0
M.anim("run", L, "loop", swim(L, 10, 4, 24, steps=10, extra={
    ("fin_l", "rotation"): wave(L, lambda p: (0, 25, -24 * S(p, 0.1)), 10),
    ("fin_r", "rotation"): wave(L, lambda p: (0, -25, 24 * S(p, 0.1)), 10),
}), "catmullrom")

# attack: 고개를 들며 입을 쩍 벌렸다가 0.35초에 덥석
T = [0, 0.2, 0.35, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-6), rx(-3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, Z]),
    ("seg0", "rotation"): keys(T, [Z, rx(6), rx(-4), rx(-2), Z]),
    ("root", "position"): keys(T, [Z, (0, 0, 2), (0, 0, -7), (0, 0, -6), Z]),
})

# breath: 고개를 쳐들고 입을 벌린 채 좌우로 훑으며 공허의 숨결 (0.7~2.0초)
T = [0, 0.4, 0.7, 1.15, 1.6, 2.0, 2.4]
M.anim("breath", 2.4, "once", {
    ("seg0", "rotation"): keys(T, [Z, rx(14), rx(-4), rx(-4), rx(-4), rx(2), Z]),
    ("seg1", "rotation"): keys(T, [Z, rx(8), rx(-2), rx(-2), rx(-2), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(22), (4, 22, 0), (4, 0, 0), (4, -22, 0), rx(8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-14), rx(-42), rx(-42), rx(-42), rx(-18), Z]),
    ("fin_l", "rotation"): keys(T, [Z, lift(-1, 25), lift(-1, 30), lift(-1, 30), lift(-1, 30), lift(-1, 10), Z]),
    ("fin_r", "rotation"): keys(T, [Z, lift(1, 25), lift(1, 30), lift(1, 30), lift(1, 30), lift(1, 10), Z]),
}, "catmullrom")

# dive: 몸을 S자로 움츠렸다가 0.7초에 앞으로 쏘아 들이받는다
T = [0, 0.4, 0.7, 0.9, 1.4]
DIVE = {("root", "position"): keys(T, [Z, (0, 2, 6), (0, -2, -20), (0, -1, -18), Z]),
        ("hi_head", "rotation"): keys(T, [Z, rx(-12), rx(6), rx(4), Z]),
        ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-34), rx(-10), Z]),
        ("fin_l", "rotation"): keys(T, [Z, lift(-1, 30), (0, 35, 0), (0, 30, 0), Z]),
        ("fin_r", "rotation"): keys(T, [Z, lift(1, 30), (0, -35, 0), (0, -30, 0), Z])}
for i in range(N):
    a = 16 if i % 2 == 0 else -16
    DIVE[(SEG[i], "rotation")] = keys(T, [Z, rx(a * (0.6 if i < 3 else 1)), rx(-a * 0.15), Z, Z])
M.anim("dive", 1.4, "once", DIVE)

# tailsweep: 몸을 옆으로 감았다가 0.8초에 꼬리를 크게 휘둘러 쓸어 버린다
T = [0, 0.5, 0.8, 1.0, 1.6]
SWEEP = {("tail", "rotation"): keys(T, [Z, ry(25), ry(-35), ry(-15), Z]),
         ("hi_head", "rotation"): keys(T, [Z, ry(15), ry(-10), ry(-5), Z])}
for i in range(N):
    if i < 3:
        SWEEP[(SEG[i], "rotation")] = keys(T, [Z, ry(-6), ry(6), ry(3), Z])
    else:
        SWEEP[(SEG[i], "rotation")] = keys(T, [Z, ry(13), ry(-17), ry(-8), Z])
M.anim("tailsweep", 1.6, "once", SWEEP, "catmullrom")

# roar: 앞몸을 세우고 지느러미를 활짝 펴며 포효 (0.8초), 머리를 부르르 떤다
T = [0, 0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4]
M.anim("roar", 2.4, "once", {
    ("seg0", "rotation"): keys(T, [Z, rx(24), rx(30), rx(30), rx(30), rx(30), rx(28), rx(10), Z]),
    ("seg1", "rotation"): keys(T, [Z, rx(12), rx(14), rx(14), rx(14), rx(14), rx(12), rx(4), Z]),
    ("seg2", "rotation"): keys(T, [Z, rx(4), rx(6), rx(6), rx(6), rx(6), rx(5), rx(2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), (-12, 0, 6), (-12, 0, -6), (-12, 0, 6), (-12, 0, -6), rx(-8), rx(4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-12), rx(-48), rx(-46), rx(-48), rx(-46), rx(-40), rx(-10), Z]),
    ("fin_l", "rotation"): keys(T, [Z, lift(-1, 35), lift(-1, 48), lift(-1, 45), lift(-1, 48), lift(-1, 45), lift(-1, 40), lift(-1, 10), Z]),
    ("fin_r", "rotation"): keys(T, [Z, lift(1, 35), lift(1, 48), lift(1, 45), lift(1, 48), lift(1, 45), lift(1, 40), lift(1, 10), Z]),
    ("tendril_l1", "rotation"): keys(T, [Z, rx(-15), rx(-35), rx(-30), rx(-35), rx(-30), rx(-25), rx(-5), Z]),
    ("tendril_r1", "rotation"): keys(T, [Z, rx(-15), rx(-35), rx(-30), rx(-35), rx(-30), rx(-25), rx(-5), Z]),
}, "catmullrom")

# coil: 평화로울 때 몸을 둥글게 말았다가 푼다
T = [0, 1.2, 2.5, 3.8, 5.0]
COIL = {("hi_head", "rotation"): keys(T, [Z, (6, -20, 0), (10, -10, 0), (6, -20, 0), Z]),
        ("tail", "rotation"): keys(T, [Z, ry(25), ry(30), ry(25), Z]),
        ("jaw", "rotation"): keys(T, [Z, rx(-4), rx(-8), rx(-4), Z])}
for i in range(N):
    COIL[(SEG[i], "rotation")] = keys(T, [Z, ry(30), (2, 33, 0), ry(30), Z])
M.anim("coil", 5.0, "once", COIL, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("seg0", "rotation"): keys(T, [Z, rz(-8), rz(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-3), Z]),
    ("seg5", "rotation"): keys(T, [Z, ry(10), ry(-4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-18), Z, Z]),
})

# appear: 아래 공허에서 머리부터 솟아오르며 몸을 편다
T = [0, 0.5, 1.0, 1.5, 2.0]
APPEAR = {("root", "position"): keys(T, [py(-60), py(-34), py(-12), py(-2), Z]),
          ("root", "rotation"): keys(T, [rx(70), rx(55), rx(30), rx(8), Z]),
          ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-30), rx(-10), Z]),
          ("fin_l", "rotation"): keys(T, [lift(-1, -30), lift(-1, -10), lift(-1, 30), lift(-1, 10), Z]),
          ("fin_r", "rotation"): keys(T, [lift(1, -30), lift(1, -10), lift(1, 30), lift(1, 10), Z])}
for i in range(N):
    a = 10 if i % 2 else -10
    APPEAR[(SEG[i], "rotation")] = keys(T, [ry(a), ry(-a), ry(a * 0.6), ry(-a * 0.2), Z])
M.anim("appear", 2.0, "once", APPEAR, "catmullrom")

# death: 힘이 빠져 옆으로 쓰러지고 몸이 S자로 늘어진다 (마지막 자세 유지)
T = [0, 0.3, 1.0, 1.8, 2.5]
DEATH = {("root", "rotation"): keys(T, [Z, rz(15), rz(55), rz(88), rz(90)]),
         ("root", "position"): keys(T, [Z, py(2), py(-2), py(-6), py(-6)]),
         ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(-5), rx(-12), rx(-12)]),
         ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-25), rx(-20), rx(-20)]),
         ("fin_l", "rotation"): keys(T, [Z, lift(-1, 30), lift(-1, -10), lift(-1, -20), lift(-1, -20)]),
         ("fin_r", "rotation"): keys(T, [Z, lift(1, 30), lift(1, -10), lift(1, -20), lift(1, -20)])}
for i in range(N):
    a = 14 * math.sin(i * 0.9 + 0.5)
    DEATH[(SEG[i], "rotation")] = keys(T, [Z, ry(-a * 0.5), ry(a * 0.6), ry(a), ry(a)])
M.anim("death", 2.5, "hold", DEATH)

M.save(OUT, visible_box=(9, 4, 1))
