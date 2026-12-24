"""보스 체력바 생성: python3 custom-items/tools/boss_bars.py

보스 여섯에게 저마다 다른 체력바 틀을 준다.
줄어드는 막대는 바닐라 보스바 그대로다 (그래서 부드럽게 줄어든다). 보스바 '제목'에 틀 그림 글자를 넣어 막대 위에 덮는다.
제목 글자는 막대보다 나중에 그려지므로, 틀 그림의 가운데 창으로 막대가 비쳐 보이고 그 위에 무늬와 눈금이 얹힌다.
바닐라 막대 그림(드래곤·위더·습격)은 바꾸지 않는다.

그림: 화면 220x35 칸을 두 배 촘촘하게(440x70) 그려 왼쪽·오른쪽 두 글자로 나눈다 (글자 하나는 256 도트까지).
자리: 제목 줄은 화면 위에서 3칸, 막대는 12~17칸. ascent 10 이면 그림 맨 위가 화면 맨 위와 맞는다.
글자: 기본 글꼴의 빈 자리 U+E910 (한 칸 뒤로), U+E911~ (보스마다 두 글자). U+E900~E904 는 종족 고르는 화면이 쓴다.

결과: custom-items/boss-bars/ (resourcepack/, 보스체력바_리소스팩.zip, preview.png), 몹 파일 여섯 개의 BossBar 부분
"""

import json
import math
import os
import random
import re
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "..", "boss-bars")
RP = os.path.join(OUT, "resourcepack")
sys.path.insert(0, HERE)
import sakura_fx as sf  # noqa: E402

GW, GH, ASC = 220, 35, 10                                # 화면 칸
W, H = GW * 2, GH * 2
X0, X1, Y0, Y1 = 38, 402, 24, 34                         # 막대가 비치는 창 (도트)
CX = W // 2
FONT = "/usr/share/fonts/opentype/unifont/unifont.otf"   # 마인크래프트가 한글에 쓰는 글꼴과 같은 GNU Unifont
NEG = "\ue910"

# 이름: (몹 파일, 바닐라 막대 색, 보이는 이름, 보이는 거리, 단계가 바뀌는 체력 비율)
BARS = {
    "zeus": ("zeus/MythicMobs/Mobs/Zeus.yml", "YELLOW", "신들의 왕: 제우스", 64, (.6, .3)),
    "void": ("voidsovereign/MythicMobs/Mobs/VoidSovereign.yml", "PURPLE", "공허의 군주", 64, (.5, .25)),
    "plum": ("plumwraith/MythicMobs/Mobs/PlumWraith.yml", "PINK", "매화 검령", 48, (.6, .3)),
    "lava": ("volcanotortoise/MythicMobs/Mobs/VolcanoTortoise.yml", "RED", "화산 거북", 48, (.5,)),
    "trex": ("trex/MythicMobs/Mobs/TRex.yml", "GREEN", "티라노사우루스", 48, ()),
    "levi": ("enderleviathan/MythicMobs/Mobs/EnderLeviathan.yml", "BLUE", "엔더 레비아탄", 48, ()),
}
# 재질: (외곽선, 그늘, 바탕, 밝은 면, 반짝임)
GOLD = ((58, 32, 8), (150, 92, 22), (214, 150, 40), (250, 206, 92), (255, 246, 196))
MARBLE = ((62, 60, 74), (150, 148, 164), (206, 204, 214), (236, 236, 242), (255, 255, 255))
VOLT = ((24, 48, 120), (70, 130, 230), (140, 200, 255), (214, 238, 255), (255, 255, 255))
DARKV = ((16, 6, 30), (44, 24, 74), (70, 42, 112), (106, 70, 160), (164, 122, 220))
VIOLET = ((40, 8, 76), (112, 34, 184), (170, 78, 240), (212, 148, 255), (248, 228, 255))
WOOD = ((34, 18, 18), (74, 44, 38), (108, 68, 54), (146, 98, 74), (184, 136, 104))
PINK = ((112, 24, 66), (222, 96, 150), (246, 150, 190), (255, 200, 222), (255, 244, 248))
LEAFG = ((150, 90, 10), (230, 170, 40), (250, 214, 90), (255, 240, 160), (255, 255, 230))
BASALT = ((14, 12, 16), (38, 34, 42), (62, 56, 66), (92, 84, 94), (132, 122, 128))
LAVA = ((110, 18, 0), (222, 70, 10), (255, 134, 28), (255, 204, 84), (255, 250, 206))
BONE = ((54, 44, 32), (158, 138, 104), (212, 196, 158), (238, 228, 200), (255, 252, 238))
HIDE = ((22, 32, 14), (52, 74, 32), (78, 106, 46), (112, 142, 66), (158, 184, 100))
SCALE = ((12, 10, 36), (38, 32, 88), (62, 54, 136), (98, 92, 190), (160, 160, 240))
FIN = ((20, 40, 110), (60, 100, 210), (104, 160, 246), (170, 214, 255), (236, 248, 255))


class Art:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def mask(self):
        m = Image.new("L", (W, H), 0)
        return m, ImageDraw.Draw(m)

    def bevel(self, m, pal, outline=True, grad=True):
        """마스크를 두께 있는 판으로: 왼쪽 위 밝게, 오른쪽 아래 그늘, 바깥 외곽선"""
        on = np.asarray(m) > 127
        a = np.array(self.im)
        p = np.pad(on, 1)
        up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        if outline:
            a[(up | dn | lf | rt) & ~on] = pal[0] + (255,)
        ys = np.nonzero(on.any(1))[0]
        if not len(ys):
            return
        a[on] = pal[2] + (255,)
        if grad:                                         # 아래쪽 절반은 엇갈린 무늬 없이 한 단 어둡게
            low = np.zeros_like(on)
            low[int(ys[0] + (ys[-1] - ys[0]) * .62) + 1:] = True
            a[on & low] = tuple((x + y) // 2 for x, y in zip(pal[1], pal[2])) + (255,)
        a[on & (~dn | ~rt)] = pal[1] + (255,)
        a[on & (~up | ~lf)] = pal[3] + (255,)
        a[on & ~up & ~lf] = pal[4] + (255,)
        self.im = Image.fromarray(a, "RGBA")

    def both(self, draw, pal, **kw):
        """왼쪽에 그린 것을 오른쪽에도 (빛 방향은 그대로)"""
        m, d = self.mask()
        draw(d)
        n = np.asarray(m)
        self.bevel(Image.fromarray(np.maximum(n, n[:, ::-1])), pal, **kw)

    def one(self, draw, pal, **kw):
        m, d = self.mask()
        draw(d)
        self.bevel(m, pal, **kw)

    def cut_window(self):
        a = np.array(self.im)
        a[Y0:Y1, X0:X1] = 0
        self.im = Image.fromarray(a, "RGBA")

    def window(self, pattern, marks, mark_pal, tint):
        """창 위에 얹는 것: 유리 광택, 10% 눈금, 무늬, 단계 표시"""
        a = np.array(self.im)
        h = Y1 - Y0
        for y in range(h):
            c = (255, 255, 255, 54) if y == 1 else (255, 255, 255, 26) if y == 2 else tint if y < 6 else (0, 0, 0, 20 + 14 * (y - 6))
            a[Y0 + y, X0:X1] = c if len(c) == 4 else c + (30,)
        for x in range(X0, X1):
            for y in range(h):
                v = pattern(x - X0, y)
                if v:
                    a[Y0 + y, x] = v
        for k in range(1, 10):
            x = X0 + round((X1 - X0) * k / 10)
            a[Y0:Y1, x - 1:x + 1] = (0, 0, 0, 120)
        self.im = Image.fromarray(a, "RGBA")
        for q in marks:
            x = X0 + round((X1 - X0) * q)
            self.one(lambda d: (d.polygon([(x - 5, Y0 - 6), (x + 4, Y0 - 6), (x, Y0 + 2), (x - 1, Y0 + 2)], fill=255),
                                d.polygon([(x - 5, Y1 + 5), (x + 4, Y1 + 5), (x, Y1 - 3), (x - 1, Y1 - 3)], fill=255)), mark_pal)

    def name(self, text, top, bot, line, y):
        """이름: 위아래로 색이 바뀌는 글씨 + 두꺼운 외곽선"""
        f = ImageFont.truetype(FONT, 16)
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        d.fontmode = "1"
        w = round(d.textlength(text, font=f))
        d.text((CX - w // 2, y), text, font=f, fill=255)
        on = np.asarray(m) > 127
        ys = np.nonzero(on.any(1))[0]
        a = np.array(self.im)
        p = np.pad(on, 2)
        ring = np.zeros_like(on)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    ring |= p[2 + dy:2 + dy + H, 2 + dx:2 + dx + W]
        a[ring & ~on] = line + (255,)
        for yy in range(ys[0], ys[-1] + 1):
            t = (yy - ys[0]) / max(1, ys[-1] - ys[0])
            a[yy][on[yy]] = tuple(round(p_ + (q - p_) * t) for p_, q in zip(top, bot)) + (255,)
        self.im = Image.fromarray(a, "RGBA")
        return w


def wave(fn, xs, w):
    """아래로 폭 w 인 물결 띠의 꼭짓점"""
    return [(x, fn(x)) for x in xs] + [(x, fn(x) + w) for x in reversed(list(xs))]


def star(cx, cy, r1, r2, n, a0=-90):
    return [(cx + (r1 if k % 2 == 0 else r2) * math.cos(math.radians(a0 + 180 * k / n)),
             cy + (r1 if k % 2 == 0 else r2) * math.sin(math.radians(a0 + 180 * k / n))) for k in range(2 * n)]


def flower(A, cx, cy, r, core=True):
    A.one(lambda d: [d.ellipse((cx + r * .58 * math.cos(math.radians(a)) - r * .46, cy + r * .58 * math.sin(math.radians(a)) - r * .46,
                                cx + r * .58 * math.cos(math.radians(a)) + r * .46, cy + r * .58 * math.sin(math.radians(a)) + r * .46), fill=255)
                     for a in range(-90, 270, 72)], PINK, grad=False)
    if core:
        A.one(lambda d: d.ellipse((cx - r * .24, cy - r * .24, cx + r * .24, cy + r * .24), fill=255), LEAFG, outline=False, grad=False)


BOLT = [(3, -11), (-6, 2), (-1, 2), (-4, 11), (6, -3), (1, -3), (6, -11)]


def bolt(d, x, y, s=1.0, flip=1):
    d.polygon([(x + a * s * flip, y + b * s) for a, b in BOLT], fill=255)


# ---------------------------------------------------------------- 보스마다 다른 틀
def zeus(A):
    """신전 지붕선: 대리석 띠에 금빛 뇌문, 양 끝은 이오니아 기둥머리, 가운데 월계관과 번개"""
    A.both(lambda d: d.rectangle((30, 16, CX, 41), fill=255), MARBLE)
    A.both(lambda d: (d.rectangle((26, 14, CX, 16), fill=255), d.rectangle((26, 41, CX, 43), fill=255)), GOLD)
    A.both(lambda d: d.rectangle((34, 21, CX, 36), fill=255), GOLD)
    key = lambda d: [d.line([(x, 39), (x, 38 - 1), (x + 5, 37), (x + 5, 39), (x + 3, 39)], fill=255) for x in range(44, CX - 4, 9)]
    m, d = A.mask()
    key(d)
    n = np.asarray(m)
    a = np.array(A.im)
    a[np.maximum(n, n[:, ::-1]) > 0] = GOLD[1] + (255,)
    A.im = Image.fromarray(a, "RGBA")
    A.both(lambda d: (d.rectangle((14, 10, 33, 47), fill=255), d.rectangle((10, 6, 36, 11), fill=255), d.rectangle((10, 46, 36, 51), fill=255)), MARBLE)
    A.both(lambda d: [d.rectangle((x, 14, x + 1, 43), fill=255) for x in (18, 23, 28)], (MARBLE[1],) * 5, outline=False)
    A.both(lambda d: (d.ellipse((2, 5, 14, 17), fill=255), d.ellipse((5, 40, 14, 49), fill=255)), GOLD)   # 소용돌이 장식
    A.both(lambda d: d.ellipse((6, 9, 10, 13), fill=255), (GOLD[0],) * 5, outline=False)
    A.both(lambda d: bolt(d, 24, 29, 1.5), VOLT)
    for k in range(7):                                    # 월계관
        a = math.radians(158 + 17 * k)
        x, y = CX + 34 * math.cos(a), 24 + 21 * math.sin(a)
        t = a + math.pi / 2 + .5
        A.both(lambda d: d.polygon([(x - 7 * math.cos(t), y - 7 * math.sin(t)), (x + 3 * math.sin(t), y - 3 * math.cos(t)), (x + 8 * math.cos(t), y + 8 * math.sin(t)),
                                    (x - 3 * math.sin(t), y + 3 * math.cos(t))], fill=255), GOLD)
    A.one(lambda d: d.polygon([(CX - 20, 20), (CX - 13, 5), (CX - 7, 13), (CX, 1), (CX + 7, 13), (CX + 13, 5), (CX + 20, 20)], fill=255), GOLD)
    A.one(lambda d: d.ellipse((CX - 4, 11, CX + 4, 19), fill=255), VOLT)
    A.both(lambda d: d.polygon([(CX, 44), (CX - 92, 44), (CX - 84, 54), (CX - 92, 65), (CX, 65)], fill=255), MARBLE)
    A.both(lambda d: d.polygon([(CX, 47), (CX - 83, 47), (CX - 76, 54), (CX - 83, 62), (CX, 62)], fill=255), ((60, 34, 8), (34, 30, 58), (46, 42, 76), (62, 58, 98), (90, 84, 130)), grad=False)
    A.cut_window()
    A.window(lambda x, y: (255, 255, 230, 120) if y == 5 + (abs((x % 16) - 8) // 4 - 1) and (x // 40) % 2 == 0 else None, BARS["zeus"][4], VOLT, (255, 84, 0, 64))
    A.name(BARS["zeus"][2], (255, 252, 214), (255, 190, 54), (62, 34, 6), 46)


def void(A):
    """부서진 왕관: 결정 가시가 돋은 검은 띠, 양 끝은 초승달 낫"""
    rnd = random.Random(8)
    sp = []
    x = 48
    while x < CX - 34:
        sp.append((x, rnd.choice((6, 9, 13)), rnd.uniform(-3, 3)))
        x += rnd.choice((9, 12, 15))
    A.both(lambda d: [d.polygon([(x - 4, 21), (x + s, 20 - h), (x + 4, 21)], fill=255) for x, h, s in sp], VIOLET)
    A.both(lambda d: [d.polygon([(x - 3, 38), (x - s, 38 + h * .8), (x + 3, 38)], fill=255) for x, h, s in sp[::2] if x < CX - 78], VIOLET)
    A.both(lambda d: d.polygon([(30, 17), (CX, 17), (CX, 41), (30, 41)], fill=255), DARKV)
    A.both(lambda d: d.rectangle((34, 21, CX, 36), fill=255), VIOLET)

    def moon(d):
        d.pieslice((2, 4, 52, 54), 90, 270, fill=255)
        d.polygon([(27, 4), (44, 7), (30, 12)], fill=255)
        d.polygon([(27, 54), (44, 51), (30, 46)], fill=255)
        d.ellipse((15, 11, 55, 47), fill=0)
    A.both(moon, DARKV)
    A.both(lambda d: d.polygon([(26, 14), (35, 29), (26, 44), (17, 29)], fill=255), VIOLET)
    A.both(lambda d: d.polygon([(26, 21), (30, 29), (26, 37), (22, 29)], fill=255), ((255, 255, 255),) + (VIOLET[4],) * 4, outline=False)
    A.one(lambda d: d.polygon([(CX - 32, 21), (CX - 36, 3), (CX - 22, 12), (CX - 13, 0), (CX, 10), (CX + 13, 0), (CX + 22, 12), (CX + 36, 3), (CX + 32, 21)], fill=255), DARKV)
    A.one(lambda d: d.polygon([(CX, 2), (CX + 7, 12), (CX, 22), (CX - 7, 12)], fill=255), VIOLET)
    A.both(lambda d: d.polygon([(CX, 43), (CX - 62, 43), (CX - 74, 54), (CX - 62, 66), (CX - 30, 64), (CX, 69)], fill=255), DARKV)
    A.both(lambda d: d.polygon([(CX, 46), (CX - 58, 46), (CX - 67, 54), (CX - 58, 62), (CX, 62)], fill=255), ((60, 20, 110), (18, 8, 34), (26, 12, 48), (40, 22, 70), (60, 36, 100)), grad=False)
    A.cut_window()
    A.window(lambda x, y: (240, 210, 255, 96) if (x + y * 2) % 26 in (0, 1) else (20, 0, 50, 70) if (x + y * 2) % 26 in (2, 3, 4) else None, BARS["void"][4], VIOLET, (120, 30, 220))
    A.name(BARS["void"][2], (250, 232, 255), (182, 96, 255), (24, 6, 48), 46)


def plum(A):
    """매화 가지: 구불구불한 가지가 막대를 감싸고 꽃이 핀다. 이름은 붓으로 쓴 종이띠 위에"""
    top, bot = (lambda x: 17 + 1.6 * math.sin(x / 15)), (lambda x: 36 + 1.8 * math.sin(x / 19 + 1))
    A.one(lambda d: (d.polygon(wave(top, range(26, W - 26), 5), fill=255), d.polygon(wave(bot, range(26, W - 26), 5), fill=255)), WOOD)
    twigs = [(62, -1, 15, 10), (104, 1, 14, 9), (150, -1, 15, -9), (286, -1, 16, 9), (330, 1, 14, -9), (374, -1, 15, -8)]
    A.one(lambda d: [d.line([(x, 20 if s < 0 else 38), (x + k, (20 if s < 0 else 38) + s * h * .6), (x + k * 1.7, (20 if s < 0 else 38) + s * h)], fill=255, width=3)
                     for x, s, h, k in twigs], WOOD)
    A.both(lambda d: d.rectangle((33, 21, CX, 36), fill=255), ((60, 14, 36), (150, 50, 92), (190, 80, 126), (226, 130, 168), (250, 190, 214)), grad=False)
    A.both(lambda d: (d.line([(34, 18), (14, 12), (6, 20)], fill=255, width=5), d.line([(34, 39), (16, 46), (8, 40)], fill=255, width=5)), WOOD)
    A.both(lambda d: d.rounded_rectangle((26, 17, 36, 41), 4, fill=255), WOOD)
    for x, y, r in ((21, 29, 13), (8, 15, 7), (10, 43, 7), (72, 8, 6), (113, 49, 5), (141, 7, 6), (100, 18, 5), (180, 18, 4)):
        flower(A, x, y, r)
    for x, y, r in ((W - 21, 29, 13), (W - 8, 15, 7), (W - 10, 43, 7), (295, 7, 6), (322, 49, 5), (366, 7, 6), (340, 18, 5), (264, 18, 4)):
        flower(A, x, y, r)
    flower(A, CX, 11, 11)
    flower(A, CX - 19, 15, 6)
    flower(A, CX + 19, 15, 6)
    A.both(lambda d: d.polygon([(CX, 44), (CX - 54, 44), (CX - 58, 47), (CX - 52, 51), (CX - 59, 55), (CX - 53, 60), (CX - 56, 65), (CX, 65)], fill=255), ((120, 96, 70), (222, 206, 176), (244, 234, 212), (252, 246, 232), (255, 255, 248)), grad=False)
    A.cut_window()
    pt = random.Random(3)
    pet = {(x + dx, y + dy) for x, y in [(pt.randrange(6, 356), pt.randrange(3, 7)) for _ in range(16)] for dx, dy in ((0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (3, 1))}
    A.window(lambda x, y: (255, 236, 244, 150) if (x, y) in pet else None, BARS["plum"][4], LEAFG, (255, 120, 180))
    A.name(BARS["plum"][2], (150, 26, 78), (96, 10, 50), (255, 250, 242), 46)


def lava(A):
    """현무암 덩어리와 달아오른 금, 양 끝은 육각 등딱지, 가운데 분화구"""
    rnd = random.Random(21)
    tops = [(x, 14 + rnd.choice((0, 0, 2, -3, -5))) for x in range(28, W - 27, 12)]
    bots = [(x, 44 + rnd.choice((0, 0, -2, 3, 5))) for x in range(28, W - 27, 12)]
    A.one(lambda d: d.polygon([(28, 29)] + [q for (x, y) in tops for q in ((x, y), (x + 10, y))] + [q for (x, y) in reversed(bots) for q in ((x + 10, y), (x, y))], fill=255), BASALT)
    m, d = A.mask()                                       # 돌 사이로 비치는 용암 금
    for i, (x, y) in enumerate(tops[1:-1]):
        d.line([(x - 1, y), (x + rnd.choice((-3, 2)), 18), (x, 22)], fill=255, width=2)
    for i, (x, y) in enumerate(bots[1:-1]):
        d.line([(x - 1, y), (x + rnd.choice((-3, 2)), 40), (x, 36)], fill=255, width=2)
    a = np.array(A.im)
    on = np.asarray(m) > 0
    a[on] = LAVA[2] + (255,)
    a[np.roll(on, 1, 1) & ~on & (a[..., 3] > 0)] = LAVA[1] + (255,)
    A.im = Image.fromarray(a, "RGBA")
    A.both(lambda d: d.rectangle((34, 21, CX, 36), fill=255), LAVA)
    hx = lambda cx, cy, r: [(cx + r * math.cos(math.pi / 3 * k), cy + r * math.sin(math.pi / 3 * k)) for k in range(6)]
    A.both(lambda d: [d.polygon(hx(12 + 0, y, 11), fill=255) for y in (15, 43)], BASALT)
    A.both(lambda d: d.polygon(hx(25, 29, 20), fill=255), BASALT)
    A.both(lambda d: d.polygon(hx(25, 29, 14), fill=255), LAVA)
    A.both(lambda d: d.polygon(hx(25, 29, 9), fill=255), BASALT)
    A.both(lambda d: [d.polygon(hx(12, y, 5), fill=255) for y in (15, 43)], LAVA)
    A.one(lambda d: d.polygon([(CX - 38, 21), (CX - 15, 6), (CX + 15, 6), (CX + 38, 21)], fill=255), BASALT)
    A.one(lambda d: d.polygon([(CX - 12, 7), (CX - 8, 0), (CX - 3, 4), (CX + 1, 0), (CX + 6, 4), (CX + 10, 0), (CX + 12, 7), (CX + 7, 12), (CX + 8, 19), (CX + 3, 13), (CX - 1, 21), (CX - 4, 12), (CX - 10, 16)], fill=255), LAVA)
    A.both(lambda d: d.polygon([(CX, 45), (CX - 50, 45), (CX - 62, 55), (CX - 50, 66), (CX, 66)], fill=255), BASALT)
    A.both(lambda d: d.polygon([(CX, 48), (CX - 47, 48), (CX - 56, 55), (CX - 47, 63), (CX, 63)], fill=255), ((160, 40, 0), (26, 16, 18), (36, 22, 24), (54, 34, 34), (80, 50, 46)), grad=False)
    A.cut_window()
    A.window(lambda x, y: (255, 220, 90, 120) if y == round(5 + 2.2 * math.sin(x / 7) + 1.2 * math.sin(x / 3.1)) else (60, 6, 0, 90) if (x * 7 + y * 13) % 47 < 3 else None, BARS["lava"][4], LAVA, (255, 100, 0))
    A.name(BARS["lava"][2], (255, 244, 180), (255, 112, 24), (48, 10, 2), 47)


def trex(A):
    """공룡 턱: 가죽 띠에 뼈 이빨이 막대를 물고 있다. 양 끝은 발톱, 가운데 발자국"""
    A.both(lambda d: (d.rounded_rectangle((26, 11, CX + 9, 22), 4, fill=255), d.rounded_rectangle((26, 36, CX + 9, 47), 4, fill=255)), HIDE)
    rnd = random.Random(5)
    a = np.array(A.im)
    for _ in range(46):                                   # 가죽 줄무늬
        x, up = rnd.randrange(40, CX - 6), rnd.random() < .5
        L = rnd.randrange(4, 8)
        for i in range(L):
            for xx in (x + i // 2, W - 1 - x - i // 2):
                a[(13 + i) if up else (45 - i), xx:xx + 2] = HIDE[1] + (255,)
    A.im = Image.fromarray(a, "RGBA")
    A.both(lambda d: d.rectangle((34, 21, CX, 36), fill=255), BONE)
    A.both(lambda d: d.rectangle((22, 16, 36, 42), fill=255), HIDE)
    for y, h in ((8, 1), (25, 1), (42, 1)):               # 발톱 셋
        A.both(lambda d: d.polygon([(34, y + 2), (22, y), (10, y + 3), (1, y + 13), (13, y + 10), (24, y + 11), (34, y + 9)], fill=255), BONE)
    A.one(lambda d: d.ellipse((CX - 20, 1, CX + 20, 25), fill=255), HIDE)
    A.one(lambda d: ([d.polygon([(CX + 1 * s, 16), (CX + 7 * s, 8), (CX + 13 * s, 5), (CX + 12 * s, 11), (CX + 5 * s, 18)], fill=255) for s in (-1, 1)],
                     d.polygon([(CX - 3, 14), (CX - 3, 7), (CX, 2), (CX + 3, 7), (CX + 3, 14)], fill=255), d.ellipse((CX - 5, 12, CX + 5, 21), fill=255)), BONE, grad=False)
    A.both(lambda d: d.polygon([(CX, 45), (CX - 66, 45), (CX - 72, 50), (CX - 67, 55), (CX - 72, 60), (CX - 66, 66), (CX, 66)], fill=255), BONE)
    A.both(lambda d: d.rectangle((CX - 62, 48, CX, 63), fill=255), ((90, 76, 52), (24, 32, 16), (34, 46, 22), (48, 62, 32), (70, 88, 46)), grad=False)
    A.cut_window()
    A.window(lambda x, y: (214, 176, 60, 70) if (x // 3 + y) % 9 < 2 else None, BARS["trex"][4], BONE, (150, 120, 20))
    k = 0                                                 # 창 안으로 조금 들어온 이빨
    for x in range(X0 + 5, X1 - 6, 13):
        h = (6, 4)[k % 2]
        A.one(lambda d: d.polygon([(x, 20), (x + 8, 20), (x + 4, 20 + h)], fill=255), BONE)
        A.one(lambda d: d.polygon([(x + 6, 37), (x + 14, 37), (x + 10, 37 - h)], fill=255) if x < X1 - 16 else None, BONE)
        k += 1
    A.name(BARS["trex"][2], (255, 250, 226), (214, 184, 118), (26, 32, 12), 47)


def levi(A):
    """막대를 휘감은 바다뱀: 비늘 몸통이 위아래 테를 이루고, 왼쪽은 꼬리지느러미, 오른쪽은 벌린 입"""
    A.one(lambda d: [d.polygon([(x, 19), (x + 5, 19 - h), (x + 10, 19)], fill=255) for x, h in ((x, 7 + 5 * math.sin((x - 40) / 330 * math.pi) + (x // 11) % 2 * 3) for x in range(44, 390, 11))], FIN)
    A.one(lambda d: [d.polygon([(x, 39), (x + 7, 39 + 6), (x + 9, 39)], fill=255) for x in list(range(48, 146, 12)) + list(range(290, 390, 12))], FIN)
    A.one(lambda d: (d.rounded_rectangle((24, 14, W - 26, 22), 4, fill=255), d.rounded_rectangle((24, 36, W - 26, 44), 4, fill=255)), SCALE)
    m, d = A.mask()
    for x in range(34, W - 34, 6):
        d.arc((x - 3, 13, x + 3, 21), 0, 180, fill=255)
        d.arc((x - 3, 36, x + 3, 43), 0, 180, fill=255)
    a = np.array(A.im)
    on = np.asarray(m) > 0
    a[on & (a[..., 3] > 0)] = SCALE[1] + (255,)
    a[np.roll(on, -1, 0) & ~on & (a[..., 3] > 0)] = SCALE[3] + (255,)
    A.im = Image.fromarray(a, "RGBA")
    A.both(lambda d: d.rectangle((34, 21, CX, 36), fill=255), FIN)
    A.one(lambda d: d.polygon([(36, 14), (24, 20), (13, 6), (1, 2), (8, 18), (3, 29), (8, 40), (1, 56), (13, 52), (24, 38), (36, 44)], fill=255), FIN)      # 꼬리지느러미
    A.one(lambda d: d.polygon([(37, 14), (25, 22), (10, 26), (6, 29), (10, 32), (25, 36), (37, 44)], fill=255), SCALE)
    A.one(lambda d: (d.polygon([(400, 12), (412, 4), (408, 13), (424, 10), (438, 20), (437, 25), (422, 25), (410, 27), (402, 29)], fill=255),                 # 머리 (오른쪽을 본다)
                     d.polygon([(400, 46), (402, 29), (412, 34), (426, 36), (436, 41), (424, 46), (412, 48)], fill=255)), SCALE)
    A.one(lambda d: [d.polygon(p, fill=255) for p in ([(418, 25), (423, 25), (421, 31)], [(428, 25), (433, 25), (431, 31)], [(419, 36), (424, 36), (422, 31)], [(429, 38), (433, 40), (431, 33)])], MARBLE)
    A.one(lambda d: (d.polygon([(400, 10), (394, 0), (408, 7)], fill=255), d.polygon([(406, 48), (396, 58), (398, 46)], fill=255)), FIN)
    A.one(lambda d: d.rectangle((417, 16, 420, 18), fill=255), ((8, 6, 24),) * 5, outline=False)                                                                # 눈 (빛나지 않음)
    A.one(lambda d: d.ellipse((CX - 13, 0, CX + 13, 24), fill=255), SCALE)
    A.one(lambda d: d.ellipse((CX - 8, 4, CX + 8, 20), fill=255), FIN)
    A.one(lambda d: d.polygon([(CX, 3), (CX + 2, 12), (CX, 21), (CX - 2, 12)], fill=255), ((8, 6, 24),) * 5, outline=False)
    A.both(lambda d: d.polygon([(CX, 45), (CX - 58, 45), (CX - 70, 50), (CX - 62, 55), (CX - 70, 61), (CX - 58, 66), (CX, 66)], fill=255), SCALE)
    A.both(lambda d: d.rectangle((CX - 57, 48, CX, 63), fill=255), ((60, 90, 190), (12, 14, 42), (18, 20, 58), (30, 34, 84), (50, 56, 120)), grad=False)
    A.cut_window()
    A.window(lambda x, y: (230, 246, 255, 110) if y == round(4 + 2 * math.sin(x / 9)) else (20, 10, 80, 80) if y == round(6 + 2 * math.sin(x / 9)) else None, BARS["levi"][4], FIN, (60, 60, 230))
    A.name(BARS["levi"][2], (236, 250, 255), (110, 168, 255), (10, 12, 44), 47)


DRAW = dict(zeus=zeus, void=void, plum=plum, lava=lava, trex=trex, levi=levi)


def glyphs(i):
    return chr(0xE911 + 2 * i), chr(0xE912 + 2 * i)


def build():
    shutil.rmtree(RP, ignore_errors=True)
    tex = os.path.join(RP, "assets/bossbar/textures/font")
    os.makedirs(tex)
    prov = [{"type": "space", "advances": {NEG: -1}}]
    arts = {}
    for i, k in enumerate(BARS):
        A = Art()
        DRAW[k](A)
        arts[k] = A.im.copy()
        im = A.im
        for x in (W // 2 - 1, W - 1):                    # 글자 폭은 마지막으로 칠해진 줄까지다: 안 보이는 점 하나로 폭을 고정
            if not im.crop((x, 0, x + 1, H)).getbbox():
                im.putpixel((x, H - 1), (0, 0, 0, 1))
        for s, c in enumerate(glyphs(i)):
            im.crop((s * W // 2, 0, (s + 1) * W // 2, H)).save(os.path.join(tex, f"{k}_{'lr'[s]}.png"), optimize=True)
            prov.append({"type": "bitmap", "file": f"bossbar:font/{k}_{'lr'[s]}.png", "height": GH, "ascent": ASC, "chars": [c]})
    sf.write(os.path.join(RP, "assets/minecraft/font/default.json"), json.dumps({"providers": prov}, indent=2))
    sf.write(os.path.join(RP, "pack.mcmeta"), json.dumps({"pack": {"description": "보스 체력바", "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999}, "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    sf.zipdir(RP, os.path.join(OUT, "보스체력바_리소스팩.zip"))
    return arts


def wire():
    """몹 파일의 BossBar 부분을 바꾼다 (없으면 Options 앞에 넣는다). 여러 번 돌려도 같은 결과"""
    for i, (k, (path, color, name, rng, _)) in enumerate(BARS.items()):
        path = os.path.join(ROOT, "mythicmobs-" + path)
        with open(path, encoding="utf-8") as f:
            s = f.read()
        esc = "".join(f"\\u{ord(c):04X}" for c in (glyphs(i)[0], NEG, glyphs(i)[1]))
        block = (f"  BossBar:                      # 체력바 ({name}). 틀과 이름은 통합 리소스팩의 그림 글자 (custom-items/boss-bars)\n"
                 f"    Enabled: true\n    Title: \"&f{esc}\"\n    Range: {rng}\n    Color: {color}\n    Style: SOLID\n")
        head, sep, rest = s.partition("\n  Options:\n")
        assert sep, path
        head = re.sub(r"\n  BossBar:.*?(?=\n  \w|\Z)", "", head, flags=re.S)
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n" + block.rstrip("\n") + sep + rest)


if __name__ == "__main__":
    build()
    wire()
    print(f"체력바 {len(BARS)}개 -> custom-items/boss-bars")
