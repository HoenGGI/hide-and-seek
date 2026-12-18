"""엔더 장비 생성: python3 custom-items/tools/ender_gear.py

엔드 느낌의 3D 아이템 두 개. 스킬과 조합법은 없고, 능력치만 붙은 아이템이다 (/give, /무기 로 받는다).
  엔더 양날도끼 (ender:ender_double_axe)   네더라이트 도끼 바탕. 손잡이 양쪽으로 뿔 끝이 뾰족한 큰 초승달 날이 둘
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
# 세워서 만든 뒤 z 축으로 -45도 눕힌다 (검 세트와 같다: 손잡이 아래 = 손에 쥐는 쪽).
# 가운데 x = z = 8. 날은 x 양쪽(+x, -x)으로 뻗는다. 모델 좌표 -16 ~ 32 를 거의 다 쓰는 큰 도끼라
# 회전 중심을 옮겨서 (cherry_sword.flip_and_shift 와 같은 방법) 손이 손잡이 가운데를 잡게 한다.
HEAD_Y = 20.0                           # 날 가운데 높이
SOCK = 2.0                              # 소켓 반 너비 (가운데에서 날이 시작하는 거리)
NECK = 2.75                             # 날 목 반 높이: 이 안쪽은 소켓에 바로 붙는다
HMAX = 10.0                             # 뿔 끝까지 높이 (날 가운데에서)
CE, RE = 2.0, 11.5                      # 날끝 원호: 가운데 (CE, HEAD_Y), 반지름 RE -> 가장 먼 날끝 13.5
K_IN = (CE + math.sqrt(RE * RE - HMAX * HMAX) - 0.3 - SOCK) / (HMAX - NECK) ** 2
CHEEK_R, CHEEK_H = SOCK + 2.2, 3.25     # 소켓 옆 도드라진 판
GRIP_Y = -1.75                          # 손이 잡는 자리 (손잡이 가운데)
HAND_Y = 1.6                            # 바닐라 손 자세에서 손이 오는 자리 (세운 모델 y, 회전 중심이 (8,8,8) 일 때)


def r_out(y):
    """날끝(바깥 초승달) 까지 가운데에서 떨어진 거리."""
    dy = abs(y - HEAD_Y)
    return CE + math.sqrt(max(0.0, RE * RE - dy * dy))


def r_in(y):
    """날이 시작하는 안쪽 거리: 목은 소켓에 붙고, 위아래 뿔 쪽은 안으로 깊게 파였다."""
    dy = abs(y - HEAD_Y)
    return SOCK + (K_IN * (dy - NECK) ** 2 if dy > NECK else 0)


EDGE_HI = (252, 248, 255)


def blade_paint(sign):
    def fn(x, y, z, face):
        r = (x - 8) * sign                                  # 가운데에서 날 쪽으로 거리
        d = r_out(y) - r                                    # 날끝까지 거리
        dy = abs(y - HEAD_Y)
        flat = face in ("north", "south")
        if r < CHEEK_R - 0.01 and dy < CHEEK_H and flat and abs(z - 8) > 0.6:
            # 도드라진 판: 바깥 끝에 엔드 돌 색 세로 줄, 안은 흑요석, 가운데 빛줄
            if r > CHEEK_R - 0.3:
                return ES
            if dy < 0.18:
                return RUNE
            return mix(OBS_HI, OBS, dy / CHEEK_H)
        if not flat:
            if d < 0.7:
                return EDGE_D
            if d < 2.0:
                return mix(EDGE_D, STEEL, 0.6)
            if r < CHEEK_R and dy < CHEEK_H:
                return ES_D
            return STEEL_D
        if d < 0.25:
            return EDGE_HI
        if d < 0.7:
            return EDGE
        if d < 2.0:                                         # 비스듬히 간 날 (밝은 쪽에서 몸 쪽으로)
            return mix(EDGE_D, STEEL_HI, (d - 0.7) / 1.3)
        if d < 2.3:
            return STEEL_D                                  # 날과 몸 사이 홈
        if r - r_in(y) < 0.35 and r > SOCK + 0.3:
            return OBS_D                                    # 안쪽(파인 쪽) 테두리 줄
        if 3.0 <= d <= 4.0 and r > SOCK + 0.6:
            # 날끝을 따라 새긴 두 줄 빛줄, 사이는 어두운 홈
            return RUNE if (d < 3.22 or d > 3.78) else STEEL_D
        if dy < 0.18 and d > 4.0:
            return RUNE                                     # 소켓에서 빛줄까지 가로줄
        t = min(1.0, max(0.0, (9.0 - d) / 7.0))             # 날 쪽으로 갈수록 밝게
        return mix(mix(STEEL_D, STEEL, 0.55), STEEL_HI, t * 0.7 + dy / HMAX * 0.3)
    return fn


def socket_paint(x, y, z, face):
    dy = y - HEAD_Y
    if face in ("north", "south"):
        if abs(x - 8) > SOCK - 0.3:
            return OBS_D
        if abs(abs(dy) - 3.6) < 0.16:
            return ES_D                                     # 가로 테 줄
        if abs(x - 8) < 0.16 and abs(dy) > 2.0:
            return RUNE                                     # 세로 빛줄
        return OBS_HI if dy > 0 else OBS
    if face in ("east", "west"):
        return RUNE if abs(dy) < 0.18 else OBS
    return shade(OBS, OBS_HI, OBS_D, face)


def es_paint(x, y, z, face):
    return shade(ES, ES_HI, ES_D, face)


def band_paint(x, y, z, face):
    """엔드 돌 색 띠: 위아래 테두리 줄."""
    if face in ("up", "down"):
        return ES_HI if face == "up" else ES_D
    return shade(ES, ES_HI, ES_D, face)


def crystal_paint(x, y, z, face):
    return shade(CRY, CRY_HI, CRY_D, face)


def gem_paint(x, y, z, face):
    if face in ("north", "south"):
        dy, dx = abs(y - HEAD_Y), abs(x - 8)
        if dy > 1.05 or dx > 0.6:
            return CRY_D                                    # 테두리
        if abs(dx - dy * 0.55) < 0.12:
            return CRY_HI                                   # 마름모 결 줄
        return CRY_HI if y > HEAD_Y + 0.4 else CRY
    return CRY_D


def frame_paint(x, y, z, face):
    if face in ("north", "south"):
        return ES if abs(y - HEAD_Y) > 1.25 or abs(x - 8) > 0.85 else ES_D
    return shade(ES, ES_HI, ES_D, face)


def shaft_paint(x, y, z, face):
    """코러스 나무 자루: 세로 결 줄, 앞뒤 가운데 빛줄 홈."""
    if face in ("up", "down"):
        return WOOD_D
    u = x if face in ("north", "south") else z
    if face in ("north", "south") and abs(u - 8) < 0.13:
        return RUNE
    if abs(abs(u - 8) - 0.5) < 0.1:
        return WOOD_D
    return shade(WOOD, mix(WOOD, (90, 70, 110), 0.5), WOOD_D, face)


def grip_paint(x, y, z, face):
    """감은 가죽 끈: 가로 띠 (위는 밝고 아래는 어둡게 겹친 모양) 와 띠 사이 어두운 줄, 가운데 세로 박음질 줄."""
    if face in ("up", "down"):
        return LEA_D
    u = x if face in ("north", "south") else z
    if abs(u - 8) < 0.1:
        return ES_D
    t = (y + 7.5) % 1.25
    if t < 0.18:
        return LEA_D
    return shade(mix(LEA, LEA_HI, (t - 0.18) / 1.07), LEA_HI, LEA_D, face)


def shift_origin(k):
    """-45도 회전 중심: 모델 전체를 손잡이 축 방향으로 k 만큼 (날 쪽으로) 옮기는 자리.
    p' = R(p - o) + o 이므로 (I - R)(o - 8) = k * R(0, 1) 을 푼다 (cherry_sword.flip_and_shift 와 같다)."""
    a = math.radians(-45)
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = k * -s_, k * c
    m00, m01, m10, m11 = 1 - c, s_, -s_, 1 - c
    det = m00 * m11 - m01 * m10
    ux, uy = (m11 * tx - m01 * ty) / det, (-m10 * tx + m00 * ty) / det
    return [round(8 + ux, 4), round(8 + uy, 4), 8]


def gui_fit_rot(elements, half_max=7.7):
    """인벤토리: 실제 회전(중심 포함)으로 돌린 윤곽이 칸 안에 들도록 줄이고 가운데로 옮긴다."""
    xs, ys = [], []
    for e in elements:
        a = math.radians(e["rotation"]["angle"])
        ox, oy = e["rotation"]["origin"][:2]
        for x in (e["from"][0], e["to"][0]):
            for y in (e["from"][1], e["to"][1]):
                dx, dy = x - ox, y - oy
                xs.append(ox + dx * math.cos(a) - dy * math.sin(a))
                ys.append(oy + dx * math.sin(a) + dy * math.cos(a))
    half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    s = min(1.0, half_max / half)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return round(s, 3), [round(-(mx - 8) * s, 2), round(-(my - 8) * s, 2), 0]


def axe():
    it = Item("ender_double_axe")
    c = 8
    sq = lambda h, y0, y1, p, **kw: it.part(kw.pop("name"), (c - h, y0, c - h), (c + h, y1, c + h), p, **kw)  # noqa: E731
    # 자루 끝: 아래로 뻗은 수정, 엔드 돌 폼멜 두 단
    sq(0.35, -12.75, -12.0, crystal_paint, name="pommel_tip", light=9)
    sq(0.7, -12.0, -10.75, crystal_paint, name="pommel_crystal", light=9)
    sq(1.0, -10.75, -10.25, lambda *a: OBS_D, name="pommel_seat")
    sq(1.35, -10.25, -8.75, band_paint, name="pommel")
    sq(1.1, -8.75, -8.0, lambda *a: OBS_D, name="pommel_neck")
    # 손잡이 (비스듬히 감은 가죽), 위아래 깃
    sq(1.05, -8.0, -7.5, band_paint, name="grip_ring_lo")
    sq(0.9, -7.5, 3.75, grip_paint, name="grip")
    sq(1.05, 3.75, 4.25, band_paint, name="grip_ring_hi")
    sq(1.2, 4.25, 5.25, band_paint, name="collar")
    # 자루와 띠
    sq(0.8, 5.25, 15.25, shaft_paint, name="shaft")
    for i, yb in enumerate((8.0, 11.0)):
        sq(0.95, yb, yb + 0.5, band_paint, name=f"band{i}")
    # 소켓 양옆으로 내려오는 쇠 띠 (랑겟)
    for sx in (-1, 1):
        x0 = c + 0.8 if sx > 0 else c - 1.1
        it.part(f"langet{sx}", (x0, 9.5, c - 0.4), (x0 + 0.3, 15.25, c + 0.4), es_paint)
        it.part(f"langet_tip{sx}", (x0, 9.0, c - 0.25), (x0 + 0.3, 9.5, c + 0.25), es_paint)
    # 소켓, 위아래 띠, 가운데 수정 (엔드 돌 틀)
    it.part("socket", (c - SOCK, HEAD_Y - 5, c - 1.2), (c + SOCK, HEAD_Y + 5, c + 1.2), socket_paint)
    for nm, y0 in (("bind_lo", HEAD_Y - 5.5), ("bind_hi", HEAD_Y + 4.5)):
        it.part(nm, (c - SOCK - 0.3, y0, c - 1.5), (c + SOCK + 0.3, y0 + 1.0, c + 1.5), band_paint)
    it.part("bind_lo2", (c - SOCK + 0.3, HEAD_Y - 6.0, c - 1.2), (c + SOCK - 0.3, HEAD_Y - 5.5, c + 1.2), band_paint)
    it.part("gem_frame", (c - 1.1, HEAD_Y - 1.6, c - 1.45), (c + 1.1, HEAD_Y + 1.6, c + 1.45), frame_paint)
    it.part("gem", (c - 0.7, HEAD_Y - 1.15, c - 1.65), (c + 0.7, HEAD_Y + 1.15, c + 1.65), gem_paint, light=10)
    # 위 수정 왕관: 가운데 큰 가시와 양옆 작은 가시
    top = HEAD_Y + 5.5
    sq(1.2, top, top + 0.5, band_paint, name="crown_base")
    for i, (h, y0, y1) in enumerate(((0.9, top + 0.5, top + 2.0), (0.65, top + 2.0, top + 3.5),
                                     (0.4, top + 3.5, top + 4.75), (0.2, top + 4.75, top + 5.75))):
        sq(h, y0, y1, crystal_paint, name=f"spike{i}", light=10)
    for sx in (-1, 1):
        x0 = c + sx * 1.45
        it.part(f"side_spike{sx}", (x0 - 0.35, top + 0.5, c - 0.35), (x0 + 0.35, top + 2.25, c + 0.35), crystal_paint, light=10)
        it.part(f"side_tip{sx}", (x0 - 0.18, top + 2.25, c - 0.18), (x0 + 0.18, top + 3.0, c + 0.18), crystal_paint, light=10)
    # 날: 0.5칸 높이 조각을 쌓아 초승달을 만든다.
    # 한 조각 안에서 바깥으로 갈수록 얇아진다: 도드라진 판(소켓 옆) > 몸 > 비스듬히 간 날 > 날끝
    STEP = 0.5
    n = int(round(2 * HMAX / STEP))
    for i in range(n):
        y = round(HEAD_Y - HMAX + i * STEP, 3)
        ym = y + STEP / 2
        ri, ro = r_in(ym), r_out(ym)
        if ro - ri < 0.15:
            continue
        cuts = [(ri, ro - 2.0, 0.55), (ro - 2.0, ro - 0.7, 0.35), (ro - 0.7, ro, 0.15)]
        if abs(ym - HEAD_Y) < CHEEK_H:
            cuts = [(ri, CHEEK_R, 0.8), (CHEEK_R, ro - 2.0, 0.55)] + cuts[1:]
        for sign in (1, -1):
            paint = blade_paint(sign)
            for j, (a0, a1, hz) in enumerate(cuts):
                a0 = max(a0, ri)
                if a1 - a0 < 0.05:
                    continue
                xa, xb = sorted((c + sign * a0, c + sign * a1))
                it.part(f"blade{sign}_{i}_{j}", (round(xa, 3), y, c - hz), (round(xb, 3), y + STEP, c + hz), paint)
    origin = shift_origin(HAND_Y - GRIP_Y)
    img, els = it.build(global_rot=(-45, "z", origin))
    gui_scale, gui_move = gui_fit_rot(els)
    model = {
        "parent": "minecraft:item/handheld",
        "textures": {"0": f"{NS}:item/{it.id}", "particle": f"{NS}:item/{it.id}"},
        "gui_light": "front",
        "display": {
            "gui": {"rotation": [0, 0, 0], "translation": gui_move, "scale": [gui_scale] * 3},
            # 3인칭: 바닐라 도끼 자세 그대로 조금 더 크게. 1인칭: 날이 화면 안에 보이게 조금 작게
            "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.9, 0.9, 0.9]},
            "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.9, 0.9, 0.9]},
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.6, 0.6, 0.6]},
            "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.6, 0.6, 0.6]}},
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
