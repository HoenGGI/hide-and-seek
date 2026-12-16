"""들소 모델 생성: python3 mythicmobs-tools/bison.py
결과: mythicmobs-bison/bison.bbmodel, bison.png
앞쪽(머리, 어깨 혹, 앞다리)은 덥수룩한 짙은 털, 뒤쪽은 짧은 밝은 털.
낮게 늘어진 큰 머리, 위로 휜 짧은 검은 뿔, 턱수염.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-bison")

M = Model("bison", (128, 128), {
    "wool_hi":   (104, 72, 46),
    "wool":      (84, 56, 36),
    "wool_mid":  (72, 47, 30),
    "wool_lo":   (58, 37, 24),
    "wool_deep": (44, 28, 18),
    "coat_hi":   (150, 108, 70),
    "coat":      (132, 94, 60),
    "coat_mid":  (116, 82, 52),
    "coat_lo":   (98, 69, 43),
    "skin":      (54, 46, 43),
    "skin_d":    (36, 30, 29),
    "horn":      (42, 39, 37),
    "horn_hi":   (86, 80, 72),
    "hoof":      (34, 30, 28),
    "eye":       (18, 14, 12),
    "eye_hi":    (220, 220, 220),
    "clear":     (0, 0, 0, 0),
}, seed=31)


# ---------------------------------------------------------------- 칠하기 규칙
def wool(x, y, w, h):
    """덥수룩한 앞쪽 털: 세로 털결 + 윗줄 밝게 + 아랫줄 어둡게."""
    if y == 0 and h > 2:
        return "wool_hi"
    if y == h - 1 and h > 2:
        return "wool_lo"
    return "wool_mid" if (x + y // 3) % 3 == 0 else "wool"


def wool_top(x, y, w, h):
    return "wool" if (x + y) % 3 == 0 else "wool_hi"


def wool_under(x, y, w, h):
    return "wool_lo"


def ragged(x, y, w, h):
    """아래로 늘어진 털: 맨 아래 줄은 들쭉날쭉 (투명 = 빈칸)."""
    if y == h - 1 and x % 2 == 1:
        return "clear"
    if y >= h - 2:
        return "wool_deep"
    return "wool_lo" if (x + y) % 3 == 0 else "wool_mid"


def coat(x, y, w, h):
    """뒤쪽 짧은 털."""
    if y == 0 and h > 2:
        return "coat_hi"
    if y == h - 1 and h > 2:
        return "coat_lo"
    return "coat_mid" if (x + y // 3) % 5 == 0 else "coat"


def coat_top(x, y, w, h):
    return "coat" if (x + y) % 4 == 0 else "coat_hi"


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y in (5, 6) and xx in (1, 2):                  # 2x2 눈 + 하이라이트
            return "eye_hi" if (y == 5 and xx == 2) else "eye"
        return wool(x, y, w, h)
    return fn


def muzzle_front(x, y, w, h):
    if y == 2 and x in (1, w - 2):
        return "skin_d"                                    # 콧구멍
    if y == h - 2:
        return "skin_d"                                    # 입
    return "skin"


def skin(x, y, w, h):
    return "skin_d" if y == h - 1 else "skin"


def horn(x, y, w, h):
    return "horn_hi" if y == 0 else "horn"


def leg(fur):
    def fn(x, y, w, h):
        if y >= h - 2:
            return "hoof"
        return fur(x, y, w, h)
    return fn


def leg_front(fur):
    def fn(x, y, w, h):
        if y >= h - 2:
            return "skin_d" if x == w // 2 else "hoof"   # 갈라진 발굽
        return fur(x, y, w, h)
    return fn


WOOL = {"*": wool, "up": wool_top, "down": wool_under}
COAT = {"*": coat, "up": coat_top, "down": lambda *a: "coat_lo"}

# ---------------------------------------------------------------- 모델
M.bone("root", (-8, 0, 0))                          # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 20, 0), parent="root")
M.cube("body", "chest", (-8, 10, -13), (16, 19, 13), WOOL)              # 덥수룩한 앞몸
M.cube("body", "hump", (-6, 29, -12), (12, 4, 10), WOOL)               # 어깨 혹
M.cube("body", "mane", (-8.5, 7, -13), (17, 3, 12),                     # 가슴 아래 늘어진 털
       {"*": ragged, "up": wool_under, "down": wool_under})
M.cube("body", "rear", (-6.5, 12, 0), (13, 14, 14), COAT)              # 짧은 털 뒷몸

M.bone("hi_head", (0, 22, -13), parent="body")
M.cube("hi_head", "head", (-5, 11, -22), (10, 13, 10),
       {**WOOL, "west": head_side(True), "east": head_side(False)})
M.cube("hi_head", "muzzle", (-3.5, 11, -25), (7, 7, 3), {"*": skin, "north": muzzle_front})
M.cube("hi_head", "brow", (-5.5, 21, -23), (11, 4, 6), WOOL)           # 이마 위 덥수룩한 털
M.cube("hi_head", "beard", (-2.5, 6, -21), (5, 5, 5),                   # 턱수염
       {"*": ragged, "up": wool_under, "down": wool_under})
for s, bx, ux in (("l", -8, -9), ("r", 5, 7)):
    M.bone(f"horn_{s}", (bx + 1.5, 21, -18), parent="hi_head")
    M.cube(f"horn_{s}", f"horn_{s}", (bx, 20, -19), (3, 2, 2), {"*": horn})     # 옆으로
    M.cube(f"horn_{s}", f"horn_{s}2", (ux, 21, -19), (2, 4, 2), {"*": horn})   # 위로

M.bone("tail", (0, 24, 14), rx(-10), parent="body")
M.cube("tail", "tail", (-0.5, 15, 14), (1, 9, 1), {"*": coat})
M.cube("tail", "tail_tuft", (-1, 11, 13.5), (2, 4, 2), {"*": lambda *a: "wool_deep"})

# 다리: 앞다리는 굵고 위쪽에 털 덮개, 뒷다리는 가늘고 밝다 (왼쪽 = -X)
for name, cx, cz in (("leg_fl", -4.5, -7), ("leg_fr", 4.5, -7)):
    M.bone(name, (cx, 12, cz), parent="root")
    M.cube(name, name, (cx - 2.5, 0, cz - 2.5), (5, 12, 5),
           {"*": leg(wool), "north": leg_front(wool), "down": lambda *a: "hoof"})
    M.cube(name, name + "_fur", (cx - 3, 6, cz - 3), (6, 7, 6),
           {"*": ragged, "up": wool_under, "down": wool_under})
for name, cx, cz in (("leg_bl", -3.5, 9), ("leg_br", 3.5, 9)):
    M.bone(name, (cx, 13, cz), parent="root")
    M.cube(name, name, (cx - 2, 0, cz - 2), (4, 13, 4),
           {"*": leg(coat), "north": leg_front(coat), "down": lambda *a: "hoof"})

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-11, 0, -10), (22, 33, 22))
M.hitbox("b_head", "hi_head", (-6, 6, -26), (12, 19, 12))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def gait(L, amp, bob, extra, gallop=False):
    """walk: 대각선 다리끼리 같이. gallop: 앞다리끼리, 뒷다리끼리 같이 (껑충)."""
    back = 0.5 if gallop else 0.0
    tr = {
        ("leg_fl", "rotation"): wave(L, lambda p: rx(amp * S(p))),
        ("leg_fr", "rotation"): wave(L, lambda p: rx(amp * S(p, 0.1 if gallop else 0.5))),
        ("leg_bl", "rotation"): wave(L, lambda p: rx(amp * S(p, back + (0 if gallop else 0.5)))),
        ("leg_br", "rotation"): wave(L, lambda p: rx(amp * S(p, back + 0.1 if gallop else 0))),
        ("body", "position"): wave(L, lambda p: py(bob * S(p, 0.25, 1 if gallop else 2))),
        ("tail", "rotation"): wave(L, lambda p: rz(12 * S(p))),
    }
    tr.update(extra)
    return tr


# idle: 숨쉬기, 꼬리로 파리 쫓기, 가끔 고개 흔들기
L = 3.2
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p))),
    ("hi_head", "rotation"): keys([0, 1.6, 1.8, 2.0, 2.2, 3.2],
                                  [Z, Z, (0, 0, 8), (0, 0, -8), Z, Z]),
    ("tail", "rotation"): keys([0, 0.4, 0.7, 1.0, 2.2, 2.5, 3.2],
                               [Z, rz(25), rz(-20), Z, Z, rz(20), Z]),
}, "catmullrom")

# walk: 묵직하게 걷기, 머리를 낮게 끄덕
L = 1.4
M.anim("walk", L, "loop", gait(L, 22, 0.5, {
    ("hi_head", "rotation"): wave(L, lambda p: rx(-3 + 4 * S(p, 0.1, 2))),
    ("body", "rotation"): wave(L, lambda p: rz(2 * S(p))),
}), "catmullrom")

# run: 껑충껑충 달리기
L = 0.7
M.anim("run", L, "loop", gait(L, 35, 1.4, {
    ("body", "rotation"): wave(L, lambda p: rx(4 * S(p, 0.25))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-8 + 5 * S(p, 0.4))),
    ("tail", "rotation"): wave(L, lambda p: (-30, 0, 10 * S(p))),
}, gallop=True), "catmullrom")

# charge: 고개를 푹 숙여 뿔을 앞세우고 돌진
L = 0.6
M.anim("charge", L, "loop", gait(L, 40, 1.6, {
    ("body", "rotation"): wave(L, lambda p: rx(-4 + 4 * S(p, 0.25))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-28 + 3 * S(p, 0.4))),
    ("tail", "rotation"): wave(L, lambda p: (-50, 0, 8 * S(p))),
}, gallop=True), "catmullrom")

# attack: 고개를 숙였다가 0.45초에 위로 확 들이받아 띄우기
T = [0, 0.3, 0.45, 0.6, 1.0]
M.anim("attack", 1.0, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-30), rx(22), rx(18), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-5), rx(6), rx(4), Z]),
    ("body", "position"): keys(T, [Z, py(-1), py(1), py(0.5), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(10), rx(-8), rx(-5), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(10), rx(-8), rx(-5), Z]),
})

# paw: 앞발로 땅을 긁으며 경고 (돌진 전)
T = [0, 0.2, 0.45, 0.65, 0.9, 1.1, 1.6]
M.anim("paw", 1.6, "once", {
    ("leg_fl", "rotation"): keys(T, [Z, rx(35), rx(-25), rx(35), rx(-25), rx(10), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(3), Z, py(3), Z, py(1), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-18), (-20, 0, 6), (-20, 0, -6), (-20, 0, 6), rx(-15), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-3), rx(-3), rx(-3), rx(-3), rx(-2), Z]),
    ("tail", "rotation"): keys(T, [Z, rz(25), rz(-25), rz(25), rz(-25), rz(15), Z]),
})

# graze: 고개를 숙여 풀 뜯기
T = [0, 0.5, 0.9, 1.3, 1.7, 2.1, 2.6, 3.0]
M.anim("graze", 3.0, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-40), rx(-44), rx(-38), rx(-44), rx(-38), rx(-30), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-3), rx(-3), rx(-3), rx(-3), rx(-3), rx(-2), Z]),
    ("tail", "rotation"): keys(T, [Z, rz(15), rz(-15), rz(15), Z, rz(-15), Z, Z]),
}, "catmullrom")

# wallow: 옆으로 누워 등을 땅에 비비며 흙 목욕
T = [0, 0.6, 1.0, 1.3, 1.6, 1.9, 2.2, 2.8, 3.4]
FOLD = rx(-70)
M.anim("wallow", 3.4, "once", {
    ("root", "rotation"): keys(T, [Z, rz(15), rz(95), rz(115), rz(90), rz(115), rz(90), rz(20), Z]),
    ("root", "position"): keys(T, [Z, py(-2), py(-1), py(-1), py(-1), py(-1), py(-1), py(-2), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, FOLD, rx(20), rx(-30), rx(20), rx(-30), rx(10), FOLD, Z]),
    ("leg_fr", "rotation"): keys(T, [Z, FOLD, rx(-20), rx(30), rx(-20), rx(30), rx(-10), FOLD, Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(60), rx(-20), rx(30), rx(-20), rx(30), Z, rx(60), Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(60), rx(20), rx(-30), rx(20), rx(-30), Z, rx(60), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), (0, 0, -20), (0, 0, -30), (0, 0, -20), (0, 0, -30),
                                      (0, 0, -20), rx(-10), Z]),
})

# hurt: 움찔
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-5), rz(2), Z]),
    ("body", "position"): keys(T, [Z, py(1), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-40), rx(-10), Z]),
})

# appear: 나타나서 몸을 부르르 털기
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95, 1.1, 1.6]
M.anim("appear", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, Z, rz(8), rz(-8), rz(8), rz(-6), rz(4), Z, Z]),
    ("body", "position"): keys(T, [py(-2), py(-2), Z, Z, Z, Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-12), rz(12), rz(-12), rz(8), rz(-5), Z, Z]),
    ("tail", "rotation"): keys(T, [Z, Z, rz(25), rz(-25), rz(25), rz(-15), rz(10), Z, Z]),
})

# death: 무릎을 꿇고 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 0.7, 1.2, 1.4, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-3), rz(-3), rz(90), rz(84), rz(88), rz(88)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-40), rx(-50), rx(-14), rx(-14), rx(-14), rx(-14)]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-40), rx(-50), rx(-14), rx(-14), rx(-14), rx(-14)]),
    ("body", "position"): keys(T, [Z, py(-3), py(-4), Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(-15), rx(-5), rx(-12), rx(-14), rx(-14)]),
    ("leg_bl", "rotation"): keys(T, [Z, Z, Z, rx(14), rx(14), rx(14), rx(14)]),
    ("tail", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(10), rx(15), rx(15), rx(15)]),
})

M.save(OUT, visible_box=(2, 2.5, 1))
