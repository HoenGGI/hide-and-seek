"""하늘가오리 모델 생성: python3 mythicmobs-tools/skymanta.py
결과: mythicmobs-skymanta/skymanta.bbmodel, skymanta.png
천국 하늘을 천천히 날갯짓하며 미끄러지는 큰 가오리. 날개 폭 약 4.8블록.
- 날개: 앞가장자리가 뒤로 휘어 젖혀지고 뒷가장자리가 안쪽으로 오목하게 들어간 진짜 가오리 날개 모양.
  안쪽, 가운데, 바깥쪽 세 마디라서 날갯짓이 뿌리에서 끝으로 물결처럼 퍼진다.
  몸 가까이는 두껍고 끝으로 갈수록 얇아진다.
- 등: 가운데가 계단처럼 둥글게 솟은 흰 하늘색, 날개 끝으로 갈수록 짙은 하늘색.
  날개 앞가장자리에 금빛 줄, 앞가장자리를 따라 휘어지는 옅은 결 줄 하나, 뒷가장자리 짙은 하늘색.
  등 가운데 옅은 등줄.
- 배: 흰색, 아가미 틈 다섯 줄씩, 날개 뒷가장자리는 옅은 회청색.
- 머리: 넓적한 머리 앞에 가로로 긴 입, 양옆에 튀어나온 눈 (빛나지 않는 짙은 남색 가는 눈).
  앞으로 뻗었다가 안쪽으로 말리는 납작한 머리지느러미 한 쌍.
- 꼬리: 세 마디로 가늘어지는 긴 꼬리와 금빛 가시 끝, 꼬리 뿌리에 작은 등지느러미.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-skymanta")

M = Model("skymanta", (256, 128), {
    "sky_hi":  (238, 247, 255),
    "sky":     (212, 232, 251),
    "sky_m":   (182, 212, 242),
    "sky_d":   (144, 182, 226),
    "sky_dd":  (104, 140, 194),
    "belly":   (250, 251, 248),
    "belly_d": (226, 232, 240),
    "gill":    (168, 184, 210),
    "gold":    (240, 202, 96),
    "gold_d":  (204, 160, 62),
    "eye":     (30, 38, 62),
    "mouth":   (66, 78, 108),
}, seed=307)

CLEAR = (0, 0, 0, 0)
BX = 7.0                                            # 몸 옆 (날개 뿌리)
SPAN = 38.0                                         # 몸 가운데에서 날개 끝까지
CY = 6.0                                            # 날개 높이


def solid(c):
    return lambda *a: c


def plane_up(cx0, cz0, up_shape, down_shape):
    """가로로 누운 판: 텍스처 칸 -> 모델 좌표 (x, z). 윗면은 y 0 = 앞, 아랫면은 y 0 = 뒤."""
    def up(x, y, w, h):
        return up_shape(cx0 + x + 0.5, cz0 + y + 0.5)

    def down(x, y, w, h):
        return down_shape(cx0 + x + 0.5, cz0 + (h - 1 - y) + 0.5)
    return {"*": solid(CLEAR), "up": up, "down": down}


# ---------------------------------------------------------------- 날개 모양
def w_t(ax):
    return (ax - BX) / (SPAN - BX)


def w_lead(t):
    """앞가장자리 z: 뿌리(-10)에서 끝(9)으로 뒤로 휘어 젖혀진다."""
    return -10 + 19 * t ** 1.25


def w_trail(t):
    """뒷가장자리 z: 가운데가 앞으로 오목하게 들어가고, 끝에서 앞가장자리와 만난다."""
    z = 10 + 1.5 * t - 4 * math.sin(math.pi * min(t, 1))
    return max(z, w_lead(t) + 0.8 + 1.5 * (1 - t))


def wing_up(x, z):
    ax = abs(x)
    t = w_t(ax)
    if t < 0 or t > 1:
        return CLEAR
    lead, trail = w_lead(t), w_trail(t)
    if z < lead or z > trail:
        return CLEAR
    if z - lead < 1.7:
        return "gold"                                       # 앞가장자리 금빛 줄 (비스듬해도 끊기지 않게 두껍게)
    if trail - z < 1.6:
        return "sky_d"                                      # 뒷가장자리
    if z - lead < 2.7 and t > 0.2:
        return "sky_hi"                                     # 금빛 줄 뒤 밝은 줄
    chord = trail - lead
    base = "sky_hi" if t < 0.3 else ("sky" if t < 0.62 else ("sky_m" if t < 0.88 else "sky_d"))
    if t > 0.15 and abs(z - (lead + 2 + (chord - 3) * 0.5)) < 0.5:
        return {"sky_hi": "sky", "sky": "sky_m", "sky_m": "sky_d", "sky_d": "sky_dd"}[base]   # 결 줄 하나
    return base


def wing_down(x, z):
    ax = abs(x)
    t = w_t(ax)
    if t < 0 or t > 1:
        return CLEAR
    lead, trail = w_lead(t), w_trail(t)
    if z < lead or z > trail:
        return CLEAR
    if trail - z < 1.6 or t > 0.85:
        return "gill"                                       # 뒷가장자리, 날개 끝은 회청색
    if z - lead < 1.7:
        return "belly_d"
    return "belly"


def side_fn(c_top, c_bot):
    def fn(x, y, w, h):
        return c_top if y == 0 else c_bot
    return fn


WING_SIDE = side_fn("sky_m", "belly_d")


# ---------------------------------------------------------------- 몸 칠하기
def body_up(x, y, w, h):
    """등: 가장자리 하늘색, 안쪽 흰 하늘색."""
    if x in (0, w - 1) or y in (0, h - 1):
        return "sky"
    return "sky_hi"


def hump_up(x, y, w, h):
    """등 혹: 가운데 등줄."""
    c = (w - 1) / 2
    if abs(x - c) < 0.6 and 1 < y < h - 1:
        return "sky"
    return "sky_hi"


def body_down(x, y, w, h):
    """배: 앞쪽 양옆에 가는 아가미 틈 다섯 줄 (아랫면 y 큰 쪽 = 앞)."""
    zz = h - 1 - y                                          # 0 = 앞
    if 1 <= zz <= 9 and zz % 2 == 1 and (1 <= x <= 4 or w - 5 <= x <= w - 2):
        return "gill"
    return "belly"


def head_front(x, y, w, h):
    if y == 1 and 2 <= x <= w - 3:
        return "mouth"                                      # 가로로 긴 입
    return "sky" if y == 0 else "belly"


def eye_fn(x, y, w, h):
    if y == 0 and 0 <= x <= 1:
        return "eye"                                        # 가는 눈 (빛나지 않음)
    return "sky" if y == 0 else "belly_d"


# ---------------------------------------------------------------- 모델
M.bone("root", (0, CY, 0))
M.bone("body", (0, CY, 0), parent="root")
M.cube("body", "body", (-8, 4, -10), (16, 4, 20),
       {"*": side_fn("sky", "belly_d"), "up": body_up, "down": body_down})
M.cube("body", "hump", (-6, 8, -8), (12, 1, 15), {"*": solid("sky"), "up": hump_up})
M.cube("body", "hump2", (-3.5, 9, -5), (7, 0.75, 9), {"*": solid("sky_hi"), "up": solid("sky_hi")})
# 배지느러미 (몸 뒤 양옆, 판)
for s, sd in (("l", -1), ("r", 1)):
    x0 = -6 if sd < 0 else 2
    M.cube("body", f"pelvic_{s}", (x0, 4.5, 9), (4, 0, 5),
           plane_up(x0, 9, lambda x, z: CLEAR if z > 13.5 - abs(abs(x) - 4) * 0.8 else "sky_m",
                    lambda x, z: CLEAR if z > 13.5 - abs(abs(x) - 4) * 0.8 else "belly_d"))

# 머리 + 눈 + 머리지느러미 (앞으로 뻗었다가 안쪽으로 말린다)
M.bone("hi_head", (0, CY, -10), parent="body")
M.cube("hi_head", "head", (-7, 4.5, -15), (14, 3, 5),
       {"*": side_fn("sky", "belly_d"), "north": head_front, "up": body_up, "down": solid("belly")})
for s, sd in (("l", -1), ("r", 1)):
    xe = -8 if sd < 0 else 7
    M.cube("hi_head", f"eye_{s}", (xe, 5.5, -14), (1, 1.5, 3),
           {"*": solid("sky"), "west": eye_fn, "east": eye_fn, "down": solid("belly_d")})
    b = f"lobe_{s}"
    x0 = -7 if sd < 0 else 5
    M.bone(b, (x0 + 1, 5.5, -15), parent="hi_head")
    M.cube(b, b, (x0, 5, -18), (2, 1, 3), {"*": solid("sky"), "up": solid("sky"), "down": solid("belly")})
    M.bone(f"{b}2", (x0 + 1, 5.5, -18), ry(-40 * sd), parent=b)
    M.cube(f"{b}2", f"{b}2", (x0 + 0.25, 5, -20.5), (1.5, 1, 2.5), {"*": solid("sky_m"), "up": solid("sky_m"), "down": solid("belly_d")})

# 날개: 세 마디 (왼쪽 = -X). 한 마디에 가로 판 하나 + 몸 가까이 두께
CUT = (BX, 18.0, 28.0, SPAN)
for s, sd in (("l", -1), ("r", 1)):
    for k in range(3):
        b = f"wing_{s}{k + 1}"
        a0, a1 = CUT[k], CUT[k + 1]
        ts = [w_t(a0 + (a1 - a0) * j / 20) for j in range(21)]
        z0 = math.floor(min(w_lead(t) for t in ts))
        z1 = math.ceil(max(w_trail(t) for t in ts))
        piv = (sd * a0, CY, w_lead(w_t(a0)) + 3)
        M.bone(b, piv, parent="body" if k == 0 else f"wing_{s}{k}")
        xa = a0 if sd > 0 else -a1
        M.cube(b, b, (xa, CY, z0), (a1 - a0, 0, z1 - z0), plane_up(xa, z0, wing_up, wing_down))
    # 두께: 몸 가까이 두 단 (위아래로 볼록)
    for (a0, a1, th, za, zb) in ((BX, 12.0, 2.0, -7.0, 7.0), (12.0, 17.0, 1.0, -5.0, 5.0)):
        xa = a0 if sd > 0 else -a1
        M.cube(f"wing_{s}1", f"wing_{s}thick{int(a0)}", (xa, CY - th / 2, za), (a1 - a0, th, zb - za),
               {"*": WING_SIDE, **plane_up(xa, za, wing_up, wing_down), "north": WING_SIDE, "south": WING_SIDE,
                "east": WING_SIDE, "west": WING_SIDE})

# 꼬리: 세 마디, 점점 가늘어진다. 뿌리에 작은 등지느러미, 끝에 금빛 가시
M.bone("tail", (0, CY, 10), parent="body")
M.cube("tail", "tail1", (-1, 5, 10), (2, 1.5, 7), {"*": solid("sky_m"), "up": solid("sky"), "down": solid("belly_d")})
M.cube("tail", "dorsal", (0, 6.5, 10), (0, 3, 4),
       {"*": solid(CLEAR), "west": lambda x, y, w, h: CLEAR if y < 3 - (x + 1) * 0.8 else "sky_m",
        "east": lambda x, y, w, h: CLEAR if y < 3 - (w - x) * 0.8 else "sky_m"})
M.bone("tail2", (0, CY, 17), parent="tail")
M.cube("tail2", "tail2", (-0.5, 5.25, 17), (1, 1, 8), {"*": solid("sky_m"), "up": solid("sky"), "down": solid("belly_d")})
M.bone("tail3", (0, CY, 25), parent="tail2")
M.cube("tail3", "tail3", (-0.5, 5.5, 25), (1, 0.75, 8), {"*": solid("sky_d"), "up": solid("sky_m")})
M.cube("tail3", "tail_tip", (-0.5, 5.25, 33), (1, 1, 2.5), {"*": solid("gold"), "up": solid("gold"), "down": solid("gold_d")})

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
    tr[("tail3", "rotation")] = wave(L, lambda p: (-amp * 0.25 * S(p, 0.7), 6 * S(p, 0.35), 0), steps)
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
    ("tail3", "rotation"): keys(T, [Z, rx(-15), rx(-40), rx(-25), Z]),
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
