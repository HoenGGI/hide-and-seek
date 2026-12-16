"""바다사자 모델 생성: python3 mythicmobs-tools/sealion.py
결과: mythicmobs-sealion/sealion.bbmodel, sealion.png
매끈한 갈색 몸, 앞지느러미로 가슴을 세우고 고개를 든 자세, 작은 귀, 큰 까만 눈, 수염.
땅에서는 앞지느러미로 뒤뚱뒤뚱 걷고, 물속에서는 몸을 눕혀 앞지느러미로 날듯이 헤엄친다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-sealion")

M = Model("sealion", (128, 64), {
    "hi":      (138, 102, 72),
    "skin":    (114, 84, 59),
    "mid":     (100, 73, 51),
    "dark":    (80, 58, 41),
    "belly":   (156, 122, 88),
    "flipper": (62, 46, 34),
    "nose":    (36, 28, 24),
    "whisker": (170, 138, 104),
    "eye":     (16, 14, 14),
    "eye_hi":  (230, 230, 230),
    "mouth":   (168, 84, 84),
    "tooth":   (236, 232, 220),
}, seed=101)


# ---------------------------------------------------------------- 칠하기 규칙
def skin(x, y, w, h):
    if y == 0 and h > 2:
        return "hi"
    if y == h - 1 and h > 2:
        return "dark"
    return "skin"


def side(belly_rows=2):
    def fn(x, y, w, h):
        if y >= h - belly_rows:
            return "belly"
        return skin(x, y, w, h)
    return fn


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y in (1, 2) and xx in (1, 2):                  # 큰 2x2 눈 + 하이라이트
            return "eye_hi" if (y == 1 and xx == 2) else "eye"
        return skin(x, y, w, h)
    return fn


def snout_side(x, y, w, h):
    if y == 1 and x == 1:
        return "whisker"                                   # 수염 점
    return "mid"


def snout_front(x, y, w, h):
    if y == 0 and x == w // 2:
        return "nose"                                      # 까만 코
    if y == 1 and x in (0, w - 1):
        return "whisker"
    return "mid"


def jaw_front(x, y, w, h):
    return "belly"


def flipper(x, y, w, h):
    return "flipper"


def solid(c):
    return lambda *a: c


SKIN = {"*": side(), "up": skin, "down": solid("belly")}
FLIP = {"*": flipper, "up": solid("dark"), "down": flipper}

# ---------------------------------------------------------------- 모델
M.bone("root", (-4, 0, 0))                          # 옆으로 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 3, 0), parent="root")
M.cube("body", "rear", (-4, 0, -1), (8, 6, 10), SKIN)
M.cube("body", "hips", (-3, 0, 9), (6, 4, 4), SKIN)

M.bone("chest", (0, 3, -1), rx(35), parent="body")  # 가슴을 세운다
M.cube("chest", "chest", (-4.5, 0, -9), (9, 8, 8), SKIN)
M.bone("neck", (0, 6, -8), rx(25), parent="chest")
M.cube("neck", "neck", (-3, 4, -13), (6, 6, 6), SKIN)

M.bone("hi_head", (0, 9, -12), rx(-60), parent="neck")  # 위의 기울기를 상쇄해 머리는 수평
M.cube("hi_head", "head", (-2.5, 7, -17), (5, 5, 5),
       {"*": skin, "west": head_side(True), "east": head_side(False), "down": solid("belly")})
M.cube("hi_head", "snout", (-1.5, 7, -20), (3, 3, 3),
       {"*": snout_side, "north": snout_front, "up": solid("mid"), "down": solid("belly")})
M.cube("hi_head", "ear_l", (-3, 11, -14), (1, 1, 1), {"*": solid("dark")})
M.cube("hi_head", "ear_r", (2, 11, -14), (1, 1, 1), {"*": solid("dark")})
M.bone("jaw", (0, 7, -15), parent="hi_head")
M.cube("jaw", "jaw", (-1.5, 6, -20), (3, 1, 5), {"*": solid("belly"), "north": jaw_front,
                                                 "up": solid("mouth")})

# 앞지느러미: 몸 옆으로 펼쳐 땅을 짚는다 (왼쪽 = -X)
M.bone("flip_l", (-4, 1, -4), ry(-20), parent="body")
M.cube("flip_l", "flip_l", (-10, 0, -6), (6, 1, 4), FLIP)
M.bone("flip_r", (4, 1, -4), ry(20), parent="body")
M.cube("flip_r", "flip_r", (4, 0, -6), (6, 1, 4), FLIP)

# 뒷지느러미: 꼬리 쪽으로 뻗어 바깥으로 벌린다
M.bone("hflip_l", (-1.5, 1, 13), ry(-20), parent="body")
M.cube("hflip_l", "hflip_l", (-3, 0, 13), (3, 1, 5), FLIP)
M.bone("hflip_r", (1.5, 1, 13), ry(20), parent="body")
M.cube("hflip_r", "hflip_r", (0, 0, 13), (3, 1, 5), FLIP)

# 히트박스: 몸통 + 머리
M.hitbox("b_body", "body", (-6, 0, -6), (12, 10, 12))
M.hitbox("b_head", "hi_head", (-3.5, 5, -21), (7, 8, 7))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    return rz(a * side)


FLAT = {"chest": rx(-35), "neck": rx(-25), "hi_head": rx(60)}    # 물속: 몸을 일자로 눕힌다


def flat_track(L, extra_head=None, steps=8):
    tr = {(n, "rotation"): wave(L, lambda p, v=v: v, 2) for n, v in FLAT.items()}
    return tr


# idle: 가슴을 세우고 숨쉬며 고개를 이리저리
L = 3.2
M.anim("idle", L, "loop", {
    ("chest", "rotation"): wave(L, lambda p: rx(2 * S(p))),
    ("hi_head", "rotation"): keys([0, 0.8, 1.1, 1.9, 2.2, 3.2],
                                  [Z, Z, (-10, 20, 0), (-10, 20, 0), (5, -15, 0), Z]),
    ("hflip_l", "rotation"): wave(L, lambda p: rx(-5 * S(p, 0, 2))),
    ("hflip_r", "rotation"): wave(L, lambda p: rx(-5 * S(p, 0.5, 2))),
}, "catmullrom")

# walk: 앞지느러미로 번갈아 짚으며 뒤뚱뒤뚱
L = 0.9
M.anim("walk", L, "loop", {
    ("chest", "rotation"): wave(L, lambda p: (4 * S(p, 0, 2), 0, 5 * S(p)), 12),
    ("body", "position"): wave(L, lambda p: py(0.6 * S(p, 0.25, 2)), 12),
    ("body", "rotation"): wave(L, lambda p: ry(5 * S(p)), 12),
    ("flip_l", "rotation"): wave(L, lambda p: (25 * S(p), 0, 0), 12),
    ("flip_r", "rotation"): wave(L, lambda p: (-25 * S(p), 0, 0), 12),
    ("hflip_l", "rotation"): wave(L, lambda p: rx(-15 * S(p, 0.5)), 12),
    ("hflip_r", "rotation"): wave(L, lambda p: rx(15 * S(p, 0.5)), 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-3 * S(p, 0.1, 2)), 12),
}, "catmullrom")

# run: 빠르게 뒤뚱뒤뚱
L = 0.5
M.anim("run", L, "loop", {
    ("chest", "rotation"): wave(L, lambda p: (6 * S(p, 0, 2), 0, 6 * S(p)), 12),
    ("body", "position"): wave(L, lambda p: py(1.0 * S(p, 0.25, 2)), 12),
    ("flip_l", "rotation"): wave(L, lambda p: (35 * S(p), 0, 0), 12),
    ("flip_r", "rotation"): wave(L, lambda p: (-35 * S(p), 0, 0), 12),
    ("hflip_l", "rotation"): wave(L, lambda p: rx(-20 * S(p, 0.5)), 12),
    ("hflip_r", "rotation"): wave(L, lambda p: rx(20 * S(p, 0.5)), 12),
}, "catmullrom")

# float: 물에 누워 둥실, 고개만 살짝 들고 지느러미 살랑
L = 3.0
M.anim("float", L, "loop", {
    **flat_track(L),
    ("hi_head", "rotation"): wave(L, lambda p: (55 + 3 * S(p), 10 * S(p, 0.2), 0)),
    ("body", "position"): wave(L, lambda p: py(0.5 * S(p))),
    ("body", "rotation"): wave(L, lambda p: rz(4 * S(p, 0.25))),
    ("flip_l", "rotation"): wave(L, lambda p: (0, -20, -10 + 8 * S(p))),
    ("flip_r", "rotation"): wave(L, lambda p: (0, 20, 10 - 8 * S(p))),
}, "catmullrom")

# swim: 몸을 눕히고 앞지느러미를 날개처럼 퍼덕이며 헤엄
L = 1.0
M.anim("swim", L, "loop", {
    **flat_track(L),
    ("body", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.25)), 12),
    ("flip_l", "rotation"): wave(L, lambda p: (0, -20, 35 * S(p)), 12),
    ("flip_r", "rotation"): wave(L, lambda p: (0, 20, -35 * S(p)), 12),
    ("hflip_l", "rotation"): wave(L, lambda p: rx(20 * S(p, 0.3)), 12),
    ("hflip_r", "rotation"): wave(L, lambda p: rx(20 * S(p, 0.3)), 12),
}, "catmullrom")

# attack: 목을 쭉 빼서 0.3초에 덥석
T = [0, 0.15, 0.3, 0.45, 0.7]
M.anim("attack", 0.7, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(10), rx(-30), rx(-25), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(20), rx(18), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, Z]),
    ("chest", "rotation"): keys(T, [Z, rx(5), rx(-10), rx(-8), Z]),
})

# bark: 고개를 쳐들고 "웍! 웍! 웍!"
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95, 1.4]
M.anim("bark", 1.4, "once", {
    ("chest", "rotation"): keys(T, [Z, rx(8), rx(10), rx(8), rx(10), rx(8), rx(10), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(18), rx(15), rx(18), rx(15), rx(18), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(20), rx(15), rx(20), rx(15), rx(20), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), Z, rx(-35), Z, rx(-35), Z, Z]),
})

# clap: 가슴을 세우고 앞지느러미로 짝짝짝
T = [0, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.5]
OPEN_L, SHUT_L = (0, -50, -50), (0, -75, -70)       # 앞으로 모으며 들어 올린다
OPEN_R, SHUT_R = (0, 50, 50), (0, 75, 70)
M.anim("clap", 1.5, "once", {
    ("chest", "rotation"): keys(T, [Z, rx(15)] + [rx(15)] * 5 + [Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10)] + [rx(-10)] * 5 + [Z]),
    ("flip_l", "rotation"): keys(T, [Z, OPEN_L, SHUT_L, OPEN_L, SHUT_L, OPEN_L, SHUT_L, Z]),
    ("flip_r", "rotation"): keys(T, [Z, OPEN_R, SHUT_R, OPEN_R, SHUT_R, OPEN_R, SHUT_R, Z]),
    ("flip_l", "position"): keys(T, [Z] + [py(5)] * 6 + [Z]),
    ("flip_r", "position"): keys(T, [Z] + [py(5)] * 6 + [Z]),
})

# bask: 엎드렸다가 옆으로 누워 지느러미를 흔들며 볕 쬐기
T = [0, 0.6, 1.2, 1.6, 2.0, 2.4, 3.0, 3.6]
M.anim("bask", 3.6, "once", {
    **{(n, "rotation"): keys(T, [Z] + [v] * 6 + [Z]) for n, v in FLAT.items() if n != "hi_head"},
    ("hi_head", "rotation"): keys(T, [Z, rx(50), (50, 0, -20), (50, 0, -20), (50, 0, -20), (50, 0, -20), rx(50), Z]),
    ("root", "rotation"): keys(T, [Z, Z, rz(70), rz(75), rz(70), rz(75), Z, Z]),
    ("flip_r", "rotation"): keys(T, [Z, Z, lift(1, 40), lift(1, 70), lift(1, 40), lift(1, 70), Z, Z]),
})

# hurt: 움찔하며 입을 벌림
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("chest", "rotation"): keys(T, [Z, (8, 0, -8), rz(3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), Z, Z]),
})

# appear: 몸을 부르르 털어 물기를 털어낸다
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0, 1.4]
M.anim("appear", 1.4, "once", {
    ("chest", "rotation"): keys(T, [Z, Z, rz(10), rz(-10), rz(10), rz(-6), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-15), rz(15), rz(-15), rz(10), Z, Z]),
    ("body", "rotation"): keys(T, [Z, Z, rz(-4), rz(4), rz(-4), rz(2), Z, Z]),
})

# death: 옆으로 쓰러져 늘어짐 (마지막 자세 유지)
T = [0, 0.3, 0.9, 1.1, 1.4]
M.anim("death", 1.4, "hold", {
    **{(n, "rotation"): keys(T, [Z, Z, v, v, v]) for n, v in FLAT.items() if n != "hi_head"},
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(55), rx(50), rx(50)]),
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-25), rx(-15), rx(-15), rx(-15)]),
})

M.save(OUT, visible_box=(1, 1, 1))
