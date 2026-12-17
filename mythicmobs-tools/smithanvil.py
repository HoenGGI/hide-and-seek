"""대장장이의 모루 모델 생성: python3 mythicmobs-tools/smithanvil.py
결과: mythicmobs-smithanvil/smithanvil.bbmodel, smithanvil.png
갑옷과 검을 만드는 설치형 대장간 기구 (움직이지 않는 MythicMobs 엔티티). 폭 약 1.3블록, 높이 약 1.3블록.
- 받침: 굵은 통나무 그루터기. 옆면은 세로 결 껍질, 윗면은 나이테 (선), 아래에 뿌리 넷.
- 모루: 넓은 발 -> 잘록한 허리 -> 두툼한 몸통. 한쪽 끝은 점점 가늘어지는 뿔, 반대쪽은 네모난 꼬리.
  윗면은 매끈하게 간 강철 판 (밝은 띠), 꼬리 쪽에 네모 구멍 (선).
- 망치: 모루 위에 누워 있는 쇠망치 (가죽 감은 손잡이). 작업할 때 들어 올려 내리친다.
- 집게: 그루터기 뒤쪽에 걸쳐 둔 긴 집게 (두 줄).
- 달군 쇠막대와 불티는 평소에는 몸통 안에 숨어 있다가 작업할 때만 위로 올라온다.
애니메이션: idle(가만히), work(한 번 내리치기 1초, 만드는 동안 반복), done(완성), place(설치)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, keys, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-smithanvil")

M = Model("smithanvil", (256, 128), {
    "wood_hi": (176, 132, 84),
    "wood": [(150, 108, 64), (144, 102, 60), (156, 114, 70)],
    "ring": (116, 80, 46),
    "bark_hi": (104, 76, 50),
    "bark": [(82, 58, 38), (78, 55, 36), (86, 62, 40)],
    "bark_lo": (56, 40, 26),
    "ir_hi": (150, 152, 160),
    "ir": (92, 94, 102),
    "ir_m": (72, 74, 82),
    "ir_lo": (54, 55, 62),
    "ir_dd": (34, 35, 40),
    "steel_hi": (206, 210, 218),
    "steel": (168, 172, 182),
    "steel_lo": (126, 130, 140),
    "grip": (96, 60, 36),
    "grip_lo": (66, 40, 24),
    "handle": (170, 128, 80),
    "handle_lo": (128, 92, 56),
    "hot_core": (255, 236, 150),
    "hot_hi": (255, 184, 70),
    "hot": (240, 110, 30),
    "hot_lo": (196, 58, 20),
    "spark": (255, 214, 110),
    "spark_hi": (255, 248, 200),
}, seed=47)


# ---------------------------------------------------------------- 칠하기 규칙
def bark_side(x, y, w, h):
    """통나무 껍질: 세로로 길게 갈라진 결 (줄). 맨 위는 잘린 테두리."""
    if y == 0:
        return "wood_hi"
    if y == h - 1:
        return "bark_lo"
    if (x * 3 + (y // 3)) % 7 == 0:
        return "bark_lo"
    if x % 5 == 2:
        return "bark_hi"
    return "bark"


def stump_top(x, y, w, h):
    """그루터기 윗면: 나이테 (동심 사각 고리 선)와 가운데에서 갈라진 금 한 줄."""
    e = min(x, y, w - 1 - x, h - 1 - y)
    if e == 0:
        return "bark"
    if x == w // 2 + 1 and y < h // 2:
        return "ring"
    if e % 2 == 0:
        return "ring"
    return "wood_hi" if e == 1 else "wood"


def iron_side(x, y, w, h):
    """무쇠 옆면: 위 테두리 밝고 아래로 갈수록 어둡게 (가로 띠)."""
    if y == 0:
        return "ir_hi"
    if y == h - 1:
        return "ir_dd"
    t = y / max(1, h - 1)
    return "ir" if t < 0.4 else ("ir_m" if t < 0.75 else "ir_lo")


def iron_flat(x, y, w, h):
    if y == 0 or x == 0:
        return "ir"
    return "ir_lo" if (y == h - 1 or x == w - 1) else "ir_m"


def steel_face(x, y, w, h):
    """모루 윗면: 매끈하게 간 강철. 길이 방향 밝은 띠 하나, 가장자리 어둡게, 꼬리 쪽 네모 구멍 (선)."""
    if y in (0, h - 1) or x in (0, w - 1):
        return "steel_lo"
    if x in (w - 4, w - 3) and y in (2, 3):
        return "ir_dd"
    if y == 2 and x < w - 5:
        return "steel_hi"
    return "steel"


def handle_side(x, y, w, h):
    """나무 자루: 길이 방향 결."""
    return "handle_lo" if y == h - 1 else ("handle" if (x + y) % 6 else "handle_lo")


def grip_side(x, y, w, h):
    """가죽 감은 손잡이: 비스듬히 감은 줄."""
    return "grip_lo" if (x + y) % 3 == 0 else "grip"


def hot_side(x, y, w, h):
    """달군 쇠막대: 가운데가 가장 밝고 양 끝으로 갈수록 붉다 (가로 그라데이션)."""
    d = abs(x - (w - 1) / 2) / max(1, (w - 1) / 2)
    if d < 0.3:
        return "hot_core"
    if d < 0.6:
        return "hot_hi"
    return "hot" if d < 0.85 else "hot_lo"


def spark_line(x, y, w, h):
    return "spark_hi" if x < w / 2 else "spark"


BARK = {"*": bark_side, "up": stump_top, "down": lambda *a: "bark_lo"}
IRON = {"*": iron_side, "up": lambda *a: "ir", "down": lambda *a: "ir_dd"}
HANDLE = {"*": handle_side, "east": lambda *a: "handle_lo", "west": lambda *a: "handle_lo"}


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, 0))

# 그루터기 받침과 뿌리 넷
SY = 8  # 그루터기 높이
M.bone("stump", (0, 0, 0), parent="root")
M.cube("stump", "stump", (-6, 0, -6), (12, SY, 12), BARK)
for name, frm, size in (("root_w", (-7.5, 0, -2), (1.5, 2.5, 4)), ("root_e", (6, 0, -1), (1.5, 2, 3.5)),
                        ("root_n", (-1.5, 0, -7.5), (3.5, 2, 1.5)), ("root_s", (-2.5, 0, 6), (4, 2.5, 1.5))):
    M.cube("stump", name, frm, size, {"*": bark_side, "up": lambda *a: "bark_hi", "down": lambda *a: "bark_lo"})

# 집게: 그루터기 뒤쪽 윗면에 걸쳐 둔다 (긴 손잡이 두 줄 + 앞쪽 집게 입)
M.cube("stump", "tong_a", (-5, SY, 4.2), (9, 0.6, 0.6), IRON)
M.cube("stump", "tong_b", (-5, SY, 5.2), (9, 0.6, 0.6), IRON)
M.cube("stump", "tong_jaw", (4, SY, 3.9), (2, 0.8, 2.2), {**IRON, "up": lambda *a: "ir_hi"})

# 모루: 발 -> 허리 -> 몸통 -> 강철 윗면. 왼쪽(-X)이 뿔, 오른쪽(+X)이 꼬리
AY = SY
M.bone("anvil", (0, AY, 0), parent="root")
M.cube("anvil", "foot", (-5, AY, -3.5), (10, 2, 7), {**IRON, "up": iron_flat})
M.cube("anvil", "foot_top", (-4, AY + 2, -2.5), (8, 1, 5), IRON)
M.cube("anvil", "waist", (-3, AY + 3, -2), (6, 2.5, 4), IRON)
M.cube("anvil", "body", (-6, AY + 5.5, -3), (11, 3, 6), IRON)
M.cube("anvil", "face", (-6, AY + 8.5, -3), (11, 0.75, 6), {**IRON, "up": steel_face, "*": lambda *a: "steel_lo"})
# 꼬리 (네모나게 튀어나옴)
M.cube("anvil", "heel", (5, AY + 6.5, -2.5), (2.5, 2.75, 5), {**IRON, "up": lambda *a: "steel"})
# 뿔: 세 단으로 점점 가늘어지며 끝이 살짝 처진다
M.cube("anvil", "horn_1", (-9, AY + 6.5, -2.25), (3, 2.75, 4.5), {**IRON, "up": lambda *a: "steel"})
M.cube("anvil", "horn_2", (-11.5, AY + 7, -1.5), (2.5, 2, 3), {**IRON, "up": lambda *a: "steel"})
M.cube("anvil", "horn_3", (-13.5, AY + 7.3, -0.75), (2, 1.2, 1.5), {**IRON, "up": lambda *a: "steel_hi"})

TOP = AY + 9.25  # 모루 윗면 높이

# 달군 쇠막대: 평소에는 몸통 안에 숨어 있다 (작업할 때 position 으로 윗면 위에 올린다)
HIDE = 3.0
M.bone("work", (0, TOP - HIDE, 0), parent="anvil")
M.cube("work", "billet", (-4.5, TOP - HIDE, -0.75), (7, 0.75, 1.5),
       {"*": hot_side, "east": lambda *a: "hot_lo", "west": lambda *a: "hot_lo"})

# 불티: 짧은 선 다섯 개가 사방으로. 평소에는 그루터기 속에 숨어 있다
SP_HIDE = 12.0
M.bone("sparks", (-1, TOP + 1 - SP_HIDE, 0), parent="anvil")
for i, (yr, zr, ln) in enumerate(((0, 30, 3), (180, 25, 2.5), (70, 50, 2), (-110, 40, 2.5), (130, 65, 2))):
    M.bone(f"spark{i}", (-1, TOP + 1 - SP_HIDE, 0), (0, yr, zr), parent="sparks")
    M.cube(f"spark{i}", f"spark{i}", (-1 + 0.8, TOP + 1 - SP_HIDE - 0.15, -0.15), (ln, 0.3, 0.3),
           {"*": spark_line})

# 망치: 손잡이 끝(+X 바깥)을 축으로 돈다. 쉬는 자세는 머리가 모루 윗면에 닿아 있다
HX, HY = 12, TOP + 2.5
M.bone("hammer", (HX, HY, 0), parent="root")
M.cube("hammer", "h_head", (-2, TOP, -1.25), (3, 3.5, 2.5),
       {"*": iron_side, "up": lambda *a: "ir_hi", "down": lambda *a: "steel_hi"})
M.cube("hammer", "h_band", (-2.25, TOP + 1.5, -1.5), (3.5, 1, 3), IRON)
M.cube("hammer", "h_handle", (1, HY - 0.6, -0.6), (8, 1.2, 1.2), HANDLE)
M.cube("hammer", "h_grip", (8, HY - 0.8, -0.8), (4, 1.6, 1.6), {"*": grip_side, "east": lambda *a: "grip_lo"})

M.hitbox("b_body", "root", (-10, 0, -8), (20, 16, 16))


# ---------------------------------------------------------------- 애니메이션
UP = rz(-62)          # 망치를 들어 올린 자세 (머리가 위로)
HIT = rz(-3.3)        # 머리가 달군 쇠막대 위에 닿는 각도 (쉬는 자세는 모루 윗면에 닿는다)
WORK_ON = py(HIDE)    # 쇠막대를 윗면 위로
SP_ON = py(SP_HIDE)

# idle: 가만히 (망치와 쇠막대 그대로)
M.anim("idle", 2.0, "loop", {("hammer", "rotation"): keys([0, 2.0], [Z, Z])})

# work: 들어 올렸다가 쾅 (0.42초에 닿음) -> 튕겨 오르며 불티 -> 내려놓을 준비. 1초. 만드는 동안 되풀이
T = [0, 0.3, 0.38, 0.42, 0.5, 0.65, 1.0]
M.anim("work", 1.0, "once", {
    ("hammer", "rotation"): keys(T, [rz(-15), UP, rz(-30), HIT, rz(-10), rz(-6), rz(-15)]),
    ("work", "position"): keys([0, 1.0], [WORK_ON, WORK_ON]),
    ("sparks", "position"): keys([0, 0.41, 0.42, 0.6, 0.61, 1.0], [Z, Z, SP_ON, SP_ON, Z, Z]),
    ("sparks", "rotation"): keys([0, 0.42, 0.6, 1.0], [Z, Z, ry(25), ry(25)]),
    ("anvil", "position"): keys([0, 0.41, 0.42, 0.5, 1.0], [Z, Z, py(-0.3), Z, Z]),
})

# done: 마지막으로 두 번 가볍게 두드리고, 다 된 쇠막대가 위로 떠올랐다가 식으며 들어간다
T = [0, 0.2, 0.3, 0.5, 0.6, 0.9, 1.4, 1.8]
M.anim("done", 1.8, "once", {
    ("hammer", "rotation"): keys(T, [HIT, rz(-35), HIT, rz(-35), HIT, rz(-20), rz(-8), Z]),
    ("work", "position"): keys(T, [WORK_ON, WORK_ON, WORK_ON, WORK_ON, WORK_ON, py(HIDE + 3),
                                   py(HIDE + 3.5), Z]),
    ("work", "rotation"): keys(T, [Z, Z, Z, Z, Z, ry(45), ry(120), ry(180)]),
    ("sparks", "position"): keys([0, 0.29, 0.3, 0.4, 0.41, 0.59, 0.6, 0.7, 0.71, 1.8],
                                 [Z, Z, SP_ON, SP_ON, Z, Z, SP_ON, SP_ON, Z, Z]),
})

# place: 위에서 내려놓으며 통 튀고, 망치가 달그락
T = [0, 0.25, 0.4, 0.55, 0.7, 1.0]
M.anim("place", 1.0, "once", {
    ("root", "position"): keys(T, [py(8), Z, py(1.2), Z, Z, Z]),
    ("hammer", "rotation"): keys(T, [Z, rz(-10), rz(4), rz(-3), Z, Z]),
})

M.save(OUT, visible_box=(1.6, 1.5, 0.7))
