"""코끼리 모델 생성: python3 mythicmobs-tools/elephant.py
결과: mythicmobs-elephant/elephant.bbmodel, elephant.png
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-elephant")

M = Model("elephant", (128, 128), {
    "hi":    [(152, 147, 142), (146, 141, 136)],
    "skin":  [(129, 124, 120), (125, 120, 116)],
    "mid":   (115, 110, 106),
    "lo":    (102, 97, 94),
    "deep":  (84, 80, 77),
    "pink":  [(190, 144, 141), (184, 138, 135)],
    "pink_d": (160, 112, 110),
    "ivory": [(236, 228, 202), (230, 221, 194)],
    "ivory_hi": (248, 243, 224),
    "nail":  (222, 212, 186),
    "dark":  (62, 57, 54),
    "eye":   (24, 21, 21),
    "white": (242, 242, 242),
    "hitbox": (200, 40, 40),
}, seed=11)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 몹처럼: 윗줄은 밝게, 아랫줄은 어둡게, 무늬는 규칙적으로, 잡티는 조금만
def base(x, y, w, h):
    if y == 0 and h > 2:
        return "hi"
    if y == h - 1 and h > 2:
        return "lo"
    return "mid" if M.chance(0.05) else "skin"


def top(x, y, w, h):
    return "skin" if M.chance(0.25) else "hi"


def bottom(x, y, w, h):
    return "lo"


def body_side(x, y, w, h):
    # 가로 주름 점선 + 다리 위 세로 접힘
    if 2 < y < h - 1 and y % 4 == 2 and (x + (y // 4) * 3) % 7 < 3:
        return "mid"
    if y > h // 2 and x in (w // 4, w - 1 - w // 4):
        return "lo"
    return base(x, y, w, h)


def leg_side(x, y, w, h):
    if y >= h - 2 and x in (0, w - 1):
        return "nail"
    if y == h - 3:
        return "lo"
    if y % 3 == 1 and 0 < y < h - 3:
        return "mid"
    return base(x, y, w, h)


def leg_front(x, y, w, h):
    if y >= h - 2:
        return "nail" if x in (0, 1, 3, 5, 6) else "lo"     # 발톱 세 개
    return leg_side(x, y, w, h)


def head_front(x, y, w, h):
    # 앞에서 보이는 눈: 흰자 + 까만 눈동자
    if y == 5 and x in (1, w - 2):
        return "white"
    if y == 5 and x in (2, w - 3):
        return "eye"
    if y == 4 and x in (1, 2, w - 3, w - 2):
        return "mid"                                       # 눈두덩
    if y in (1, 2) and 4 <= x < w - 4 and (x + y) % 3 == 0:
        return "mid"                                       # 이마 주름
    if y >= h - 3 and x in (1, 2, w - 3, w - 2):
        return "lo"                                        # 상아 뿌리
    if y >= h - 2 and w // 2 - 2 <= x <= w // 2 + 1:
        return "pink_d"                                    # 입
    return base(x, y, w, h)


def ear_inner(x, y, w, h):
    # 가장자리 2칸은 회색, 안쪽만 분홍
    if x < 2 or y < 2 or x > w - 3 or y > h - 3:
        return "lo" if x in (0, w - 1) or y in (0, h - 1) else "skin"
    return "pink_d" if (x + y * 2) % 9 == 0 else "pink"


def ear_outer(x, y, w, h):
    if x in (0, w - 1) or y in (0, h - 1):
        return "lo"
    return "mid" if (x + y) % 6 == 0 else "skin"


def trunk(x, y, w, h):
    if y % 2 == 1:
        return "lo" if x % 2 == 0 else "mid"
    return "skin"


def trunk_tip(x, y, w, h):
    if (x, y) in ((1, 1), (w - 2, 1)):
        return "dark"                                      # 콧구멍
    return "pink_d"


def ivory(x, y, w, h):
    return "ivory"


def ivory_tip(x, y, w, h):
    return "ivory_hi"


def tail(x, y, w, h):
    return "dark" if y >= h - 3 else "skin"


def hitbox_px(*_):
    return "hitbox"


SKIN = {"*": base, "up": top, "down": bottom}

# ---------------------------------------------------------------- 모델
M.bone("root", (-10, 0, 0))                         # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 21, 0), parent="root")
M.cube("body", "body", (-10, 13, -14), (20, 17, 28), {**SKIN, "*": body_side})

M.bone("hi_head", (0, 26, -14), parent="body")       # h_ : 바라보는 방향을 따라 돈다
M.cube("hi_head", "head", (-7, 19, -26), (14, 14, 12), {**SKIN, "north": head_front})

# 귀: 두께 1 판. 앞쪽(바깥으로 펼쳐진 면)은 분홍, 뒤쪽은 회색
M.bone("ear_l", (-7, 33, -22), ry(-50), parent="hi_head")
M.cube("ear_l", "ear_l", (-8, 18, -22), (1, 15, 12), {"*": ear_outer, "west": ear_inner})
M.bone("ear_r", (7, 33, -22), ry(50), parent="hi_head")
M.cube("ear_r", "ear_r", (7, 18, -22), (1, 15, 12), {"*": ear_outer, "east": ear_inner})

# 상아: 앞아래로 뻗다가 끝이 위로
for s, x0 in (("l", -6), ("r", 4)):
    M.bone(f"tusk_{s}", (x0 + 1, 21, -25), rx(-22), parent="hi_head")
    M.cube(f"tusk_{s}", f"tusk_{s}", (x0, 20, -32), (2, 2, 7), {"*": ivory})
    M.bone(f"tusk_{s}_tip", (x0 + 1, 21, -32), rx(40), parent=f"tusk_{s}")
    M.cube(f"tusk_{s}_tip", f"tusk_{s}_tip", (x0 + 0.5, 20.5, -35), (1, 1, 3), {"*": ivory_tip})

# 코: 세 마디, 갈수록 가늘고 끝이 살짝 앞으로 말림
M.bone("trunk1", (0, 21, -25.5), parent="hi_head")
M.cube("trunk1", "trunk1", (-2.5, 14, -28), (5, 7, 5), {"*": trunk, "up": top})
M.bone("trunk2", (0, 14, -25.5), rx(8), parent="trunk1")
M.cube("trunk2", "trunk2", (-2, 8, -27.5), (4, 6, 4), {"*": trunk})
M.bone("trunk3", (0, 8, -25.5), rx(14), parent="trunk2")
M.cube("trunk3", "trunk3", (-1.5, 2, -27), (3, 6, 3), {"*": trunk, "down": trunk_tip})

M.bone("tail", (0, 29, 14), rx(-20), parent="body")
M.cube("tail", "tail", (-0.5, 20, 14), (1, 9, 1), {"*": tail})

# 다리: 짧고 굵게 (왼쪽 = -X)
for name, cx, cz in (("leg_fl", -6.5, -8.5), ("leg_fr", 6.5, -8.5),
                     ("leg_bl", -6.5, 8.5), ("leg_br", 6.5, 8.5)):
    M.bone(name, (cx, 13, cz), parent="root")
    M.cube(name, name, (cx - 3.5, 0, cz - 3.5), (7, 14, 7),
           {"*": leg_side, "north": leg_front, "up": base, "down": lambda *a: "deep"})

M.bone("hitbox", (0, 0, 0))                         # BetterModel 이 히트박스로 읽고 그리지 않음 (2 x 2.25 블록)
M.cube("hitbox", "hitbox", (-16, 0, -16), (32, 36, 32), {"*": hitbox_px}, tiny_uv=True)


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")
TRUNK = ("trunk1", "trunk2", "trunk3")


def per(names, times, *value_lists):
    """여러 뼈에 같은 시간표로 회전값을 준다."""
    return {(n, "rotation"): keys(times, vals) for n, vals in zip(names, value_lists)}


def ears(times, vals):
    """귀 두 개를 대칭으로 펄럭 (값: 왼쪽 기준, 음수 = 더 펼침)."""
    return {("ear_l", "rotation"): keys(times, [ry(v) for v in vals]),
            ("ear_r", "rotation"): keys(times, [ry(-v) for v in vals])}


# idle: 숨쉬기, 귀 펄럭, 코와 꼬리 흔들기
L = 3.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(2 * S(p, 0.1))),
    ("ear_l", "rotation"): wave(L, lambda p: ry(-7 * S(p, 0, 2))),
    ("ear_r", "rotation"): wave(L, lambda p: ry(7 * S(p, 0.1, 2))),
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


# walk: 대각선 다리끼리 같이
L = 1.6
M.anim("walk", L, "loop", gait(L, 22, 0.5, {
    ("hi_head", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2))),
    ("ear_l", "rotation"): wave(L, lambda p: ry(-8 * S(p))),
    ("ear_r", "rotation"): wave(L, lambda p: ry(8 * S(p, 0.5))),
    ("trunk1", "rotation"): wave(L, lambda p: (6 * S(p), 0, 3 * S(p, 0.25))),
    ("trunk2", "rotation"): wave(L, lambda p: (9 * S(p, 0.15), 0, 4 * S(p, 0.4))),
    ("trunk3", "rotation"): wave(L, lambda p: (12 * S(p, 0.3), 0, 5 * S(p, 0.55))),
}), "catmullrom")

# run: 돌진. 귀를 뒤로 붙이고 코를 앞으로 치켜든 채 쿵쿵 달린다
L = 0.8
M.anim("run", L, "loop", gait(L, 35, 1.2, {
    ("body", "rotation"): wave(L, lambda p: (-3 + 3 * S(p, 0.25, 2), 0, 3 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-8 + 4 * S(p, 0.1, 2))),
    ("ear_l", "rotation"): wave(L, lambda p: ry(28 + 4 * S(p, 0, 2))),
    ("ear_r", "rotation"): wave(L, lambda p: ry(-28 - 4 * S(p, 0, 2))),
    ("trunk1", "rotation"): wave(L, lambda p: rx(25 + 5 * S(p))),
    ("trunk2", "rotation"): wave(L, lambda p: rx(20 + 6 * S(p, 0.15))),
    ("trunk3", "rotation"): wave(L, lambda p: rx(20 + 8 * S(p, 0.3))),
    ("tail", "rotation"): wave(L, lambda p: (-35, 0, 12 * S(p))),
}), "catmullrom")

# attack: 앞발 들고 코 치켜든 뒤 내려찍기 (0.75초에 쿵)
T = [0, 0.35, 0.55, 0.75, 1.25]
M.anim("attack", 1.25, "once", {
    ("body", "rotation"): keys(T, [Z, rx(16), rx(17), rx(-3), Z]),
    ("body", "position"): keys(T, [Z, py(3), py(3.5), py(-1), Z]),
    **per(("leg_fl", "leg_fr"), T, [Z, rx(45), rx(50), rx(-5), Z], [Z, rx(40), rx(46), rx(-5), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(6), py(7), Z, Z]),
    ("leg_fr", "position"): keys(T, [Z, py(6), py(7), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(18), rx(-18), Z]),
    **per(TRUNK, T, [Z, rx(35), rx(40), rx(-8), Z], [Z, rx(45), rx(50), rx(-6), Z],
          [Z, rx(50), rx(55), rx(-6), Z]),
    **ears(T, [0, -30, -32, -20, 0]),
    ("tail", "rotation"): keys(T, [Z, rx(-25), rx(-25), Z, Z]),
})

# trumpet: 뒷발로 일어서서 코를 하늘로 치켜들고 울부짖기
T = [0, 0.4, 0.6, 1.4, 1.7, 2.0]
M.anim("trumpet", 2.0, "once", {
    ("body", "rotation"): keys(T, [Z, rx(24), rx(26), rx(26), rx(8), Z]),
    ("body", "position"): keys(T, [Z, py(4), py(5), py(5), py(1), Z]),
    **per(("leg_fl", "leg_fr"), T, [Z, rx(55), rx(60), rx(60), rx(15), Z],
          [Z, rx(50), rx(58), rx(58), rx(15), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(7), py(8), py(8), py(1), Z]),
    ("leg_fr", "position"): keys(T, [Z, py(7), py(8), py(8), py(1), Z]),
    **per(("leg_bl", "leg_br"), T, [Z, rx(-14), rx(-16), rx(-16), rx(-4), Z],
          [Z, rx(-14), rx(-16), rx(-16), rx(-4), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(25), rx(25), rx(6), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(45), rx(55), rx(55), rx(15), Z]),
    ("trunk2", "rotation"): keys(T, [Z, rx(50), rx(60), rx(60), rx(15), Z]),
    ("trunk3", "rotation"): keys([0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.7, 2.0],
                                 [Z, rx(55), rx(65), (65, 0, 10), (65, 0, -10), (65, 0, 10),
                                  rx(65), rx(15), Z]),
    **ears(T, [0, -35, -40, -40, -10, 0]),
    ("tail", "rotation"): keys(T, [Z, rx(-30), rx(-32), rx(-32), rx(-5), Z]),
})

# spray: 코를 땅에 대고 물을 빨아들였다가 앞으로 뿜기 (0.8초에 발사)
T = [0, 0.35, 0.6, 0.8, 1.3, 1.5, 1.8]
M.anim("spray", 1.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(-15), rx(10), rx(10), rx(5), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-4), rx(-4), rx(3), rx(3), rx(1), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(50), rx(50), rx(20), Z]),
    ("trunk2", "rotation"): keys(T, [Z, rx(-5), rx(-8), rx(40), rx(42), rx(15), Z]),
    ("trunk3", "rotation"): keys([0, 0.35, 0.6, 0.8, 0.95, 1.1, 1.3, 1.5, 1.8],
                                 [Z, rx(-5), rx(-8), rx(30), (34, 0, 6), (34, 0, -6), rx(34),
                                  rx(10), Z]),
    **ears(T, [0, 0, 0, -20, -20, -5, 0]),
})

# graze: 고개 숙여 코로 풀을 집어 입으로 가져가기 (평화로울 때)
T = [0, 0.5, 0.8, 1.1, 1.5, 1.9, 2.2, 2.6]
M.anim("graze", 2.6, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-12), rx(-12), rx(-12), Z, rx(2), rx(2), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(-8), rx(-8), rx(-8), rx(-25), rx(-30), rx(-10), Z]),
    ("trunk2", "rotation"): keys(T, [Z, Z, rx(8), Z, rx(-40), rx(-45), rx(-15), Z]),
    ("trunk3", "rotation"): keys(T, [Z, rx(5), (15, 0, 10), (5, 0, -10), rx(-50), rx(-55),
                                     rx(-20), Z]),
    **ears(T, [0, 5, 5, 5, -5, -8, -5, 0]),
    ("tail", "rotation"): keys(T, [Z, rz(10), rz(-10), rz(10), rz(-10), rz(10), rz(-5), Z]),
})

# hurt: 맞았을 때 움찔
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-6), rz(3), Z]),
    ("body", "position"): keys(T, [Z, py(1), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-3), Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(15), Z, Z]),
    **ears(T, [0, -20, -5, 0]),
})

# appear: 나타나서 몸을 부르르 털기
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95, 1.1, 1.6]
M.anim("appear", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, Z, rz(8), rz(-8), rz(8), rz(-6), rz(4), Z, Z]),
    ("body", "position"): keys(T, [py(-2), py(-2), Z, Z, Z, Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-10), rz(10), rz(-10), rz(8), rz(-5), Z, Z]),
    ("trunk1", "rotation"): keys(T, [Z, rx(10), rx(25), rx(15), rx(25), rx(15), rx(10), Z, Z]),
    ("trunk3", "rotation"): keys(T, [Z, Z, rz(15), rz(-15), rz(15), rz(-10), rz(5), Z, Z]),
    **ears(T, [0, -10, -30, 0, -30, 0, -20, 0, 0]),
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
    ("ear_l", "rotation"): keys(T, [Z, ry(-15), ry(25), ry(30), ry(30), ry(30)]),
    ("tail", "rotation"): keys(T, [Z, rx(-20), rx(10), rx(15), rx(15), rx(15)]),
})

M.save(OUT, visible_box=(2, 2.25, 1))
