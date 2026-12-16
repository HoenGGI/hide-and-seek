"""상어 모델 생성: python3 mythicmobs-tools/shark.py
결과: mythicmobs-shark/shark.bbmodel, shark.png
물고기처럼 꼬리를 좌우(Y축)로 흔들며 헤엄친다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-shark")

M = Model("shark", (128, 128), {
    "hi":       (124, 140, 156),
    "top":      (104, 119, 134),
    "shade":    (90, 104, 118),
    "belly":    (234, 236, 234),
    "belly_sh": (210, 214, 214),
    "gill":     (70, 80, 92),
    "eye":      (20, 20, 24),
    "eye_hi":   (240, 240, 240),
    "tooth":    (246, 246, 240),
    "mouth":    (180, 90, 98),
    "mouth_d":  (128, 50, 60),
    "hitbox":   (200, 40, 40),
}, seed=31)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 몹처럼: 무작위 잡티 없이 단색 + 정해진 자리의 음영만.
#   윗줄 = 밝은색, 배 경계 바로 위 1줄 = 어두운색, 배는 흰색(맨 아랫줄만 살짝 어둡게)
def side(belly_part=0.45):
    """옆면: 위는 회청색, 아래는 흰 배. 경계는 곧은 직선."""
    def fn(x, y, w, h):
        b = h if belly_part <= 0 else h - max(1, round(h * belly_part))
        if y >= b:
            return "belly_sh" if y == h - 1 and h > 3 else "belly"
        if y == 0:
            return "hi"
        if y == b - 1:
            return "shade"
        return "top"
    return fn


def body_side(front_left):
    base = side()

    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        b = h - round(h * 0.45)
        if xx in (2, 4, 6) and 3 <= y < b - 1:
            return "gill"                                  # 아가미 세 줄
        return base(x, y, w, h)
    return fn


def top(x, y, w, h):
    return "top"


def belly(x, y, w, h):
    return "belly_sh" if x in (0, w - 1) else "belly"


def teeth(x):
    return "tooth" if x % 2 == 0 else "mouth_d"


def head_side(front_left):
    base = side(0.3)

    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y in (2, 3) and xx in (3, 4):                   # 2x2 눈 + 하이라이트 1칸
            return "eye_hi" if (y == 2 and xx == 4) else "eye"
        if y == h - 1:
            if xx < 7:
                return teeth(xx)                           # 윗니는 앞쪽에만
            if xx < 10:
                return "mouth_d"                           # 입꼬리
        return base(x, y, w, h)
    return fn


def snout_front(x, y, w, h):
    if y == 2 and x in (2, w - 3):
        return "shade"                                     # 콧구멍
    if y == h - 1:
        return teeth(x + 1)
    return side(0.3)(x, y, w, h)


def snout_side(x, y, w, h):
    if y == h - 1:
        return teeth(x)
    return side(0.3)(x, y, w, h)


def mouth(x, y, w, h):
    if x in (0, w - 1) or y == 0:
        return teeth(x + y)
    return "mouth"


def jaw_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 0:
            return teeth(xx + 1) if xx < 10 else "mouth_d"  # 아랫니는 앞쪽에만
        return "belly_sh" if y == h - 1 else "belly"
    return fn


def jaw_front(x, y, w, h):
    if y == 0:
        return teeth(x + 1)
    return "belly_sh" if y == h - 1 else "belly"


def fin(x, y, w, h):
    return "shade" if h == 1 or y == h - 1 else "top"


def fin_under(x, y, w, h):
    return "belly_sh"


def hitbox_px(*_):
    return "hitbox"


def _grey_side(x, y, w, h):
    if y == 0:
        return "hi"
    return "shade" if y == h - 1 else "top"


GREY = {"*": _grey_side, "up": lambda *a: "hi", "down": lambda *a: "shade"}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 8, 0))                           # 죽을 때 배를 뒤집는 회전축 (몸 한가운데)

M.bone("body", (0, 8, -2), parent="root")
M.cube("body", "body", (-7, 1, -12), (14, 14, 22),
       {"*": side(), "west": body_side(True), "east": body_side(False), "up": top, "down": belly})

M.bone("hi_head", (0, 8, -12), parent="body")
M.cube("hi_head", "head", (-6, 4, -24), (12, 10, 12),
       {"*": side(0.3), "west": head_side(True), "east": head_side(False), "up": top,
        "down": mouth})
M.cube("hi_head", "snout", (-5, 5, -30), (10, 8, 6),
       {"*": snout_side, "north": snout_front, "up": top, "down": mouth})
M.bone("jaw", (0, 4, -14), parent="hi_head")
M.cube("jaw", "jaw", (-5, 1, -28), (10, 3, 14), {"*": jaw_front, "west": jaw_side(True), "east": jaw_side(False),
        "south": lambda *a: "belly", "up": mouth, "down": belly})

# 등지느러미: 계단식으로 쌓아 뒤로 휜 삼각형
M.bone("fin_dorsal", (0, 15, -2), parent="body")
for i, (frm, size) in enumerate((((-1, 15, -7), (2, 5, 9)), ((-1, 20, -4), (2, 4, 6)),
                                 ((-1, 24, -1), (2, 3, 3)))):
    M.cube("fin_dorsal", f"fin_dorsal{i}", frm, size, GREY)

# 가슴지느러미: 얇은 판, 아래로 비스듬히
M.bone("fin_l", (-7, 4, -6), rz(25), parent="body")
M.cube("fin_l", "fin_l", (-17, 3, -9), (10, 1, 7), {"*": fin, "down": fin_under})
M.bone("fin_r", (7, 4, -6), rz(-25), parent="body")
M.cube("fin_r", "fin_r", (7, 3, -9), (10, 1, 7), {"*": fin, "down": fin_under})

# 꼬리: 두 마디 + 위아래로 갈라진 꼬리지느러미
M.bone("tail1", (0, 8, 10), parent="body")
M.cube("tail1", "tail1", (-5, 3, 10), (10, 10, 12), {"*": side(), "up": top, "down": belly})
M.cube("tail1", "fin_dorsal2", (-1, 13, 16), (2, 2, 3), GREY)
M.cube("tail1", "fin_anal", (-1, 1, 16), (2, 2, 3), GREY)
M.bone("tail2", (0, 8, 22), parent="tail1")
M.cube("tail2", "tail2", (-3, 5, 22), (6, 6, 10), {"*": side(0.4), "up": top, "down": belly})
M.bone("tail_fin", (0, 8, 32), parent="tail2")
for i, (frm, size) in enumerate((((-1, 8, 30), (2, 6, 5)), ((-1, 14, 32), (2, 5, 4)),
                                 ((-1, 19, 34), (2, 3, 3)), ((-1, 3, 30), (2, 5, 4)),
                                 ((-1, 0, 32), (2, 3, 3)))):
    M.cube("tail_fin", f"tail_fin{i}", frm, size, GREY)

M.bone("hitbox", (0, 0, 0))                         # 1.5 x 1 블록
M.cube("hitbox", "hitbox", (-12, 0, -12), (24, 16, 24), {"*": hitbox_px}, tiny_uv=True)


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail_fin")


def swim(L, amps, body_amp, extra=None, steps=8):
    """꼬리를 좌우로 물결치듯: 뒤로 갈수록 늦고 크게."""
    tr = {(n, "rotation"): wave(L, (lambda a, sh: lambda p: ry(a * S(p, sh)))(a, i * 0.15), steps)
          for i, (n, a) in enumerate(zip(TAIL, amps))}
    tr[("body", "rotation")] = wave(L, lambda p: ry(-body_amp * S(p, -0.1)), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: ry(body_amp * 0.5 * S(p, -0.2)), steps)
    tr[("fin_l", "rotation")] = wave(L, lambda p: rz(4 * S(p, 0.25)), steps)
    tr[("fin_r", "rotation")] = wave(L, lambda p: rz(-4 * S(p, 0.25)), steps)
    tr.update(extra or {})
    return tr


L = 2.4
M.anim("idle", L, "loop", swim(L, (6, 9, 12), 2, {
    ("body", "position"): wave(L, lambda p: py(0.4 * S(p, 0, 1))),
    ("jaw", "rotation"): wave(L, lambda p: rx(-2 * (0.5 + 0.5 * S(p)))),
}), "catmullrom")

L = 1.2
M.anim("walk", L, "loop", swim(L, (12, 16, 22), 4), "catmullrom")

L = 0.6
M.anim("run", L, "loop", swim(L, (18, 24, 30), 6, {
    ("fin_l", "rotation"): wave(L, lambda p: (0, 25, -10 + 3 * S(p))),
    ("fin_r", "rotation"): wave(L, lambda p: (0, -25, 10 - 3 * S(p))),
    ("jaw", "rotation"): wave(L, lambda p: rx(-6)),
}), "catmullrom")

# attack (물기): 주둥이를 들며 입을 쩍 벌렸다가 0.4초에 덥석
T = [0, 0.25, 0.4, 0.55, 0.8]
M.anim("attack", 0.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(14), rx(-4), rx(-2), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, Z]),
    ("body", "position"): keys(T, [Z, (0, 0, 1), (0, 0, -6), (0, 0, -5), Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-10), ry(5), Z]),
})

# thrash (물고 흔들기): 덥석 문 뒤 몸을 비틀며 마구 흔든다
T = [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2]
M.anim("thrash", 1.2, "once", {
    ("jaw", "rotation"): keys(T, [Z, rx(-35), Z, Z, Z, Z, Z, rx(-15), Z]),
    ("body", "rotation"): keys(T, [Z, Z, rz(25), rz(-25), rz(25), rz(-25), rz(15), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), ry(15), ry(-15), ry(15), ry(-15), ry(8), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, Z, ry(-20), ry(20), ry(-20), ry(20), ry(-10), Z, Z]),
    ("tail2", "rotation"): keys(T, [Z, Z, ry(-25), ry(25), ry(-25), ry(25), ry(-12), Z, Z]),
})

# breach (뛰어오르기): 주둥이를 치켜들고 물 밖으로 솟구쳤다 다시 입수
T = [0, 0.25, 0.5, 0.75, 1.0, 1.2]
M.anim("breach", 1.2, "once", {
    ("root", "rotation"): keys(T, [Z, rx(25), rx(30), Z, rx(-25), Z]),
    ("root", "position"): keys(T, [Z, py(4), py(10), py(12), py(4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-35), Z, Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(25), ry(-25), ry(20), Z, Z]),
    ("tail2", "rotation"): keys(T, [Z, ry(30), ry(-30), ry(25), Z, Z]),
    ("fin_l", "rotation"): keys(T, [Z, rz(-20), rz(-25), rz(-10), Z, Z]),
    ("fin_r", "rotation"): keys(T, [Z, rz(20), rz(25), rz(10), Z, Z]),
})

# hurt
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-10), rz(4), Z]),
    ("hi_head", "rotation"): keys(T, [Z, ry(10), ry(-4), Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(-15), ry(5), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-15), Z, Z]),
})

# appear: 깊은 곳에서 꼬리를 흔들며 떠오른다
T = [0, 0.3, 0.6, 0.9, 1.2, 1.5]
M.anim("appear", 1.5, "once", {
    ("root", "position"): keys(T, [py(-10), py(-8), py(-4), py(-1), Z, Z]),
    ("root", "rotation"): keys(T, [rx(20), rx(15), rx(8), rx(3), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(15), ry(-15), ry(12), ry(-6), Z]),
    ("tail2", "rotation"): keys(T, [Z, ry(20), ry(-20), ry(15), ry(-8), Z]),
})

# death: 배를 뒤집고 둥실 떠오른 채 멈춤
T = [0, 0.4, 1.2, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(20), rz(150), rz(180), rz(180)]),
    ("root", "position"): keys(T, [Z, Z, py(2), py(3), py(3)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-15), rx(-15), rx(-15)]),
    ("tail1", "rotation"): keys(T, [Z, ry(20), ry(-10), ry(5), ry(5)]),
    ("fin_l", "rotation"): keys(T, [Z, rz(-20), rz(10), rz(15), rz(15)]),
    ("fin_r", "rotation"): keys(T, [Z, rz(20), rz(-10), rz(-15), rz(-15)]),
})

M.save(OUT, visible_box=(1.5, 1, 0.5))
