"""화산 거북 모델 생성: python3 mythicmobs-tools/volcanotortoise.py
결과: mythicmobs-volcanotortoise/volcanotortoise.bbmodel, volcanotortoise.png
네더의 현무암 삼각주에 사는 거대한 거북 보스. 길이 약 6블록 (모델 1.3배 기준), 높이 약 3.4블록.
- 등껍질: 네 겹으로 쌓인 현무암 판. 판과 판 사이 이음매로 주황색 용암이 흐른다 (점이 아니라 줄).
  옆면은 세로 현무암 기둥 결, 가장자리 위에 흑요석 가시 여덟 개.
- 등 위에 화산 세 개: 가운데 큰 분화구 (세 단, 꼭대기 용암 웅덩이), 뒤 양옆 작은 분화구 두 개.
  분화구 옆면으로 용암 줄기가 흘러내린다.
- 머리: 검붉은 비늘 피부, 흑요석 부리 (위 부리 끝이 갈고리), 뒤로 휜 흑요석 뿔 두 개, 빛나지 않는 검은 눈.
- 다리 네 개: 굵은 기둥 다리, 비늘 줄, 흑요석 발톱 세 개씩. 짧은 꼬리 끝에 흑요석 가시.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-volcanotortoise")

M = Model("volcanotortoise", (512, 256), {
    "bas_hi": (112, 108, 116),
    "bas": [(80, 77, 84), (75, 72, 79)],
    "bas_m": (64, 61, 68),
    "bas_lo": (48, 45, 52),
    "bas_dd": (34, 32, 38),
    "obs_hi": (74, 56, 100),
    "obs": (40, 27, 58),
    "obs_lo": (22, 14, 32),
    "lava_hi": (255, 196, 70),
    "lava": (244, 116, 28),
    "lava_d": (184, 62, 22),
    "crust": (66, 34, 26),
    "skin_hi": (132, 66, 48),
    "skin": [(106, 50, 38), (100, 46, 35)],
    "skin_m": (86, 39, 31),
    "skin_lo": (66, 29, 24),
    "belly": (146, 102, 72),
    "belly_m": (124, 84, 58),
    "belly_lo": (98, 64, 44),
    "eye": (16, 10, 10),
    "eye_rim": (52, 24, 20),
}, seed=666)


# ---------------------------------------------------------------- 칠하기 규칙
def shell_side(period, off, bottom_dark=False):
    """등껍질 옆면: 세로 현무암 기둥 결 + 판 사이 용암 이음매 (세로 줄)."""
    def fn(x, y, w, h):
        k = (x + off) % period
        if y == 0:
            return "bas_hi"
        if y == h - 1:
            return "bas_dd" if bottom_dark else "bas_lo"
        if k == 0:
            return "lava_hi" if y == h // 2 else "lava"
        if k in (1, period - 1):
            return "bas_lo"
        if bottom_dark and y == h - 2:
            return "bas_lo"
        return "bas_m" if (x + off) % 3 == 1 else "bas"
    return fn


def shell_up(cell, off):
    """등껍질 윗면: 엇갈린 네모 판, 판 사이로 용암, 판의 위·왼쪽 가장자리는 밝게."""
    def fn(x, y, w, h):
        col = (x + off) // cell
        gx = (x + off) % cell
        gy = (y + (col % 2) * (cell // 2)) % cell
        # 판 사이 틈은 대부분 식은 어두운 줄, 가운데 일부만 용암이 비친다
        if gx == 0 or gy == 0:
            if gx == 0 and abs(gy - cell // 2) <= 1:
                return "lava"
            return "bas_dd"
        if gx == 1 or gy == 1:
            return "bas_hi"
        if gx == cell - 1 or gy == cell - 1:
            return "bas_lo"
        return "bas"
    return fn


def belly(x, y, w, h):
    """배딱지: 큰 판 여섯 장 (가운데 세로 이음매 + 가로 이음매)."""
    if x == w // 2 or y % (h // 3) == 0:
        return "belly_lo"
    if x == w // 2 + 1 or y % (h // 3) == 1:
        return "belly"
    return "belly_m"


def belly_side(x, y, w, h):
    if y == 0:
        return "belly"
    return "belly_lo" if y == h - 1 else "belly_m"


def vent_side(off, h_lava):
    """분화구 옆면: 거친 현무암에 위에서 흘러내리는 용암 줄기."""
    def fn(x, y, w, h):
        if y == 0:
            return "crust"
        flows = (x * 5 + off) % 7 == 0
        length = 1 + ((x * 3 + off) % (h_lava + 1))
        if flows and y <= length:
            return "lava_hi" if y == 1 else "lava"
        if flows and y == length + 1:
            return "lava_d"
        if y == h - 1:
            return "bas_lo"
        return "bas_m" if (x + y + off) % 4 == 0 else "bas"
    return fn


def vent_top(x, y, w, h):
    """분화구 꼭대기: 검게 식은 테두리 안에 끓는 용암."""
    if x in (0, w - 1) or y in (0, h - 1):
        return "crust"
    if 1 < x < w - 2 and 1 < y < h - 2:
        return "lava_hi"
    return "lava"


def plain_bas(x, y, w, h):
    if y == 0:
        return "bas_hi"
    return "bas_lo" if y == h - 1 else "bas"


def skin(x, y, w, h):
    """비늘 피부: 끊어진 가로 비늘 줄, 위는 밝고 아래는 어둡다. 가끔 비스듬한 용암 금."""
    if y == 0 and h > 2:
        return "skin_hi"
    if y == h - 1 and h > 2:
        return "skin_lo"
    if (x + 2 * y) % 17 == 0 and 0 < y < h - 2:
        return "lava_d"
    if y % 3 == 2 and (x + (y // 3) * 2) % 4 != 3:
        return "skin_m"
    return "skin"


def skin_top(x, y, w, h):
    return "skin_hi" if (x + y) % 5 else "skin"


def skin_bottom(x, y, w, h):
    return "skin_lo"


def leg_side(x, y, w, h):
    if y >= h - 2:
        return "skin_lo"
    if y % 4 == 3:
        return "skin_m"
    return skin(x, y, w, h)


def head_side(front_at_zero):
    """머리 옆: 앞쪽에 검은 눈 (빛나지 않음)과 그 위 눈두덩 줄, 입꼬리 줄."""
    def fn(x, y, w, h):
        fx = x if front_at_zero else w - 1 - x       # 0 = 앞
        if y == 2 and 1 <= fx <= 4:
            return "skin_lo"                          # 눈두덩
        if y in (3, 4) and fx in (2, 3):
            return "eye" if not (y == 3 and fx == 2) else "eye_rim"
        if y == h - 1 and fx <= 6:
            return "crust"                            # 입꼬리
        return skin(x, y, w, h)
    return fn


def head_front(x, y, w, h):
    """머리 앞: 이마에 흑요석 판, 콧구멍 두 개."""
    if y <= 1 and 2 <= x < w - 2:
        return "obs_hi" if y == 0 else "obs"
    if y == 5 and x in (w // 2 - 2, w // 2 + 1):
        return "skin_lo"
    return skin(x, y, w, h)


def obs(x, y, w, h):
    if y == 0:
        return "obs_hi"
    return "obs_lo" if y == h - 1 else "obs"


def obs_all(*a):
    return "obs"


def obs_hi(*a):
    return "obs_hi"


def tail_fn(x, y, w, h):
    if y == 0 and x % 2 == 0:
        return "obs"
    return skin(x, y, w, h)


SKIN = {"*": skin, "up": skin_top, "down": skin_bottom}
OBS = {"*": obs, "up": obs_hi, "down": lambda *a: "obs_lo"}


def shell(name, frm, size, period, off, cell, bottom_dark=False):
    M.cube("body", name, frm, size, {"*": shell_side(period, off, bottom_dark), "up": shell_up(cell, off),
                                     "down": lambda *a: "bas_dd"})


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, 0))
M.bone("body", (0, 14, 0), parent="root")

M.cube("body", "plastron", (-17, 7, -22), (34, 6, 44), {"*": belly_side, "down": belly, "up": belly})
# 아래에서 위로 갈수록 조금씩 좁아지는 다섯 겹 (낮은 가장자리 띠 + 둥글게 솟은 등)
shell("shell1", (-23, 12, -28), (46, 4, 56), 14, 2, 14, bottom_dark=True)
shell("shell2", (-21, 16, -26), (42, 7, 52), 13, 5, 13)
shell("shell3", (-18, 23, -22), (36, 6, 44), 12, 1, 12)
shell("shell4", (-14, 29, -17), (28, 4, 34), 11, 3, 11)
shell("shell5", (-9, 33, -11), (18, 2, 22), 9, 4, 9)

# 등껍질 가장자리 위 흑요석 가시 (양옆 셋, 뒤 둘)
for i, (x, z) in enumerate(((-23, -18), (-23, -4), (-23, 10), (21, -18), (21, -4), (21, 10), (-7, 26), (5, 26))):
    M.cube("body", f"spike{i}", (x, 16, z), (2, 3, 2), OBS)
    M.cube("body", f"spike{i}_tip", (x + 0.5, 19, z + 0.5), (1, 2, 1), {"*": obs_hi})

# 분화구: 가운데 큰 것 (세 단), 뒤 양옆 작은 것 (두 단)
M.bone("vent_m", (0, 35, -2), parent="body")
M.cube("vent_m", "vent_m1", (-5, 35, -7), (10, 4, 10), {"*": vent_side(1, 2), "up": plain_bas, "down": plain_bas})
M.cube("vent_m", "vent_m2", (-4, 39, -6), (8, 3, 8), {"*": vent_side(3, 2), "up": plain_bas, "down": plain_bas})
M.cube("vent_m", "vent_m3", (-3, 42, -5), (6, 2, 6), {"*": vent_side(5, 1), "up": vent_top, "down": plain_bas})
for s, x0 in (("l", -14), ("r", 8)):
    M.bone(f"vent_{s}", (x0 + 3, 33, 9), parent="body")
    M.cube(f"vent_{s}", f"vent_{s}1", (x0, 33, 6), (6, 3, 6), {"*": vent_side(2 if s == "l" else 4, 2),
                                                               "up": plain_bas, "down": plain_bas})
    M.cube(f"vent_{s}", f"vent_{s}2", (x0 + 1, 36, 7), (4, 2, 4), {"*": vent_side(6, 1), "up": vent_top,
                                                                   "down": plain_bas})

# 목과 머리 (h_ 가 아니라 hi_: 턱과 뿔도 시선을 따라 돈다)
M.bone("hi_head", (0, 17, -24), parent="body")
M.cube("hi_head", "neck", (-5, 12, -35), (10, 9, 12), SKIN)
M.cube("hi_head", "head", (-7, 13, -46), (14, 10, 12),
       {**SKIN, "north": head_front, "west": head_side(True), "east": head_side(False)})
M.cube("hi_head", "beak", (-4, 15, -49), (8, 6, 3), OBS)
M.cube("hi_head", "beak_hook", (-2, 13, -50), (4, 3, 2), OBS)
# 뿔: 머리 옆에서 뒤로 눕듯이 휘어 나간다
for s, x0, yr in (("l", -8, 22), ("r", 5, -22)):
    M.bone(f"horn_{s}", (x0 + 1.5, 21.5, -40), (-10, yr, 0), parent="hi_head")
    M.cube(f"horn_{s}", f"horn_{s}", (x0, 20, -40), (3, 3, 6), OBS)
    M.bone(f"horn_{s}2", (x0 + 1.5, 21.5, -34), (-22, yr * 0.4, 0), parent=f"horn_{s}")
    M.cube(f"horn_{s}2", f"horn_{s}2", (x0 + 0.5, 20.5, -34), (2, 2, 5), {"*": obs_all, "up": obs_hi})
M.bone("jaw", (0, 14, -35), parent="hi_head")
M.cube("jaw", "jaw", (-6, 11, -47), (12, 3, 12), {**SKIN, "up": lambda *a: "crust"})
M.cube("jaw", "beak_low", (-4, 11, -49), (8, 3, 2), OBS)

# 다리 (왼쪽 = -X). 발톱 세 개는 흑요석
for name, cx, cz in (("leg_fl", -15, -15), ("leg_fr", 15, -15), ("leg_bl", -15, 15), ("leg_br", 15, 15)):
    M.bone(name, (cx, 14, cz), parent="root")
    M.cube(name, name, (cx - 5, 0, cz - 5), (10, 15, 10), {"*": leg_side, "up": skin_top, "down": skin_bottom})
    for i, dx in enumerate((-4, -1, 2)):
        M.cube(name, f"{name}_claw{i}", (cx + dx, 0, cz - 6.5), (2, 2, 2), OBS)

M.bone("tail", (0, 13, 26), parent="body")
M.cube("tail", "tail1", (-3, 9, 26), (6, 5, 7), {**SKIN, "up": tail_fn})
M.bone("tail2", (0, 11, 33), parent="tail")
M.cube("tail2", "tail2", (-2, 9, 33), (4, 3, 5), {**SKIN, "up": tail_fn})
M.cube("tail2", "tail_spike", (-0.5, 12, 34), (1, 2, 3), OBS)

# 히트박스: 등껍질(다리 포함) + 머리
M.hitbox("b_body", "body", (-25, 0, -27), (50, 44, 54))
M.hitbox("b_head", "hi_head", (-8, 9, -51), (16, 16, 16))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")
VENTS = ("vent_m", "vent_l", "vent_r")


def per(names, ch, times, *value_lists):
    return {(n, ch): keys(times, vals) for n, vals in zip(names, value_lists)}


# idle: 묵직한 숨쉬기, 고개를 천천히 두리번, 분화구가 숨에 맞춰 들썩
L = 4.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.4 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: (3 * S(p, 0.1), 8 * S(p, 0.2), 0)),
    ("jaw", "rotation"): wave(L, lambda p: rx(-2 - 2 * S(p, 0.3, 2))),
    ("vent_m", "position"): wave(L, lambda p: py(0.3 * S(p, 0.25, 2))),
    ("vent_l", "position"): wave(L, lambda p: py(0.25 * S(p, 0.5, 2))),
    ("vent_r", "position"): wave(L, lambda p: py(0.25 * S(p, 0.75, 2))),
    ("tail", "rotation"): wave(L, lambda p: ry(10 * S(p))),
}, "catmullrom")

# walk: 대각선 다리끼리 천천히, 몸이 좌우로 묵직하게 기운다
L = 2.4
M.anim("walk", L, "loop", {
    ("leg_fl", "rotation"): wave(L, lambda p: rx(20 * S(p))),
    ("leg_br", "rotation"): wave(L, lambda p: rx(20 * S(p))),
    ("leg_fr", "rotation"): wave(L, lambda p: rx(-20 * S(p))),
    ("leg_bl", "rotation"): wave(L, lambda p: rx(-20 * S(p))),
    ("body", "position"): wave(L, lambda p: py(0.7 * S(p, 0.25, 2))),
    ("body", "rotation"): wave(L, lambda p: rz(2.5 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: (2 * S(p, 0.1, 2), 6 * S(p, 0.25), 0)),
    ("tail", "rotation"): wave(L, lambda p: ry(14 * S(p, 0.5))),
}, "catmullrom")

# attack: 고개를 젖히며 부리를 벌렸다가 앞으로 내밀며 콱 문다 (0.45초)
T = [0, 0.3, 0.45, 0.6, 1.0]
M.anim("attack", 1.0, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-12), rx(-8), Z]),
    ("hi_head", "position"): keys(T, [Z, (0, 1, 2), (0, -1, -5), (0, -0.5, -4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-34), Z, rx(-4), Z]),
    ("body", "rotation"): keys(T, [Z, rx(3), rx(-2), rx(-1), Z]),
})

# slam: 앞몸을 들어 올렸다가 쿵 내려찍기 (0.9초에 땅에 닿음)
T = [0, 0.55, 0.75, 0.9, 1.05, 1.5, 2.0]
M.anim("slam", 2.0, "once", {
    ("body", "rotation"): keys(T, [Z, rx(20), rx(22), rx(-5), rx(-3), rx(-1), Z]),
    ("body", "position"): keys(T, [Z, py(5), py(6), py(-1.5), py(-1), Z, Z]),
    **per(("leg_fl", "leg_fr"), "rotation", T, [Z, rx(50), rx(55), rx(-8), rx(-5), Z, Z],
          [Z, rx(46), rx(52), rx(-8), rx(-5), Z, Z]),
    **per(("leg_fl", "leg_fr"), "position", T, [Z, py(8), py(9), Z, Z, Z, Z], [Z, py(8), py(9), Z, Z, Z, Z]),
    **per(("leg_bl", "leg_br"), "rotation", T, [Z, rx(-12), rx(-14), rx(4), rx(2), Z, Z],
          [Z, rx(-12), rx(-14), rx(4), rx(2), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(18), rx(20), rx(-14), rx(-10), rx(-3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-25), rx(-30), rx(-10), rx(-6), Z, Z]),
    **per(VENTS, "position", T, *[[Z, Z, Z, py(1.6), py(-0.4), Z, Z]] * 3),
})

# erupt: 몸을 낮추고 떨다가 분화구가 솟구치며 폭발 (0.8초부터 1.8초까지 분화)
T = [0, 0.4, 0.8, 0.95, 1.1, 1.25, 1.4, 1.55, 1.8, 2.4]
shake = [Z, Z, rz(3), rz(-3), rz(3), rz(-3), rz(2), rz(-2), Z, Z]
M.anim("erupt", 2.4, "once", {
    ("body", "position"): keys(T, [Z, py(-2), py(-1), py(-1.5), py(-1), py(-1.5), py(-1), py(-1.5), py(-1), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-3)] + shake[2:]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(16), rx(18), rx(16), rx(18), rx(16), rx(18), rx(10), Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-32), rx(-34), rx(-32), rx(-34), rx(-30), rx(-30), rx(-10), Z]),
    ("vent_m", "position"): keys(T, [Z, py(-0.5), py(2.4), py(1.2), py(2.4), py(1.2), py(2.2), py(1), py(0.6), Z]),
    ("vent_l", "position"): keys(T, [Z, py(-0.4), py(1.6), py(2.2), py(1), py(2.2), py(1), py(1.8), py(0.4), Z]),
    ("vent_r", "position"): keys(T, [Z, py(-0.4), py(2.2), py(1), py(2.2), py(1), py(1.8), py(1), py(0.4), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(-8), rx(-10), rx(-8), rx(-10), rx(-8), rx(-4), Z]),
})

# breath: 고개를 쳐들었다가 부리를 벌리고 왼쪽에서 오른쪽으로 훑으며 불을 뿜는다 (0.8~2.0초)
T = [0, 0.5, 0.8, 1.2, 1.6, 2.0, 2.6]
M.anim("breath", 2.6, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(22), (-4, 24, 0), (-6, 0, 0), (-4, -24, 0), (-2, -20, 0), Z]),
    ("hi_head", "position"): keys(T, [Z, (0, 1, 2), (0, 0, -3), (0, 0, -4), (0, 0, -3), (0, 0, -2), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-12), rx(-38), rx(-40), rx(-38), rx(-30), Z]),
    ("body", "rotation"): keys(T, [Z, rx(4), (-2, 4, 0), (-2, 0, 0), (-2, -4, 0), rx(-1), Z]),
})

# shell: 머리, 다리, 꼬리를 등껍질 속으로 넣고 바닥에 내려앉았다가 (0.6~3.2초) 다시 나온다
T = [0, 0.6, 1.0, 1.6, 2.2, 2.8, 3.2, 4.0]
hold = lambda v: [Z, v, v, v, v, v, v, Z]
M.anim("shell", 4.0, "once", {
    ("body", "position"): keys(T, hold(py(-7))),
    ("body", "rotation"): keys(T, [Z, Z, rz(1.5), rz(-1.5), rz(1.5), rz(-1), Z, Z]),
    ("hi_head", "position"): keys(T, hold((0, -3, 9))),
    ("hi_head", "rotation"): keys(T, hold(rx(10))),
    # 다리는 등껍질 안쪽으로 접어 넣는다 (위로 3, 몸 가운데 쪽으로 4)
    **{(n, "position"): keys(T, hold((4 * sx, 3, 4 * sz))) for n, sx, sz in
       (("leg_fl", 1, 1), ("leg_fr", -1, 1), ("leg_bl", 1, -1), ("leg_br", -1, -1))},
    ("tail", "position"): keys(T, hold((0, 0, -5))),
    **per(VENTS, "position", T, *[[Z, Z, py(1), Z, py(1), Z, Z, Z]] * 3),
})

# hurt: 맞았을 때 움찔하며 고개를 움츠림
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-4), rz(2), Z]),
    ("hi_head", "position"): keys(T, [Z, (0, -1, 3), (0, 0, 1), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-2), Z]),
})

# appear: 용암 속에서 천천히 솟아올라 분화구가 한 번 들썩이고 고개를 흔든다
T = [0, 1.4, 1.7, 1.9, 2.1, 2.3, 2.5, 3.0]
M.anim("appear", 3.0, "once", {
    ("root", "position"): keys(T, [py(-42), Z, Z, Z, Z, Z, Z, Z]),
    ("root", "rotation"): keys(T, [rx(-12), Z, Z, Z, Z, Z, Z, Z]),
    **per(VENTS, "position", T, *[[Z, Z, py(2), Z, py(1.5), Z, Z, Z]] * 3),
    ("hi_head", "rotation"): keys(T, [rx(20), rx(5), rz(-10), rz(10), rz(-8), rz(6), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-30), rx(-30), rx(-30), rx(-20), Z, Z]),
})

# death: 다리가 옆으로 풀리며 배를 깔고 주저앉고, 고개를 떨군다 (마지막 자세 유지)
T = [0, 0.4, 1.2, 1.5, 1.8, 2.5]
M.anim("death", 2.5, "hold", {
    ("body", "position"): keys(T, [Z, py(1), py(-8), py(-6.5), py(-7), py(-7)]),
    ("body", "rotation"): keys(T, [Z, rx(4), rz(-3), rz(-2), rz(-3), rz(-3)]),
    ("leg_fl", "rotation"): keys(T, [Z, Z, rz(-55), rz(-50), rz(-52), rz(-52)]),
    ("leg_bl", "rotation"): keys(T, [Z, Z, rz(-55), rz(-50), rz(-52), rz(-52)]),
    ("leg_fr", "rotation"): keys(T, [Z, Z, rz(55), rz(50), rz(52), rz(52)]),
    ("leg_br", "rotation"): keys(T, [Z, Z, rz(55), rz(50), rz(52), rz(52)]),
    **per(LEGS, "position", T, *[[Z, Z, py(-3), py(-3), py(-3), py(-3)]] * 4),
    ("hi_head", "rotation"): keys(T, [Z, rx(16), rx(-20), rx(-26), (-24, 10, 0), (-24, 10, 0)]),
    ("hi_head", "position"): keys(T, [Z, Z, (0, -2, 0), (0, -3, 0), (0, -3, 0), (0, -3, 0)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-14), rx(-18), rx(-16), rx(-16)]),
    ("tail", "rotation"): keys(T, [Z, ry(10), rx(15), rx(18), rx(18), rx(18)]),
    **per(VENTS, "position", T, *[[Z, py(1.5), py(-1), py(-0.5), py(-0.8), py(-0.8)]] * 3),
})

M.save(OUT, visible_box=(4, 3, 1.5))
