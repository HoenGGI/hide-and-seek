"""철판 화덕 조리 기구 모델 생성: python3 mythicmobs-tools/cookgriddle.py
결과: mythicmobs-cookgriddle/cookgriddle.bbmodel, cookgriddle.png
요리 시스템용 설치형 조리 기구 (움직이지 않는 MythicMobs 엔티티). 폭 약 1.1블록, 높이 약 1블록 (굴뚝 포함 1.5블록).
- 화덕: 벽돌로 쌓은 낮은 상자. 앞에 아치 모양 아궁이가 뚫려 있고 안에서 불이 일렁인다. 뒤에 무쇠 굴뚝.
- 철판: 화덕 위를 덮는 두꺼운 무쇠 판. 왼쪽 위에 고기 패티 한 장이 구워지고 있다.
- 프라이팬: 오른쪽 위에 손잡이 달린 팬, 안에 채소·고기 조각. 볶을 때 팬을 튕기면 재료가 위로 뛴다.
- 뒤집개: 패티 옆에 놓인 나무 손잡이 뒤집개. 볶을 때 패티를 뒤집는다.
애니메이션: idle(불 일렁임, 자동), cook(볶고 뒤집기, 2초짜리를 요리하는 동안 반복), done(완성), place(설치)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-cookgriddle")

M = Model("cookgriddle", (256, 128), {
    "br_hi": (178, 98, 74),
    "br": [(150, 78, 58), (144, 74, 56), (156, 82, 62)],
    "br_lo": (112, 56, 44),
    "mortar": (196, 184, 164),
    "mortar_lo": (150, 140, 126),
    "soot": (38, 32, 30),
    "ir_hi": (118, 118, 124),
    "ir": (72, 72, 78),
    "ir_m": (58, 58, 64),
    "ir_lo": (44, 44, 49),
    "ir_dd": (28, 28, 32),
    "oil": (90, 84, 70),
    "wood_hi": (168, 124, 80),
    "wood": (128, 90, 56),
    "wood_lo": (92, 62, 38),
    "ember": (232, 96, 30),
    "ash": (70, 62, 58),
    "f_core": (255, 240, 170),
    "f_hi": (255, 206, 80),
    "f": (250, 150, 40),
    "f_lo": (222, 84, 24),
    "meat_hi": (178, 102, 64),
    "meat": (138, 70, 44),
    "meat_lo": (100, 48, 30),
    "sear": (70, 36, 24),
    "raw": (206, 110, 106),
    "veg_hi": (140, 196, 80),
    "veg": (92, 150, 52),
    "veg_lo": (62, 110, 36),
    "car_hi": (250, 160, 70),
    "car": (226, 120, 40),
    "onion": (236, 226, 196),
}, seed=47)

CLEAR = (0, 0, 0, 0)


# ---------------------------------------------------------------- 칠하기 규칙
def brick(x, y, w, h):
    """벽돌: 3칸 높이 줄, 줄마다 엇갈린 세로 줄눈. 맨 위는 밝은 갓돌 선."""
    if y == 0:
        return "br_hi"
    if y % 3 == 0:
        return "mortar_lo" if y == h - 1 else "mortar"
    row = y // 3
    if (x + row * 3) % 6 == 0:
        return "mortar"
    if y % 3 == 1 and (x + row * 3) % 6 == 1:
        return "br_hi"
    return "br_lo" if y == h - 1 else "br"


def brick_front(x, y, w, h):
    """앞면: 벽돌 + 가운데 아치 아궁이 (안은 그을음, 아래 숯불 선)."""
    cx = (w - 1) / 2
    aw = 3.2  # 아궁이 반폭
    top = 2.5  # 아치 꼭대기
    dx = abs(x - cx)
    if dx <= aw:
        arch_y = top + (dx / aw) ** 2 * 2.0
        if y >= arch_y:
            if y >= h - 2:
                return "ember" if (x + y) % 3 else "ash"
            return "soot"
        if y >= arch_y - 1:
            return "br_lo"  # 아치 테두리 벽돌
    return brick(x, y, w, h)


def iron_side(x, y, w, h):
    if y == 0:
        return "ir_hi"
    return "ir_dd" if y == h - 1 else "ir_m"


def griddle_top(x, y, w, h):
    """철판 윗면: 가장자리 테, 기름 자국은 비스듬한 선 두 줄, 나머지 매끈한 무쇠."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    if e == 0:
        return "ir_hi" if (x == 0 or y == 0) else "ir"
    if e == 1:
        return "ir_lo"
    if (x - y) % 9 == 0 and 3 < x < w - 4:
        return "oil"
    return "ir" if (x + y) % 4 else "ir_m"


def pan_top(x, y, w, h):
    """팬 안쪽: 테두리는 밝고 바닥은 어둡게."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    if e == 0:
        return "ir_hi"
    return "ir_dd" if e > 1 else "ir_lo"


def wood_grip(x, y, w, h):
    if y == 0:
        return "wood_hi"
    return "wood_lo" if (y == h - 1 or x % 4 == 0) else "wood"


def patty_top(x, y, w, h):
    """구운 패티 윗면: 석쇠 자국 가로 줄 두 개, 가장자리는 진하게."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    if e == 0:
        return "meat_lo"
    if y in (1, 3):
        return "sear"
    return "meat_hi"


def patty_bottom(x, y, w, h):
    """안 익은 쪽: 분홍. 뒤집으면 보인다."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    return "meat" if e == 0 else "raw"


def patty_side(x, y, w, h):
    return "meat_lo" if y == h - 1 else "meat"


def flame(tongues):
    """불꽃: 아래는 붉고 위로 갈수록 노랗다가, 혀 모양으로 갈라진 끝 (빈칸은 투명)."""
    def fn(x, y, w, h):
        k = (x * tongues) / max(1, w)
        frac = k - int(k)
        top = int(round(abs(frac - 0.5) * 2 * (h * 0.5)))
        if y < top:
            return CLEAR
        t = y / max(1, h - 1)
        if t > 0.75:
            return "f_core"
        if t > 0.45:
            return "f_hi"
        return "f" if t > 0.2 else "f_lo"
    return fn


BRICK = {"*": brick, "north": brick_front, "up": lambda *a: "br_lo", "down": lambda *a: "br_lo"}
IRON = {"*": iron_side, "up": lambda *a: "ir", "down": lambda *a: "ir_dd"}
WOOD = {"*": wood_grip, "up": lambda *a: "wood_hi", "down": lambda *a: "wood_lo"}


def solid(k):
    return {"*": lambda *a: k}


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, 0))

# 화덕: 벽돌 상자 (앞이 -Z). 안쪽 불은 아궁이 바로 뒤에 얇게 세운 불꽃 판
M.bone("stove", (0, 0, 0), parent="root")
M.cube("stove", "stove", (-8, 0, -7), (16, 9, 14), BRICK)
M.cube("stove", "stove_cap", (-8.5, 9, -7.5), (17, 0.5, 15), {"*": lambda *a: "mortar_lo", "up": lambda *a: "br_lo"})
for name, (x, w, h, t) in {"flame_c": (-2, 4, 5, 3), "flame_l": (-3, 2, 3.5, 1), "flame_r": (1, 2, 3.5, 1)}.items():
    M.bone(name, (x + w / 2, 0.5, -7.1), parent="stove")
    M.cube(name, name, (x, 0.5, -7.15), (w, h, 0.1), {"*": flame(t)})

# 굴뚝: 뒤 오른쪽, 무쇠 관 + 갓
M.cube("stove", "chimney", (4, 9.5, 4), (3, 9, 3), {**IRON, "*": lambda x, y, w, h: "ir_hi" if x == 0 else ("ir_lo" if x == w - 1 else "ir_m")})
M.cube("stove", "chimney_cap", (3.5, 18.5, 3.5), (4, 1, 4), {**IRON, "up": lambda *a: "soot"})

# 철판: 화덕 위 두꺼운 무쇠 판 (앞쪽에 손잡이 턱 두 개)
M.bone("griddle", (0, 9.5, 0), parent="root")
M.cube("griddle", "plate", (-8, 9.5, -7), (16, 1, 11), {**IRON, "up": griddle_top})
M.cube("griddle", "lip_l", (-7, 9.75, -8), (2, 0.5, 1), IRON)
M.cube("griddle", "lip_r", (5, 9.75, -8), (2, 0.5, 1), IRON)

# 패티: 철판 왼쪽 위. 뼈는 패티 가운데 (뒤집을 때 X축으로 한 바퀴)
M.bone("patty", (-4.5, 11, -2.5), parent="griddle")
M.cube("patty", "patty", (-7, 10.5, -5), (5, 1.25, 5), {"*": patty_side, "up": patty_top, "down": patty_bottom})

# 뒤집개: 패티 오른쪽 옆에 비스듬히. 뼈는 손잡이 끝 (뒤집을 때 날을 패티 밑으로 밀어 넣고 들어 올린다)
M.bone("spatula", (-0.5, 10.75, -7.5), ry(-20), parent="griddle")
M.cube("spatula", "sp_blade", (-1.75, 10.5, -3.5), (2.5, 0.25, 3), solid("ir_hi"))
M.cube("spatula", "sp_neck", (-0.75, 10.6, -5), (0.5, 0.25, 1.5), solid("ir"))
M.cube("spatula", "sp_grip", (-1, 10.5, -8.5), (1, 0.75, 3.5), WOOD)

# 프라이팬: 철판 오른쪽 위, 손잡이는 오른쪽 앞으로. 뼈는 손잡이 쪽 팬 가장자리 (튕길 때 그쪽을 축으로 앞이 들린다)
M.bone("pan", (5.5, 10.5, -3), parent="griddle")
M.cube("pan", "pan_bottom", (-1, 10.5, -6), (7, 0.5, 7), {**IRON, "up": pan_top})
M.cube("pan", "pan_wall_n", (-1.5, 10.5, -6.5), (8, 1.5, 0.5), IRON)
M.cube("pan", "pan_wall_s", (-1.5, 10.5, 1), (8, 1.5, 0.5), IRON)
M.cube("pan", "pan_wall_w", (-1.5, 10.5, -6), (0.5, 1.5, 7), IRON)
M.cube("pan", "pan_wall_e", (6, 10.5, -6), (0.5, 1.5, 7), IRON)
M.cube("pan", "pan_neck", (6.5, 11.25, -3), (1.5, 0.5, 1), IRON)
M.cube("pan", "pan_grip", (8, 11.25, -3.25), (3.5, 0.75, 1.5), WOOD)

# 팬 안 재료 (조각마다 뼈. 튕길 때 서로 다르게 뛰고 돈다)
FOOD = {
    "food_meat": ((0, 11, -5), (2, 1, 2), {"*": lambda *a: "meat", "up": lambda x, y, w, h: "sear" if (x + y) % 2 else "meat_hi"}),
    "food_veg": ((3, 11, -4.5), (2, 0.5, 2), {"*": lambda *a: "veg_lo", "up": lambda x, y, w, h: "veg_hi" if x == y else "veg"}),
    "food_car": ((0.5, 11, -1.5), (2, 0.75, 1), {"*": lambda *a: "car", "up": lambda *a: "car_hi"}),
    "food_onion": ((3.5, 11, -1.5), (1.5, 0.5, 1.5), {"*": lambda *a: "onion"}),
    "food_meat2": ((2, 11, -2.75), (1.5, 0.75, 1.5), {"*": lambda *a: "meat_lo", "up": lambda *a: "meat"}),
}
for n, (frm, size, paint) in FOOD.items():
    M.bone(n, (frm[0] + size[0] / 2, frm[1], frm[2] + size[2] / 2), parent="pan")
    M.cube(n, n, frm, size, paint)

M.hitbox("b_body", "root", (-8.5, 0, -8.5), (20, 13, 16))


# ---------------------------------------------------------------- 애니메이션
FLAMES = ("flame_c", "flame_l", "flame_r")


def flicker(L, k, big=0.0):
    out = {}
    for i, n in enumerate(FLAMES):
        sh = i * 0.33
        out[(n, "rotation")] = wave(L, lambda p, sh=sh: (0, 0, 6 * S(p, sh, k)))
        out[(n, "position")] = wave(L, lambda p, sh=sh: py(big + 0.4 * S(p, sh + 0.2, k * 2)))
    return out


L = 2.0
M.anim("idle", L, "loop", {**flicker(L, 2)}, "catmullrom")

# cook (2초): 팬을 두 번 튕겨 재료가 뛰어오르며 돌고, 그 사이 뒤집개가 패티를 뒤집는다
T = [0, 0.2, 0.35, 0.55, 0.75, 1.0, 1.2, 1.35, 1.55, 1.75, 2.0]
pan_r = [Z, rz(-10), rz(4), Z, Z, Z, rz(-10), rz(4), Z, Z, Z]
pan_p = [Z, py(1), Z, Z, Z, Z, py(1), Z, Z, Z, Z]
track = {
    ("pan", "rotation"): keys(T, pan_r),
    ("pan", "position"): keys(T, pan_p),
    **flicker(2.0, 4, big=0.6),
}
FOOD_JUMP = {"food_meat": (4, 200), "food_veg": (5, -160), "food_car": (3.5, 180),
             "food_onion": (4.5, -200), "food_meat2": (3, 140)}
for n, (hgt, spin) in FOOD_JUMP.items():
    up = [Z, py(hgt * 0.5), py(hgt), py(hgt * 0.4), Z, Z]
    rot = [Z, (spin * 0.3, spin * 0.2, 0), (spin * 0.7, spin * 0.4, 0), (spin, spin * 0.5, 0), Z, Z]
    # 같은 튕김을 두 번. 각도는 360 의 배수로 돌아오도록 마지막 회전값은 0 (같은 모습)
    tt = [0, 0.25, 0.4, 0.55, 0.7, 1.0]
    tt2 = [t + 1.0 for t in tt[1:]]
    track[(n, "position")] = keys(tt + tt2, up + up[1:])
    track[(n, "rotation")] = keys(tt + tt2, rot + rot[1:])
# 뒤집개: 0.5~1.3초에 패티 밑으로 밀고 들어 올려 뒤집기
TS = [0, 0.5, 0.65, 0.85, 1.05, 1.3, 2.0]
track[("spatula", "position")] = keys(TS, [Z, (-1.5, 0, 0.5), (-2.5, 0.2, 1.2), (-2.5, 2.5, 1.2), (-2, 0.5, 1), Z, Z])
track[("spatula", "rotation")] = keys(TS, [Z, Z, ry(-10), (-25, -10, 0), (-5, -5, 0), Z, Z])
TP = [0, 0.75, 0.85, 1.0, 1.15, 1.25, 2.0]
track[("patty", "position")] = keys(TP, [Z, Z, py(2.5), py(4), py(1.5), Z, Z])
track[("patty", "rotation")] = keys(TP, [Z, Z, rx(-60), rx(-120), rx(-170), rx(-180), rx(-180)])
M.anim("cook", 2.0, "once", track)

# done: 팬을 마지막으로 크게 한 번 튕겨 재료를 모으고, 뒤집개로 철판을 탁탁 두 번
T = [0, 0.2, 0.35, 0.55, 0.8, 0.95, 1.1, 1.25, 1.6]
M.anim("done", 1.6, "once", {
    ("pan", "rotation"): keys(T, [Z, rz(-14), rz(5), Z, Z, Z, Z, Z, Z]),
    ("pan", "position"): keys(T, [Z, py(1.5), Z, Z, Z, Z, Z, Z, Z]),
    **{(n, "position"): keys([0, 0.25, 0.4, 0.55, 1.6], [Z, py(3), py(4.5), Z, Z]) for n in FOOD_JUMP},
    ("spatula", "position"): keys(T, [Z, Z, Z, Z, py(1.5), Z, py(1.5), Z, Z]),
    ("spatula", "rotation"): keys(T, [Z, Z, Z, Z, rx(-10), Z, rx(-10), Z, Z]),
    **flicker(1.6, 2, big=0.3),
})

# place: 위에서 내려놓으며 통 튀고, 팬과 뒤집개가 달그락
T = [0, 0.25, 0.4, 0.55, 0.7, 1.0]
M.anim("place", 1.0, "once", {
    ("root", "position"): keys(T, [py(8), Z, py(1.2), Z, Z, Z]),
    ("pan", "position"): keys(T, [Z, py(1.2), Z, py(0.4), Z, Z]),
    ("spatula", "position"): keys(T, [Z, py(0.8), Z, py(0.3), Z, Z]),
    ("patty", "position"): keys(T, [Z, py(0.6), Z, Z, Z, Z]),
})

M.save(OUT, visible_box=(1.5, 1.5, 0.7))
