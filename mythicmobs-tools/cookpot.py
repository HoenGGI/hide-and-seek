"""가마솥 조리 기구 모델 생성: python3 mythicmobs-tools/cookpot.py
결과: mythicmobs-cookpot/cookpot.bbmodel, cookpot.png
요리 시스템용 설치형 조리 기구 (움직이지 않는 MythicMobs 엔티티). 폭·깊이 약 1.1블록, 높이 약 1.3블록.
- 아궁이: 돌로 네모나게 두른 화덕. 앞쪽은 낮게 터 있어서 안의 장작과 불이 보인다.
- 장작 두 개가 X자로 놓이고 그 위로 불꽃 세 갈래가 일렁인다 (점이 아니라 위로 갈라지는 혀 모양).
- 가마솥: 짧은 다리 네 개로 돌 테 위에 앉은 무쇠 솥 (아래가 좁고 배가 불룩), 양옆 고리 손잡이, 테두리 안쪽으로 국물이 보인다.
- 뚜껑: 두 단 무쇠 뚜껑과 손잡이. 끓일 때 들썩이고, 다 되면 툭 튀어 오른다.
애니메이션: idle(불 일렁임, 자동), cook(보글보글 끓기, 2초짜리를 요리하는 동안 반복), done(완성), place(설치)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-cookpot")

M = Model("cookpot", (256, 128), {
    "st_hi": (150, 146, 140),
    "st": [(124, 120, 116), (118, 114, 110), (128, 124, 119)],
    "st_m": (104, 100, 97),
    "st_lo": (82, 79, 77),
    "mortar": (66, 62, 60),
    "soot": (40, 36, 36),
    "ir_hi": (112, 112, 118),
    "ir": (70, 70, 76),
    "ir_m": (56, 56, 62),
    "ir_lo": (42, 42, 47),
    "ir_dd": (28, 28, 32),
    "wood_hi": (150, 110, 70),
    "wood": (118, 84, 52),
    "bark": (78, 56, 36),
    "bark_lo": (58, 40, 26),
    "ring": (176, 136, 90),
    "ember": (232, 96, 30),
    "ember_hi": (255, 170, 60),
    "ash": (70, 62, 58),
    "f_core": (255, 240, 170),
    "f_hi": (255, 206, 80),
    "f": (250, 150, 40),
    "f_lo": (222, 84, 24),
    "stew_hi": (214, 140, 70),
    "stew": (176, 100, 46),
    "stew_lo": (140, 74, 34),
    "veg": (110, 150, 60),
}, seed=31)

CLEAR = (0, 0, 0, 0)


# ---------------------------------------------------------------- 칠하기 규칙
def stone_side(x, y, w, h):
    """돌 벽: 두 줄마다 가로 줄눈, 줄마다 엇갈린 세로 줄눈 (벽돌처럼 쌓은 돌)."""
    if y == 0:
        return "st_hi"
    if y == h - 1:
        return "st_lo"
    if (y - 1) % 2 == 1 and y < h - 1:
        return "mortar" if y % 4 == 2 else "st_m"
    row = (y - 1) // 2
    if (x + row * 3) % 6 == 0:
        return "mortar"
    return "st"


def stone_top(x, y, w, h):
    """돌 윗면: 납작한 돌 판 이음매 (선)."""
    if (x + (y // 3) * 2) % 5 == 0 and y % 3 != 0:
        return "mortar"
    if y % 3 == 0:
        return "st_m"
    return "st_hi" if (x + y) % 7 == 0 else "st"


def stone_inner(x, y, w, h):
    """불 쪽 안벽: 그을음."""
    return "soot" if y < h - 1 else "st_lo"


def iron_round(hi_at=0.3):
    """둥근 무쇠 옆면: 왼쪽에서 3할쯤에 밝은 띠, 가장자리로 갈수록 어둡게. 위아래 테두리선."""
    def fn(x, y, w, h):
        t = x / max(1, w - 1)
        d = abs(t - hi_at)
        if y == 0:
            return "ir_hi" if d < 0.25 else "ir"
        if y == h - 1:
            return "ir_dd"
        if d < 0.07:
            return "ir_hi"
        if d < 0.2:
            return "ir"
        if d < 0.45:
            return "ir_m"
        return "ir_lo"
    return fn


def iron_flat(x, y, w, h):
    if y == 0 or x == 0:
        return "ir"
    return "ir_lo" if (y == h - 1 or x == w - 1) else "ir_m"


def iron_top_ring(x, y, w, h):
    """뚜껑 윗면: 바깥 테두리 밝게, 안쪽 동심 선 하나."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    if e == 0:
        return "ir_hi" if (x < w // 2 or y < h // 2) else "ir"
    if e == 2:
        return "ir_lo"
    return "ir" if (x + y) % 5 else "ir_m"


def stew_top(x, y, w, h):
    """국물: 둥글게 도는 밝은 결 두 줄 + 건더기 조각 몇 개 (판 모양 2칸)."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if (x, y) in ((3, 3), (4, 3), (7, 6), (7, 7), (3, 8), (4, 8)):
        return "veg" if x < 5 else "wood_hi"
    if abs(r - 2.0) < 0.5 or abs(r - 4.4) < 0.45:
        return "stew_hi"
    return "stew_lo" if r > 5.2 else "stew"


def log_side(x, y, w, h):
    """나무껍질: 길이 방향 결 (줄)."""
    if y == 0:
        return "wood_hi" if x % 4 else "bark"
    if y == h - 1:
        return "bark_lo"
    return "bark_lo" if (x + y * 3) % 5 == 0 else "bark"


def log_end(x, y, w, h):
    """장작 끝: 나이테."""
    if x in (0, w - 1) or y in (0, h - 1):
        return "bark"
    return "ring" if (x + y) % 2 else "wood"


def embers(x, y, w, h):
    """숯불 바닥: 재 사이로 빨간 숯 결 (비스듬한 선)."""
    if (x + y) % 4 == 0:
        return "ember_hi"
    if (x + y) % 4 == 1:
        return "ember"
    return "ash"


def flame(tongues):
    """불꽃 옆면: 아래는 노랗고 위로 갈수록 붉다. 위쪽은 tongues 개의 혀 모양으로 갈라진다 (빈칸이 투명)."""
    def fn(x, y, w, h):
        # 혀 끝 높이: 가운데가 높고 양옆이 낮게
        k = (x * tongues) / max(1, w)
        frac = k - int(k)
        top = int(round(abs(frac - 0.5) * 2 * (h * 0.45)))
        if y < top:
            return CLEAR
        t = y / max(1, h - 1)
        if t > 0.8:
            return "f_core" if 0 < x < w - 1 else "f_hi"
        if t > 0.55:
            return "f_hi"
        if t > 0.3:
            return "f"
        return "f_lo"
    return fn


def flame_top(*a):
    return "f_lo"


def flame_bottom(*a):
    return "f_core"


STONE = {"*": stone_side, "up": stone_top, "down": lambda *a: "st_lo"}
IRON = {"*": iron_flat, "up": lambda *a: "ir", "down": lambda *a: "ir_dd"}


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, 0))

# 아궁이: 돌 테 (뒤, 왼쪽, 오른쪽, 앞 양쪽). 앞 가운데가 터 있어 장작과 불이 보인다
HH = 4  # 돌 테 높이
M.bone("hearth", (0, 0, 0), parent="root")
M.cube("hearth", "st_back", (-9, 0, 5), (18, HH, 4), {**STONE, "north": stone_inner})
M.cube("hearth", "st_left", (-9, 0, -5), (4, HH, 10), {**STONE, "west": stone_inner})
M.cube("hearth", "st_right", (5, 0, -5), (4, HH, 10), {**STONE, "east": stone_inner})
M.cube("hearth", "st_fl", (-9, 0, -9), (6, HH, 4), STONE)
M.cube("hearth", "st_fr", (3, 0, -9), (6, HH, 4), STONE)
M.cube("hearth", "st_sill", (-3, 0, -9), (6, 1, 4), STONE)
M.cube("hearth", "embers", (-5, 0, -5), (10, 0.5, 10), {"*": lambda *a: "ash", "up": embers})

# 장작 두 개 (X자)
for i, (yr, yy) in enumerate(((32, 0.5), (-32, 1.8))):
    M.bone(f"log{i}", (0, yy + 1, 0), ry(yr), parent="hearth")
    M.cube(f"log{i}", f"log{i}", (-5.5, yy, -1.2), (11, 2.2, 2.4),
           {"*": log_side, "east": log_end, "west": log_end})

# 불꽃 세 갈래 (가운데 크고 양옆 작게). 솥 바닥을 핥듯이 올라온다. 뼈마다 따로 일렁인다
for name, (x, z, w, h, d, tongues) in {
        "flame_c": (-2, -2, 4, 6.5, 4, 3),
        "flame_l": (-4.5, -1, 3, 5, 3, 2),
        "flame_r": (1.5, -1.5, 3, 5, 3, 2)}.items():
    M.bone(name, (x + w / 2, 1, z + d / 2), parent="hearth")
    M.cube(name, name, (x, 1.5, z), (w, h, d), {"*": flame(tongues), "up": flame_top, "down": flame_bottom})

# 가마솥: 짧은 다리 네 개로 돌 테 위에 올라앉아, 솥 밑으로 불이 보인다
PY = 7  # 솥 바닥 높이
M.bone("pot", (0, PY, 0), parent="root")
for lx in (-7, 5):
    for lz in (-7, 5):
        M.cube("pot", f"leg_{lx}_{lz}", (lx, HH, lz), (2, PY - HH + 1, 2), IRON)
M.cube("pot", "pot_base", (-5, PY, -5), (10, 2, 10), {**IRON, "*": iron_round(0.3)})
M.cube("pot", "pot_belly", (-7, PY + 2, -7), (14, 6, 14), {**IRON, "*": iron_round(0.3), "up": lambda *a: "ir_lo"})
M.cube("pot", "pot_shoulder", (-6, PY + 8, -6), (12, 1.5, 12), {**IRON, "*": iron_round(0.3), "up": stew_top})
# 테두리 (네 조각 고리, 안쪽으로 국물이 보인다)
R = PY + 9.5
for name, frm, size in (("rim_n", (-6.5, R, -6.5), (13, 1, 1.5)), ("rim_s", (-6.5, R, 5), (13, 1, 1.5)),
                        ("rim_w", (-6.5, R, -5), (1.5, 1, 10)), ("rim_e", (5, R, -5), (1.5, 1, 10))):
    M.cube("pot", name, frm, size, {"*": lambda *a: "ir", "up": lambda *a: "ir_hi", "down": lambda *a: "ir_dd"})
# 양옆 고리 손잡이
for sx in (-1, 1):
    x0 = -8.5 if sx < 0 else 7
    xo = -9.5 if sx < 0 else 8.5
    M.cube("pot", f"handle_{sx}_a", (x0, PY + 5, -2.5), (1.5, 3, 1), IRON)
    M.cube("pot", f"handle_{sx}_b", (x0, PY + 5, 1.5), (1.5, 3, 1), IRON)
    M.cube("pot", f"handle_{sx}_c", (xo, PY + 7, -2.5), (1, 1, 5), {**IRON, "up": lambda *a: "ir_hi"})

# 뚜껑: 납작한 판 + 가운데 볼록 + 손잡이. 뼈는 뚜껑 가운데 아래 (들썩이며 살짝 기울게)
LY = R + 1
M.bone("lid", (0, LY, 0), parent="pot")
M.cube("lid", "lid", (-6, LY, -6), (12, 1, 12), {**IRON, "up": iron_top_ring})
M.cube("lid", "lid_top", (-3.5, LY + 1, -3.5), (7, 0.75, 7), {**IRON, "up": iron_top_ring})
M.cube("lid", "knob", (-1.5, LY + 1.75, -1), (3, 1.5, 2), {**IRON, "up": lambda *a: "ir_hi"})

M.hitbox("b_body", "root", (-9, 0, -9), (18, 21, 18))  # 솥 뚜껑 손잡이까지


# ---------------------------------------------------------------- 애니메이션
FLAMES = ("flame_c", "flame_l", "flame_r")


def flicker(L, k, big=0.0):
    """불꽃 일렁임: 뼈마다 위상이 다르게 흔들리고 솟는다."""
    out = {}
    for i, n in enumerate(FLAMES):
        sh = i * 0.33
        out[(n, "rotation")] = wave(L, lambda p, sh=sh: (5 * S(p, sh, k), 12 * S(p, sh + 0.2, k), 6 * S(p, sh + 0.5, k)))
        out[(n, "position")] = wave(L, lambda p, sh=sh: py(big + 0.5 * S(p, sh + 0.1, k * 2)))
    return out


# idle: 약한 불에 불꽃만 일렁인다
L = 2.0
M.anim("idle", L, "loop", {**flicker(L, 2)}, "catmullrom")

# cook: 센 불, 뚜껑이 들썩들썩, 솥이 살짝 떤다 (2초. 요리하는 동안 MythicMobs 가 되풀이해서 튼다)
T = [0, 0.2, 0.35, 0.55, 0.7, 0.9, 1.05, 1.3, 1.45, 1.65, 1.8, 2.0]
lid_y = [0, 0.8, 0, 0.6, 0, 0.9, 0, 0.7, 0, 0.8, 0, 0]
lid_r = [Z, rz(3), Z, rx(-3), Z, rz(-3), Z, rx(3), Z, rz(2), Z, Z]
M.anim("cook", 2.0, "once", {
    **flicker(2.0, 4, big=1.0),
    ("lid", "position"): keys(T, [py(v) for v in lid_y]),
    ("lid", "rotation"): keys(T, lid_r),
    ("pot", "rotation"): keys(T, [Z, rz(0.6), Z, rz(-0.6), Z, rz(0.6), Z, rz(-0.6), Z, rz(0.5), Z, Z]),
})

# done: 뚜껑이 툭 튀어 올라 기울었다가 내려앉고, 솥이 한 번 들썩
T = [0, 0.15, 0.35, 0.6, 0.8, 0.95, 1.6]
M.anim("done", 1.6, "once", {
    ("lid", "position"): keys(T, [Z, py(3), py(3.5), py(2), py(0.4), Z, Z]),
    ("lid", "rotation"): keys(T, [Z, (-12, 20, 5), (-16, 30, 6), (-8, 20, 3), rx(-2), Z, Z]),
    ("pot", "position"): keys(T, [Z, py(0.8), Z, Z, Z, Z, Z]),
    ("pot", "rotation"): keys(T, [Z, rz(1.5), rz(-1), rz(0.5), Z, Z, Z]),
    **flicker(1.6, 2, big=0.5),
})

# place: 위에서 내려놓으며 통 튀고, 뚜껑이 달그락
T = [0, 0.25, 0.4, 0.55, 0.7, 1.0]
M.anim("place", 1.0, "once", {
    ("root", "position"): keys(T, [py(8), Z, py(1.2), Z, Z, Z]),
    ("lid", "position"): keys(T, [Z, py(1.5), Z, py(0.6), Z, Z]),
    ("lid", "rotation"): keys(T, [Z, rz(-4), rz(3), Z, Z, Z]),
})

M.save(OUT, visible_box=(1.5, 1.5, 0.7))
