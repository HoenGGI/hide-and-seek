"""종족 고르는 화면 그림 만들기: python3 race/make_race_gui.py

상자 화면(3줄) 제목 자리에 폰트 글자 하나로 큰 그림을 깐다.
  - 위쪽 상자 칸 27개를 세 장의 카드(인간, 엘프, 언데드, 각 3x3칸)로 덮는다. 카드 아무 칸이나 누르면 그 종족.
  - 칸마다 투명 모델(race:blank) 아이템을 넣어 두어서, 마우스를 올리면 종족 설명이 뜬다.
  - 아래쪽 내 인벤토리는 바닐라 그대로.

결과
  race/resourcepack/                 리소스팩 (assets/minecraft/font/default.json 에 글자 3개 추가, assets/race/...)
  race/종족선택창_리소스팩.zip        (통합 리소스팩에도 들어간다)
  race/gui_preview.png               게임 화면 흉내 (바닐라 상자 화면 위에 얹은 모습)

글자 (기본 폰트, 사용자 영역)
  U+E900  -8 칸 (제목 시작점 8 -> 화면 왼쪽 끝 0)
  U+E901  그림 176 x 73 (텍스처는 4배 704 x 292). 폭 177 만큼 나아감
  U+E902  -169 칸 (다시 제목 시작점 8 로)
race.sk 제목: "&f" + E900 E901 E902 + "&e종족을 고르세요"
"""

import json
import math
import os
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.join(HERE, "resourcepack")
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
UNIFONT = "/usr/share/fonts/opentype/unifont/unifont.otf"

GW, GH = 176, 73          # 그림 크기 (화면 픽셀)
S = 8                     # 그릴 때 배율 (나중에 4배로 줄여 부드럽게)
OUTX = 4                  # 텍스처 배율
CARD_X = [7, 61, 115]     # 카드 왼쪽 (상자 칸 테두리와 맞춤: 칸은 x=7+18c, y=17+18r)
CARD_Y = 17
CARD = 54

GLYPH_NEG = "\ue900"
GLYPH_IMG = "\ue901"
GLYPH_BACK = "\ue902"


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Pen:
    """카드 한 장 (54 x 54 화면 픽셀) 을 S 배로 그리는 붓. 좌표는 화면 픽셀 단위 실수."""

    def __init__(self, size=CARD):
        self.n = size * S
        self.img = Image.new("RGBA", (self.n, self.n), (0, 0, 0, 0))

    def layer(self):
        return Image.new("RGBA", (self.n, self.n), (0, 0, 0, 0))

    def comp(self, lay):
        self.img = Image.alpha_composite(self.img, lay)

    def poly(self, pts, col, outline=None, w=0.6):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        p = [(x * S, y * S) for x, y in pts]
        d.polygon(p, fill=col)
        if outline:
            d.line(p + [p[0]], fill=outline, width=max(1, int(w * S)), joint="curve")
        self.comp(lay)

    def ell(self, cx, cy, rx, ry, col, outline=None, w=0.6):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=col,
                  outline=outline, width=max(1, int(w * S)) if outline else 0)
        self.comp(lay)

    def line(self, pts, col, w=0.8):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        p = [(x * S, y * S) for x, y in pts]
        d.line(p, fill=col, width=max(1, int(w * S)), joint="curve")
        for x, y in (p[0], p[-1]):
            r = w * S / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        self.comp(lay)

    def glow(self, cx, cy, r, col, blur=4):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=col)
        self.comp(lay.filter(ImageFilter.GaussianBlur(blur * S)))

    def gradient(self, top, bottom):
        t, b = hexc(top), hexc(bottom)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for y in range(self.n):
            k = y / (self.n - 1)
            d.line([(0, y), (self.n, y)], fill=tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(3)) + (255,))
        self.comp(lay)

    def shade(self, pts, col):
        """바탕 위에만 얹는 그늘 (모양 그대로)"""
        self.poly(pts, col)


def mirror(pts, cx=27):
    return [(2 * cx - x, y) for x, y in pts]


# ---------------------------------------------------------------- 인간: 주먹
def human():
    p = Pen()
    p.gradient("#F7C46A", "#A9482A")
    p.glow(27, 21, 17, hexc("#FFF0C0", 170), 3)
    for i in range(18):                                   # 해살 (가는 선)
        a = math.radians(i * 20 + 10)
        p.line([(27 + 13 * math.cos(a), 21 + 13 * math.sin(a)), (27 + 40 * math.cos(a), 21 + 40 * math.sin(a))],
               hexc("#FFE6A6", 70), 0.7)
    # 몸통 (윗옷) + 어깨 솔기
    p.poly([(6, 55), (9, 42), (17, 36.5), (37, 36.5), (45, 42), (48, 55)], hexc("#7C3A24"))
    p.poly([(9, 42), (17, 36.5), (20, 37), (13, 45), (11, 55), (6, 55)], hexc("#5E2A1A"))
    p.poly(mirror([(9, 42), (17, 36.5), (20, 37), (13, 45), (11, 55), (6, 55)]), hexc("#5E2A1A"))
    p.line([(20, 37), (27, 47), (34, 37)], hexc("#C98A3A"), 0.9)            # 깃 테두리
    p.poly([(21.5, 36.5), (32.5, 36.5), (27, 45.5)], hexc("#D59C72"))       # 목 아래 살
    # 목, 귀, 얼굴
    p.poly([(22.8, 30), (31.2, 30), (31.6, 38), (22.4, 38)], hexc("#D79E76"))
    p.poly([(22.8, 33), (31.2, 33), (31.4, 35.5), (22.6, 35.5)], hexc("#C4885F"))
    for x in (18.6, 35.4):
        p.ell(x, 25.2, 1.7, 2.7, hexc("#E2A982"))
    p.poly([(18.6, 18), (19, 28), (21.5, 32.5), (25, 34.8), (29, 34.8), (32.5, 32.5), (35, 28), (35.4, 18),
            (31, 13.5), (23, 13.5)], hexc("#EDB78D"))
    p.poly([(31.5, 29), (35, 26), (35, 28), (32.5, 32.5), (29, 34.8), (28, 34.6)], hexc("#D89C74"))   # 턱 그늘
    # 머리띠 (빨강) + 휘날리는 끈
    p.poly([(18.3, 18.6), (35.7, 18.6), (35.7, 21.2), (18.3, 21.2)], hexc("#B8251F"))
    p.line([(18.3, 19.2), (35.7, 19.2)], hexc("#E2483C"), 0.5)
    p.poly([(35, 19), (42, 15.5), (44.5, 17.2), (36, 21)], hexc("#B8251F"))
    p.poly([(35, 20.4), (41.5, 23), (40.5, 25.2), (35.2, 21.4)], hexc("#9A1C17"))
    # 머리카락 (짧고 삐죽)
    p.poly([(18.2, 18.8), (17.6, 14.5), (20.5, 10.8), (24.5, 9.2), (29.5, 9.2), (33.5, 10.8), (36.4, 14.5),
            (35.8, 18.8), (33.8, 16.6), (31.5, 18.2), (29.6, 15.6), (27, 17.8), (24.4, 15.6), (22.5, 18.2),
            (20.2, 16.6)], hexc("#3B2415"))
    for a, b in (((21, 11.5), (24, 15.5)), ((26, 10), (27.5, 15)), ((31, 11), (30, 15))):
        p.line([a, b], hexc("#5A3822"), 0.5)
    # 눈썹, 눈, 코, 입 (선)
    p.line([(21.3, 23.4), (25.4, 24.3)], hexc("#3B2415"), 1.0)
    p.line([(28.6, 24.3), (32.7, 23.4)], hexc("#3B2415"), 1.0)
    p.line([(22.2, 25.9), (25.1, 26.1)], hexc("#24160D"), 0.85)
    p.line([(28.9, 26.1), (31.8, 25.9)], hexc("#24160D"), 0.85)
    p.line([(27.3, 26.5), (26.4, 29.4), (27.8, 29.7)], hexc("#B97A55"), 0.6)
    p.line([(25, 31.6), (29, 31.4)], hexc("#8A4434"), 0.75)
    # 주먹 둘 (붕대 감은 손, 가드 자세로 어깨 앞)
    for side in (0, 1):
        x0 = 4.5 if side == 0 else 39.5
        y = 31.5
        fist = [(x0, y + 2.5), (x0 + 1.5, y), (x0 + 9, y), (x0 + 10.5, y + 2.5), (x0 + 10.5, y + 9), (x0 + 9, y + 10.5),
                (x0 + 1.5, y + 10.5), (x0, y + 9)]
        p.poly(fist, hexc("#EBB48A"), hexc("#7A4A30"), 0.5)
        for k in range(1, 4):                                 # 손가락 마디 (세로 선)
            p.line([(x0 + 2.6 * k, y + 0.4), (x0 + 2.6 * k, y + 3.5)], hexc("#B57A55"), 0.45)
        p.poly([(x0 + 0.4, y + 5.5), (x0 + 10.1, y + 5.5), (x0 + 10.1, y + 10.5), (x0 + 0.4, y + 10.5)], hexc("#EFE8D8"))
        for yy in (y + 7, y + 8.7):
            p.line([(x0 + 0.6, yy), (x0 + 9.9, yy - 0.6)], hexc("#C9BEA6"), 0.4)
        p.poly([(x0 + 2, y + 10.5), (x0 + 8.5, y + 10.5), (x0 + 9.5, 55), (x0 + 1, 55)], hexc("#E2D9C4"))
        p.line([(x0 + 1.8, y + 13), (x0 + 8.8, y + 12.4)], hexc("#C9BEA6"), 0.4)
    return p


# ---------------------------------------------------------------- 엘프: 지팡이
def elf():
    p = Pen()
    p.gradient("#2F8064", "#0E2B29")
    p.glow(27, 22, 16, hexc("#A6F0C8", 120), 3.5)
    # 덩굴과 잎 (선 + 잎판)
    for flip in (False, True):
        f = (lambda pts: mirror(pts)) if flip else (lambda pts: pts)
        p.line(f([(0, 9), (4, 7.5), (8, 8.5), (11, 6)]), hexc("#2C6B45"), 0.6)
        for (x, y, a) in ((3, 7.8, -40), (7, 8.3, 30), (10, 6.3, -60)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            leaf = [(0, 0), (1.3, -0.9), (2.8, 0), (1.3, 0.9)]
            pts = [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in leaf]
            p.poly(f(pts), hexc("#4FB37A"))
    # 지팡이 (오른쪽)
    p.glow(45, 8.5, 6, hexc("#BDF2FF", 150), 2)
    p.line([(45, 55), (45, 12)], hexc("#6E4A28"), 2.0)
    p.line([(45.6, 55), (45.6, 12)], hexc("#8E6538"), 0.6)
    p.line([(45, 13), (42.5, 11), (42.2, 7.5), (44, 5.2)], hexc("#6E4A28"), 1.1)       # 휘감은 머리
    p.line([(45, 13), (47.5, 11), (47.8, 7.5), (46, 5.2)], hexc("#6E4A28"), 1.1)
    p.poly([(45, 3.6), (47.3, 8.5), (45, 13), (42.7, 8.5)], hexc("#8FE4FA"), hexc("#E8FBFF"), 0.35)
    p.poly([(45, 3.6), (45, 13), (42.7, 8.5)], hexc("#6CC6E6"))
    # 망토 + 내려진 두건
    p.poly([(5, 55), (8, 42), (16, 36), (38, 36), (46, 42), (49, 55)], hexc("#2E6B3C"))
    p.poly([(8, 42), (16, 36), (19, 36.5), (12, 46), (10, 55), (5, 55)], hexc("#22522D"))
    p.poly(mirror([(8, 42), (16, 36), (19, 36.5), (12, 46), (10, 55), (5, 55)]), hexc("#22522D"))
    p.poly([(14, 37.5), (18, 33.5), (36, 33.5), (40, 37.5), (35, 40), (19, 40)], hexc("#3E8A4F"))
    p.line([(17, 38.5), (27, 41), (37, 38.5)], hexc("#C9A84A"), 0.6)                  # 금 테두리
    p.poly([(27, 39), (28.6, 41), (27, 43), (25.4, 41)], hexc("#E2C25A"))              # 브로치
    p.poly([(27, 40), (27.8, 41), (27, 42), (26.2, 41)], hexc("#3EA06A"))
    # 긴 머리 (뒤)
    back = [(17.6, 16), (19, 10), (27, 7.6), (35, 10), (36.4, 16), (38.6, 39), (33.8, 40.5), (32, 31),
            (22, 31), (20.2, 40.5), (15.4, 39)]
    p.poly(back, hexc("#E8DCA0"))
    p.line([(18, 20), (16.6, 37)], hexc("#C9BB7C"), 0.5)
    p.line(mirror([(18, 20), (16.6, 37)]), hexc("#C9BB7C"), 0.5)
    # 목, 얼굴
    p.poly([(24, 29), (30, 29), (30.4, 35.5), (23.6, 35.5)], hexc("#EBCDB6"))
    p.poly([(19.4, 18), (19.8, 27), (22, 31.5), (25.2, 33.6), (28.8, 33.6), (32, 31.5), (34.2, 27), (34.6, 18),
            (31, 13.5), (23, 13.5)], hexc("#F5DECB"))
    p.poly([(31.6, 28), (34.2, 25), (34.2, 27), (32, 31.5), (28.8, 33.6), (28, 33.4)], hexc("#E6C7B0"))
    # 옆 머리 (얼굴 앞)
    p.poly([(19, 17.5), (21.3, 17.5), (21.6, 31.5), (19.2, 34)], hexc("#E8DCA0"))
    p.poly(mirror([(19, 17.5), (21.3, 17.5), (21.6, 31.5), (19.2, 34)]), hexc("#E8DCA0"))
    # 긴 뾰족 귀 (머리카락 사이로)
    for pts in ([(19.6, 22.2), (9.5, 14.6), (11, 16.8), (19.8, 26.6)],):
        p.poly(pts, hexc("#F2D6C0"), hexc("#C9A28A"), 0.35)
        p.poly(mirror(pts), hexc("#F2D6C0"), hexc("#C9A28A"), 0.35)
        p.line([(18.6, 23.4), (12, 16.6)], hexc("#DDB49C"), 0.4)
        p.line(mirror([(18.6, 23.4), (12, 16.6)]), hexc("#DDB49C"), 0.4)
    # 앞머리
    p.poly([(19.2, 20.5), (19.8, 13.5), (23.5, 10.4), (30.5, 10.4), (34.2, 13.5), (34.8, 20.5), (32.2, 15.8),
            (29.2, 18.2), (27, 14.8), (24.8, 18.2), (21.8, 15.8)], hexc("#F0E5B0"))
    # 머리띠 (금) + 초록 보석
    p.line([(19.6, 18.2), (23, 19), (27, 19.3), (31, 19), (34.4, 18.2)], hexc("#D7B24A"), 0.55)
    p.poly([(27, 18.3), (28, 19.4), (27, 20.5), (26, 19.4)], hexc("#3FC07A"))
    # 눈썹, 눈 (아몬드), 코, 입
    p.line([(21.8, 22.3), (25, 21.8)], hexc("#B9A663"), 0.5)
    p.line(mirror([(21.8, 22.3), (25, 21.8)]), hexc("#B9A663"), 0.5)
    eye = [(21.9, 24.6), (23.7, 23.5), (25.4, 24.3), (23.8, 25.3)]
    p.poly(eye, hexc("#2E9A62"))
    p.poly(mirror(eye), hexc("#2E9A62"))
    p.line([(21.7, 24.5), (23.7, 23.3), (25.6, 24.2)], hexc("#3A2A1A"), 0.45)
    p.line(mirror([(21.7, 24.5), (23.7, 23.3), (25.6, 24.2)]), hexc("#3A2A1A"), 0.45)
    p.line([(27.2, 25.4), (26.7, 28), (27.5, 28.2)], hexc("#D7AE97"), 0.5)
    p.line([(25.6, 30.1), (27, 30.6), (28.4, 30.1)], hexc("#B9766C"), 0.55)
    return p


# ---------------------------------------------------------------- 언데드: 검
def undead():
    p = Pen()
    p.gradient("#3E2559", "#0F0717")
    p.glow(38, 13, 11, hexc("#D9CCF2", 90), 3)
    p.ell(38, 13, 8.5, 8.5, hexc("#E6DFF0"))                                           # 보름달
    p.ell(40.5, 11.5, 7.2, 7.6, hexc("#CFC5E0"))
    p.ell(41.6, 10.8, 6.2, 6.6, hexc("#E6DFF0"))
    # 마른 가지 (선)
    p.line([(0, 18), (6, 15.5), (10, 10), (13, 7.5)], hexc("#1B1026"), 1.0)
    p.line([(6, 15.5), (9.5, 16.5), (12, 14.5)], hexc("#1B1026"), 0.7)
    p.line([(10, 10), (9, 5.5)], hexc("#1B1026"), 0.6)
    # 검 (등 뒤로 비스듬히)
    a = math.atan2(54 - 12.5, 53 - 12.5)
    nx, ny = -math.sin(a), math.cos(a)
    bw = 1.7
    tipx, tipy = 56, 57
    p.poly([(12.5 + nx * bw, 12.5 + ny * bw), (tipx + nx * 0.3, tipy + ny * 0.3), (tipx - nx * 0.3, tipy - ny * 0.3),
            (12.5 - nx * bw, 12.5 - ny * bw)], hexc("#B7BECB"))
    p.line([(12.5 + nx * 0.2, 12.5 + ny * 0.2), (tipx, tipy)], hexc("#EEF2F8"), 0.45)
    p.line([(12.5 + nx * 4.5, 12.5 + ny * 4.5), (12.5 - nx * 4.5, 12.5 - ny * 4.5)], hexc("#6B4FA0"), 1.3)   # 코등이
    p.line([(12.2, 12.2), (8.6, 8.6)], hexc("#3A2347"), 1.5)                                                # 손잡이
    for k in (0.3, 0.55, 0.8):
        x = 12.2 - 3.6 * k
        p.line([(x - 0.8, x + 0.8), (x + 0.8, x - 0.8)], hexc("#6B4FA0"), 0.35)
    p.ell(8.1, 8.1, 1.3, 1.3, hexc("#8E6BC7"))
    # 해진 망토 + 어깨 판갑
    p.poly([(4, 55), (8, 41), (17, 35), (37, 35), (46, 41), (50, 55)], hexc("#2A1F35"))
    p.poly([(37, 35), (46, 41), (50, 55), (44, 55), (41, 46)], hexc("#20172A"))
    for x in (12, 20, 34, 42):                                                          # 망토 주름 (선)
        p.line([(x + 1.5, 41), (x, 55)], hexc("#1A1222"), 0.5)
    p.poly([(6.5, 43.5), (9.5, 38.5), (18, 36), (19.5, 42), (12.5, 46.5)], hexc("#5A5468"), hexc("#8C86A0"), 0.4)
    p.line([(8.5, 42), (18.4, 39)], hexc("#8C86A0"), 0.35)
    # 두건 (얼굴 둘레)
    p.poly([(15, 36), (15.4, 22), (19, 12), (27, 8.4), (35, 12), (38.6, 22), (39, 36), (33.5, 35.5),
            (27, 37), (20.5, 35.5)], hexc("#3B2D4A"))
    p.poly([(17.6, 33), (18, 22), (21, 14.5), (27, 12), (33, 14.5), (36, 22), (36.4, 33)], hexc("#1B1324"))
    p.line([(19, 12), (27, 8.4), (35, 12)], hexc("#56456A"), 0.45)
    # 얼굴 (잿빛)
    p.poly([(20.4, 20), (20.8, 27.5), (22.6, 31.4), (25.4, 33.4), (28.6, 33.4), (31.4, 31.4), (33.2, 27.5),
            (33.6, 20), (30.6, 15.8), (23.4, 15.8)], hexc("#A3B09D"))
    p.poly([(31, 27), (33.2, 24), (33.2, 27.5), (31.4, 31.4), (28.6, 33.4), (28, 33.2)], hexc("#8A9886"))
    p.line([(21.8, 26.2), (23.2, 30.2)], hexc("#728070"), 0.5)                          # 꺼진 볼
    p.line(mirror([(21.8, 26.2), (23.2, 30.2)]), hexc("#728070"), 0.5)
    # 눈구멍 (빛나지 않음)
    for cx in (24, 30):
        p.ell(cx, 23.9, 2.1, 1.55, hexc("#2B2234"))
        p.line([(cx - 0.6, 23.9), (cx + 0.6, 23.9)], hexc("#8E8899"), 0.4)
    p.line([(21.7, 21.6), (25.6, 22.2)], hexc("#4A4552"), 0.6)
    p.line(mirror([(21.7, 21.6), (25.6, 22.2)]), hexc("#4A4552"), 0.6)
    # 코 (두 줄), 꿰맨 흉터, 이를 드러낸 입
    p.line([(26.4, 26.5), (26.4, 27.9)], hexc("#5D6A5B"), 0.45)
    p.line([(27.6, 26.5), (27.6, 27.9)], hexc("#5D6A5B"), 0.45)
    p.line([(29.6, 17.4), (32.6, 26.4)], hexc("#5B3D52"), 0.5)
    for t in (0.2, 0.45, 0.7):
        x, y = 29.6 + 3 * t, 17.4 + 9 * t
        p.line([(x - 0.9, y + 0.3), (x + 0.9, y - 0.3)], hexc("#5B3D52"), 0.35)
    p.poly([(24.4, 29.8), (29.6, 29.8), (29.2, 31.4), (24.8, 31.4)], hexc("#2B2234"))
    for x in (25.4, 26.5, 27.6, 28.7):
        p.line([(x, 29.9), (x, 31.3)], hexc("#C9C3B3"), 0.35)
    # 늘어진 머리카락 (선)
    for x0, x1 in ((21, 20), (22.3, 21.8), (33, 34), (31.7, 32.3)):
        p.line([(x0, 16.5), (x1, 31)], hexc("#BDB7AC"), 0.45)
    return p


RACES = [("human", "인간", "#FFB347", human), ("elf", "엘프", "#8CF0B0", elf), ("undead", "언데드", "#CDA8FF", undead)]


# ---------------------------------------------------------------- 전체 그림
def text_img(s, px, col):
    """유니폰트로 글자 그리기 (px = 글자 높이, 그릴 때 배율 기준)"""
    f = ImageFont.truetype(UNIFONT, px)
    box = f.getbbox(s)
    im = Image.new("RGBA", (box[2] - box[0] + 8, px + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((4 - box[0], 4 - box[1] + (px - (box[3] - box[1])) // 2), s, font=f, fill=(0, 0, 0, 170))
    d.text((4 - box[0] - px // 16, 4 - box[1] + (px - (box[3] - box[1])) // 2 - px // 16), s, font=f, fill=col)
    return im


def build():
    W, H = GW * S, GH * S
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def R(x0, y0, x1, y1, col):   # 화면 픽셀 칸 단위 (x1, y1 포함 안 함)
        d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=col)
    # 바닐라 상자 화면 테두리 흉내 (아래쪽 바닐라 부분과 이어지게)
    R(0, 0, GW, GH, hexc("#C6C6C6"))
    R(2, 0, GW - 2, 1, hexc("#000000"))
    R(1, 1, 2, 2, hexc("#000000"))
    R(GW - 2, 1, GW - 1, 2, hexc("#000000"))
    R(0, 2, 1, GH, hexc("#000000"))
    R(GW - 1, 2, GW, GH, hexc("#000000"))
    R(2, 1, GW - 2, 3, hexc("#FFFFFF"))
    R(1, 2, 3, GH, hexc("#FFFFFF"))
    R(GW - 3, 3, GW - 1, GH, hexc("#555555"))
    for x, y in ((0, 0), (1, 0), (0, 1), (GW - 1, 0), (GW - 2, 0), (GW - 1, 1)):
        R(x, y, x + 1, y + 1, (0, 0, 0, 0))
    # 제목 띠 (글씨는 게임이 그 위에 쓴다: x=8, y=6~13)
    R(4, 3, GW - 4, 16, hexc("#2A1D14"))
    R(4, 3, GW - 4, 4, hexc("#120C08"))
    R(5, 4, GW - 5, 5, hexc("#C9A04A"))
    R(5, 14, GW - 5, 15, hexc("#C9A04A"))
    for x in (5, GW - 6):
        R(x, 4, x + 1, 15, hexc("#C9A04A"))
    for k, x in enumerate((GW - 60, GW - 40, GW - 20)):                               # 오른쪽 장식 (선과 판)
        R(x, 8, x + 14, 9, hexc("#8C6A2E"))
        R(x + 5, 6, x + 9, 11, hexc(RACES[k][2]))
        R(x + 6, 7, x + 8, 10, hexc("#2A1D14"))
    # 카드 바탕 (칸 영역 전체)
    R(CARD_X[0] - 1, CARD_Y - 1, CARD_X[2] + CARD + 1, CARD_Y + CARD + 1, hexc("#120C08"))
    for (rid, name, col, fn), cx in zip(RACES, CARD_X):
        pen = fn()
        card = pen.img
        # 이름판
        cd = ImageDraw.Draw(card)
        band = Image.new("RGBA", card.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        bd.rectangle([0, 43 * S, CARD * S, CARD * S], fill=(10, 6, 4, 190))
        bd.rectangle([0, 43 * S, CARD * S, 43 * S + S // 2], fill=hexc("#C9A04A"))
        card = Image.alpha_composite(card, band)
        t = text_img(name, 16 * S // 2, hexc(col))
        card.alpha_composite(t, ((CARD * S - t.width) // 2, int(44.2 * S)))
        # 테두리 (검정 1 + 금 선)
        cd = ImageDraw.Draw(card)
        cd.rectangle([0, 0, CARD * S - 1, CARD * S - 1], outline=hexc("#120C08"), width=S)
        cd.rectangle([S, S, CARD * S - 1 - S, CARD * S - 1 - S], outline=hexc("#C9A04A"), width=S // 2)
        img.alpha_composite(card, (cx * S, CARD_Y * S))
    out = img.resize((GW * OUTX, GH * OUTX), Image.LANCZOS)
    return out


# ---------------------------------------------------------------- 리소스팩
def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
        f.write(data)


def resourcepack(art):
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    write(os.path.join(RP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "종족 고르는 화면 그림 (race:*)", "pack_format": 46,
        "supported_formats": {"min_inclusive": 46, "max_inclusive": 999}, "min_format": 46, "max_format": 999}},
        ensure_ascii=False, indent=2) + "\n")
    os.makedirs(os.path.join(RP, "assets", "race", "textures", "font"), exist_ok=True)
    art.save(os.path.join(RP, "assets", "race", "textures", "font", "select.png"))
    # 기본 폰트에 글자 셋 더하기 (폰트는 팩끼리 합쳐지므로 바닐라 글자는 그대로)
    write(os.path.join(RP, "assets", "minecraft", "font", "default.json"), json.dumps({"providers": [
        {"type": "space", "advances": {GLYPH_NEG: -8, GLYPH_BACK: -169}},
        {"type": "bitmap", "file": "race:font/select.png", "height": GH, "ascent": 13, "chars": [GLYPH_IMG]},
    ]}, ensure_ascii=True, indent=2) + "\n")
    # 투명 아이템 모델 (카드 칸에 넣어 설명만 보이게)
    write(os.path.join(RP, "assets", "race", "items", "blank.json"),
          json.dumps({"model": {"type": "minecraft:model", "model": "race:item/blank"}}, indent=2) + "\n")
    write(os.path.join(RP, "assets", "race", "models", "item", "blank.json"),
          json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": "race:item/blank"}}, indent=2) + "\n")
    os.makedirs(os.path.join(RP, "assets", "race", "textures", "item"), exist_ok=True)
    Image.new("RGBA", (16, 16), (0, 0, 0, 0)).save(os.path.join(RP, "assets", "race", "textures", "item", "blank.png"))
    dst = os.path.join(HERE, "종족선택창_리소스팩.zip")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(RP):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                zi = zipfile.ZipInfo(os.path.relpath(full, RP).replace(os.sep, "/"), FIXED_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(full, "rb") as f:
                    zf.writestr(zi, f.read())


# ---------------------------------------------------------------- 미리보기 (바닐라 상자 화면 흉내)
def preview(art, path, k=4):
    W, H = 176, 168
    g = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)

    def R(x0, y0, x1, y1, col):
        d.rectangle([x0 * k, y0 * k, x1 * k - 1, y1 * k - 1], fill=col)
    R(0, 0, W, H, hexc("#C6C6C6"))
    R(0, 2, 1, H - 2, hexc("#000000")); R(W - 1, 2, W, H - 2, hexc("#000000"))
    R(2, 0, W - 2, 1, hexc("#000000")); R(2, H - 1, W - 2, H, hexc("#000000"))
    R(1, 2, 3, H - 3, hexc("#FFFFFF")); R(2, 1, W - 3, 3, hexc("#FFFFFF"))
    R(W - 3, 3, W - 1, H - 2, hexc("#555555")); R(3, H - 3, W - 2, H - 1, hexc("#555555"))

    def slot(x, y):
        R(x, y, x + 18, y + 1, hexc("#373737")); R(x, y, x + 1, y + 18, hexc("#373737"))
        R(x + 1, y + 17, x + 18, y + 18, hexc("#FFFFFF")); R(x + 17, y + 1, x + 18, y + 18, hexc("#FFFFFF"))
        R(x + 1, y + 1, x + 17, y + 17, hexc("#8B8B8B"))
    for r in range(3):
        for c in range(9):
            slot(7 + 18 * c, 17 + 18 * r)
            slot(7 + 18 * c, 83 + 18 * r)
    for c in range(9):
        slot(7 + 18 * c, 141)
    # 제목 그림
    g.alpha_composite(art.resize((GW * k, GH * k), Image.LANCZOS), (0, 0))
    f = ImageFont.truetype(UNIFONT, 8 * k)
    d = ImageDraw.Draw(g)
    d.text((8 * k, 6 * k - k), "종족을 고르세요", font=f, fill=hexc("#FFFF55"))
    d.text((8 * k, 74 * k - k), "인벤토리", font=f, fill=hexc("#404040"))
    # 마우스를 올린 칸 + 설명 상자 흉내
    hx, hy = 61 + 18, 17 + 36
    ov = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([(hx + 1) * k, (hy + 1) * k, (hx + 17) * k - 1, (hy + 17) * k - 1], fill=(255, 255, 255, 110))
    g = Image.alpha_composite(g, ov)
    lines = [("엘프", "#55FF55"), ("잘 쓰는 것: 지팡이 (마법), 활", "#FFFF55"), ("+ 지팡이 스킬 쿨타임 -25%", "#FFFFFF"),
             ("...", "#AAAAAA"), ("▶ 눌러서 고르기", "#55FF55")]
    tw = max(int(ImageDraw.Draw(g).textlength(s, font=f)) for s, _ in lines) // k + 8
    th = len(lines) * 10 + 6
    tx, ty = hx + 14, hy + 14
    big = Image.new("RGBA", ((W + 120) * k, H * k), (0, 0, 0, 0))
    big.alpha_composite(g, (0, 0))
    d = ImageDraw.Draw(big)
    d.rectangle([tx * k, ty * k, (tx + tw) * k, (ty + th) * k], fill=(16, 0, 16, 240), outline=hexc("#2A0A5E"), width=k)
    for i, (s, c) in enumerate(lines):
        d.text(((tx + 4) * k, (ty + 3 + i * 10) * k - k), s, font=f, fill=hexc(c))
    bg = Image.new("RGBA", big.size, hexc("#3A3A3A"))
    Image.alpha_composite(bg, big).convert("RGB").save(path)


def main():
    art = build()
    resourcepack(art)
    preview(art, os.path.join(HERE, "gui_preview.png"))
    art.save(os.path.join(HERE, "art_preview.png"))
    print("race gui:", art.size)


if __name__ == "__main__":
    main()
