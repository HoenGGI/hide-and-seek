"""벚꽃 검(동양 도) 아이템 모델 생성: python3 custom-items/tools/cherry_sword.py

결과 (custom-items/cherry-blossom-sword/):
  resourcepack/                          리소스팩 폴더 (assets/sakura/...)
  벚꽃검_리소스팩.zip                    위 폴더를 압축한 것
  cherry_blossom_sword.json / .png       Blockbench 로 열어 볼 수 있는 모델과 텍스처

고급판 카타나 (모델 1칸에 텍스처 4칸, 색을 칸마다 계산해 그러데이션과 무늬를 그린다):
  칼날  - 길고 고르게 휜 날. 두꺼운 칼등·몸 / 얇은 날 두 단으로 깎여 단면이 쐐기 모양.
          칼등은 짙은 자줏빛 강철, 몸은 연보랏빛 강철에 시노기(능선) 빛줄, 날 쪽은 벚꽃 분홍 물결 하몬(뿌연 빛 니오이)과 흰 날.
          칼날 밑동에는 벚꽃 가지 조각(호리모노), 날 위로 흩날리는 꽃잎 무늬. 칼끝은 요코테 선이 있는 세 단 키사키.
  하바키 - 금빛 고리에 비스듬한 줄무늬
  쓰바  - 둥근 검은 옻칠 원판 (모서리를 투명하게 깎아 둥글다): 금 테두리, 꽃잎 다섯 장 벚꽃 다섯 송이, 위아래 금 셋파
  손잡이 - 흰 상어가죽 위에 짙은 자줏빛 끈을 마름모로 감고, 마름모 사이로 분홍빛 가죽이 보인다. 양옆 금 벚꽃 메누키, 대나무 못
  카시라 - 벚꽃 문양 금 마개 + 늘어진 분홍 술 (사게오)
바닐라 검 그림과 같은 자리(왼쪽 아래 손잡이 -> 오른쪽 위 칼끝)에 놓인 입체 모델이라
바닐라 `item/handheld` 의 손에 쥐는 자세를 그대로 쓴다.
모델은 세로로 세워 만든 뒤 모든 부품을 (8, 8, 8) 을 축으로 Z 방향 -45도 돌린다.
세운 상태에서 날은 +X 쪽, 등(무네)은 -X 쪽. 칼끝으로 갈수록 등 쪽으로 휜다.

(solid, blade_top, tip_face, build 는 검 세트·지팡이 세트 스크립트도 가져다 쓴다)
"""

import json
import math
import os
import shutil
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cherry-blossom-sword")
NS, NAME = "sakura", "cherry_blossom_sword"

T = 64          # 텍스처 크기 (정사각형)
D = 2           # 모델 1칸(1/16 블록)당 텍스처 칸 수

PAL = {
    # 칼날
    "mune":     (150, 140, 160),   # 칼등: 어두운 강철
    "ji":       (214, 208, 224),   # 칼 몸: 연보랏빛 강철
    "ji_hi":    (232, 228, 240),
    "hamon":    (246, 160, 194),   # 물결 무늬(하몬): 벚꽃 분홍
    "edge":     (255, 240, 246),   # 날: 거의 흰 분홍
    # 금속 장식
    "gold":     (234, 190, 112),
    "gold_d":   (184, 132, 72),
    # 쓰바, 카시라: 검은 옻칠
    "lacquer":  (46, 30, 38),
    "lacq_hi":  (78, 54, 64),
    # 벚꽃
    "petal":    (247, 168, 198),
    "petal_hi": (255, 214, 230),
    "heart":    (196, 64, 108),
    # 손잡이
    "ito":      (232, 132, 168),   # 분홍 끈
    "ito_d":    (196, 96, 134),
    "same":     (246, 242, 232),   # 흰 상어가죽
}


# ---------------------------------------------------------------- 칠하기 규칙
# fn(x, y, w, h): 면 안의 텍스처 칸 좌표. 위가 y=0 (칼끝 쪽).
# 앞(south) 면은 x=0 이 -X(칼등), 뒤(north) 면은 x=0 이 +X(날).

def solid(c):
    return lambda *a: c


def blade_top(x, y, w, h):
    # 윗면·아랫면: x=0 이 -X(칼등)
    return ("mune", "ji", "hamon", "edge")[min(3, x * 4 // w)]


def tip_face(back_first):
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x
        return ("mune", "ji_hi", "edge")[min(2, c)]
    return fn


# ================================================================ 고급판 벚꽃 검
HQ_D = 6           # 벚꽃 검은 모델 1칸당 텍스처 6칸으로 촘촘하게 그린다 (검 세트·지팡이는 D 그대로)

# 색 (칸마다 섞어 쓴다)
MUNE, MUNE_HI = (70, 48, 82), (112, 86, 128)                   # 칼등: 짙은 자줏빛 강철
JI_D, JI, JI_HI = (150, 140, 172), (196, 188, 214), (230, 226, 242)   # 칼 몸: 연보랏빛 강철
SHINOGI = (248, 246, 255)                                      # 능선 빛줄
HI_D, HI_C = (64, 28, 58), (214, 78, 136)                       # 홈(보히): 짙은 자주 + 가운데 분홍 빛줄
NIOI, HAMON, HAMON_D = (255, 222, 236), (247, 150, 190), (228, 110, 160)
EDGE = (255, 247, 251)
PETAL, PETAL_HI, HEART = (247, 160, 194), (255, 216, 232), (196, 60, 106)
GOLD_DD, GOLD_D, GOLD, GOLD_HI = (120, 78, 38), (178, 124, 62), (232, 188, 108), (255, 230, 166)
LACQ, LACQ_HI = (34, 22, 30), (70, 48, 60)
ITO_D, ITO, ITO_HI = (40, 18, 34), (74, 34, 60), (122, 66, 100)
SAME, SAME_D = (250, 238, 242), (226, 200, 212)
TASSEL_D, TASSEL, TASSEL_HI = (176, 56, 98), (232, 106, 148), (255, 176, 204)
BAMBOO = (206, 172, 112)


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def face_point(frm, to, face, x, y, w, h):
    """텍스처 칸 (x, y) -> 그 칸이 덮는 모델 표면의 점 (세운 상태 좌표). 면 그림의 위(y=0)는 +Y 쪽."""
    u, v = (x + 0.5) / w, (y + 0.5) / h
    (x0, y0, z0), (x1, y1, z1) = frm, to
    my = y1 - v * (y1 - y0)
    if face == "north":
        return x1 - u * (x1 - x0), my, z0
    if face == "south":
        return x0 + u * (x1 - x0), my, z1
    if face == "east":
        return x1, my, z1 - u * (z1 - z0)
    if face == "west":
        return x0, my, z0 + u * (z1 - z0)
    if face == "up":
        return x0 + u * (x1 - x0), y1, z0 + v * (z1 - z0)
    return x0 + u * (x1 - x0), y0, z1 - v * (z1 - z0)


def at(frm, to, fn3):
    """fn3(x, y, z, 면) -> 색 으로 여섯 면을 칠하는 칠하기 규칙. None 이면 투명."""
    return {"*": None, **{f: (lambda x, y, w, h, f=f: fn3(*face_point(frm, to, f, x, y, w, h), f))
                         for f in ("north", "south", "east", "west", "up", "down")}}


def part(name, frm, to, fn3):
    return (name, frm, to, at(frm, to, fn3))


def blossom(dx, dy, r, rot=0.0):
    """벚꽃 한 송이 안의 점인지: 0 = 바깥, 1 = 꽃잎, 2 = 꽃술(가운데). 꽃잎 끝이 살짝 패인 다섯 장."""
    d = math.hypot(dx, dy) / r
    if d < 0.28:
        return 2
    a = (math.degrees(math.atan2(dy, dx)) - rot) % 72 - 36           # 꽃잎 가운데에서 벗어난 각도
    edge = 0.62 + 0.38 * math.cos(math.radians(a * 2.2)) ** 0.5 if abs(a) < 40 else 0.5
    if abs(a) < 5:
        edge -= 0.12                                                   # 꽃잎 끝의 패임
    return 1 if d < edge else 0


# ---------------------------------------------------------------- 칼날
DY = -0.75
GUI_HALF = 7.3          # 인벤토리 칸 가운데에서 검 끝까지 허용할 거리 (칸 절반 = 8)
BX0 = 7.2               # 칼날 밑동의 칼등 x
HILT_DY = -2.0          # 손잡이·쓰바를 이만큼 내리고 그 자리만큼 칼날을 늘인다 (쥐는 자리는 거의 그대로)
HILT_TOP = 6.25         # 손잡이 쪽 좌표에서 하바키 윗면
Y_BASE, Y_TIP = HILT_TOP + HILT_DY, 32.7     # 칼날 밑동 ~ 칼끝 (모델 한계 32 - DY)


def L(y):
    """예전 칼날(6.25~28.4) 기준 높이를 지금 칼날 높이로 늘린다."""
    return Y_BASE + (y - 6.25) * (Y_TIP - Y_BASE) / (28.4 - 6.25)


Y_KISSAKI = L(25.5)
FB = 0.58               # 칼 몸(두꺼움) / 날(얇음) 나뉘는 자리 (칼등에서 날까지 0~1)


def sori(y):
    """휨: 칼끝으로 갈수록 칼등(-X) 쪽으로 고르게 휜다."""
    return -1.7 * ((y - Y_BASE) / (Y_TIP - Y_BASE)) ** 2


def width(y):
    return 2.35 - 0.4 * (y - Y_BASE) / (Y_TIP - Y_BASE)


def hamon_line(y):
    """하몬 경계 (0~1): 큰 물결과 작은 물결이 겹친 미다레."""
    return 0.6 + 0.06 * math.sin(y * 1.25) + 0.03 * math.sin(y * 3.3 + 1.2)


PETALS = [(L(y), f, r) for y, f, r in [(11.6, 0.47, 0), (13.6, 0.74, 30), (15.5, 0.43, 50), (17.4, 0.7, 10),
                                       (19.4, 0.5, 40), (21.3, 0.76, 20), (23.2, 0.46, 60), (24.7, 0.72, 25)]]
HORI = [(L(y), f) for y, f in [(7.2, 0.36), (8.3, 0.33), (9.4, 0.36), (10.5, 0.33)]]                  # 홈 안의 벚꽃 조각 (y, 위치)


def blade_color(y, f, w, face):
    """칼날 한 점의 색. f: 칼등 0 ~ 날 1."""
    if face == "west":
        return mix(MUNE, MUNE_HI, 0.3 + 0.3 * math.sin(y * 0.8))
    if face == "east" or f > 0.93:
        return EDGE
    if f < 0.07:
        return MUNE_HI if f > 0.045 else MUNE
    for py, pf, rot in PETALS:                                         # 흩날리는 꽃잎
        k = blossom((f - pf) * w, y - py, 0.42, rot)
        if k:
            return HEART if k == 2 else PETAL_HI
    hb = hamon_line(y)
    if f < 0.33:
        # 홈(보히): 밑동에서 y 20 까지, 끝은 둥글게 닫힌다
        if 0.1 < f < 0.3 and y < L(20) - 3 * ((f - 0.2) / 0.1) ** 2:
            for py, pf in HORI:
                k = blossom((f - 0.2) * w, y - py, 0.36, py * 20)
                if k:
                    return HEART if k == 2 else PETAL
            c = abs(f - 0.2) / 0.1
            return mix(HI_C, HI_D, c ** 0.6) if c < 0.45 else HI_D
        if f > 0.305:
            return SHINOGI                                             # 능선
        return mix(JI_D, JI, (f - 0.07) / 0.26)
    if f < hb:                                                         # 히라지: 하몬 쪽으로 밝아진다 (우츠리)
        return mix(JI, JI_HI, (f - 0.33) / max(0.05, hb - 0.33))
    if f < hb + 0.05:
        return NIOI                                                    # 하몬 경계의 뿌연 빛
    return mix(HAMON, HAMON_D, 0.5 + 0.5 * math.sin(y * 2.1 + f * 9))


def blade_parts():
    parts = []
    n = 24
    ys = [Y_BASE + (Y_KISSAKI - Y_BASE) * i / n for i in range(n + 1)]
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        ym = (y0 + y1) / 2
        x0, w = BX0 + sori(ym), width(ym)
        xm = x0 + w * FB

        def fn(x, y, z, face, x0=x0, w=w):
            f = (x - x0) / w
            if face in ("up", "down"):
                f = min(0.999, f)
            return blade_color(y, f, w, face)
        parts.append(part(f"body{i}", (x0, y0, 7.55), (xm, y1, 8.45), fn))
        parts.append(part(f"edge{i}", (xm, y0, 7.78), (x0 + w, y1, 8.22), fn))
    # 키사키 (칼끝): 날 쪽이 둥글게 깎여 칼등 쪽으로 모인다. 아래에 요코테(가로 선), 날 따라 분홍 보시
    ym = (Y_KISSAKI + Y_TIP) / 2
    x0, w = BX0 + sori(ym), width(ym)
    steps = [(L(a), L(b), frac, z0, z1) for a, b, frac, z0, z1 in [
        (25.5, 26.1, 0.97, 7.58, 8.42), (26.1, 26.6, 0.88, 7.6, 8.4), (26.6, 27.05, 0.76, 7.64, 8.36),
        (27.05, 27.45, 0.61, 7.68, 8.32), (27.45, 27.8, 0.45, 7.73, 8.27), (27.8, 28.1, 0.3, 7.78, 8.22),
        (28.1, 28.4, 0.16, 7.84, 8.16)]]
    for i, (y0, y1, frac, z0, z1) in enumerate(steps):
        right = x0 + w * frac

        def kfn(x, y, z, face, right=right):
            if face == "west":
                return MUNE
            if face == "east":
                return EDGE
            if y < Y_KISSAKI + 0.18:
                return SHINOGI                                         # 요코테
            d = right - x                                              # 날 끝까지 거리
            if d < 0.28:
                return EDGE
            if d < 0.6:
                return HAMON
            if d < 0.7:
                return NIOI
            return MUNE_HI if x < x0 + 0.15 else JI_HI
        parts.append(part(f"kissaki{i}", (x0, y0, z0), (right, y1, z1), kfn))
    return parts


# ---------------------------------------------------------------- 하바키, 셋파, 쓰바, 후치
CX, CZ = 8.2, 8.0        # 손잡이·쓰바 가운데
R_TSUBA = 3.1


def habaki(x, y, z, face):
    """금빛 하바키: 위가 밝고 아래가 어두운 매끈한 그러데이션 + 아래쪽 가는 띠 하나."""
    if face in ("up", "down"):
        return GOLD_D
    if 5.05 < y < 5.22:
        return GOLD_DD
    t = (y - 4.9) / (HILT_TOP - 4.9)
    return mix(GOLD_D, GOLD_HI, t ** 0.8)


def seppa(x, y, z, face):
    return GOLD_HI if face == "up" else GOLD_D if face == "down" else GOLD


def tsuba(x, y, z, face):
    dx, dz = x - CX, z - CZ
    r = math.hypot(dx, dz) / R_TSUBA
    if r > 1.0:
        return None                                                    # 모서리는 투명하게 깎아 둥글게
    if face not in ("up", "down"):                                     # 옆면: 둥근 테두리 띠만 남긴다
        if r < 0.9:
            return None
        return GOLD_HI if y > 4.55 else (GOLD_D if y < 3.95 else GOLD)
    if r > 0.9:
        return GOLD_HI if r < 0.94 else GOLD
    if r > 0.86:
        return LACQ
    a = math.degrees(math.atan2(dz, dx))
    for k in range(5):                                                 # 벚꽃 다섯 송이 (가운데에서 0.63)
        b = math.radians(18 + 72 * k)
        c = blossom(dx - 0.63 * R_TSUBA * math.cos(b), dz - 0.63 * R_TSUBA * math.sin(b), 0.27 * R_TSUBA, 72 * k)
        if c:
            return GOLD_HI if c == 2 else (PETAL_HI if math.hypot(dx, dz) / R_TSUBA > 0.66 else PETAL)
    if abs(r - 0.63) < 0.025:
        return GOLD                                                    # 꽃을 잇는 금 고리
    if 0.47 < r < 0.86:
        return None                                                    # 꽃 사이는 뚫어 새김(스카시)
    if r > 0.42:
        return GOLD_D if r > 0.45 else GOLD
    return LACQ_HI if (a % 30) < 2 else LACQ


def fuchi(x, y, z, face):
    if face in ("up", "down"):
        return GOLD_D
    return GOLD_HI if y > 3.55 else (GOLD_D if y < 3.3 else GOLD)


# ---------------------------------------------------------------- 손잡이, 메누키, 카시라, 술
GRIP0, GRIP1 = -4.5, 3.2
P_ITO = 1.5            # 마름모 한 칸 길이


def tsuka(x, y, z, face):
    if face in ("up", "down"):
        return ITO
    u = (x - 7.3) / 1.8 if face in ("north", "south") else (z - 7.2) / 1.6
    v = ((y - GRIP0) / P_ITO) % 1
    dd = abs(u - 0.5) / 0.36 + abs(v - 0.5) / 0.36
    if dd < 1:                                                         # 마름모 사이로 보이는 상어가죽
        grain = (int(x * 9) * 7 + int(y * 9) * 3 + int(z * 9) * 5) % 5 == 0
        return mix(SAME_D if grain else SAME, PETAL_HI, 0.35 * (1 - dd))
    if dd < 1.18:
        return ITO_HI                                                  # 접힌 끈의 빛
    seam = abs(((v + 0.5 + (u - 0.5) * 0.55) % 1) - 0.5) < 0.06       # 끈이 엇갈리는 줄
    return ITO_D if seam or dd > 2.1 else ITO


def menuki(x, y, z, face):
    if face in ("east", "west", "up", "down"):
        return GOLD_D
    c = blossom(x - 8.2, y - (-0.55), 0.62, 90)
    return None if not c else (HEART if c == 2 else (GOLD_HI if y > -0.55 else GOLD))


def kashira(x, y, z, face):
    if face == "down":
        c = blossom(x - CX, z - CZ, 0.85, 0)
        return (GOLD_HI if c == 2 else PETAL) if c else GOLD_D
    if face == "up":
        return GOLD_D
    return GOLD_HI if y < -5.1 else (GOLD_DD if y < -4.9 else GOLD)


def tassel(x, y, z, face):
    if y < -8.0:
        return TASSEL_HI
    k = (x * 7 + z * 5) % 1 if face in ("north", "south", "east", "west") else 0.5
    return TASSEL_D if k < 0.3 else TASSEL


def cord(x, y, z, face):
    return TASSEL_D if (y * 5) % 1 < 0.35 else TASSEL


TSUBA_STEPS = [(0.98, 0.2), (0.2, 0.98), (0.92, 0.39), (0.39, 0.92), (0.8, 0.6), (0.6, 0.8)]

HILT = [
    part("habaki", (7.05, 4.9, 7.38), (9.65, HILT_TOP, 8.62), habaki),
    part("seppa_t", (6.85, 4.65, 7.05), (9.75, 4.9, 8.95), seppa),
] + [  # 쓰바: 상자 여섯 개를 겹쳐 둥근 16각 테두리를 만든다
    part(f"tsuba_{i}", (CX - ax * R_TSUBA, 3.85, CZ - az * R_TSUBA), (CX + ax * R_TSUBA, 4.65, CZ + az * R_TSUBA), tsuba)
    for i, (ax, az) in enumerate(TSUBA_STEPS)
] + [
    part("seppa_b", (6.95, 3.6, 7.1), (9.45, 3.85, 8.9), seppa),
    part("fuchi", (7.15, 3.2, 7.1), (9.25, 3.6, 8.9), fuchi),
    part("tsuka", (7.3, GRIP0, 7.2), (9.1, GRIP1, 8.8), tsuka),
    part("menuki_f", (7.58, -1.17, 7.05), (8.82, 0.07, 7.2), menuki),
    part("menuki_b", (7.58, -1.17, 8.8), (8.82, 0.07, 8.95), menuki),
    part("mekugi_f", (8.05, 2.3, 7.1), (8.35, 2.6, 7.2), lambda *a: BAMBOO),
    part("mekugi_b", (8.05, 2.3, 8.8), (8.35, 2.6, 8.9), lambda *a: BAMBOO),
    part("kashira", (7.15, -5.3, 7.05), (9.25, GRIP0, 8.95), kashira),
    part("kashira2", (7.45, -5.6, 7.35), (8.95, -5.3, 8.65), lambda x, y, z, f: GOLD_D if f != "down" else GOLD),
    # 사게오 술: 카시라 옆 구멍에서 나와 매듭을 짓고 늘어진다
    part("cord1", (6.75, -5.25, 7.85), (7.15, -4.85, 8.15), cord),
    part("cord2", (6.35, -6.0, 7.85), (6.75, -5.0, 8.15), cord),
    part("knot", (6.1, -6.6, 7.7), (7.0, -6.0, 8.3), lambda x, y, z, f: TASSEL_D if f in ("up", "down") else
         (TASSEL if (y * 4) % 1 < 0.5 else TASSEL_HI)),
    part("tassel", (6.15, -8.4, 7.75), (6.95, -6.6, 8.25), tassel),
]

# 손잡이 쪽은 위 좌표로 칠한 뒤 통째로 HILT_DY 만큼 내린다
PARTS = blade_parts() + [(n, (f[0], f[1] + HILT_DY, f[2]), (t[0], t[1] + HILT_DY, t[2]), paint)
                         for n, f, t, paint in HILT]


# ---------------------------------------------------------------- 텍스처 배치
def face_dims(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}


def build():
    img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    px = img.load()
    cx = cy = row_h = 0
    elements = []
    for name, frm, to, paint in PARTS:
        faces = {}
        for face, (fw, fh) in face_dims(frm, to).items():
            w, h = max(1, round(fw * D)), max(1, round(fh * D))
            if cx + w > T:
                cx, cy, row_h = 0, cy + row_h, 0
            if cy + h > T:
                raise SystemExit("텍스처가 모자랍니다. T 를 키우세요")
            fn = paint.get(face) or paint["*"]
            for y in range(h):
                for x in range(w):
                    c = fn(x, y, w, h)                   # 팔레트 이름, (r, g, b), None(투명)
                    px[cx + x, cy + y] = (0, 0, 0, 0) if c is None else (PAL[c] if isinstance(c, str) else c) + (255,)
            s = 16 / T
            faces[face] = {"uv": [cx * s, cy * s, (cx + w) * s, (cy + h) * s], "texture": "#0"}
            cx += w
            row_h = max(row_h, h)
        elements.append({
            "name": name, "from": [frm[0], frm[1] + DY, frm[2]], "to": [to[0], to[1] + DY, to[2]],
            "rotation": {"angle": -45, "axis": "z", "origin": [8, 8, 8]},
            "faces": faces,
        })
    return img, elements


def glow_edges(elements):
    """벚꽃 검의 날·칼끝은 어두운 곳에서도 은은하게 빛난다."""
    for e in elements:
        if e["name"].startswith(("edge", "kissaki")):
            e["light_emission"] = 7


GRIP_SHIFT = 4.0        # 손에 쥘 때 손이 코등이가 아니라 손잡이 윗부분을 잡도록 검 전체를 칼끝 쪽으로 옮기는 거리
FLIP_CX = 8.2           # 날을 반대쪽으로 돌릴 때 기준이 되는 칼 가운데 x (손잡이 가운데와 같음)


def flip_and_shift(elements):
    """손에 들었을 때 날이 아래(앞)를 향하도록 세운 상태에서 검을 세로축으로 180도 돌리고 (날 +X -> -X),
    손이 손잡이를 잡도록 검 전체를 칼끝 방향으로 GRIP_SHIFT 만큼 옮긴다.
    부품 좌표는 -16~32 를 넘으면 안 되므로, 옮기는 것은 회전 중심(origin)을 바꿔서 한다.
    (회전 중심 o 로 돌리면 p' = R(p - o) + o 이므로, (I - R)(o - 8) = k * R(0, 1) 을 풀면 된다)"""
    a = math.radians(-45)
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = GRIP_SHIFT * -s_, GRIP_SHIFT * c          # k * R(0, 1)
    # (I - R) = [[1 - c, s], [-s, 1 - c]]
    m00, m01, m10, m11 = 1 - c, s_, -s_, 1 - c
    det = m00 * m11 - m01 * m10
    ux, uy = (m11 * tx - m01 * ty) / det, (-m10 * tx + m00 * ty) / det
    origin = [round(8 + ux, 4), round(8 + uy, 4), 8]
    swap = {"east": "west", "west": "east", "north": "south", "south": "north", "up": "up", "down": "down"}
    for e in elements:
        f, t = e["from"], e["to"]
        e["from"] = [round(2 * FLIP_CX - t[0], 4), f[1], round(16 - t[2], 4)]
        e["to"] = [round(2 * FLIP_CX - f[0], 4), t[1], round(16 - f[2], 4)]
        faces = {}
        for name, face in e["faces"].items():
            face = dict(face)
            if name in ("up", "down"):                   # 위아래 면은 그림이 180도 돌아간다
                u1, v1, u2, v2 = face["uv"]
                face["uv"] = [u2, v2, u1, v1]
            faces[swap[name]] = face
        e["faces"] = faces
        e["rotation"] = dict(e["rotation"], origin=origin)


def gui_fit():
    """인벤토리 표시: 검 길이 방향의 가운데를 칸 가운데로 옮기고, 끝이 GUI_HALF 안에 들도록 줄인다.
    (gui 변환은 크기를 줄인 다음 옮긴다. 옮기는 값은 1/16 블록 단위)"""
    y0 = min(p[1][1] for p in PARTS) + DY
    y1 = max(p[2][1] for p in PARTS) + DY
    c = (y0 + y1) / 2 - 8 + GRIP_SHIFT                 # 검 가운데가 (8, 8) 에서 축 방향으로 벗어난 거리
    half = (y1 - y0) / 2 * math.sqrt(0.5)              # 45도로 누웠을 때 가로·세로 반 길이
    s = min(1.0, GUI_HALF / half)
    t = -round(c * math.sqrt(0.5) * s, 2)              # 축 방향 (1, 1)/sqrt2 로 c 만큼 -> 반대로 옮김
    return round(s, 3), [t, t, 0]


def main():
    global D, T
    D = HQ_D
    for T in (256, 512, 1024):                         # 부품이 다 들어가는 가장 작은 텍스처
        try:
            img, elements = build()
            break
        except SystemExit:
            continue
    glow_edges(elements)
    flip_and_shift(elements)
    gui_scale, gui_move = gui_fit()
    model = {
        "parent": "minecraft:item/handheld",           # 바닐라 검과 같은 손 자세
        "textures": {"0": f"{NS}:item/{NAME}", "particle": f"{NS}:item/{NAME}"},
        "gui_light": "front",
        "display": {"gui": {"rotation": [0, 0, 0], "translation": gui_move,
                            "scale": [gui_scale] * 3}},
        "elements": elements,
    }
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    files = {
        "pack.mcmeta": json.dumps({"pack": {
            "description": "벚꽃 검 (sakura:cherry_blossom_sword)",
            "pack_format": 46,
            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
            "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2),
        f"assets/{NS}/items/{NAME}.json": json.dumps(
            {"model": {"type": "minecraft:model", "model": f"{NS}:item/{NAME}"}}, indent=2),
        f"assets/{NS}/models/item/{NAME}.json": json.dumps(model, ensure_ascii=False, indent=1),
    }
    for path, text in files.items():
        full = os.path.join(rp, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    tex = os.path.join(rp, f"assets/{NS}/textures/item/{NAME}.png")
    os.makedirs(os.path.dirname(tex), exist_ok=True)
    img.save(tex)

    # Blockbench 로 열어 보기용: 텍스처 경로를 같은 폴더의 png 로
    bb = dict(model, textures={"0": NAME, "particle": NAME})
    with open(os.path.join(OUT, f"{NAME}.json"), "w", encoding="utf-8") as f:
        json.dump(bb, f, ensure_ascii=False, indent=1)
    img.save(os.path.join(OUT, f"{NAME}.png"))

    z = os.path.join(OUT, "벚꽃검_리소스팩.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print(f"saved {len(elements)} elements, texture {T}x{T} -> {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
