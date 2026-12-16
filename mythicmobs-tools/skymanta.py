"""하늘가오리 모델 생성: python3 mythicmobs-tools/skymanta.py
결과: mythicmobs-skymanta/skymanta.bbmodel, skymanta.png
천국 하늘을 천천히 날갯짓하며 미끄러지는 큰 가오리. 날개 폭 약 4.6블록.
등은 가운데가 희고 날개 끝으로 갈수록 짙어지는 하늘색, 날개 앞가장자리에 금빛 줄,
날개 앞뒤 가장자리를 따라 옅은 띠. 배는 흰색이고 아가미 줄이 있다.
머리 앞에 앞으로 말린 머리지느러미 한 쌍, 가늘고 긴 꼬리, 꼬리 뿌리에 작은 등지느러미.
눈은 빛나지 않는 짙은 남색.

날개는 안쪽, 가운데, 바깥쪽 세 마디라서 날갯짓이 뿌리에서 끝으로 물결처럼 퍼진다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-skymanta")

M = Model("skymanta", (128, 128), {
    "sky_hi":  (238, 247, 255),
    "sky":     (210, 230, 250),
    "sky_m":   (180, 210, 240),
    "sky_d":   (142, 178, 222),
    "sky_dd":  (104, 138, 190),
    "belly":   (250, 251, 248),
    "belly_d": (226, 231, 238),
    "gill":    (170, 184, 208),
    "gold":    (240, 202, 96),
    "gold_d":  (204, 160, 62),
    "eye":     (30, 38, 62),
    "mouth":   (66, 78, 108),
}, seed=307)

SPAN = 37.0                                         # 몸 가운데에서 날개 끝까지


def solid(c):
    return lambda *a: c


def back_color(ax, y, h):
    """등 색: 가운데(ax 0)는 희고 날개 끝(ax 1)으로 갈수록 짙은 하늘색."""
    if ax < 0.25:
        c = "sky_hi"
    elif ax < 0.5:
        c = "sky"
    elif ax < 0.75:
        c = "sky_m"
    else:
        c = "sky_d"
    return c


def back_up(x0, front_gold=True):
    """윗면 칠하기. x0: 이 면의 왼쪽 끝 모델 x. 윗면은 y 0 = 앞."""
    def fn(x, y, w, h):
        ax = abs(x0 + x + 0.5) / SPAN
        if y == 0 and front_gold and ax > 0.2:
            return "gold"                                   # 날개 앞가장자리 금빛 줄
        if y == h - 1:
            return "sky_dd" if ax > 0.2 else "sky_m"        # 날개 뒷가장자리
        if ax > 0.3 and y in (3, h - 4) and h > 6:
            return "sky_m" if ax < 0.6 else "sky_dd"        # 앞뒤 가장자리를 따라가는 옅은 띠
        return back_color(ax, y, h)
    return fn


def belly_down(x, y, w, h):
    if y == 0:
        return "belly_d"                                    # 아랫면 y 0 = 뒤
    return "belly"


def side_fn(c_top, c_bot):
    def fn(x, y, w, h):
        return c_top if y == 0 else c_bot
    return fn


WING_SIDE = side_fn("sky_m", "belly_d")


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 1 and xx == 2:
            return "eye"
        return "sky" if y == 0 else "belly_d"
    return fn


def head_front(x, y, w, h):
    if y == h - 2 and 2 <= x <= w - 3:
        return "mouth"                                      # 넓은 입
    return "sky" if y == 0 else "belly"


def body_down(x, y, w, h):
    """배: 앞쪽 양옆에 아가미 줄 다섯 개 (아랫면 y 큰 쪽 = 앞)."""
    yy = h - 1 - y                                          # 0 = 앞
    if 2 <= yy <= 10 and yy % 2 == 0 and (x in (2, 3) or x in (w - 4, w - 3)):
        return "gill"
    return "belly"


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 6, 0))
M.bone("body", (0, 6, 0), parent="root")
M.cube("body", "body", (-8, 4, -9), (16, 4, 18),
       {"*": side_fn("sky", "belly_d"), "up": back_up(-8, False), "down": body_down})
M.cube("body", "hump", (-5, 8, -7), (10, 1, 13),
       {"*": solid("sky_hi"), "up": back_up(-5, False)})
M.cube("body", "dorsal", (-0.5, 9, 3), (1, 2, 3), {"*": solid("sky_m"), "up": solid("sky_d")})
# 배지느러미 (몸 뒤 양옆)
M.cube("body", "pelvic_l", (-6, 4, 8), (3, 1, 4), {"*": solid("sky_m"), "down": solid("belly")})
M.cube("body", "pelvic_r", (3, 4, 8), (3, 1, 4), {"*": solid("sky_m"), "down": solid("belly")})

# 머리 + 머리지느러미 (앞으로 말려 있다)
M.bone("hi_head", (0, 6, -9), parent="body")
M.cube("hi_head", "head", (-6, 4, -14), (12, 3, 5),
       {"*": solid("sky"), "west": head_side(True), "east": head_side(False), "north": head_front,
        "up": back_up(-6, False), "down": solid("belly")})
for s, x0 in (("l", -6), ("r", 4)):
    M.bone(f"lobe_{s}", (x0 + 1, 5, -14), parent="hi_head")
    M.cube(f"lobe_{s}", f"lobe_{s}", (x0, 4, -19), (2, 2, 5),
           {"*": solid("sky"), "down": solid("belly"), "north": solid("sky_m")})
    M.cube(f"lobe_{s}", f"lobe_{s}_tip", (x0 + (1 if s == "l" else 0), 4, -21), (1, 1, 2), {"*": solid("sky_m")})

# 날개: 세 마디 (왼쪽 = -X). 끝으로 갈수록 얇고 좁아지며 뒤로 젖혀진다
for s, sd in (("l", -1), ("r", 1)):
    def X(a, w, sd=sd):                                  # 왼쪽은 -X 로 뒤집기 (a: 몸에서 먼 쪽 시작)
        return -a - w if sd < 0 else a

    M.bone(f"wing_{s}1", (8 * sd, 6, -2), parent="body")
    x0 = X(8, 11)
    M.cube(f"wing_{s}1", f"wing_{s}1", (x0, 5, -8), (11, 2, 16),
           {"*": WING_SIDE, "up": back_up(x0), "down": belly_down})
    M.bone(f"wing_{s}2", (19 * sd, 6, -2), parent=f"wing_{s}1")
    x0 = X(19, 9)
    M.cube(f"wing_{s}2", f"wing_{s}2", (x0, 5.5, -6), (9, 1, 12),
           {"*": WING_SIDE, "up": back_up(x0), "down": belly_down})
    M.bone(f"wing_{s}3", (28 * sd, 6, -1), parent=f"wing_{s}2")
    x0 = X(28, 6)
    M.cube(f"wing_{s}3", f"wing_{s}3", (x0, 5.5, -3), (6, 1, 7),
           {"*": WING_SIDE, "up": back_up(x0), "down": belly_down})
    x0 = X(34, 3)
    M.cube(f"wing_{s}3", f"wing_{s}tip", (x0, 5.5, 0), (3, 1, 3),
           {"*": solid("sky_d"), "up": solid("sky_dd"), "down": solid("belly_d")})

# 꼬리: 두 마디, 가늘고 길다
M.bone("tail", (0, 6, 9), parent="body")
M.cube("tail", "tail1", (-1, 5, 9), (2, 2, 8), {"*": solid("sky_m"), "up": solid("sky"), "down": solid("belly_d")})
M.bone("tail2", (0, 6, 17), parent="tail")
M.cube("tail2", "tail2", (-0.5, 5.5, 17), (1, 1, 14), {"*": solid("sky_d"), "up": solid("sky_m")})
M.cube("tail2", "tail_tip", (-0.5, 5.5, 31), (1, 1, 2), {"*": solid("gold")})

# 히트박스: 몸통과 날개 안쪽
M.hitbox("b_body", "body", (-13, 2, -13), (26, 10, 26))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    return rz(a * side)


def flap(L, amp, base=0, lag=0.12, steps=12, extra=None):
    """날갯짓: 안쪽 -> 가운데 -> 바깥쪽 순서로 조금씩 늦게, 바깥으로 갈수록 크게 휜다."""
    tr = {}
    for s, sd in (("l", -1), ("r", 1)):
        for k, (g, sh) in enumerate(((1.0, 0.0), (0.7, lag), (0.6, 2 * lag))):
            tr[(f"wing_{s}{k + 1}", "rotation")] = wave(
                L, (lambda sd, g, sh, k: lambda p: lift(sd, (base if k == 0 else 0) + amp * g * S(p, sh)))(sd, g, sh, k), steps)
    tr[("body", "position")] = wave(L, lambda p: py(-amp * 0.06 * S(p, 0.05)), steps)
    tr[("body", "rotation")] = wave(L, lambda p: rx(amp * 0.08 * S(p, 0.3)), steps)
    tr[("tail", "rotation")] = wave(L, lambda p: rx(-amp * 0.15 * S(p, 0.4)), steps)
    tr[("tail2", "rotation")] = wave(L, lambda p: (-amp * 0.2 * S(p, 0.55), 4 * S(p, 0.2), 0), steps)
    for s in ("l", "r"):
        tr[(f"lobe_{s}", "rotation")] = wave(L, lambda p: rx(4 * S(p, 0.2)), steps)
    tr.update(extra or {})
    return tr


L = 3.0
M.anim("idle", L, "loop", flap(L, 10, 2, extra={
    ("root", "position"): wave(L, lambda p: py(1.2 * S(p, 0.25)), 12),
}), "catmullrom")

L = 2.0
M.anim("walk", L, "loop", flap(L, 22, 4), "catmullrom")

L = 1.0
M.anim("run", L, "loop", flap(L, 30, 4, lag=0.1, steps=10), "catmullrom")

# attack: 몸을 쳐들며 꼬리를 등 위로 휘둘러 앞쪽을 찌른다 (0.45초)
T = [0, 0.25, 0.45, 0.6, 0.9]
M.anim("attack", 0.9, "once", {
    ("body", "rotation"): keys(T, [Z, rx(14), rx(-6), rx(-4), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-35), rx(-80), rx(-60), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(-25), rx(-60), rx(-40), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 25), lift(sd, -10), lift(sd, -5), Z])
       for s, sd in (("l", -1), ("r", 1))},
})

# gust: 날개를 높이 들었다가 0.6초에 힘껏 내리쳐 돌풍을 일으킨다
T = [0, 0.4, 0.6, 0.8, 1.2]
GUST = {("body", "position"): keys(T, [Z, py(-2), py(4), py(3), Z]),
        ("body", "rotation"): keys(T, [Z, rx(-8), rx(10), rx(6), Z]),
        ("tail", "rotation"): keys(T, [Z, rx(10), rx(-15), rx(-8), Z])}
for s, sd in (("l", -1), ("r", 1)):
    GUST[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 45), lift(sd, -30), lift(sd, -15), Z])
    GUST[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 20), lift(sd, -25), lift(sd, -10), Z])
    GUST[(f"wing_{s}3", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -20), lift(sd, -10), Z])
M.anim("gust", 1.2, "once", GUST, "catmullrom")

# somersault: 평화로울 때 앞으로 크게 한 바퀴 공중제비
T = [0, 0.5, 1.0, 1.5, 2.0, 2.5]
M.anim("somersault", 2.5, "once", {
    ("root", "rotation"): keys(T, [Z, rx(-80), rx(-170), rx(-260), rx(-340), rx(-360)]),
    ("root", "position"): keys(T, [Z, py(10), py(22), py(18), py(6), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -15), lift(sd, 20), lift(sd, -10), Z])
       for s, sd in (("l", -1), ("r", 1))},
    ("tail2", "rotation"): keys(T, [Z, rx(20), rx(30), rx(20), rx(10), Z]),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-12), rz(4), Z]),
    ("tail", "rotation"): keys(T, [Z, ry(20), ry(-8), Z]),
})

# appear: 구름 위에서 날개를 펄럭이며 내려온다
T = [0, 0.5, 1.0, 1.5, 2.0]
APPEAR = {("root", "position"): keys(T, [py(40), py(26), py(12), py(3), Z]),
          ("root", "rotation"): keys(T, [rx(-20), rx(-10), rx(-5), Z, Z])}
for s, sd in (("l", -1), ("r", 1)):
    APPEAR[(f"wing_{s}1", "rotation")] = keys(T, [lift(sd, 30), lift(sd, -20), lift(sd, 25), lift(sd, -10), Z])
    APPEAR[(f"wing_{s}2", "rotation")] = keys(T, [lift(sd, 15), lift(sd, -15), lift(sd, 15), lift(sd, -5), Z])
M.anim("appear", 2.0, "once", APPEAR, "catmullrom")

# death: 배를 위로 뒤집으며 날개를 늘어뜨리고 내려앉는다 (마지막 자세 유지)
T = [0, 0.3, 1.0, 1.6, 2.2]
DEATH = {("root", "rotation"): keys(T, [Z, rz(20), rz(120), rz(175), rz(180)]),
         ("root", "position"): keys(T, [Z, py(2), py(4), py(6), py(6)]),
         ("tail", "rotation"): keys(T, [Z, rx(-10), rx(10), rx(5), rx(5)])}
for s, sd in (("l", -1), ("r", 1)):
    DEATH[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 20), lift(sd, -15), lift(sd, -20), lift(sd, -20)])
    DEATH[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -10), lift(sd, -15), lift(sd, -15)])
M.anim("death", 2.2, "hold", DEATH)

M.save(OUT, visible_box=(5, 2, 1))
