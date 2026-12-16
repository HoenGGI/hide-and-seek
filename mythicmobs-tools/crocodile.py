"""악어 모델 생성: python3 mythicmobs-tools/crocodile.py
결과: mythicmobs-crocodile/crocodile.bbmodel, crocodile.png
납작하고 긴 몸, 옆으로 벌어진 짧은 다리, 등과 꼬리에 돌기.
땅에서는 몸을 S자로 흔들며 기고, 물에서는 다리를 붙이고 꼬리로 헤엄친다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-crocodile")

M = Model("crocodile", (128, 128), {
    "hi":       (96, 116, 60),
    "top":      (76, 94, 48),
    "scale":    (62, 78, 39),
    "shade":    (52, 65, 33),
    "belly":    (200, 190, 142),
    "belly_d":  (176, 166, 120),
    "eye":      (222, 188, 58),
    "pupil":    (22, 20, 14),
    "tooth":    (240, 238, 226),
    "mouth":    (188, 110, 102),
    "mouth_d":  (142, 72, 68),
    "claw":     (58, 54, 44),
}, seed=17)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 스타일: 잡티 없이 2x2 비늘 체크무늬 + 윗줄 밝게 + 배는 가로 줄
def scales(x, y):
    return "scale" if ((x // 2) + (y // 2)) % 2 == 0 else "top"


def side(belly_rows=2):
    def fn(x, y, w, h):
        if belly_rows and y >= h - belly_rows:
            return "belly_d" if y == h - 1 else "belly"
        if y == 0:
            return "hi"
        if y == h - belly_rows - 1:
            return "shade"
        return scales(x, y)
    return fn


def back(x, y, w, h):
    """등: 비늘 판이 줄지어 있는 모양 (3칸마다 밝은 돌기)."""
    if y % 3 == 0 and x % 2 == 0:
        return "hi"
    return scales(x, y)


def belly(x, y, w, h):
    return "belly_d" if y % 2 == 1 else "belly"


def ridge(x, y, w, h):
    return "hi" if y % 2 == 0 else "shade"


def snout_side(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "shade"          # 다물어도 보이는 이빨
    return side(0)(x, y, w, h)


def snout_front(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 1 else "shade"
    return side(0)(x, y, w, h)


def jaw_side(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 1 else "mouth_d"        # 아랫니
    return "belly"


def mouth(x, y, w, h):
    if x in (0, w - 1):
        return "tooth" if y % 2 == 0 else "mouth_d"
    return "mouth"


def eye_side(x, y, w, h):
    if y == 0:
        return "hi"
    return "pupil" if x == w // 2 else "eye"               # 세로로 찢어진 눈동자


def foot(x, y, w, h):
    if y == h - 1 and x % 2 == 0:
        return "claw"
    return side(0)(x, y, w, h)


def foot_front(x, y, w, h):
    if y == h - 1:
        return "claw" if x % 2 == 0 else "shade"           # 발톱
    return side(0)(x, y, w, h)


SKIN = {"*": side(), "up": back, "down": belly}
PLAIN = {"*": side(0), "up": back, "down": lambda *a: "shade"}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 5, 0))                           # 죽을 때 배를 뒤집는 회전축, 죽음의 회전 축

M.bone("body", (0, 6, 0), parent="root")
M.cube("body", "body", (-6, 2, -10), (12, 7, 20), SKIN)
M.cube("body", "ridge_l", (-4, 9, -8), (1, 1, 16), {"*": ridge})
M.cube("body", "ridge_r", (3, 9, -8), (1, 1, 16), {"*": ridge})

M.bone("hi_head", (0, 6, -10), parent="body")
M.cube("hi_head", "skull", (-5, 3, -17), (10, 5, 7), {**SKIN, "*": side(1)})
M.cube("hi_head", "snout", (-3.5, 3, -30), (7, 3, 13),
       {"*": snout_side, "north": snout_front, "up": back, "down": mouth})
M.cube("hi_head", "nose", (-2, 6, -30), (4, 1, 2), PLAIN)
M.cube("hi_head", "eye_l", (-4, 8, -16), (2, 2, 2), {"*": eye_side, "up": lambda *a: "hi"})
M.cube("hi_head", "eye_r", (2, 8, -16), (2, 2, 2), {"*": eye_side, "up": lambda *a: "hi"})

M.bone("jaw", (0, 3, -16), parent="hi_head")
M.cube("jaw", "jaw", (-3.5, 1, -30), (7, 2, 14),
       {"*": jaw_side, "up": mouth, "down": belly})
M.cube("jaw", "jaw_back", (-4.5, 1, -17), (9, 2, 3), {"*": side(1), "down": belly})

# 다리: 몸 옆으로 벌어진 윗다리 + 땅을 짚는 발 (왼쪽 = -X)
for s, sx in (("l", -1), ("r", 1)):
    for fb, cz, dz in (("f", -7, 3), ("b", 7, 4)):
        name = f"leg_{fb}{s}"
        M.bone(name, (6 * sx, 4, cz), parent="root")
        ux = -9 if sx < 0 else 6
        fx = -10 if sx < 0 else 7
        M.cube(name, f"{name}_upper", (ux, 2, cz - 1), (3, 3, dz), PLAIN)
        M.cube(name, f"{name}_foot", (fx, 0, cz - 2), (3, 2, dz + 1),
               {"*": foot, "north": foot_front, "up": back, "down": lambda *a: "shade"})

# 꼬리: 세 마디, 위에 돌기
M.bone("tail1", (0, 5, 10), parent="body")
M.cube("tail1", "tail1", (-4.5, 2, 10), (9, 6, 10), SKIN)
M.cube("tail1", "tail1_ridge_l", (-3, 8, 11), (1, 1, 8), {"*": ridge})
M.cube("tail1", "tail1_ridge_r", (2, 8, 11), (1, 1, 8), {"*": ridge})
M.bone("tail2", (0, 5, 20), parent="tail1")
M.cube("tail2", "tail2", (-3, 3, 20), (6, 4, 10), SKIN)
M.cube("tail2", "tail2_ridge", (-0.5, 7, 21), (1, 1, 8), {"*": ridge})
M.bone("tail3", (0, 5, 30), parent="tail2")
M.cube("tail3", "tail3", (-1.5, 3, 30), (3, 3, 10), {**SKIN, "*": side(1)})
M.cube("tail3", "tail3_ridge", (-0.5, 6, 31), (1, 1, 6), {"*": ridge})

# 히트박스: 몸통 + 머리 + 꼬리 앞쪽
M.hitbox("b_body", "body", (-8, 0, -8), (16, 10, 16))
M.hitbox("b_head", "hi_head", (-5, 0, -29), (10, 9, 12))
M.hitbox("b_tail", "tail1", (-5, 1, 10), (10, 8, 12))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3")
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def tail_wave(L, amp, k=1, steps=8, base=0.0):
    """꼬리를 마디마다 조금씩 늦게, 점점 크게 좌우로."""
    return {(t, "rotation"): wave(L, lambda p, i=i: ry(base + amp * (1 + 0.4 * i) * S(p, 0.12 * (i + 1), k)),
                                  steps)
            for i, t in enumerate(TAIL)}


# idle: 숨쉬기, 꼬리 천천히, 가끔 입을 살짝 벌림
L = 4.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.25 * S(p))),
    ("jaw", "rotation"): keys([0, 2.4, 2.8, 3.4, 4.0], [Z, Z, rx(-8), Z, Z]),
    **tail_wave(L, 4),
}, "catmullrom")


def crawl(L, amp, extra=None):
    """옆으로 벌어진 다리로 기기: 대각선 다리끼리 같이 앞뒤로(Y축), 몸은 S자로 흔들림."""
    tr = {
        ("leg_fl", "rotation"): wave(L, lambda p: ry(-amp * S(p))),
        ("leg_br", "rotation"): wave(L, lambda p: ry(amp * S(p))),
        ("leg_fr", "rotation"): wave(L, lambda p: ry(-amp * S(p))),
        ("leg_bl", "rotation"): wave(L, lambda p: ry(amp * S(p))),
        ("body", "rotation"): wave(L, lambda p: ry(6 * S(p, 0.25))),
        ("hi_head", "rotation"): wave(L, lambda p: ry(-5 * S(p, 0.25))),
        ("body", "position"): wave(L, lambda p: py(0.3 * S(p, 0.25, 2))),
        **tail_wave(L, 10),
    }
    if extra:
        tr.update(extra)
    return tr


# walk: 땅에서 기기
M.anim("walk", 1.2, "loop", crawl(1.2, 30), "catmullrom")

# run: 빠르게 기기 (돌진할 때)
M.anim("run", 0.6, "loop", crawl(0.6, 40, {
    ("hi_head", "rotation"): wave(0.6, lambda p: (6, -6 * S(p, 0.25), 0)),
}), "catmullrom")

# swim: 물속 헤엄. 다리를 몸에 붙이고 꼬리로 크게 저어 나간다
L = 1.4
M.anim("swim", L, "loop", {
    ("leg_fl", "rotation"): wave(L, lambda p: ry(50)),
    ("leg_bl", "rotation"): wave(L, lambda p: ry(55)),
    ("leg_fr", "rotation"): wave(L, lambda p: ry(-50)),
    ("leg_br", "rotation"): wave(L, lambda p: ry(-55)),
    ("body", "rotation"): wave(L, lambda p: ry(5 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: ry(-4 * S(p))),
    **tail_wave(L, 16),
}, "catmullrom")

# float: 물에 떠서 가만히 (다리는 살짝 늘어뜨림)
L = 3.0
M.anim("float", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.6 * S(p))),
    ("leg_fl", "rotation"): wave(L, lambda p: (0, 15, -10 + 4 * S(p))),
    ("leg_bl", "rotation"): wave(L, lambda p: (0, 20, -10 + 4 * S(p, 0.3))),
    ("leg_fr", "rotation"): wave(L, lambda p: (0, -15, 10 - 4 * S(p))),
    ("leg_br", "rotation"): wave(L, lambda p: (0, -20, 10 - 4 * S(p, 0.3))),
    **tail_wave(L, 6),
}, "catmullrom")

# attack: 고개를 들며 입을 쩍 벌렸다가 0.35초에 콱
T = [0, 0.2, 0.35, 0.45, 0.8]
M.anim("attack", 0.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-6), rx(-4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-38), Z, Z, Z]),
    ("body", "position"): keys(T, [Z, py(1), py(-0.5), Z, Z]),
    ("body", "rotation"): keys(T, [Z, rx(4), rx(-2), Z, Z]),
})

# deathroll: 물고 몸통을 두 바퀴 굴리기 (악어의 필살기)
T = [0, 0.2, 0.5, 0.8, 1.1, 1.4, 1.6]
M.anim("deathroll", 1.6, "once", {
    ("root", "rotation"): keys(T, [Z, rz(20), rz(200), rz(380), rz(560), rz(720), rz(720)]),
    ("root", "position"): keys(T, [Z, py(1), py(1), py(1), py(1), py(1), Z]),
    ("jaw", "rotation"): keys(T, [rx(-20), Z, Z, Z, Z, Z, Z]),
    **{(t, "rotation"): keys(T, [Z, ry(10), ry(-10), ry(10), ry(-10), ry(5), Z]) for t in TAIL},
    **{(l, "rotation"): keys(T, [Z] + [rz(25 if l.endswith("l") else -25)] * 5 + [Z]) for l in LEGS},
})

# tailwhip: 몸을 틀며 꼬리로 옆을 후려치기 (0.4초에 맞음)
T = [0, 0.2, 0.4, 0.55, 0.9]
M.anim("tailwhip", 0.9, "once", {
    ("body", "rotation"): keys(T, [Z, ry(-15), ry(20), ry(18), Z]),
    ("hi_head", "rotation"): keys(T, [Z, ry(10), ry(-15), ry(-12), Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(25), ry(-40), ry(-35), Z]),
    ("tail2", "rotation"): keys(T, [Z, ry(30), ry(-50), ry(-40), Z]),
    ("tail3", "rotation"): keys(T, [Z, ry(35), ry(-55), ry(-45), Z]),
})

# bask: 볕을 쬐며 입을 크게 벌리고 가만히 (평화로울 때)
T = [0, 0.6, 3.4, 4.0]
M.anim("bask", 4.0, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), rx(-40), Z]),
    ("body", "position"): keys(T, [Z, py(-0.5), py(-0.5), Z]),
})

# hurt: 움찔하며 입을 벌림
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, ry(-8), ry(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(15), ry(-5), Z]),
})

# appear: 물속(땅속)에서 천천히 떠올라 꼬리를 한 번 치기
T = [0, 0.8, 1.2, 1.5, 1.8]
M.anim("appear", 1.8, "once", {
    ("root", "position"): keys(T, [py(-6), py(0), py(0.5), Z, Z]),
    ("hi_head", "rotation"): keys(T, [rx(10), rx(4), rx(6), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-25), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-25), ry(10), Z]),
    ("tail2", "rotation"): keys(T, [Z, ry(12), ry(-30), ry(12), Z]),
})

# death: 배를 뒤집고 다리를 버둥거리다 멈춤 (마지막 자세 유지)
T = [0, 0.4, 0.8, 1.2, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(40), rz(170), rz(180), rz(180), rz(180)]),
    ("root", "position"): keys(T, [Z, py(2), py(2), py(1.5), py(1.5), py(1.5)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-25), rx(-15), rx(-15), rx(-15), rx(-15)]),
    **{(l, "rotation"): keys(T, [Z, Z, rx(20), rx(-15), rx(10), rx(10)]) for l in LEGS},
    ("tail1", "rotation"): keys(T, [Z, ry(15), ry(-10), Z, Z, Z]),
})

M.save(OUT, visible_box=(1.5, 1, 1))
