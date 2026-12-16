"""매머드 모델 생성: python3 mythicmobs-tools/mammoth.py
결과: mythicmobs-mammoth/mammoth.bbmodel, mammoth.png
코끼리보다 크고 털이 덥수룩하다. 어깨 혹, 둥근 정수리, 길게 위로 휜 상아.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-mammoth")

M = Model("mammoth", (256, 128), {
    "fur_hi":   (132, 90, 56),
    "fur":      (108, 71, 43),
    "fur_mid":  (94, 60, 36),
    "fur_lo":   (78, 49, 29),
    "fur_deep": (60, 37, 22),
    "skin":     (70, 58, 52),
    "skin_d":   (52, 43, 39),
    "ivory":    (232, 222, 196),
    "ivory_hi": (246, 240, 222),
    "ivory_lo": (206, 194, 164),
    "eye":      (20, 16, 14),
    "eye_hi":   (236, 236, 236),
    "clear":    (0, 0, 0, 0),
}, seed=13)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 스타일: 잡티 없이, 세로 털결 줄무늬 + 윗줄 밝게 + 아랫단 들쭉날쭉한 털끝
def fur(x, y, w, h):
    if y == 0 and h > 2:
        return "fur_hi"
    if y == h - 1 and h > 2:
        return "fur_lo"
    if (x + (y // 4)) % 3 == 0:
        return "fur_mid"                                   # 세로 털결
    return "fur"


def fur_top(x, y, w, h):
    return "fur" if (x + y) % 4 == 0 else "fur_hi"


def fur_under(x, y, w, h):
    return "fur_lo"


def fringe(x, y, w, h):
    """몸 아래로 늘어진 털: 아래 두 줄은 길이가 들쭉날쭉 (투명 = 빈칸)."""
    if y == h - 1 and x % 2 == 1:
        return "clear"
    if y == h - 2 and x % 4 == 3:
        return "clear"
    if y >= h - 2:
        return "fur_deep"
    return "fur_lo" if (x + y) % 3 == 0 else "fur_mid"


def head_front(x, y, w, h):
    # 양쪽 끝 2x2 눈 + 하이라이트
    for ex in (1, w - 3):
        if y in (6, 7) and x in (ex, ex + 1):
            return "eye_hi" if (y == 6 and x == ex + 1) else "eye"
    if y >= h - 3 and x in (3, 4, w - 5, w - 4):
        return "fur_lo"                                    # 상아 뿌리 둘레
    return fur(x, y, w, h)


def leg(x, y, w, h):
    if y >= h - 2:
        return "skin_d" if y == h - 1 else "skin"          # 발바닥 쪽 맨살
    return fur(x, y, w, h)


def leg_front(x, y, w, h):
    if y >= h - 2:
        return "ivory_lo" if x in (1, 3, 4, 6) and y == h - 2 else "skin"   # 발톱
    return fur(x, y, w, h)


def trunk(x, y, w, h):
    if y % 3 == 2:
        return "fur_lo"                                    # 코 주름
    return "fur_mid" if x % 2 == 0 else "fur"


def trunk_tip(x, y, w, h):
    return "skin_d" if (x, y) in ((1, 1), (w - 2, 1)) else "skin"


def ivory(x, y, w, h):
    return "ivory_hi" if y == 0 else "ivory"


def ear(x, y, w, h):
    return "fur_lo" if x in (0, w - 1) else "fur_mid"


def tail(x, y, w, h):
    return "fur_deep" if y >= h - 3 else "fur"


FUR = {"*": fur, "up": fur_top, "down": fur_under}

# ---------------------------------------------------------------- 모델
M.bone("root", (-11, 0, 0))                         # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 22, 0), parent="root")
M.cube("body", "body", (-11, 12, -15), (22, 20, 30), FUR)
M.cube("body", "hump", (-8, 32, -13), (16, 3, 12), FUR)                 # 어깨 혹
M.cube("body", "fringe", (-12, 9, -14), (24, 6, 28),                     # 배 아래 늘어진 털
       {"*": fringe, "up": fur_under, "down": fur_under})

M.bone("hi_head", (0, 28, -15), parent="body")
M.cube("hi_head", "head", (-8, 18, -27), (16, 16, 12), {**FUR, "north": head_front})
M.cube("hi_head", "dome", (-6, 34, -24), (12, 3, 8), FUR)              # 둥근 정수리
M.cube("hi_head", "ear_l", (-9, 25, -21), (1, 6, 5), {"*": ear})        # 작은 귀
M.cube("hi_head", "ear_r", (8, 25, -21), (1, 6, 5), {"*": ear})

# 상아: 앞아래로 뻗다가 위로, 끝은 안쪽으로 휜다 (세 마디)
for s, x0, side in (("l", -6, 1), ("r", 4, -1)):
    cx = x0 + 1
    M.bone(f"tusk_{s}", (cx, 21, -26), (-32, 8 * side, 0), parent="hi_head")
    M.cube(f"tusk_{s}", f"tusk_{s}", (x0, 20, -34), (2, 2, 8), {"*": ivory})
    M.bone(f"tusk_{s}2", (cx, 21, -34), rx(50), parent=f"tusk_{s}")
    M.cube(f"tusk_{s}2", f"tusk_{s}2", (x0, 20, -41), (2, 2, 7), {"*": ivory})
    M.bone(f"tusk_{s}3", (cx, 21, -41), (45, -40 * side, 0), parent=f"tusk_{s}2")
    M.cube(f"tusk_{s}3", f"tusk_{s}3", (x0, 20, -46), (2, 2, 5), {"*": ivory})

# 코: 세 마디, 털이 덮인 굵은 코
M.bone("trunk1", (0, 22, -26.5), parent="hi_head")
M.cube("trunk1", "trunk1", (-3, 15, -30), (6, 7, 6), {"*": trunk, "up": fur_top})
M.bone("trunk2", (0, 15, -27), rx(8), parent="trunk1")
M.cube("trunk2", "trunk2", (-2.5, 9, -29.5), (5, 6, 5), {"*": trunk})
M.bone("trunk3", (0, 9, -27), rx(14), parent="trunk2")
M.cube("trunk3", "trunk3", (-2, 3, -29), (4, 6, 4), {"*": trunk, "down": trunk_tip})

M.bone("tail", (0, 29, 15), rx(-20), parent="body")
M.cube("tail", "tail", (-1, 20, 15), (2, 9, 2), {"*": tail})

# 다리: 굵고 털이 덮였다 (왼쪽 = -X)
for name, cx, cz in (("leg_fl", -7, -9), ("leg_fr", 7, -9),
                     ("leg_bl", -7, 9), ("leg_br", 7, 9)):
    M.bone(name, (cx, 14, cz), parent="root")
    M.cube(name, name, (cx - 4, 0, cz - 4), (8, 14, 8),
           {"*": leg, "north": leg_front, "up": fur, "down": lambda *a: "skin_d"})

# 히트박스: 몸통(다리 포함) + 머리(코, 상아 포함)
M.hitbox("b_body", "body", (-14, 0, -14), (28, 38, 28))
M.hitbox("b_head", "hi_head", (-9, 4, -38), (18, 34, 20))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")
TRUNK = ("trunk1", "trunk2", "trunk3")


def per(names, times, *value_lists):
    return {(n, "rotation"): keys(times, vals) for n, vals in zip(names, value_lists)}


# idle: 숨쉬기, 코와 꼬리 흔들기
L = 3.2
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.35 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(2 * S(p, 0.1))),
    ("trunk1", "rotation"): wave(L, lambda p: (3 * S(p), 0, 4 * S(p, 0.25))),
    ("trunk2", "rotation"): wave(L, lambda p: (5 * S(p, 0.2), 0, 5 * S(p, 0.45))),
    ("trunk3", "rotation"): wave(L, lambda p: (8 * S(p, 0.4), 0, 6 * S(p, 0.65))),
    ("tail", "rotation"): wave(L, lambda p: rz(12 * S(p, 0, 2))),
}, "catmullrom")


def gait(L, amp, bob, extra):
    tr = {
        ("leg_fl", "rotation"): wave(L, lambda p: rx(amp * S(p))),
        ("leg_br", "rotation"): wave(L, lambda p: rx(amp * S(p))),
        ("leg_fr", "rotation"): wave(L, lambda p: rx(-amp * S(p))),
        ("leg_bl", "rotation"): wave(L, lambda p: rx(-amp * S(p))),
        ("body", "position"): wave(L, lambda p: py(bob * S(p, 0.25, 2))),
        ("body", "rotation"): wave(L, lambda p: rz(2 * S(p))),
        ("tail", "rotation"): wave(L, lambda p: rz(15 * S(p))),
    }
    tr.update(extra)
    return tr


# walk: 대각선 다리끼리 같이, 육중하게
L = 1.8
M.anim("walk", L, "loop", gait(L, 20, 0.6, {
    ("hi_head", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2))),
    ("trunk1", "rotation"): wave(L, lambda p: (6 * S(p), 0, 3 * S(p, 0.25))),
    ("trunk2", "rotation"): wave(L, lambda p: (9 * S(p, 0.15), 0, 4 * S(p, 0.4))),
    ("trunk3", "rotation"): wave(L, lambda p: (12 * S(p, 0.3), 0, 5 * S(p, 0.55))),
}), "catmullrom")

# run: 고개를 숙여 상아를 앞세우고 돌진
L = 0.9
M.anim("run", L, "loop", gait(L, 32, 1.3, {
    ("body", "rotation"): wave(L, lambda p: (-3 + 3 * S(p, 0.25, 2), 0, 3 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-14 + 3 * S(p, 0.1, 2))),
    ("trunk1", "rotation"): wave(L, lambda p: rx(-15 + 5 * S(p))),
    ("trunk2", "rotation"): wave(L, lambda p: rx(-10 + 6 * S(p, 0.15))),
    ("trunk3", "rotation"): wave(L, lambda p: rx(-5 + 8 * S(p, 0.3))),
    ("tail", "rotation"): wave(L, lambda p: (-35, 0, 12 * S(p))),
}), "catmullrom")

# attack: 앞발 들고 내려찍기 (0.8초에 쿵)
T = [0, 0.4, 0.6, 0.8, 1.3]
M.anim("attack", 1.3, "once", {
    ("body", "rotation"): keys(T, [Z, rx(15), rx(16), rx(-3), Z]),
    ("body", "position"): keys(T, [Z, py(3), py(3.5), py(-1), Z]),
    **per(("leg_fl", "leg_fr"), T, [Z, rx(42), rx(48), rx(-5), Z], [Z, rx(38), rx(44), rx(-5), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(6), py(7), Z, Z]),
    ("leg_fr", "position"): keys(T, [Z, py(6), py(7), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(16), rx(-16), Z]),
    **per(TRUNK, T, [Z, rx(30), rx(35), rx(-8), Z], [Z, rx(40), rx(45), rx(-6), Z],
          [Z, rx(45), rx(50), rx(-6), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-25), rx(-25), Z, Z]),
})

# tusk: 머리를 크게 휘둘러 상아로 옆을 후려치기 (0.55초에 맞음)
T = [0, 0.3, 0.55, 0.75, 1.2]
M.anim("tusk", 1.2, "once", {
    ("hi_head", "rotation"): keys(T, [Z, (-8, 30, 8), (-12, -32, -10), (-10, -36, -10), Z]),
    ("body", "rotation"): keys(T, [Z, (0, 6, 2), (0, -8, -3), (0, -8, -3), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rz(-15), rz(20), rz(20), Z]),
    ("trunk3", "rotation"): keys(T, [Z, rz(-20), rz(25), rz(25), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-6), rx(8), rx(8), Z]),
    ("tail", "rotation"): keys(T, [Z, rz(-15), rz(20), rz(20), Z]),
})

# roar: 뒷발로 일어서서 코를 하늘로 치켜들고 울부짖기
T = [0, 0.4, 0.6, 1.4, 1.7, 2.0]
M.anim("roar", 2.0, "once", {
    ("body", "rotation"): keys(T, [Z, rx(20), rx(22), rx(22), rx(6), Z]),
    ("body", "position"): keys(T, [Z, py(4), py(5), py(5), py(1), Z]),
    **per(("leg_fl", "leg_fr"), T, [Z, rx(50), rx(55), rx(55), rx(12), Z],
          [Z, rx(46), rx(52), rx(52), rx(12), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(6), py(7), py(7), py(1), Z]),
    ("leg_fr", "position"): keys(T, [Z, py(6), py(7), py(7), py(1), Z]),
    **per(("leg_bl", "leg_br"), T, [Z, rx(-12), rx(-14), rx(-14), rx(-3), Z],
          [Z, rx(-12), rx(-14), rx(-14), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(18), rx(22), rx(22), rx(5), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(45), rx(55), rx(55), rx(15), Z]),
    ("trunk2", "rotation"): keys(T, [Z, rx(50), rx(60), rx(60), rx(15), Z]),
    ("trunk3", "rotation"): keys([0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.7, 2.0],
                                 [Z, rx(55), rx(65), (65, 0, 10), (65, 0, -10), (65, 0, 10),
                                  rx(65), rx(15), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-30), rx(-32), rx(-32), rx(-5), Z]),
})

# dig: 상아와 코로 눈을 쓸어 풀을 찾아 먹기 (평화로울 때)
T = [0, 0.5, 0.8, 1.1, 1.4, 1.8, 2.2, 2.6, 3.0]
M.anim("dig", 3.0, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-18), (-18, 15, 0), (-18, -15, 0), (-18, 15, 0),
                                      rx(-10), Z, rx(2), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-3), rx(-3), rx(-3), rx(-3), rx(-2), Z, Z, Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(-10), rx(-10), rx(-25), rx(-30),
                                     rx(-10), Z]),
    ("trunk2", "rotation"): keys(T, [Z, Z, rz(10), rz(-10), rz(10), rx(-40), rx(-45), rx(-15), Z]),
    ("trunk3", "rotation"): keys(T, [Z, rx(5), rz(12), rz(-12), rz(12), rx(-50), rx(-55),
                                     rx(-20), Z]),
    ("tail", "rotation"): keys(T, [Z, rz(10), rz(-10), rz(10), rz(-10), rz(10), rz(-5), Z, Z]),
})

# hurt: 맞았을 때 움찔
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-5), rz(2), Z]),
    ("body", "position"): keys(T, [Z, py(1), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-3), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(15), Z, Z]),
})

# appear: 나타나서 몸을 부르르 털어 눈을 털어내기
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95, 1.1, 1.6]
M.anim("appear", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, Z, rz(8), rz(-8), rz(8), rz(-6), rz(4), Z, Z]),
    ("body", "position"): keys(T, [py(-2), py(-2), Z, Z, Z, Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-10), rz(10), rz(-10), rz(8), rz(-5), Z, Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(10), rx(25), rx(15), rx(25), rx(15), rx(10), Z, Z]),
    ("trunk3", "rotation"): keys(T, [Z, Z, rz(15), rz(-15), rz(15), rz(-10), rz(5), Z, Z]),
    ("tail", "rotation"): keys(T, [Z, Z, rz(20), rz(-20), rz(20), rz(-15), rz(10), Z, Z]),
})

# death: 휘청이다 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 1.1, 1.3, 1.5, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-12), rx(-14), rx(-14)]),
    **per(TRUNK, T, [Z, rx(20), Z, rx(-10), rx(-10), rx(-10)],
          [Z, rx(25), Z, rx(-8), rx(-8), rx(-8)], [Z, rx(25), Z, rx(-14), rx(-14), rx(-14)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-14), rx(-14), rx(-14)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(14), rx(14), rx(14)]),
    ("tail", "rotation"): keys(T, [Z, rx(-20), rx(10), rx(15), rx(15), rx(15)]),
})

M.save(OUT, visible_box=(2.5, 2.5, 1))
