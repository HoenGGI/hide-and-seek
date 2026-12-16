"""말코손바닥사슴(무스) 모델 생성: python3 mythicmobs-tools/moose.py
결과: mythicmobs-moose/moose.bbmodel, moose.png
키 큰 짙은 갈색 몸, 밝은 회갈색 긴 다리, 어깨 혹, 늘어진 큰 코, 목 아래 턱살(벨),
손바닥처럼 넓적한 뿔. 앞다리는 몸통에 붙어 있어서 뒷다리로 일어서며 앞발로 찰 수 있다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-moose")

M = Model("moose", (128, 128), {
    "coat_hi":   (98, 72, 52),
    "coat":      (78, 56, 40),
    "coat_mid":  (66, 47, 33),
    "coat_lo":   (52, 37, 26),
    "coat_deep": (40, 28, 20),
    "leg":       (156, 140, 118),
    "leg_d":     (132, 116, 96),
    "hoof":      (36, 32, 30),
    "nose":      (62, 46, 36),
    "nose_d":    (40, 30, 24),
    "antler_hi": (222, 206, 172),
    "antler":    (198, 178, 142),
    "antler_lo": (166, 146, 112),
    "eye":       (18, 14, 12),
    "eye_hi":    (220, 220, 220),
}, seed=53)


# ---------------------------------------------------------------- 칠하기 규칙
def coat(x, y, w, h):
    if y == 0 and h > 2:
        return "coat_hi"
    if y == h - 1 and h > 2:
        return "coat_lo"
    return "coat_mid" if (x + y // 3) % 4 == 0 else "coat"


def coat_top(x, y, w, h):
    return "coat" if (x + y) % 3 == 0 else "coat_hi"


def under(x, y, w, h):
    return "coat_lo"


def leg(x, y, w, h):
    if y >= h - 2:
        return "hoof"
    if y < 6:
        return coat(x, y, w, h)                            # 윗다리는 몸 색
    return "leg_d" if (y + x) % 5 == 0 else "leg"          # 아랫다리는 밝은 회갈색


def leg_front(x, y, w, h):
    if y >= h - 2:
        return "coat_deep" if x == w // 2 else "hoof"     # 갈라진 발굽
    return leg(x, y, w, h)


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y in (2, 3) and xx in (3, 4):                  # 2x2 눈 + 하이라이트
            return "eye_hi" if (y == 2 and xx == 4) else "eye"
        return coat(x, y, w, h)
    return fn


def nose(x, y, w, h):
    return "nose_d" if y == h - 1 else "nose"


def nose_front(x, y, w, h):
    if y == 3 and x in (1, w - 2):
        return "nose_d"                                    # 콧구멍
    if y == h - 2:
        return "nose_d"                                    # 입
    return "nose"


def antler(x, y, w, h):
    if y == 0:
        return "antler_hi"
    return "antler_lo" if (x + y) % 4 == 0 else "antler"


def antler_top(x, y, w, h):
    return "antler_hi" if (x + y) % 3 else "antler"


SKIN = {"*": coat, "up": coat_top, "down": under}
ANTLER = {"*": antler, "up": antler_top, "down": lambda *a: "antler_lo"}

# ---------------------------------------------------------------- 모델
M.bone("root", (-6, 0, 0))                          # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 24, 9), parent="root")           # 엉덩이 축: 일어설 때 여기서 돈다
M.cube("body", "body", (-6, 22, -13), (12, 13, 25), SKIN)
M.cube("body", "hump", (-5, 35, -12), (10, 3, 10), SKIN)               # 어깨 혹

M.bone("neck", (0, 31, -12), rx(20), parent="body")
M.cube("neck", "neck", (-3, 27, -20), (6, 8, 9), SKIN)

M.bone("hi_head", (0, 32, -19), rx(-20), parent="neck")   # 목 기울기를 상쇄해 머리는 수평
M.cube("hi_head", "head", (-3.5, 28, -26), (7, 7, 8),
       {**SKIN, "west": head_side(True), "east": head_side(False)})
M.cube("hi_head", "muzzle", (-3, 25, -32), (6, 8, 6),                   # 늘어진 큰 코
       {"*": nose, "north": nose_front, "up": coat_top})
M.cube("hi_head", "bell", (-1, 21, -25), (2, 7, 3), {"*": coat})        # 목 아래 턱살
M.cube("hi_head", "ear_l", (-7, 33, -20), (3, 2, 2), {"*": coat})
M.cube("hi_head", "ear_r", (4, 33, -20), (3, 2, 2), {"*": coat})

# 뿔: 옆으로 뻗은 줄기 + 손바닥처럼 넓적한 판 + 가장자리 가지
for s, side in (("l", -1), ("r", 1)):
    bx = -7 if side < 0 else 3                         # 줄기 시작 x
    px = -17 if side < 0 else 7                        # 판 시작 x
    ox = -17 if side < 0 else 16                       # 바깥 가장자리 x
    M.bone(f"antler_{s}", (3 * side, 35, -21), parent="hi_head")
    M.cube(f"antler_{s}", f"beam_{s}", (bx, 35, -22), (4, 2, 2), ANTLER)
    M.bone(f"palm_{s}", (7 * side, 36, -21), rz(-32 * side), parent=f"antler_{s}")
    M.cube(f"palm_{s}", f"palm_{s}", (px, 35, -25), (10, 2, 8), ANTLER)
    for i, z in enumerate((-25, -22, -19)):
        M.cube(f"palm_{s}", f"tine_{s}{i}", (ox, 37, z), (1, 3, 1), ANTLER)
    for i, x in enumerate((-14, -11) if side < 0 else (10, 13)):
        M.cube(f"palm_{s}", f"tine_{s}f{i}", (x, 37, -25), (1, 2, 1), ANTLER)

M.bone("tail", (0, 34, 12), parent="body")
M.cube("tail", "tail", (-1, 30, 12), (2, 4, 1), {"*": coat})

# 다리: 길다. 앞다리는 몸통에 붙인다 (일어서면 같이 들린다)
for name, cx, cz, parent in (("leg_fl", -3.5, -9, "body"), ("leg_fr", 3.5, -9, "body"),
                             ("leg_bl", -3.5, 8, "root"), ("leg_br", 3.5, 8, "root")):
    M.bone(name, (cx, 24, cz), parent=parent)
    M.cube(name, name, (cx - 2, 0, cz - 2), (4, 24, 4),
           {"*": leg, "north": leg_front, "up": coat, "down": lambda *a: "hoof"})

# 히트박스: 몸통(다리 포함) + 머리(뿔 포함)
M.hitbox("b_body", "body", (-12, 0, -12), (24, 38, 24))
M.hitbox("b_head", "hi_head", (-9, 21, -33), (18, 19, 16))


# ---------------------------------------------------------------- 애니메이션
def gait(L, amp, bob, extra, pace=False):
    # walk: 대각선 다리끼리 / pace(trot): 대각선이 더 빠르게
    ph = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}
    tr = {(n, "rotation"): wave(L, lambda p, s=s: rx(amp * S(p, s))) for n, s in ph.items()}
    tr[("body", "position")] = wave(L, lambda p: py(bob * S(p, 0.25, 2)))
    tr[("tail", "rotation")] = wave(L, lambda p: rz(10 * S(p)))
    tr.update(extra)
    return tr


# idle: 귀를 까딱이고 우물우물 씹기
L = 3.4
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p))),
    ("hi_head", "rotation"): keys([0, 0.4, 0.6, 0.8, 1.0, 2.0, 2.3, 3.4],
                                  [Z, rx(-2), rx(0), rx(-2), Z, Z, (0, 10, 0), Z]),
    ("neck", "rotation"): wave(L, lambda p: rx(2 * S(p))),
    ("tail", "rotation"): keys([0, 1.2, 1.4, 1.6, 3.4], [Z, Z, rz(25), rz(-15), Z]),
}, "catmullrom")

# walk: 긴 다리로 성큼성큼
L = 1.6
M.anim("walk", L, "loop", gait(L, 20, 0.4, {
    ("neck", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2))),
    ("body", "rotation"): wave(L, lambda p: rz(2 * S(p))),
}), "catmullrom")

# run: 고개를 내밀고 빠른 걸음으로 달리기
L = 0.8
M.anim("run", L, "loop", gait(L, 32, 1.0, {
    ("neck", "rotation"): wave(L, lambda p: rx(-12 + 3 * S(p, 0.1, 2))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(10)),
    ("body", "rotation"): wave(L, lambda p: rz(3 * S(p))),
}), "catmullrom")

# attack: 고개를 숙여 0.5초에 뿔로 들이받기
T = [0, 0.3, 0.5, 0.65, 1.1]
M.anim("attack", 1.1, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(-35), rx(-25), rx(-25), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(15), rx(12), Z]),
    ("body", "position"): keys(T, [Z, (0, -1, 2), (0, 0, -2), (0, 0, -1), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-10), rx(10), rx(5), Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-10), rx(10), rx(5), Z]),
})

# kick: 뒷다리로 일어서서 앞발로 번갈아 내려차기 (0.9초에 쿵)
T = [0, 0.4, 0.55, 0.7, 0.9, 1.1, 1.6]
M.anim("kick", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, rx(30), rx(32), rx(28), rx(-3), rx(-2), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(30), rx(-15), rx(40), rx(10), Z, Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-10), rx(40), rx(-15), rx(10), Z, Z]),
    ("neck", "rotation"): keys(T, [Z, rx(-20), rx(-20), rx(-20), rx(5), rx(2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-5), rx(-5), rx(-5), rx(-5), Z, Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-8), rx(-8), rx(-8), Z, Z, Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-8), rx(-8), rx(-8), Z, Z, Z]),
})

# threat: 고개를 낮추고 뿔을 좌우로 흔들며 위협
T = [0, 0.3, 0.55, 0.8, 1.05, 1.3, 1.8]
M.anim("threat", 1.8, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(-25), rx(-25), rx(-25), rx(-25), rx(-25), Z]),
    ("hi_head", "rotation"): keys(T, [Z, (-10, 0, 15), (-10, 0, -15), (-10, 0, 15),
                                      (-10, 0, -15), rx(-10), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(15), Z, rx(15), Z, Z, Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-30), rx(-30), rx(-30), rx(-30), rx(-30), Z]),
})

# bellow: 고개를 쳐들고 길게 울기
T = [0, 0.5, 1.6, 2.2]
M.anim("bellow", 2.2, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(25), rx(25), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(25), rx(25), Z]),
    ("body", "position"): keys(T, [Z, py(0.5), py(0.5), Z]),
}, "catmullrom")

# browse: 고개를 숙여 풀과 물풀 뜯기
T = [0, 0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 3.2]
M.anim("browse", 3.2, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(-70), rx(-72), rx(-68), rx(-72), rx(-68), rx(-60), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(5), rx(8), rx(2), rx(8), rx(2), rx(5), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-3), rx(-3), rx(-3), rx(-3), rx(-3), rx(-2), Z]),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-5), rz(2), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
})

# appear: 나타나서 몸을 털고 뿔을 한 번 흔들기
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0, 1.6]
M.anim("appear", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, Z, rz(7), rz(-7), rz(7), rz(-4), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-12), rz(12), rz(-12), rz(8), Z, Z]),
    ("tail", "rotation"): keys(T, [Z, Z, rz(25), rz(-25), rz(25), rz(-15), Z, Z]),
})

# death: 앞무릎을 꿇고 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 0.7, 1.2, 1.4, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-3), rz(-3), rz(90), rz(84), rz(88), rz(88)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-50), rx(-60), rx(-14), rx(-14), rx(-14), rx(-14)]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-50), rx(-60), rx(-14), rx(-14), rx(-14), rx(-14)]),
    ("body", "position"): keys(T, [Z, py(-5), py(-7), Z, Z, Z, Z]),
    ("neck", "rotation"): keys(T, [Z, rx(-20), rx(-25), rx(-15), rx(-20), rx(-22), rx(-22)]),
    ("leg_bl", "rotation"): keys(T, [Z, Z, Z, rx(14), rx(14), rx(14), rx(14)]),
})

M.save(OUT, visible_box=(2.5, 3, 1))
