"""엔더 장비 생성: python3 custom-items/tools/ender_gear.py

엔드 느낌의 3D 아이템 두 개. 스킬과 조합법은 없고, 능력치만 붙은 아이템이다 (/give, /무기 로 받는다).
  엔더 양날도끼 (ender:ender_double_axe)   네더라이트 도끼 바탕. 손잡이 양쪽으로 초승달 날이 둘
  엔더 마법책   (ender:ender_spellbook)    펼친 책 위에 엔드 수정이 떠 있다. 어느 손에 들어도 능력치가 붙는다

무늬는 점 대신 줄과 판으로만 그린다. 눈 모양은 없다.
텍스처는 모델 한 칸에 6칸 (검 세트, 벚꽃 검과 같은 밀도) 이고 3차원 위치로 칠한다 (cherry_sword.face_point).

결과 (custom-items/ender-gear/):
  resourcepack/                 리소스팩 폴더 (assets/ender/...)
  엔더장비_리소스팩.zip         위 폴더를 압축한 것
  <이름>.json / .png            Blockbench 로 열어 볼 수 있는 모델과 텍스처
  give_commands.txt             지급 명령어 (README 에 붙여 넣는다)
"""

import json
import math
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
import cherry_sword as cs  # noqa: E402  (face_point: 텍스처 칸 -> 모델 표면 점)
import sword_set as ss  # noqa: E402  (snbt, gui_fit)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "ender-gear")
NS = "ender"
D = 6                                   # 모델 1칸당 텍스처 칸 수


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- 색
OBS, OBS_HI, OBS_D = (40, 28, 58), (66, 48, 92), (22, 15, 34)          # 흑요석 같은 짙은 보라 검정
STEEL, STEEL_HI, STEEL_D = (70, 52, 106), (104, 82, 148), (46, 34, 72)  # 엔더 강철 (날 몸)
EDGE, EDGE_D = (232, 222, 252), (186, 166, 230)                          # 날끝 빛
RUNE = (196, 112, 255)                                                   # 새긴 줄 (보라 빛)
ES, ES_HI, ES_D = (222, 220, 164), (242, 240, 196), (176, 172, 116)     # 엔드 돌 색 금속
CRY, CRY_HI, CRY_D = (214, 170, 255), (246, 228, 255), (150, 96, 214)   # 엔드 수정
LEA, LEA_HI, LEA_D = (60, 40, 82), (88, 62, 116), (34, 22, 48)          # 보라 가죽
WOOD, WOOD_D = (52, 40, 66), (36, 27, 46)                               # 코러스 나무 자루
PAPER, PAPER_D, INK = (236, 230, 244), (204, 196, 220), (118, 64, 170)


def shade(base, hi, lo, face):
    """면 방향으로 밝기 (위·앞 밝게, 아래·옆 어둡게)."""
    return {"up": hi, "north": base, "south": base, "west": mix(base, lo, 0.35),
            "east": mix(base, lo, 0.35), "down": lo}[face]


# ---------------------------------------------------------------- 부품과 텍스처
class Item:
    def __init__(self, iid):
        self.id = iid
        self.parts = []          # (name, frm, to, fn3, rot, light)

    def part(self, name, frm, to, fn3, rot=None, light=0):
        assert all(-16 <= v <= 32 for v in frm + to), (name, frm, to)
        assert all(to[i] > frm[i] for i in range(3)), (name, frm, to)
        self.parts.append((name, tuple(frm), tuple(to), fn3, rot, light))

    def build(self, global_rot=None):
        for T in (256, 512, 1024, 2048):
            try:
                return self._build(T, global_rot)
            except OverflowError:
                continue
        raise SystemExit("텍스처가 모자랍니다")

    def _build(self, T, global_rot):
        img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        px = img.load()
        cx = cy = row_h = 0
        elements = []
        for name, frm, to, fn3, rot, light in self.parts:
            faces = {}
            for face, (fw, fh) in cs.face_dims(frm, to).items():
                w, h = max(1, round(fw * D)), max(1, round(fh * D))
                if cx + w > T:
                    cx, cy, row_h = 0, cy + row_h, 0
                if cy + h > T:
                    raise OverflowError
                for y in range(h):
                    for x in range(w):
                        c = fn3(*cs.face_point(frm, to, face, x, y, w, h), face)
                        px[cx + x, cy + y] = (0, 0, 0, 0) if c is None else tuple(c) + (255,)
                s = 16 / T
                faces[face] = {"uv": [round(cx * s, 5), round(cy * s, 5), round((cx + w) * s, 5), round((cy + h) * s, 5)],
                               "texture": "#0"}
                cx += w
                row_h = max(row_h, h)
            el = {"name": name, "from": list(frm), "to": list(to), "faces": faces}
            r = rot or global_rot
            if r:
                a, axis, o = r
                el["rotation"] = {"angle": a, "axis": axis, "origin": list(o)}
            if light:
                el["light_emission"] = light
            elements.append(el)
        return img, elements


# ================================================================ 엔더 양날도끼
# 세워서 만든 뒤 (8, 8, 8) 을 축으로 -45도 눕힌다 (검 세트와 같다: 손잡이 아래 = 손에 쥐는 쪽).
# 가운데 x = z = 8. 날은 x 양쪽(+x, -x)으로 뻗는다.
HEAD_Y = 18.0                           # 날 가운데 높이
SOCK_X = 1.5                            # 날 끼우는 쇠(소켓) 반 너비


def x_out(y):
    """날끝(바깥 초승달) 까지 가운데에서 떨어진 거리."""
    return 9.25 - 0.045 * (y - HEAD_Y) ** 2


def x_in(y):
    """날이 시작하는 안쪽 거리 (가운데 목은 소켓에 붙고, 위아래 뿔 쪽은 안으로 파였다)."""
    d = abs(y - HEAD_Y)
    return SOCK_X + (0.21 * (d - 1.75) ** 2 if d > 1.75 else 0)


def blade_paint(sign):
    def fn(x, y, z, face):
        r = (x - 8) * sign                                  # 가운데에서 날 쪽으로 거리
        d = x_out(y) - r                                    # 날끝까지 거리
        if face in ("north", "south"):
            if d < 0.55:
                return EDGE
            if d < 1.15:
                return mix(EDGE_D, STEEL_HI, (d - 0.55) / 0.6)
            if d < 1.45:
                return STEEL_D                              # 날과 몸 사이 홈
            if 2.9 < d < 3.35 and r > SOCK_X + 0.6:
                return RUNE                                 # 날끝을 따라 새긴 빛줄
            if abs(y - HEAD_Y) < 0.22 and r < x_out(y) - 3.3:
                return RUNE                                 # 소켓에서 빛줄까지 가로줄
            if r - x_in(y) < 0.3 and r > SOCK_X + 0.2:
                return STEEL_D                              # 안쪽(파인 쪽) 테두리 줄
            return mix(STEEL, STEEL_HI, abs(y - HEAD_Y) / 7)
        if d < 1.2:
            return EDGE_D if face in ("east", "west") else mix(EDGE_D, STEEL_HI, 0.5)
        return shade(STEEL, STEEL_HI, STEEL_D, face)
    return fn


def socket_paint(x, y, z, face):
    if face in ("north", "south"):
        if abs(y - HEAD_Y) < 0.22 or abs(x - 8) > SOCK_X - 0.25:
            return RUNE if abs(y - HEAD_Y) < 0.22 else OBS_D
        return OBS_HI if y > HEAD_Y else OBS
    return shade(OBS, OBS_HI, OBS_D, face)


def es_paint(x, y, z, face):
    return shade(ES, ES_HI, ES_D, face)


def band_paint(x, y, z, face):
    """엔드 돌 색 띠: 가운데 가로 홈 줄."""
    c = shade(ES, ES_HI, ES_D, face)
    return c


def crystal_paint(x, y, z, face):
    return shade(CRY, CRY_HI, CRY_D, face)


def gem_paint(x, y, z, face):
    if face in ("north", "south"):
        dy = abs(y - HEAD_Y)
        if dy > 0.75 or abs(x - 8) > 0.55:
            return CRY_D                                    # 테두리
        return CRY_HI if y > HEAD_Y else CRY
    return CRY_D


def shaft_paint(x, y, z, face):
    """코러스 나무 자루: 세로 결 줄."""
    if face in ("up", "down"):
        return WOOD_D
    u = x if face in ("north", "south") else z
    return WOOD_D if abs((u * 4) % 3 - 1.5) < 0.3 else shade(WOOD, mix(WOOD, (90, 70, 110), 0.5), WOOD_D, face)


def grip_paint(x, y, z, face):
    """감은 가죽 끈: 가로 띠와 띠 사이 어두운 줄."""
    if face in ("up", "down"):
        return LEA_D
    t = (y + 4) % 1.25
    if t < 0.22:
        return LEA_D
    return shade(LEA_HI if t < 0.55 else LEA, LEA_HI, LEA_D, face)


def axe():
    it = Item("ender_double_axe")
    c = 8
    # 자루 끝 수정과 폼멜
    it.part("pommel_crystal", (c - 0.5, -6.75, c - 0.5), (c + 0.5, -5.5, c + 0.5), crystal_paint, light=9)
    it.part("pommel", (c - 1.1, -5.5, c - 1.1), (c + 1.1, -4.25, c + 1.1), es_paint)
    it.part("pommel_ring", (c - 0.9, -4.25, c - 0.9), (c + 0.9, -3.75, c + 0.9), lambda *a: OBS_D)
    # 손잡이 (가죽) 과 깃
    it.part("grip", (c - 0.8, -3.75, c - 0.8), (c + 0.8, 5.5, c + 0.8), grip_paint)
    it.part("collar", (c - 1.0, 5.5, c - 1.0), (c + 1.0, 6.25, c + 1.0), es_paint)
    # 자루
    it.part("shaft", (c - 0.7, 6.25, c - 0.7), (c + 0.7, 14.5, c + 0.7), shaft_paint)
    it.part("band1", (c - 0.85, 9.0, c - 0.85), (c + 0.85, 9.5, c + 0.85), band_paint)
    # 소켓 양옆으로 내려오는 쇠 띠 (랑겟)
    for sx in (-1, 1):
        x0 = c + sx * 0.7 if sx > 0 else c - 0.95
        it.part(f"langet{sx}", (x0, 11.0, c - 0.35), (x0 + 0.25, 14.5, c + 0.35), es_paint)
    # 소켓 (날 끼우는 쇠), 위아래 띠, 가운데 수정
    it.part("socket", (c - SOCK_X, 14.5, c - 1.1), (c + SOCK_X, 21.5, c + 1.1), socket_paint)
    it.part("bind_lo", (c - SOCK_X - 0.25, 14.0, c - 1.35), (c + SOCK_X + 0.25, 15.0, c + 1.35), band_paint)
    it.part("bind_hi", (c - SOCK_X - 0.25, 21.0, c - 1.35), (c + SOCK_X + 0.25, 22.0, c + 1.35), band_paint)
    it.part("gem", (c - 0.75, HEAD_Y - 1.0, c - 1.3), (c + 0.75, HEAD_Y + 1.0, c + 1.3), gem_paint, light=9)
    # 위 수정 가시
    it.part("spike1", (c - 0.8, 22.0, c - 0.8), (c + 0.8, 23.5, c + 0.8), crystal_paint, light=9)
    it.part("spike2", (c - 0.55, 23.5, c - 0.55), (c + 0.55, 25.0, c + 0.55), crystal_paint, light=9)
    it.part("spike3", (c - 0.3, 25.0, c - 0.3), (c + 0.3, 26.25, c + 0.3), crystal_paint, light=9)
    # 날: 0.5칸 높이 조각을 쌓아 초승달을 만든다. 몸(두꺼움) + 날끝(얇음)
    STEP = 0.5
    y = 11.5
    while y < 24.5 - 1e-6:
        ym = y + STEP / 2
        xi, xo = x_in(ym), x_out(ym)
        xe = xo - 1.2                                       # 날끝 띠 시작
        for sign in (1, -1):
            paint = blade_paint(sign)
            if xe - xi > 0.05:
                a, b = sorted((c + sign * xi, c + sign * xe))
                it.part(f"blade{sign}_{y}", (round(a, 3), y, c - 0.5), (round(b, 3), y + STEP, c + 0.5), paint)
            e0 = max(xi, xe)
            a, b = sorted((c + sign * e0, c + sign * xo))
            it.part(f"edge{sign}_{y}", (round(a, 3), y, c - 0.25), (round(b, 3), y + STEP, c + 0.25), paint)
        y += STEP
    img, els = it.build(global_rot=(-45, "z", [8, 8, 8]))
    gui_scale, gui_move = ss.gui_fit(els, half_max=7.6)
    model = {
        "parent": "minecraft:item/handheld",
        "textures": {"0": f"{NS}:item/{it.id}", "particle": f"{NS}:item/{it.id}"},
        "gui_light": "front",
        "display": {
            "gui": {"rotation": [0, 0, 0], "translation": gui_move, "scale": [gui_scale] * 3},
            # 1인칭: 큰 도끼라 바닐라 도끼보다 조금 작게 들어 날이 화면 안에 보이게 한다
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.55, 0.55, 0.55]},
            "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.55, 0.55, 0.55]}},
        "elements": els,
    }
    return img, model


# ================================================================ 엔더 마법책
# 펼친 책. 책등은 z 방향 (앞뒤), 책장은 위(+y)를 본다. 양쪽 표지는 z 축으로 22.5도씩 들려 V 자로 벌어진다.
# 책 위에는 엔드 수정이 떠 있고 (y 45도 회전), 책등 위쪽에서 보라 책갈피 끈이 늘어진다.
BC = 8.0          # 책등 x
BY = 4.0          # 책등 높이 (표지 회전 중심)
Z0, Z1 = 2.0, 14.0


def cover_paint(x, y, z, face):
    """보라 가죽 표지. 바깥(아래) 면에 엔드 돌 색 테 줄과 가운데 마름모 줄."""
    if face == "down":
        u, v = abs(x - BC), abs(z - 8)
        if min(abs(u - 7.0), abs(v - 6.0)) < 0.3 and u < 7.4 and v < 6.4:
            return ES_D
        if abs(abs(u - 4.2) + v * 0.8 - 2.4) < 0.22:
            return RUNE
        return LEA
    if face == "up":
        return LEA_D
    return shade(LEA, LEA_HI, LEA_D, face)


def corner_paint(x, y, z, face):
    return shade(ES, ES_HI, ES_D, face)


def pages_paint(side):
    def fn(x, y, z, face):
        u = abs(x - BC)                                     # 책등에서 거리
        if face == "up":
            if u < 0.5:
                return PAPER_D                              # 가운데 접힌 골
            if z < Z0 + 1.2 or z > Z1 - 1.2 or u > 6.3:
                return PAPER                                # 여백
            if side < 0:
                # 왼쪽: 글줄 (가로 줄, 길이가 조금씩 다르다)
                row = (z - (Z0 + 1.4)) / 0.9
                if abs(row - round(row)) < 0.16 and u < 6.0 - (round(row) % 3) * 0.9:
                    return INK
                return PAPER
            # 오른쪽: 원과 가로지르는 선으로 그린 마법진
            cxp, czp = 3.6, 8.0
            r = math.hypot(u - cxp, z - czp)
            if abs(r - 2.6) < 0.16 or abs(r - 1.5) < 0.14:
                return INK
            if r < 2.6 and (abs(u - cxp) < 0.12 or abs(z - czp) < 0.12 or abs(abs(u - cxp) - abs(z - czp)) < 0.14):
                return RUNE if r < 1.5 else INK
            return PAPER
        if face in ("north", "south", "east", "west"):
            # 책장 옆면: 가로 종이 줄
            return PAPER_D if (y * 5) % 1 < 0.35 else PAPER
        return PAPER_D
    return fn


def spine_paint(x, y, z, face):
    if face in ("north", "south"):
        return LEA_D
    return ES_D if abs((z - 2) % 3 - 1.5) < 0.25 else shade(LEA, LEA_HI, LEA_D, face)


def ribbon_paint(x, y, z, face):
    return RUNE if face in ("north", "south") else mix(RUNE, LEA, 0.4)


def book():
    it = Item("ender_spellbook")
    for side, ang in ((-1, -22.5), (1, 22.5)):
        rot = (ang, "z", [BC, BY, 8])
        lo, hi = (BC - 7.5, BC) if side < 0 else (BC, BC + 7.5)
        it.part(f"cover{side}", (lo, BY - 0.6, Z0 - 0.5), (hi, BY + 0.1, Z1 + 0.5), cover_paint, rot)
        plo, phi = (BC - 6.9, BC) if side < 0 else (BC, BC + 6.9)
        it.part(f"pages{side}", (plo, BY + 0.1, Z0), (phi, BY + 1.6, Z1), pages_paint(side), rot)
        # 표지 바깥 모서리 쇠 (엔드 돌 색), 앞뒤 두 개
        ex = (BC - 7.7, BC - 6.2) if side < 0 else (BC + 6.2, BC + 7.7)
        for zz in ((Z0 - 0.7, Z0 + 0.8), (Z1 - 0.8, Z1 + 0.7)):
            it.part(f"corner{side}_{zz[0]}", (ex[0], BY - 0.75, zz[0]), (ex[1], BY + 0.25, zz[1]), corner_paint, rot)
    # 책등 (둥근 등을 두 단으로)
    it.part("spine", (BC - 0.9, BY - 1.1, Z0 - 0.5), (BC + 0.9, BY - 0.2, Z1 + 0.5), spine_paint)
    # 책갈피 끈: 가운데 골을 따라 놓였다가 위쪽(남쪽) 가장자리 밖으로 조금 늘어진다
    it.part("ribbon", (BC - 0.3, BY + 1.6, 9.0), (BC + 0.3, BY + 1.65, Z1 + 0.6), ribbon_paint)
    it.part("ribbon_end", (BC - 0.3, BY - 0.4, Z1 + 0.55), (BC + 0.3, BY + 1.65, Z1 + 0.6), ribbon_paint)
    # 떠 있는 엔드 수정: y 45도로 돌린 마름모 기둥 (가운데가 가장 넓다)
    q = (45, "y", [8, 11, 8])
    for i, (h0, h1, half) in enumerate(((8.6, 9.2, 0.4), (9.2, 10.0, 0.7), (10.0, 11.4, 1.0),
                                        (11.4, 12.3, 0.7), (12.3, 13.1, 0.4), (13.1, 13.7, 0.2))):
        it.part(f"crystal{i}", (8 - half, h0, 8 - half), (8 + half, h1, 8 + half), crystal_paint, q, light=10)
    # 고리: 얇은 네모 테 두 개를 서로 45도 어긋나게 겹쳐 여덟 꼭지 별을 만든다 (줄로만)
    R, W = 3.0, 0.22
    for j, ang in enumerate((22.5, -22.5)):
        for i, (a, b) in enumerate((((8 - R, 8 - R), (8 + R, 8 - R + W)), ((8 - R, 8 + R - W), (8 + R, 8 + R)),
                                    ((8 - R, 8 - R + W), (8 - R + W, 8 + R - W)), ((8 + R - W, 8 - R + W), (8 + R, 8 + R - W)))):
            it.part(f"ring{j}{i}", (a[0], 10.6, a[1]), (b[0], 10.8, b[1]), lambda *a_: RUNE, (ang, "y", [8, 11, 8]), light=8)
    img, els = it.build()
    model = {
        "textures": {"0": f"{NS}:item/{it.id}", "particle": f"{NS}:item/{it.id}"},
        "gui_light": "side",
        "display": BOOK_DISPLAY,
        "elements": els,
    }
    return img, model


BOOK_DISPLAY = {
    "thirdperson_righthand": {"rotation": [70, 0, 0], "translation": [0, 3, 1.5], "scale": [0.55, 0.55, 0.55]},
    "thirdperson_lefthand": {"rotation": [70, 0, 0], "translation": [0, 3, 1.5], "scale": [0.55, 0.55, 0.55]},
    "firstperson_righthand": {"rotation": [35, -20, 0], "translation": [-3, 5, -1], "scale": [0.45, 0.45, 0.45]},
    "firstperson_lefthand": {"rotation": [35, 20, 0], "translation": [-3, 5, -1], "scale": [0.45, 0.45, 0.45]},
    "gui": {"rotation": [35, -30, 0], "translation": [0, 0.5, 0], "scale": [0.95, 0.95, 0.95]},
    "ground": {"translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [-90, 0, 0], "translation": [0, 0, -2], "scale": [1, 1, 1]},
    "head": {"rotation": [0, 0, 0], "translation": [0, 12, 0], "scale": [0.8, 0.8, 0.8]},
}


# ================================================================ 아이템 (능력치)
def attr(t, amount, op, slot, key):
    return {"type": f"minecraft:{t}", "amount": amount, "operation": op, "slot": slot, "id": f"ender:{key}"}


ITEMS = [
    {
        "id": "ender_double_axe", "name": "엔더 양날도끼", "base": "netherite_axe", "build": axe,
        "lore": ["영웅 등급", "", "공허에서 벼린 두 날의 도끼", "날끝을 따라 보라 빛줄이 흐른다"],
        # 공격력 13, 공격 속도 0.9 (네더라이트 도끼 10 / 1.0), 닿는 거리 +0.5
        "attrs": [{"type": "minecraft:attack_damage", "amount": 12.0, "operation": "add_value", "slot": "mainhand",
                   "id": "minecraft:base_attack_damage"},
                  {"type": "minecraft:attack_speed", "amount": -3.1, "operation": "add_value", "slot": "mainhand",
                   "id": "minecraft:base_attack_speed"},
                  attr("entity_interaction_range", 0.5, "add_value", "mainhand", "axe_reach")],
        "stats": ["공격력 13 (네더라이트 도끼 10)", "공격 속도 0.9", "공격 거리 +0.5칸", "나무 베기는 네더라이트 도끼와 같다"],
    },
    {
        "id": "ender_spellbook", "name": "엔더 마법책", "base": "debug_stick", "build": book,
        "lore": ["영웅 등급", "", "펼친 책장 위에 엔드 수정이 떠 있다", "어느 손에 들어도 힘이 깃든다"],
        "attrs": [attr("max_health", 4.0, "add_value", "hand", "book_health"),
                  attr("armor", 2.0, "add_value", "hand", "book_armor"),
                  attr("entity_interaction_range", 1.0, "add_value", "hand", "book_reach"),
                  attr("block_interaction_range", 1.5, "add_value", "hand", "book_block_reach"),
                  attr("safe_fall_distance", 3.0, "add_value", "hand", "book_fall")],
        "stats": ["최대 체력 +4 (하트 2칸)", "방어 +2", "공격 거리 +1칸, 블록 닿는 거리 +1.5칸",
                  "떨어져도 다치지 않는 높이 +3칸", "왼손(보조 손)에 들어도 된다"],
    },
]


def components(k):
    lore = [{"text": t, "color": ("light_purple" if i == 0 else "gray"), "italic": False} for i, t in enumerate(k["lore"])]
    c = {
        "minecraft:item_model": f"{NS}:{k['id']}",
        "minecraft:custom_name": {"text": k["name"], "color": "light_purple", "italic": False},
        "minecraft:lore": lore,
        "minecraft:attribute_modifiers": k["attrs"],
        "minecraft:enchantment_glint_override": False,
    }
    if k["base"] == "debug_stick":
        c["minecraft:max_stack_size"] = 1
    return c


def give_command(k):
    comps = ",".join(f"{kk}={ss.snbt(vv)}" for kk, vv in components(k).items())
    return f"/give @s minecraft:{k['base']}[{comps}]"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def main():
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    write(os.path.join(rp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "엔더 장비 (ender:*)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in ITEMS:
        img, model = k["build"]()
        kid = k["id"]
        write(os.path.join(rp, f"assets/{NS}/items/{kid}.json"),
              json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{kid}"}}, indent=2))
        write(os.path.join(rp, f"assets/{NS}/models/item/{kid}.json"), json.dumps(model, ensure_ascii=False, indent=1))
        tex = os.path.join(rp, f"assets/{NS}/textures/item/{kid}.png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        img.save(tex)
        write(os.path.join(OUT, f"{kid}.json"),
              json.dumps(dict(model, textures={"0": kid, "particle": kid}), ensure_ascii=False, indent=1))
        img.save(os.path.join(OUT, f"{kid}.png"))
        print(f"{kid}: {len(model['elements'])} cubes, texture {img.size[0]}")
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for k in ITEMS:
            f.write(give_command(k) + "\n")
    with zipfile.ZipFile(os.path.join(OUT, "엔더장비_리소스팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))


if __name__ == "__main__":
    main()
