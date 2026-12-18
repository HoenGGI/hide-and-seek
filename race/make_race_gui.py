"""종족 고르는 화면 그림 만들기: python3 race/make_race_gui.py

상자 화면(3줄) 제목 자리에 폰트 글자 하나로 그림을 깐다. 바닐라 회색 화면은 그대로 두고,
  - 위쪽 상자 칸 27개만 마인크래프트 도트 풍경 카드 세 장으로 덮는다 (인물 없음).
      인간 = 평원 마을 낮 / 엘프 = 숲 속 연못 해질녘 / 언데드 = 밤 묘지
    카드 아무 칸이나 누르면 그 종족.
  - 칸마다 투명 모델(race:blank) 아이템을 넣어 두어서, 마우스를 올리면 종족 설명이 뜬다.
  - 아래쪽 내 인벤토리는 바닐라 그대로.

결과
  race/resourcepack/                 리소스팩 (assets/minecraft/font/default.json 에 글자 3개 추가, assets/race/...)
  race/종족선택창_리소스팩.zip        (통합 리소스팩에도 들어간다)
  race/gui_preview.png               게임 화면 흉내 (바닐라 상자 화면 위에 얹은 모습)

글자 (기본 폰트, 사용자 영역)
  U+E900  -8 칸 (제목 시작점 8 -> 화면 왼쪽 끝 0)
  U+E901  그림 176 x 73 (텍스처는 2배 352 x 146, 도트는 1:1, 이름 글씨만 반 픽셀). 오른쪽 끝 카드까지의 폭만큼 나아감
  U+E902  다시 제목 시작점 8 로 (폭에 맞춰 계산)
  U+E903  그림 오른쪽 반 (텍스처 한 장을 두 글자로 나눔: 한 글자가 256 칸을 넘으면 게임이 안 그린다)
  U+E904  왼쪽 반 뒤에 붙는 1칸을 되돌림
race.sk 제목: "&f" + E900 E901 E904 E903 E902 + "&r종족을 고르세요" (이 스크립트가 race.sk 제목 줄을 고쳐 준다.
  &f = 그림이 제목 색으로 어두워지지 않게, &r = 바닐라 제목 색)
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
CARD_X = [7, 61, 115]     # 카드 왼쪽 (상자 칸 테두리와 맞춤: 칸은 x=7+18c, y=17+18r)
CARD_Y = 17
CARD = 54

GLYPH_NEG = "\ue900"
GLYPH_IMG = "\ue901"
GLYPH_BACK = "\ue902"
GLYPH_IMG2 = "\ue903"      # 그림 오른쪽 반
GLYPH_FIX = "\ue904"       # 왼쪽 반 글자 뒤 1칸 띄움 되돌리기
# 게임은 폰트 글자 그림을 256 x 256 장에 모아 붙인다. 한 글자가 그보다 크면 (그림 텍스처 352 x 146)
# 조용히 빠져서 화면에 안 나온다. 그래서 그림을 왼쪽·오른쪽 반 (176 x 146 씩) 두 글자로 나눈다.
SK = os.path.join(HERE, "skript", "race.sk")


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Px:
    """카드 한 장 (54 x 54) 을 1:1 화면 픽셀로 찍는 도트 붓"""

    def __init__(self):
        self.img = Image.new("RGBA", (CARD, CARD), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def r(self, x0, y0, x1, y1, col):          # x1, y1 포함 안 함
        if x1 > x0 and y1 > y0:
            self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=hexc(col) if isinstance(col, str) else col)

    def px(self, x, y, col):
        self.r(x, y, x + 1, y + 1, col)

    def bands(self, y0, y1, top, bottom, step=4):
        t, b = hexc(top), hexc(bottom)
        n = max(1, (y1 - y0 + step - 1) // step)
        for i in range(n):
            k = i / max(1, n - 1)
            self.r(0, y0 + i * step, CARD, min(y1, y0 + (i + 1) * step),
                   tuple(int(t[j] + (b[j] - t[j]) * k) for j in range(3)) + (255,))

    def blocks(self, x0, y0, x1, y1, a, b, size=6, off=0):
        """블록 판 무늬: 칸마다 두 색을 번갈아 (점이 아니라 판)"""
        for by in range(y0, y1, size):
            for bx in range(x0 - off, x1, size):
                k = ((bx + off) // size * 7 + by // size * 3) % 3
                self.r(max(bx, x0), by, min(bx + size, x1), min(by + size, y1), a if k else b)

    def ground(self, y, top, top2, dirt, dirt2, deep, deep2, deep_y=44):
        self.r(0, y, CARD, y + 1, top)
        self.r(0, y + 1, CARD, y + 2, top2)
        self.blocks(0, y + 2, CARD, deep_y, dirt, dirt2, 6, 2)
        self.blocks(0, deep_y, CARD, CARD, deep, deep2, 6, 4)


def tree(p, x, y_ground, h, trunk, trunk2, leaf, leaf2, w=11, birch=False):
    """참나무/자작나무: 줄기 2칸 + 네모 잎 덩어리"""
    p.r(x, y_ground - h, x + 2, y_ground, trunk)
    p.r(x + 1, y_ground - h, x + 2, y_ground, trunk2)
    if birch:
        for k, yy in enumerate(range(y_ground - h + 2, y_ground, 3)):
            p.r(x + (k % 2), yy, x + (k % 2) + 1 + (k % 3 == 0), yy + 1, "#33302C")
    top = y_ground - h - 6
    p.r(x + 1 - w // 2, top + 2, x + 1 + w // 2 + 1, top + 7, leaf)
    p.r(x + 3 - w // 2, top, x + w // 2, top + 2, leaf)
    p.r(x + 1 - w // 2, top + 6, x + 1 + w // 2 + 1, top + 7, leaf2)
    p.r(x + 3 - w // 2, top, x + w // 2, top + 1, leaf2 if False else leaf)
    for bx in range(x + 1 - w // 2, x + 2 + w // 2, 4):                      # 잎 판 (밝은 네모)
        p.r(bx, top + 2, min(bx + 2, x + 2 + w // 2), top + 4, leaf2)


# ---------------------------------------------------------------- 인간: 평원 마을, 낮
def human():
    p = Px()
    p.bands(0, 34, "#79A6FF", "#B9D3FF", 5)
    p.r(36, 5, 45, 14, "#FFF6B0"); p.r(38, 7, 43, 12, "#FFE66A")                 # 네모 해
    p.r(4, 11, 18, 14, "#FFFFFF"); p.r(7, 9, 15, 11, "#FFFFFF"); p.r(4, 13, 18, 14, "#E4EAF6")   # 구름
    p.r(28, 18, 44, 20, "#FFFFFF"); p.r(31, 16, 39, 18, "#FFFFFF"); p.r(28, 19, 44, 20, "#E4EAF6")
    for i, h in enumerate([27, 26, 26, 25, 25, 26, 27, 27, 26, 25, 24, 25, 26, 27]):   # 먼 언덕
        p.r(i * 4, h, i * 4 + 4, 34, "#83AE6A")
    p.ground(33, "#86C84F", "#5E9C36", "#8B6240", "#80593A", "#7E7E7E", "#8A8A8A")
    # 집 (참나무 판자 + 통나무 기둥 + 조약돌 바닥 + 짙은 참나무 계단 지붕)
    p.r(5, 22, 22, 33, "#B8925A")
    for yy in (24, 27, 30):
        p.r(5, yy, 22, yy + 1, "#9C7944")
    for xx in (5, 20):
        p.r(xx, 22, xx + 2, 33, "#6E5232"); p.r(xx + 1, 22, xx + 2, 33, "#5A4228")
    p.r(4, 32, 23, 33, "#7C7C7C")
    for xx in range(4, 23, 3):
        p.r(xx, 32, xx + 1, 33, "#9A9A9A")
    for i in range(8):                                                            # 지붕 (계단처럼)
        p.r(3 + i, 21 - i, 24 - i, 22 - i, "#5B3D20")
        p.r(3 + i, 21 - i, 4 + i, 22 - i, "#7A5634")
        p.r(23 - i, 21 - i, 24 - i, 22 - i, "#7A5634")
    p.r(11, 13, 16, 14, "#7A5634")
    p.r(12, 26, 15, 33, "#6B4A28"); p.r(13, 26, 14, 33, "#5A3D20"); p.r(14, 29, 15, 30, "#3A2A18")   # 문
    for xx in (7, 17):                                                           # 유리창
        p.r(xx, 25, xx + 3, 28, "#A9DCEE"); p.r(xx + 1, 25, xx + 2, 28, "#D6F0F8")
    # 밀밭 (세로 줄)
    p.r(25, 33, 39, 34, "#5A3A22")
    for xx in range(25, 39, 2):
        p.r(xx, 29, xx + 1, 33, "#C9A23A"); p.r(xx, 28, xx + 1, 29, "#E5C960")
    # 참나무
    tree(p, 45, 33, 9, "#6B5130", "#57412A", "#4C8C2C", "#61A538", 11)
    return p


# ---------------------------------------------------------------- 엘프: 숲 속 연못, 해질녘
def elf():
    p = Px()
    p.bands(0, 34, "#1D3B4E", "#467E70", 5)
    p.r(0, 18, CARD, 34, "#21473A")                                               # 먼 숲
    for i, h in enumerate([16, 14, 15, 12, 14, 16, 13, 15, 14, 12, 15, 16, 14, 13]):
        p.r(i * 4, h, i * 4 + 4, 20, "#21473A")
    p.ground(34, "#5F9A3A", "#4A7E2C", "#6A4E36", "#5F4530", "#5A5A5E", "#66666B", 45)
    # 연못
    p.r(26, 36, 52, 41, "#3966C9"); p.r(28, 41, 50, 43, "#3966C9")
    p.r(26, 36, 52, 37, "#6E9AF0")
    for xx, yy in ((30, 38), (42, 39)):
        p.r(xx, yy, xx + 5, yy + 1, "#5585E3")                                    # 물결 (가로 줄)
    p.r(45, 37, 48, 38, "#3F8A2A")                                                # 수련잎
    # 큰 짙은 참나무 (가운데 뒤)
    p.r(21, 4, 27, 34, "#3E2C1A"); p.r(25, 4, 27, 34, "#33240F")
    p.r(12, 0, 38, 9, "#2C6328"); p.r(14, 9, 36, 12, "#2C6328")
    for bx in range(12, 38, 5):
        p.r(bx, 2, bx + 3, 4, "#3B7D33")
    for xx, l in ((15, 7), (30, 9), (34, 5)):                                      # 늘어진 덩굴 (선)
        p.r(xx, 12, xx + 1, 12 + l, "#3E8E36")
    # 자작나무 둘
    tree(p, 6, 34, 18, "#E4E1D8", "#CFCBC0", "#6EA84A", "#86BF5C", 9, birch=True)
    tree(p, 44, 34, 15, "#E4E1D8", "#CFCBC0", "#6EA84A", "#86BF5C", 9, birch=True)
    # 진달래 덤불 + 꽃 (줄기 선 + 네모 꽃)
    p.r(11, 30, 19, 34, "#4E8A2E"); p.r(12, 29, 18, 30, "#4E8A2E")
    p.r(12, 30, 14, 32, "#D57AD3"); p.r(16, 31, 18, 33, "#D57AD3")
    for xx, col in ((22, "#2FA4E8"), (32, "#B56BE0")):
        p.r(xx, 31, xx + 1, 34, "#3F7F2A"); p.r(xx - 1, 29, xx + 2, 31, col)
    return p


# ---------------------------------------------------------------- 언데드: 밤 묘지
def undead():
    p = Px()
    p.bands(0, 34, "#0A0818", "#2D1F4A", 5)
    p.r(6, 5, 16, 15, "#E8E8F4")                                                   # 네모 달
    p.r(8, 7, 10, 9, "#C8C8DA"); p.r(12, 10, 14, 13, "#C8C8DA"); p.r(8, 11, 10, 13, "#D6D6E6")
    # 무너진 탑 (심층암)
    p.r(37, 11, 47, 34, "#1F1B2B")
    for xx in (37, 41, 45):
        p.r(xx, 9, xx + 2, 11, "#1F1B2B")
    p.r(44, 7, 46, 9, "#1F1B2B")
    p.r(41, 16, 43, 19, "#4A3478"); p.r(41, 24, 43, 27, "#4A3478")
    # 죽은 나무 (선)
    p.r(27, 14, 29, 34, "#1A1422")
    for x0, y0, dx, n in ((29, 18, 1, 6), (27, 21, -1, 5), (29, 25, 1, 4), (27, 16, -1, 3)):
        for k in range(n):
            p.r(x0 + dx * k - (0 if dx > 0 else 1), y0 - k, x0 + dx * k + (1 if dx > 0 else 0), y0 - k + 1, "#1A1422")
    p.ground(33, "#4E3D30", "#3E3026", "#3A3A44", "#32323B", "#26262E", "#2C2C35", 42)
    # 묘비 셋 (돌, 십자)
    p.r(5, 27, 11, 33, "#8E8E98"); p.r(6, 26, 10, 27, "#8E8E98"); p.r(10, 27, 11, 33, "#6C6C78")
    p.r(7, 28, 9, 29, "#5C5C66")
    p.r(18, 23, 20, 33, "#8E8E98"); p.r(16, 25, 22, 27, "#8E8E98"); p.r(19, 23, 20, 33, "#6C6C78")
    p.r(31, 29, 37, 33, "#7A7A86"); p.r(31, 29, 37, 30, "#9A9AA6")
    # 영혼 불 (청록)
    p.r(45, 32, 48, 33, "#3A6E78")
    p.r(45, 30, 48, 32, "#4FC9D6"); p.r(46, 28, 47, 30, "#8BF0F4")
    # 보랏빛 안개 (반투명 띠)
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([0, 29, CARD - 1, 33], fill=(150, 120, 210, 55))
    p.img.alpha_composite(lay)
    p.d = ImageDraw.Draw(p.img)
    return p


RACES = [("human", "인간", "#FFAA00", human), ("elf", "엘프", "#55FF55", elf), ("undead", "언데드", "#FF55FF", undead)]
TEX = 2                    # 텍스처 배율 (그림은 1:1 도트, 글씨만 반 픽셀로 또렷하게)


def build():
    """바닐라 회색 화면 위에 카드 세 장만 (나머지는 투명)"""
    img = Image.new("RGBA", (GW * TEX, GH * TEX), (0, 0, 0, 0))
    f = ImageFont.truetype(UNIFONT, 16)
    for (rid, name, col, fn), cx in zip(RACES, CARD_X):
        card = fn().img
        # 이름 칸: 땅속을 조금 어둡게
        dark = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(dark).rectangle([0, 43, CARD - 1, CARD - 1], fill=(0, 0, 0, 80))
        card = Image.alpha_composite(card, dark)
        # 칸처럼 들어간 테두리 (위·왼쪽 어둡게, 아래·오른쪽 밝게)
        cd = ImageDraw.Draw(card)
        cd.rectangle([0, 0, CARD - 1, 0], fill=hexc("#373737"))
        cd.rectangle([0, 0, 0, CARD - 1], fill=hexc("#373737"))
        cd.rectangle([0, CARD - 1, CARD - 1, CARD - 1], fill=hexc("#FFFFFF"))
        cd.rectangle([CARD - 1, 0, CARD - 1, CARD - 1], fill=hexc("#FFFFFF"))
        big = card.resize((CARD * TEX, CARD * TEX), Image.NEAREST)
        # 이름 (게임 글씨처럼 그림자 1칸)
        bd = ImageDraw.Draw(big)
        w = bd.textlength(name, font=f)
        tx, ty = (CARD * TEX - w) / 2, 44 * TEX - 1
        c = hexc(col)
        bd.text((tx + TEX, ty + TEX), name, font=f, fill=(c[0] // 4, c[1] // 4, c[2] // 4, 255))
        bd.text((tx, ty), name, font=f, fill=c)
        img.alpha_composite(big, (cx * TEX, CARD_Y * TEX))
    return img


def advance(img):
    """글자 폭 = 오른쪽 끝 불투명 열까지 x 배율 + 1"""
    a = img.getchannel("A")
    right = max(x for x in range(img.width) if a.crop((x, 0, x + 1, img.height)).getbbox())
    return int(0.5 + (right + 1) / TEX) + 1


def title_glyphs():
    """race.sk 제목 앞에 붙는 글자들: 왼쪽 끝으로 -> 왼쪽 반 -> (1칸 되돌림) -> 오른쪽 반 -> 제목 시작점으로"""
    return GLYPH_NEG + GLYPH_IMG + GLYPH_FIX + GLYPH_IMG2 + GLYPH_BACK


def patch_skript():
    """race.sk 의 종족 화면 제목 줄을 지금 글자들로 바꾼다."""
    import re
    t = open(SK, encoding="utf-8").read()
    new = re.sub(r'(chest inventory with 3 rows named "&f)[\ue900-\ue9ff]*(&r종족을 고르세요")',
                 lambda m: m.group(1) + title_glyphs() + m.group(2), t)
    assert new.count(title_glyphs()) >= 1, "race.sk 제목 줄을 못 찾았습니다"
    if new != t:
        open(SK, "w", encoding="utf-8").write(new)


# ---------------------------------------------------------------- 리소스팩
def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
        f.write(data)


def resourcepack(art):
    half = art.width // 2
    left, right = art.crop((0, 0, half, art.height)), art.crop((half, 0, art.width, art.height))
    assert half <= 256 and art.height <= 256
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
        # 왼쪽 반은 화면 0 ~ 88, 오른쪽 반은 88 ~ 176 에 그린다. 글자마다 뒤에 1칸이 붙으므로 FIX 로 되돌린다
        {"type": "space", "advances": {GLYPH_NEG: -8, GLYPH_FIX: GW // 2 - advance(left),
                                       GLYPH_BACK: 8 - (GW // 2 + advance(right))}},
        {"type": "bitmap", "file": "race:font/select.png", "height": GH, "ascent": 13, "chars": [GLYPH_IMG + GLYPH_IMG2]},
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
    g.alpha_composite(art.resize((GW * k, GH * k), Image.NEAREST), (0, 0))
    f = ImageFont.truetype(UNIFONT, 8 * k)
    d = ImageDraw.Draw(g)
    d.text((8 * k, 6 * k - k), "종족을 고르세요", font=f, fill=hexc("#404040"))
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
    tx, ty = 180, hy - 20
    big = Image.new("RGBA", ((W + 150) * k, H * k), (0, 0, 0, 0))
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
    patch_skript()
    preview(art, os.path.join(HERE, "gui_preview.png"))
    art.save(os.path.join(HERE, "art_preview.png"))
    print("race gui:", art.size)


if __name__ == "__main__":
    main()
