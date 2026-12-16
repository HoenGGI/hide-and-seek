"""도롱뇽(불도롱뇽) 모델 생성: python3 mythicmobs-tools/salamander.py
결과: mythicmobs-salamander/salamander.bbmodel, salamander.png
반들반들한 검은 몸에 노란 반점 두 줄, 툭 튀어나온 까만 눈, 귀 뒤 노란 독샘,
옆으로 벌어진 짧은 다리, 굵다가 가늘어지는 꼬리.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-salamander")

M = Model("salamander", (64, 64), {
    "gloss":    (70, 68, 76),
    "black_hi": (40, 38, 44),
    "black":    (24, 22, 26),
    "belly":    (54, 50, 56),
    "yellow":   (244, 198, 40),
    "yellow_d": (214, 160, 24),
    "orange":   (232, 128, 32),
    "eye":      (10, 10, 12),
    "eye_hi":   (190, 190, 200),
    "mouth":    (96, 60, 66),
}, seed=127)


# ---------------------------------------------------------------- 칠하기 규칙
def back(seg=0):
    """등: 양쪽으로 엇갈린 노란 반점 두 줄 + 가운데 반들거리는 줄."""
    def fn(x, y, w, h):
        g = y + seg * 3
        if x <= 1 and (g // 2) % 3 == 0:
            return "yellow" if (x + g) % 3 else "yellow_d"
        if x >= w - 2 and (g // 2) % 3 == 1:
            return "yellow" if (x + g) % 3 else "orange"
        if x == w // 2 and g % 3 == 0:
            return "gloss"
        return "black"
    return fn


def side(x, y, w, h):
    if y == h - 1:
        return "belly"
    if y == 0 and (x * 2) % 5 == 1:
        return "yellow"                                    # 옆구리 작은 반점
    return "black_hi" if y == 0 else "black"


def belly(x, y, w, h):
    return "belly"


def head_top(x, y, w, h):
    if y >= h - 2 and x in (0, 1, w - 2, w - 1):
        return "yellow"                                    # 귀 뒤 노란 독샘 (윗면: y 큰 쪽 = 뒤)
    if y == 0 and x in (1, w - 2):
        return "yellow_d"
    return "black"


def snout_front(x, y, w, h):
    if y == h - 1:
        return "mouth"
    return "black_hi" if y == 0 else "black"


def eye(x, y, w, h):
    return "eye_hi" if (x + y) % 3 == 0 else "eye"


def limb(x, y, w, h):
    return "yellow" if (x + y) % 4 == 0 else "black"


def solid(c):
    return lambda *a: c


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 1.5, 0))                          # 뒤집힐 때 회전축 (몸 가운데)

M.bone("body", (0, 2, 0), parent="root")
M.cube("body", "body", (-2.5, 1, -5), (5, 3, 10), {"*": side, "up": back(0), "down": belly})

M.bone("hi_head", (0, 2.5, -5), parent="body")
M.cube("hi_head", "head", (-2.5, 1, -9), (5, 3, 4), {"*": side, "up": head_top, "down": belly})
M.cube("hi_head", "snout", (-2, 1, -10), (4, 2, 1), {"*": side, "north": snout_front, "down": belly,
                                                     "up": solid("black_hi")})
M.cube("hi_head", "eye_l", (-2.5, 3.5, -8.5), (1, 1, 1), {"*": eye})
M.cube("hi_head", "eye_r", (1.5, 3.5, -8.5), (1, 1, 1), {"*": eye})

# 다리: 옆으로 벌어져 땅을 짚는다 (왼쪽 = -X)
for name, cx, cz, side_ in (("leg_fl", -2.5, -3.5, -1), ("leg_fr", 2.5, -3.5, 1),
                            ("leg_bl", -2.5, 3.5, -1), ("leg_br", 2.5, 3.5, 1)):
    M.bone(name, (cx, 2, cz), parent="body")
    x_upper = cx - 2 if side_ < 0 else cx
    x_foot = cx - 3 if side_ < 0 else cx + 1
    M.cube(name, name, (x_upper, 1, cz - 0.5), (2, 1, 1), {"*": limb})
    M.cube(name, name + "_foot", (x_foot, 0, cz - 1), (2, 1, 2), {"*": solid("black"), "up": limb})

# 꼬리: 세 마디, 점점 가늘어진다
M.bone("tail1", (0, 2.5, 5), parent="body")
M.cube("tail1", "tail1", (-2, 1, 5), (4, 3, 5), {"*": side, "up": back(4), "down": belly})
M.bone("tail2", (0, 2.5, 10), parent="tail1")
M.cube("tail2", "tail2", (-1.5, 1.5, 10), (3, 2, 5), {"*": side, "up": back(6), "down": belly})
M.bone("tail3", (0, 2.5, 15), parent="tail2")
M.cube("tail3", "tail3", (-1, 2, 15), (2, 1, 4), {"*": side, "up": back(8), "down": belly})

# 히트박스: 몸통 + 머리 + 꼬리
M.hitbox("b_body", "body", (-5, 0, -5), (10, 5, 10))
M.hitbox("b_head", "hi_head", (-3, 0, -11), (6, 5, 6))
M.hitbox("b_tail", "tail1", (-3, 0, 6), (6, 4, 6))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3")
SIDES = {"leg_fl": -1, "leg_fr": 1, "leg_bl": -1, "leg_br": 1}


def crawl(L, amp, bend, steps=12):
    """옆으로 벌린 다리를 대각선끼리 앞뒤로 젓고, 몸통과 꼬리는 S자로 휜다."""
    tr = {}
    for n, sd in SIDES.items():
        ph = 0 if n in ("leg_fl", "leg_br") else 0.5
        # 앞뒤로 젓기(Y축) + 앞으로 저을 때 살짝 들기(Z축)
        tr[(n, "rotation")] = wave(L, lambda p, ph=ph, sd=sd: (0, -amp * sd * S(p, ph),
                                                               12 * sd * max(0.0, S(p, ph + 0.25))), steps)
    tr[("body", "rotation")] = wave(L, lambda p: ry(bend * S(p)), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: ry(-bend * 0.8 * S(p)), steps)
    for i, t in enumerate(TAIL):
        tr[(t, "rotation")] = wave(L, lambda p, i=i: ry(-bend * (1 + 0.3 * i) * S(p, 0.15 * (i + 1))), steps)
    return tr


# idle: 가만히 숨쉬며 가끔 고개를 돌리고 꼬리 끝을 까딱
L = 3.6
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.12 * S(p, 0, 2))),
    ("hi_head", "rotation"): keys([0, 1.0, 1.3, 2.2, 2.5, 3.6], [Z, Z, (-6, 20, 0), (-6, 20, 0), Z, Z]),
    ("tail3", "rotation"): wave(L, lambda p: ry(10 * S(p))),
}, "catmullrom")

# walk: 느릿느릿 S자로 기어가기
L = 1.4
M.anim("walk", L, "loop", crawl(L, 35, 10), "catmullrom")

# run: 빠르게 기어가기
L = 0.7
M.anim("run", L, "loop", crawl(L, 45, 14), "catmullrom")

# defend: 몸을 활처럼 세우고 고개를 숙이고 꼬리를 쳐들어 독샘을 내보인다
T = [0, 0.3, 1.6, 2.0]
POSE = {"body": rx(8), "hi_head": rx(-20), "tail1": rx(-25), "tail2": rx(-15), "tail3": rx(-10)}
M.anim("defend", 2.0, "once", {
    **{(n, "rotation"): keys(T, [Z, v, v, Z]) for n, v in POSE.items()},
    ("body", "position"): keys(T, [Z, py(1), py(1), Z]),
    **{(n, "rotation"): keys(T, [Z, rz(-15 * sd), rz(-15 * sd), Z]) for n, sd in SIDES.items()},
    ("tail3", "position"): keys([0, 0.3, 0.6, 0.9, 1.2, 1.6, 2.0], [Z, Z, (0.3, 0, 0), (-0.3, 0, 0),
                                                                     (0.3, 0, 0), Z, Z]),
})

# hurt: 몸을 움찔 비틀기
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, ry(-15), ry(5), Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(25), ry(-8), Z]),
    ("hi_head", "rotation"): keys(T, [Z, ry(15), Z, Z]),
})

# appear: 돌 틈에서 스르륵 기어 나오기
T = [0, 0.4, 0.8, 1.2, 1.6]
M.anim("appear", 1.6, "once", {
    ("root", "position"): keys(T, [(0, -2, 6), (0, -1.5, 4), (0, -0.5, 2), Z, Z]),
    ("hi_head", "rotation"): keys(T, [rx(15), rx(10), (0, 15, 0), (0, -10, 0), Z]),
    ("body", "rotation"): keys(T, [Z, ry(8), ry(-8), ry(4), Z]),
})

# death: 배를 뒤집고 다리를 버둥거리다 멈춤 (마지막 자세 유지)
T = [0, 0.3, 0.7, 1.0, 1.4]
M.anim("death", 1.4, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(40), rz(170), rz(180), rz(180)]),
    **{(n, "rotation"): keys(T, [Z, Z, rz(20 * sd), rz(-10 * sd), rz(5 * sd)]) for n, sd in SIDES.items()},
    ("tail1", "rotation"): keys(T, [Z, ry(20), ry(-15), ry(8), ry(8)]),
})

M.save(OUT, visible_box=(1, 1, 1))
