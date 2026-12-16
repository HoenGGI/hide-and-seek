"""검독수리 모델 생성: python3 mythicmobs-tools/eagle.py
결과: mythicmobs-eagle/eagle.bbmodel, eagle.png
짙은 갈색 깃털, 금빛 뒷머리, 갈고리 부리, 노란 발과 검은 발톱.
날개는 안쪽과 바깥쪽 두 마디이고 끝에 손가락처럼 벌어진 날개깃이 있다.
늘 하늘을 나는 몹이라 idle(활공)과 walk(날갯짓) 모두 나는 동작이다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-eagle")

M = Model("eagle", (128, 64), {
    "gold_hi":   (214, 172, 92),
    "gold":      (186, 140, 66),
    "hi":        (104, 76, 50),
    "brown":     (78, 56, 37),
    "mid":       (66, 47, 31),
    "dark":      (46, 33, 23),
    "under":     (118, 92, 66),
    "band":      (150, 132, 108),
    "beak":      (214, 196, 136),
    "cere":      (232, 196, 70),
    "beak_tip":  (54, 50, 48),
    "eye":       (40, 26, 14),
    "eye_hi":    (226, 160, 60),
    "foot":      (232, 192, 64),
    "talon":     (30, 26, 24),
}, seed=71)


# ---------------------------------------------------------------- 칠하기 규칙
def plume(x, y, w, h):
    if y == 0 and h > 2:
        return "hi"
    return "mid" if (x + y) % 4 == 0 else "brown"


def plume_top(x, y, w, h):
    return "mid" if (x + 2 * y) % 5 == 0 else "brown"


def under(x, y, w, h):
    return "under"


def wing_up(x, y, w, h):
    """날개 윗면: 윗면은 y 작은 쪽이 앞(북쪽). 뒤쪽 가장자리는 짙은 칼깃, 앞쪽 가장자리는 밝게."""
    if y >= h - 2:
        return "dark" if (x + y) % 2 == 0 else "mid"
    if y == 0:
        return "hi"
    return "mid" if (x + y) % 3 == 0 else "brown"


def wing_down(x, y, w, h):
    # 아랫면은 y 작은 쪽이 뒤(남쪽)
    if y <= 1:
        return "dark" if x % 2 == 0 else "mid"
    return "band" if (x + y) % 4 == 0 else "under"


def edge(x, y, w, h):
    return "dark"


def tail_up(x, y, w, h):
    if y >= h - 2:
        return "dark"                                      # 꼬리 끝 짙은 띠 (윗면: y 큰 쪽 = 뒤)
    return "band" if y % 3 == 0 else "mid"


def tail_down(x, y, w, h):
    return tail_up(x, h - 1 - y, w, h)                     # 아랫면: y 작은 쪽 = 뒤


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y == 1 and xx in (1, 2):
            return "dark"                                  # 눈썹뼈
        if y == 2 and xx == 1:
            return "eye_hi"
        if y == 2 and xx == 2:
            return "eye"
        if y == 0 or xx >= 3:
            return "gold" if (x + y) % 3 else "gold_hi"   # 금빛 뒷머리
        return "brown"
    return fn


def head_top(x, y, w, h):
    return "gold_hi" if (x + y) % 3 == 0 else "gold"


def beak_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if xx == 0:
            return "beak_tip"
        if xx == w - 1:
            return "cere"                                  # 부리 뿌리 노란 납막
        return "beak"
    return fn


def solid(c):
    return lambda *a: c


PLUME = {"*": plume, "up": plume_top, "down": under}
WING = {"*": edge, "up": wing_up, "down": wing_down}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 7, 0))

M.bone("body", (0, 7, 0), parent="root")
M.cube("body", "body", (-3, 4, -6), (6, 6, 12), PLUME)

M.bone("hi_head", (0, 8, -6), parent="body")
M.cube("hi_head", "head", (-2.5, 6, -11), (5, 5, 5),
       {"*": plume, "up": head_top, "west": head_side(True), "east": head_side(False),
        "south": head_top, "down": under})
M.cube("hi_head", "beak", (-1, 7, -14), (2, 3, 3),
       {"*": solid("beak"), "west": beak_side(True), "east": beak_side(False),
        "north": solid("beak_tip"), "south": solid("cere")})
M.cube("hi_head", "beak_hook", (-1, 6, -14), (2, 1, 1), {"*": solid("beak_tip")})
M.bone("beak_lo", (0, 7, -11), parent="hi_head")
M.cube("beak_lo", "beak_lo", (-1, 6, -13), (2, 1, 2), {"*": solid("beak")})

# 날개: 안쪽 + 바깥쪽 + 벌어진 날개깃 (왼쪽 = -X)
for s, side in (("l", -1), ("r", 1)):
    ix = -13 if side < 0 else 3
    ox = -22 if side < 0 else 13
    fx = -25 if side < 0 else 22
    M.bone(f"wing_{s}", (3 * side, 9, -3), parent="body")
    M.cube(f"wing_{s}", f"wing_{s}", (ix, 8, -5), (10, 1, 9), WING)
    M.bone(f"wing_{s}2", (13 * side, 9, -3), parent=f"wing_{s}")
    M.cube(f"wing_{s}2", f"wing_{s}2", (ox, 8, -4), (9, 1, 7), WING)
    for i, z in enumerate((-4, -2, 0)):
        M.cube(f"wing_{s}2", f"finger_{s}{i}", (fx, 8, z), (3, 1, 1), {"*": edge})

M.bone("tail", (0, 8, 6), parent="body")
M.cube("tail", "tail", (-3, 7, 6), (6, 1, 7), {"*": edge, "up": tail_up, "down": tail_down})

# 다리: 깃털 바지 + 노란 발. 날 때는 뒤로 접어 둔다 (발톱이 뒤쪽)
M.bone("legs", (0, 5, 1), parent="body")
for s, x0 in (("l", -2.5), ("r", 0.5)):
    M.cube("legs", f"thigh_{s}", (x0, 2, 0), (2, 3, 3), PLUME)
    M.cube("legs", f"foot_{s}", (x0, 1, 1), (2, 1, 4),
           {"*": solid("foot"), "south": solid("talon"), "down": solid("foot")})

# 히트박스: 몸통 (날개는 너무 넓어서 몸 가운데만)
M.hitbox("b_body", "body", (-8, 1, -10), (16, 11, 16))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    """날개 바깥쪽을 a도 들어 올린다 (side: 왼쪽 -1, 오른쪽 1)."""
    return rz(a * side)


def sweep(side, a):
    """날개 끝을 뒤로 a도 젖힌다."""
    return ry(-a * side)


def both(fn, *args):
    return {"l": fn(-1, *args), "r": fn(1, *args)}


def flap(L, amp, base=5, lag=0.12, outer=1.0):
    tr = {}
    for s, side in (("l", -1), ("r", 1)):
        tr[(f"wing_{s}", "rotation")] = wave(L, lambda p, sd=side: lift(sd, base + amp * S(p)), 12)
        tr[(f"wing_{s}2", "rotation")] = wave(L, lambda p, sd=side: lift(sd, amp * 0.6 * outer * S(p, lag)), 12)
    tr[("body", "position")] = wave(L, lambda p: py(-1.0 * S(p, 0.05)), 12)
    return tr


# idle: 날개를 쭉 펴고 활공. 천천히 기울며 고개를 돌려 아래를 살핀다
L = 4.0
M.anim("idle", L, "loop", {
    ("wing_l", "rotation"): wave(L, lambda p: lift(-1, 8 + 3 * S(p))),
    ("wing_r", "rotation"): wave(L, lambda p: lift(1, 8 - 3 * S(p))),
    ("wing_l2", "rotation"): wave(L, lambda p: lift(-1, -4 + 2 * S(p, 0.1))),
    ("wing_r2", "rotation"): wave(L, lambda p: lift(1, -4 - 2 * S(p, 0.1))),
    ("body", "rotation"): wave(L, lambda p: rz(5 * S(p))),
    ("body", "position"): wave(L, lambda p: py(0.8 * S(p, 0.25))),
    ("tail", "rotation"): wave(L, lambda p: (2 * S(p, 0.25), 0, -4 * S(p))),
    ("hi_head", "rotation"): keys([0, 1.0, 1.3, 2.3, 2.6, 3.6, 4.0],
                                  [Z, Z, (-15, 25, 0), (-15, 25, 0), (-10, -20, 0), (-10, -20, 0), Z]),
}, "catmullrom")

# walk: 힘차게 날갯짓
L = 0.8
M.anim("walk", L, "loop", {
    **flap(L, 32),
    ("tail", "rotation"): wave(L, lambda p: rx(4 * S(p, 0.3)), 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-3 * S(p, 0.05)), 12),
}, "catmullrom")

# run: 빠른 날갯짓
L = 0.45
M.anim("run", L, "loop", {
    **flap(L, 40, base=8),
    ("tail", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.3)), 12),
}, "catmullrom")

# dive: 날개를 반쯤 접고 머리부터 내리꽂기
T = [0, 0.25, 0.8, 1.0]
M.anim("dive", 1.0, "once", {
    ("body", "rotation"): keys(T, [Z, rx(-45), rx(-50), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(25), Z]),
    **{(f"wing_{s}", "rotation"): keys(T, [Z, (0, -55 * sd, 25 * sd), (0, -60 * sd, 28 * sd), Z])
       for s, sd in (("l", -1), ("r", 1))},
    **{(f"wing_{s}2", "rotation"): keys(T, [Z, (0, -30 * sd, -20 * sd), (0, -35 * sd, -20 * sd), Z])
       for s, sd in (("l", -1), ("r", 1))},
    ("tail", "rotation"): keys(T, [Z, rx(10), rx(10), Z]),
})

# attack: 몸을 세우고 발톱을 앞으로 내밀어 0.4초에 낚아채기
T = [0, 0.2, 0.4, 0.6, 0.9]
M.anim("attack", 0.9, "once", {
    ("body", "rotation"): keys(T, [Z, rx(30), rx(35), rx(15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-25), rx(-30), rx(-10), Z]),
    ("legs", "rotation"): keys(T, [Z, rx(110), rx(130), rx(60), Z]),
    **{(f"wing_{s}", "rotation"): keys(T, [Z, lift(sd, 45), lift(sd, -25), lift(sd, 10), Z])
       for s, sd in (("l", -1), ("r", 1))},
    **{(f"wing_{s}2", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -20), Z, Z])
       for s, sd in (("l", -1), ("r", 1))},
    ("tail", "rotation"): keys(T, [Z, rx(-20), rx(-25), rx(-10), Z]),
})

# screech: 고개를 쳐들고 부리를 벌려 날카롭게 울기
T = [0, 0.3, 0.5, 0.7, 0.9, 1.4]
M.anim("screech", 1.4, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(25), rx(30), rx(25), rx(30), Z]),
    ("beak_lo", "rotation"): keys(T, [Z, rx(-35), rx(-25), rx(-35), rx(-25), Z]),
    **{(f"wing_{s}", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, 22), lift(sd, 20), lift(sd, 22), Z])
       for s, sd in (("l", -1), ("r", 1))},
    ("tail", "rotation"): keys(T, [Z, rx(-10), rx(-12), rx(-10), rx(-12), Z]),
})

# hurt: 휘청이며 날개를 퍼덕
T = [0, 0.1, 0.25, 0.45]
M.anim("hurt", 0.45, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-18), rz(8), Z]),
    ("wing_l", "rotation"): keys(T, [Z, lift(-1, 35), lift(-1, -15), Z]),
    ("wing_r", "rotation"): keys(T, [Z, lift(1, 35), lift(1, -15), Z]),
    ("beak_lo", "rotation"): keys(T, [Z, rx(-30), Z, Z]),
})

# appear: 접은 날개를 활짝 펴며 크게 날갯짓
T = [0, 0.3, 0.6, 0.9, 1.2, 1.6]
M.anim("appear", 1.6, "once", {
    **{(f"wing_{s}", "rotation"): keys(T, [(0, -70 * sd, 60 * sd), (0, -30 * sd, 50 * sd), lift(sd, 45),
                                           lift(sd, -25), lift(sd, 35), Z])
       for s, sd in (("l", -1), ("r", 1))},
    **{(f"wing_{s}2", "rotation"): keys(T, [lift(sd, -120), lift(sd, -60), lift(sd, 20),
                                            lift(sd, -15), lift(sd, 15), Z])
       for s, sd in (("l", -1), ("r", 1))},
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(20), Z, Z, Z]),
    ("body", "position"): keys(T, [py(-4), py(-3), py(-1), py(1), py(0.5), Z]),
})

# death: 날개가 꺾이며 빙글 돌아 떨어짐 (마지막 자세 유지)
T = [0, 0.3, 0.8, 1.2, 1.6]
M.anim("death", 1.6, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(30), (0, 0, 120), (0, 0, 170), (0, 0, 175)]),
    ("root", "position"): keys(T, [Z, py(-1), py(-3), py(-4), py(-4)]),
    ("wing_l", "rotation"): keys(T, [Z, lift(-1, 40), lift(-1, -20), lift(-1, -10), lift(-1, -10)]),
    ("wing_r", "rotation"): keys(T, [Z, lift(1, -30), lift(1, 30), lift(1, 15), lift(1, 15)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(-20), rx(-25), rx(-25)]),
    ("beak_lo", "rotation"): keys(T, [Z, rx(-30), rx(-20), rx(-20), rx(-20)]),
})

M.save(OUT, visible_box=(3, 1, 1))
