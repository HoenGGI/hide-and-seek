"""천국 건축 블록 만들기: python3 custom-items/tools/heaven_blocks.py

방식 (플러그인 없이 바닐라 리소스팩 + Skript)
  소리 블록(note_block)의 상태 중 instrument=banjo, note=1~N 에 리소스팩으로 새 그림을 입힌다.
  그 상태로 놓인 소리 블록이 천국 블록으로 보인다. 진짜 블록이라 많이 깔아도 가볍다.
  서버 paper-global.yml 의 block-updates.disable-noteblock-updates 를 true 로 켜야
  옆 블록·레드스톤 때문에 상태가 바뀌지 않는다.

만드는 것 (custom-items/heaven-blocks/)
  resourcepack/                 블록 그림·모델, 아이템 모델, minecraft:note_block 블록 상태
  천국블록_리소스팩.zip
  skript/heaven_blocks.sk       놓기(상태 바꾸기) / 부수기(천국 블록 아이템 떨구기) / 조율 막기 / 제작 메뉴 /천국블록
  README.md, preview.png

블록은 아래 BLOCKS 순서대로 note=1, 2, ... 를 쓴다. 순서를 바꾸면 이미 깔린 블록의 모양이 바뀌니
새 블록은 항상 맨 뒤에 붙인다.
"""

import json
import math
import os
import random
import shutil
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "heaven-blocks")
RP = os.path.join(OUT, "resourcepack")
NS = "heavenblocks"
N = 16
INSTRUMENT = "banjo"           # 이 악기의 note=1~ 를 쓴다 (banjo 는 건초 더미 위에 놓은 소리 블록. note=0 은 그대로 둔다)


# ---------------------------------------------------------------- 픽셀 도구 (16x16, 가장자리는 이어 붙도록 감싼다)
class Tex:
    def __init__(self, base):
        self.p = [[tuple(base)] * N for _ in range(N)]

    def set(self, x, y, c):
        self.p[y % N][x % N] = tuple(c)

    def get(self, x, y):
        return self.p[y % N][x % N]

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0, y0, x1, y1, c):
        for x in range(x0, x1 + 1):
            self.set(x, y0, c)
            self.set(x, y1, c)
        for y in range(y0, y1 + 1):
            self.set(x0, y, c)
            self.set(x1, y, c)

    def bevel(self, x0, y0, x1, y1, light, dark):
        """왼쪽·위 가장자리는 밝게, 오른쪽·아래는 어둡게 (바닐라 돌벽돌처럼)."""
        for x in range(x0, x1 + 1):
            self.set(x, y0, light)
            self.set(x, y1, dark)
        for y in range(y0, y1 + 1):
            self.set(x0, y, light)
            self.set(x1, y, dark)
        self.set(x1, y0, self.get(x1, y0) if light == dark else mix(light, dark, 0.5))
        self.set(x0, y1, mix(light, dark, 0.5))

    def image(self):
        img = Image.new("RGB", (N, N))
        for y in range(N):
            for x in range(N):
                img.putpixel((x, y), self.p[y][x])
        return img


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def soft_noise(seed, blobs=7, r=(3, 6)):
    """감싸 이어지는 부드러운 얼룩 (0~1). 큰 원 몇 개를 흐리게 겹친 것."""
    rnd = random.Random(seed)
    pts = [(rnd.uniform(0, N), rnd.uniform(0, N), rnd.uniform(*r), rnd.uniform(-1, 1)) for _ in range(blobs)]
    out = [[0.0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            v = 0.0
            for px, py, pr, s in pts:
                dx = min(abs(x - px), N - abs(x - px))
                dy = min(abs(y - py), N - abs(y - py))
                d = math.hypot(dx, dy) / pr
                if d < 1:
                    v += s * (1 - d * d) ** 2
            out[y][x] = v
    lo = min(min(r) for r in out)
    hi = max(max(r) for r in out)
    return [[(v - lo) / (hi - lo + 1e-9) for v in row] for row in out]


def tones(t, noise, cols, cuts):
    """얼룩 값을 몇 단계 색으로 나눠 칠한다. cuts 는 경계값 (오름차순), cols 는 len(cuts)+1 색."""
    for y in range(N):
        for x in range(N):
            v = noise[y][x]
            k = sum(1 for c in cuts if v > c)
            t.set(x, y, cols[k])


def vein(t, seed, x0, col, side=None, slope=0.0):
    """위에서 아래로 내려가며 살짝 흔들리는 가는 결. 기울기 slope 로 비스듬히 흐르고,
    16칸 내려가면 x 가 정수 칸만큼만 옮겨져 위아래 블록과 이어진다."""
    rnd = random.Random(seed)
    shift = round(slope * N)
    wob = [0.0]
    v = 0.0
    for _ in range(N - 1):
        v = max(-0.6, min(0.6, v + rnd.uniform(-0.35, 0.35)))
        wob.append(wob[-1] + v)
    end = wob[-1]
    prev = None
    for y in range(N):
        w = wob[y] - end * y / N                                 # 흔들림의 끝을 처음과 맞춘다
        x = round(x0 + shift * y / N + w)
        if prev is not None and abs(x - prev) > 1:
            t.line(prev, y - 1, x, y, col)
        t.set(x, y, col)
        if side is not None and rnd.random() < 0.3:
            t.set(x + 1, y, side)
        prev = x


# ---------------------------------------------------------------- 색
CLOUD = dict(h=(253, 254, 255), l=(244, 248, 253), m=(228, 236, 247), d=(206, 218, 236), o=(184, 198, 222))
MARBLE = dict(h=(250, 249, 245), l=(241, 239, 233), m=(229, 226, 218), d=(210, 205, 196), o=(186, 180, 170))
GOLD = dict(h=(255, 243, 176), l=(246, 214, 112), m=(222, 178, 72), d=(176, 128, 44), o=(128, 88, 30))
SKY = dict(h=(222, 240, 252), l=(196, 226, 247), m=(172, 209, 238), d=(146, 188, 226), o=(116, 158, 204))
NIGHT = dict(h=(70, 82, 150), l=(50, 58, 116), m=(38, 44, 94), d=(28, 32, 74), o=(20, 22, 56))
STAR = dict(h=(255, 252, 228), l=(255, 232, 150), m=(232, 196, 104))


# ---------------------------------------------------------------- 블록 그림
def tex_cloud():
    """구름: 둥근 덩이가 물고기 비늘처럼 줄마다 어긋나 겹친다 (아래 덩이가 위 덩이를 덮는다).
    덩이마다 위쪽은 하얗게 빛나고, 아래 둘레에 푸른 그늘 선이 진다."""
    t = Tex(CLOUD["m"])
    R = 4.6
    puffs = [(cx + (4 if row % 2 else 0), row * 4 + 2) for row in range(4) for cx in (0, 8)]
    for y in range(N):
        for x in range(N):
            best = None
            for cx, cy in puffs:
                dx = (x - cx + 8) % N - 8
                dy = (y - cy + 8) % N - 8
                if math.hypot(dx, dy * 1.2) <= R and (best is None or dy < best[1]):
                    best = (dx, dy)                             # 중심이 가장 아래에 있는 덩이가 앞
            if best is None:
                continue
            dx, dy = best
            d = math.hypot(dx, dy * 1.2)
            if d > R - 1.1:
                c = CLOUD["o"] if abs(dx) < 3 else CLOUD["d"]   # 위 덩이 아래로 드리운 그늘 선 (보이는 둘레)
            elif d > R - 2.1:
                c = CLOUD["l"]
            elif dy <= 0 and dx <= 1:
                c = CLOUD["h"]                                  # 위·왼쪽 빛
            elif dy <= 1:
                c = CLOUD["l"]
            else:
                c = CLOUD["m"]
            t.set(x, y, c)
    return t


def bricks(pal, rows, width, offset, seed, mortar=None, inner=None):
    """벽돌: 줄마다 높이 rows[i], 가로 width, 줄마다 offset 만큼 어긋난다. 벽돌마다 테두리 명암."""
    rnd = random.Random(seed)
    t = Tex(pal["m"])
    y = 0
    for i, hgt in enumerate(rows):
        off = (offset * i) % width
        for bx in range(-width, N + width, width):
            x0 = bx + off
            x1 = x0 + width - 1
            base = pal["m"] if rnd.random() < 0.6 else pal["l"]
            t.rect(x0, y, x1, y + hgt - 1, base)
            t.bevel(x0, y, x1, y + hgt - 1, pal["h"], pal["d"])
            if inner:
                inner(t, x0, y, x1, y + hgt - 1, rnd)
            if mortar:
                for xx in range(x0, x1 + 1):
                    t.set(xx, y + hgt - 1, mortar)
                for yy in range(y, y + hgt):
                    t.set(x1, yy, mortar)
        y += hgt
    return t


def tex_cloud_bricks():
    return bricks(CLOUD, [4, 4, 4, 4], 8, 4, 5, mortar=CLOUD["o"])


def tex_marble():
    t = Tex(MARBLE["l"])
    tones(t, soft_noise(11, 8, (4, 8)), [MARBLE["h"], MARBLE["l"], MARBLE["m"]], [0.35, 0.72])
    vein(t, 21, 3, GOLD["m"], side=MARBLE["d"], slope=0.5)
    vein(t, 37, 11, MARBLE["d"], slope=0.5)
    return t


def tex_marble_bricks():
    """큰 마름돌 (8x8, 두 줄, 반 칸씩 어긋남) + 돌마다 짧은 결 하나."""
    def inner(t, x0, y0, x1, y1, rnd):
        sx = x0 + rnd.randint(2, 4)
        sy = y0 + rnd.randint(2, 3)
        t.line(sx, sy, sx + 2, sy + 2, MARBLE["d"])
    return bricks(MARBLE, [8, 8], 8, 4, 7, mortar=MARBLE["o"], inner=inner)


def tex_marble_chiseled():
    """깎은 대리석: 두 겹 테두리 안에 금빛 해 문양 (고리 + 여덟 갈래 빛살)."""
    t = Tex(MARBLE["l"])
    t.bevel(0, 0, 15, 15, MARBLE["h"], MARBLE["o"])
    t.bevel(2, 2, 13, 13, MARBLE["d"], MARBLE["h"])
    t.rect(3, 3, 12, 12, MARBLE["m"])
    for a in range(8):
        ang = a * math.pi / 4
        x0, y0 = 7.5 + 2.6 * math.cos(ang), 7.5 + 2.6 * math.sin(ang)
        x1, y1 = 7.5 + 4.6 * math.cos(ang), 7.5 + 4.6 * math.sin(ang)
        t.line(round(x0), round(y0), round(x1), round(y1), GOLD["d"] if a % 2 else GOLD["m"])
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            if 1.6 <= d < 2.6:
                t.set(x, y, GOLD["l"] if (x + y) < 15 else GOLD["m"])
            elif d < 1.6:
                t.set(x, y, GOLD["h"])
    return t


def tex_marble_pillar():
    """기둥 옆면: 세로 홈 네 줄 + 위아래 금 띠."""
    t = Tex(MARBLE["l"])
    for x in range(N):
        k = x % 4
        t.rect(x, 0, x, 15, [MARBLE["h"], MARBLE["l"], MARBLE["m"], MARBLE["d"]][k])
    for y in (0, 15):
        t.rect(0, y, 15, y, GOLD["m"])
    t.rect(0, 1, 15, 1, GOLD["l"])
    t.rect(0, 14, 15, 14, GOLD["d"])
    return t


def tex_marble_pillar_top():
    """기둥 윗면: 금 테두리 + 동심원 고리."""
    t = Tex(MARBLE["l"])
    t.frame(0, 0, 15, 15, GOLD["m"])
    t.bevel(1, 1, 14, 14, MARBLE["h"], MARBLE["d"])
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            if 5.2 <= d < 6.1:
                t.set(x, y, MARBLE["d"])
            elif 2.6 <= d < 3.4:
                t.set(x, y, MARBLE["m"])
    return t


def tex_marble_tiles():
    """대리석 타일: 8x8 네 장, 타일마다 테두리 명암과 안쪽 금 선 네모."""
    t = Tex(MARBLE["l"])
    for ty in (0, 8):
        for tx in (0, 8):
            t.rect(tx, ty, tx + 7, ty + 7, MARBLE["l"] if (tx + ty) % 16 == 0 else MARBLE["m"])
            t.bevel(tx, ty, tx + 7, ty + 7, MARBLE["h"], MARBLE["o"])
            t.frame(tx + 2, ty + 2, tx + 5, ty + 5, GOLD["m"])
    return t


def tex_gilded_marble():
    """금테 대리석: 대리석 바탕 + 두 줄 금 테두리, 모서리 금 마름모."""
    t = tex_marble()
    t.frame(0, 0, 15, 15, GOLD["d"])
    t.frame(1, 1, 14, 14, GOLD["l"])
    for cx, cy in ((3, 3), (12, 3), (3, 12), (12, 12)):
        t.set(cx, cy, GOLD["h"])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t.set(cx + dx, cy + dy, GOLD["m"])
    return t


def tex_sky_stone():
    """하늘 돌: 옅은 하늘색 돌, 부드러운 얼룩 + 비스듬한 바람결 몇 줄."""
    t = Tex(SKY["l"])
    tones(t, soft_noise(5, 9, (3, 7)), [SKY["h"], SKY["l"], SKY["m"], SKY["d"]], [0.25, 0.55, 0.82])
    rnd = random.Random(8)
    for _ in range(4):
        x, y = rnd.randrange(N), rnd.randrange(N)
        t.line(x, y, x + 3, y - 1, SKY["h"])
        t.line(x + 1, y + 1, x + 3, y, SKY["l"])
    return t


def tex_sky_bricks():
    return bricks(SKY, [4, 4, 4, 4], 8, 4, 13, mortar=SKY["o"])


def tex_sky_tiles():
    """하늘 타일: 흰 대리석 바탕에 하늘색 마름모, 마름모 테두리 금 선."""
    t = Tex(MARBLE["l"])
    for y in range(N):
        for x in range(N):
            dx, dy = (x % 8) - 4, (y % 8) - 4
            d = abs(dx) + abs(dy)
            if d <= 2:
                t.set(x, y, SKY["l"] if dx + dy < 0 else SKY["m"])
            elif d == 3:
                t.set(x, y, GOLD["m"] if dx + dy < 0 or dx - dy == 3 or dy - dx == 3 else GOLD["d"])
            elif d >= 7:
                t.set(x, y, MARBLE["h"])
    return t


def star(t, x, y, arm):
    t.set(x, y, STAR["h"])
    for k in range(1, arm + 1):
        c = STAR["l"] if k < arm else STAR["m"]
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            t.set(x + dx, y + dy, c)


def tex_starlight():
    """별빛 블록: 짙은 밤하늘 + 희미한 별자리 선 + 네 갈래 별."""
    t = Tex(NIGHT["m"])
    tones(t, soft_noise(17, 8, (4, 7)), [NIGHT["l"], NIGHT["m"], NIGHT["d"]], [0.3, 0.7])
    stars = [(4, 4, 2), (12, 9, 1), (6, 12, 1), (13, 2, 1)]
    for (x0, y0, _), (x1, y1, _) in ((stars[0], stars[1]), (stars[0], stars[2]), (stars[1], stars[3])):
        t.line(x0, y0, x1, y1, NIGHT["h"])
    for x, y, a in stars:
        star(t, x, y, a)
    return t


# (아이디, 이름, 그림 함수 또는 (옆, 위), 만드는 수, 재료 [(재료, 개수)], 설명)
# 재료: 바닐라는 Skript 이름, 천국 블록은 "@아이디"
BLOCKS = [
    ("cloud", "구름 블록", tex_cloud, 8, [("white wool", 8), ("feather", 1)], "뭉게뭉게 솟은 구름을 굳힌 블록"),
    ("cloud_bricks", "구름 벽돌", tex_cloud_bricks, 4, [("@cloud", 4)], "구름 블록을 반듯하게 다듬어 쌓은 벽돌"),
    ("marble", "천상 대리석", tex_marble, 8, [("calcite", 8), ("quartz", 1)], "금빛 결이 흐르는 하얀 대리석"),
    ("marble_bricks", "천상 대리석 벽돌", tex_marble_bricks, 4, [("@marble", 4)], "크게 깎아 쌓은 대리석 마름돌"),
    ("marble_chiseled", "깎은 천상 대리석", tex_marble_chiseled, 4, [("@marble_bricks", 4), ("gold ingot", 1)],
     "가운데에 금빛 해 문양을 새겼다"),
    ("marble_pillar", "천상 대리석 기둥", (tex_marble_pillar, tex_marble_pillar_top), 2, [("@marble", 2)],
     "세로 홈과 금 띠를 두른 기둥 (세워서만 놓인다)"),
    ("marble_tiles", "천상 대리석 타일", tex_marble_tiles, 4, [("@marble", 4)], "금 선을 두른 네모 타일"),
    ("gilded_marble", "금테 대리석", tex_gilded_marble, 8, [("@marble", 8), ("gold ingot", 1)], "두 줄 금테를 두른 대리석"),
    ("sky_stone", "하늘 돌", tex_sky_stone, 8, [("calcite", 8), ("light blue dye", 1)], "바람결이 스친 옅은 하늘빛 돌"),
    ("sky_bricks", "하늘 돌 벽돌", tex_sky_bricks, 4, [("@sky_stone", 4)], "하늘 돌을 잘라 쌓은 벽돌"),
    ("sky_tiles", "하늘 타일", tex_sky_tiles, 4, [("@sky_stone", 2), ("@marble", 2)], "하늘색 마름모를 박은 대리석 타일"),
    ("starlight", "별빛 블록", tex_starlight, 4, [("@sky_stone", 4), ("lapis lazuli", 2), ("gold nugget", 2)],
     "밤하늘과 별자리를 담은 블록"),
]

# 바닐라 재료의 한글 이름 (메뉴·README 에 쓴다)
VAN_KO = {"white wool": "흰색 양털", "feather": "깃털", "calcite": "방해석", "quartz": "네더 석영",
          "gold ingot": "금 주괴", "light blue dye": "하늘색 염료", "lapis lazuli": "청금석", "gold nugget": "금 조각"}


def textures(b):
    """{텍스처 이름: Tex}"""
    bid, _, fn = b[0], b[1], b[2]
    if isinstance(fn, tuple):
        return {bid: fn[0](), bid + "_top": fn[1]()}
    return {bid: fn()}


def note_of(i):
    return i + 1


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def zipdir(src, dst):
    import zipfile
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, names in os.walk(src):
            dirs.sort()
            for n in sorted(names):
                full = os.path.join(root, n)
                zi = zipfile.ZipInfo(os.path.relpath(full, src).replace(os.sep, "/"), (2024, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(full, "rb") as fp:
                    zf.writestr(zi, fp.read())


# ---------------------------------------------------------------- 리소스팩
def build_resources():
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    write(os.path.join(RP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "천국 건축 블록 (heavenblocks:*, 소리 블록 banjo 상태)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    tex_dir = os.path.join(RP, f"assets/{NS}/textures/block")
    os.makedirs(tex_dir, exist_ok=True)
    parts = []
    used = []
    for i, b in enumerate(BLOCKS):
        bid = b[0]
        for name, t in textures(b).items():
            t.image().save(os.path.join(tex_dir, f"{name}.png"))
        if isinstance(b[2], tuple):
            model = {"parent": "minecraft:block/cube_column",
                     "textures": {"side": f"{NS}:block/{bid}", "end": f"{NS}:block/{bid}_top"}}
        else:
            model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{bid}"}}
        write(os.path.join(RP, f"assets/{NS}/models/block/{bid}.json"), json.dumps(model, indent=2))
        write(os.path.join(RP, f"assets/{NS}/items/{bid}.json"),
              json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:block/{bid}"}}, indent=2))
        n = note_of(i)
        used.append(str(n))
        parts.append({"when": {"instrument": INSTRUMENT, "note": str(n)}, "apply": {"model": f"{NS}:block/{bid}"}})
    # 나머지 상태는 모두 원래 소리 블록 (다른 악기 전부 + banjo 의 쓰지 않는 음)
    rest = [str(n) for n in range(25) if str(n) not in used]
    parts.insert(0, {"when": {"OR": [{"instrument": "!" + INSTRUMENT}, {"instrument": INSTRUMENT, "note": "|".join(rest)}]},
                     "apply": {"model": "minecraft:block/note_block"}})
    write(os.path.join(RP, "assets/minecraft/blockstates/note_block.json"), json.dumps({"multipart": parts}, indent=2))


# ---------------------------------------------------------------- 미리보기 (블록을 비스듬히 본 모습)
def iso_cube(side, top, a=40):
    """정육면체를 위에서 비스듬히 본 그림. side / top 은 16x16 Image. 왼쪽 면 0.82, 오른쪽 면 0.64 밝기."""
    W, H = 2 * a + 2, 2 * a + 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = a + 1, a + 1

    def P(x, y, z):                                    # x: 오른쪽 아래, z: 왼쪽 아래, y: 위 (0~1)
        return (ox + (x - z) * a, oy + (x + z) * a / 2 - y * a)

    def shade(c, k):
        return tuple(int(v * k) for v in c[:3]) + (255,)

    for j in range(N):
        for i in range(N):
            u0, u1, v0, v1 = i / N, (i + 1) / N, j / N, (j + 1) / N
            # 윗면 (y=1): 그림의 i 는 x, j 는 z
            d.polygon([P(u0, 1, v0), P(u1, 1, v0), P(u1, 1, v1), P(u0, 1, v1)], fill=shade(top.getpixel((i, j)), 1.0))
            # 왼쪽 앞면 (z=1): 그림의 i 는 x, j 는 아래로
            d.polygon([P(u0, 1 - v0, 1), P(u1, 1 - v0, 1), P(u1, 1 - v1, 1), P(u0, 1 - v1, 1)],
                      fill=shade(side.getpixel((i, j)), 0.82))
            # 오른쪽 앞면 (x=1): 그림의 i 는 1-z
            d.polygon([P(1, 1 - v0, 1 - u0), P(1, 1 - v0, 1 - u1), P(1, 1 - v1, 1 - u1), P(1, 1 - v1, 1 - u0)],
                      fill=shade(side.getpixel((i, j)), 0.64))
    return img


def preview(path):
    from PIL import ImageFont
    font_path = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
    if not os.path.exists(font_path):
        font_path = None
    cols = 6
    cw, ch = 150, 150
    rows = math.ceil(len(BLOCKS) / cols)
    out = Image.new("RGBA", (cols * cw, rows * ch), (150, 196, 236, 255))
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype(font_path, 15) if font_path else ImageFont.load_default()
    for k, b in enumerate(BLOCKS):
        tx = textures(b)
        side = tx[b[0]].image()
        top = tx.get(b[0] + "_top", tx[b[0]]).image()
        cube = iso_cube(side, top)
        x, y = (k % cols) * cw, (k // cols) * ch
        out.alpha_composite(cube, (x + (cw - cube.width) // 2, y + 12))
        bb = d.textbbox((0, 0), b[1], font=font)
        d.text((x + (cw - (bb[2] - bb[0])) // 2, y + ch - 30), b[1], font=font, fill=(30, 40, 70), )
    out.save(path)


# ---------------------------------------------------------------- Skript
def need_ko(ing):
    if ing.startswith("@"):
        return next(b[1] for b in BLOCKS if b[0] == ing[1:])
    return VAN_KO[ing]


def write_skript():
    L = []
    w = L.append
    w("# 천국 건축 블록 (Skript 2.17 이상, Paper 26.3). custom-items/tools/heaven_blocks.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.")
    w("# 넣을 곳: plugins/Skript/scripts/heaven_blocks.sk  ->  /sk reload heaven_blocks")
    w("#")
    w(f"# 소리 블록(note_block) 중 instrument={INSTRUMENT}, note=1~{len(BLOCKS)} 상태를 천국 블록으로 쓴다 (리소스팩이 그림을 입힌다).")
    w("# 꼭 필요한 서버 설정: config/paper-global.yml 의 block-updates.disable-noteblock-updates: true")
    w("#   (꺼져 있으면 옆 블록이 바뀌거나 레드스톤이 닿을 때 상태가 바뀌어 다른 블록이나 소리 블록으로 변한다)")
    w("#")
    w("#   천국 블록 아이템을 놓으면  -> 1틱 뒤 그 블록의 상태로 바꾼다")
    w("#   천국 블록을 부수면         -> 소리 블록 대신 그 천국 블록 아이템을 떨군다")
    w(f"#   {INSTRUMENT} 소리 블록 우클릭   -> 막는다 (음을 바꾸면 다른 천국 블록이 되므로). 웅크리고 블록을 들면 옆에 놓을 수 있다")
    w("#   /천국블록                  제작 메뉴 (작업대 근처에서 만들기)")
    w("#   /천국블록 줘 <이름> [개수] [플레이어]   (오피) 바로 주기. 이름은 띄어쓰기 없이 (예: 천상대리석)")
    w("")
    w("options:")
    w("\t# 작업대 몇 칸 안에서 만들 수 있나 (0 이면 아무 데서나)")
    w("\ttable_radius: 5")
    w("")
    w("on load:")
    w("\tdelete {-hb::*}")
    slots = list(range(10, 17)) + list(range(20, 25))
    for i, b in enumerate(BLOCKS):
        bid, name, _fn, count, need, desc = b
        w(f'\tadd "{bid}" to {{-hb::ids::*}}')
        w(f'\tset {{-hb::name::{bid}}} to "{name}"')
        w(f'\tset {{-hb::desc::{bid}}} to "{desc}"')
        w(f'\tset {{-hb::note::{bid}}} to {note_of(i)}')
        w(f'\tset {{-hb::bynote::{note_of(i)}}} to "{bid}"')
        w(f'\tset {{-hb::byname::{name}}} to "{bid}"')
        w(f'\tset {{-hb::bykey::{name.replace(" ", "")}}} to "{bid}"')
        w(f'\tset {{-hb::count::{bid}}} to {count}')
        w(f'\tset {{-hb::slot::{slots[i]}}} to "{bid}"')
        for k, (ing, n) in enumerate(need, 1):
            if ing.startswith("@"):
                w(f'\tset {{-hb::needblock::{bid}::{k}}} to "{ing[1:]}"')
            else:
                w(f'\tset {{-hb::needitem::{bid}::{k}}} to {ing}')
            w(f'\tset {{-hb::needcount::{bid}::{k}}} to {n}')
            w(f'\tset {{-hb::needname::{bid}::{k}}} to "{need_ko(ing)}"')
    w("")
    w(SK_BODY.replace("@INSTRUMENT@", INSTRUMENT).replace("@NS@", NS).strip("\n"))
    os.makedirs(os.path.join(OUT, "skript"), exist_ok=True)
    write(os.path.join(OUT, "skript", "heaven_blocks.sk"), "\n".join(L))


SK_BODY = r"""
# ---------------------------------------------------------------- 아이템
function hbItem(id: text, n: number) :: item:
	set {_i} to note block with item model "@NS@:%{_id}%"
	set name of {_i} to "&f%{-hb::name::%{_id}%}%"
	set lore of {_i} to "&b천국 블록 · 건축" and "&7%{-hb::desc::%{_id}%}%"
	set item amount of {_i} to {_n}
	return {_i}

# 천국 블록 아이템이면 아이디, 아니면 없음
function hbIdOf(i: item) :: text:
	{_i} is a note block
	set {_lore::*} to lore of {_i}
	uncolored {_lore::1} is "천국 블록 · 건축"
	return {-hb::byname::%uncolored name of {_i}%}

# 놓인 블록이 @INSTRUMENT@ 소리 블록이면 음(note) 숫자, 아니면 없음
function hbNoteOf(b: block) :: number:
	{_b} is a note block
	set {_d} to "%block data of {_b}%"
	{_d} contains "instrument=@INSTRUMENT@"
	set {_k} to index of "note=" in {_d}
	{_k} is set
	set {_s} to subtext of {_d} from characters ({_k} + 5) to ({_k} + 6)
	replace all "," and ";" and "]" and " " in {_s} with ""
	return {_s} parsed as number

function hbGive(p: player, id: text, n: number):
	set {_i} to hbItem({_id}, {_n})
	if {_p} can hold {_i}:
		give {_i} to {_p}
	else:
		drop {_i} at {_p}


# ---------------------------------------------------------------- 놓기 / 부수기 / 조율 막기
on place of note block:
	set {_id} to hbIdOf(player's tool)
	if {_id} is not set:
		set {_id} to hbIdOf(player's offhand tool)
	{_id} is set
	set {_n} to {-hb::note::%{_id}%}
	set {_x} to floor(x-coordinate of event-block)
	set {_y} to floor(y-coordinate of event-block)
	set {_z} to floor(z-coordinate of event-block)
	set {_loc} to location of event-block
	set {_p} to player
	wait 1 tick
	block at {_loc} is a note block
	execute console command "execute as %uuid of {_p}% at @s run setblock %{_x}% %{_y}% %{_z}% minecraft:note_block[instrument=@INSTRUMENT@,note=%{_n}%,powered=false]"
	play sound "block.stone.place" with volume 0.8 at {_loc}

on break of note block:
	set {_n} to hbNoteOf(event-block)
	{_n} is set
	{_n} > 0
	set {_id} to {-hb::bynote::%{_n}%}
	{_id} is set
	cancel the drops of items
	player's gamemode is not creative
	drop hbItem({_id}, 1) at event-block

# 음을 바꾸면 다른 천국 블록(또는 소리 블록)이 되므로 @INSTRUMENT@ 소리 블록은 조율을 막는다.
# 블록을 들고 웅크리면 바닐라처럼 옆에 놓을 수 있다
on right click on note block:
	hbNoteOf(event-block) is set
	if player is sneaking:
		if player's tool is not air:
			stop
	cancel event


# ---------------------------------------------------------------- 제작 메뉴
function hbNearTable(p: player) :: boolean:
	if {@table_radius} <= 0:
		return true
	loop blocks in radius {@table_radius} around {_p}:
		if loop-block is a crafting table:
			return true
	return false

# 재료 k 번째를 몇 개 가졌나. 바닐라는 이름 없는 것만, 천국 블록은 같은 블록만
function hbHas(p: player, id: text, k: number) :: number:
	set {_n} to 0
	set {_b} to {-hb::needblock::%{_id}%::%{_k}%}
	loop items in {_p}'s inventory:
		if {_b} is set:
			if hbIdOf(loop-item) is {_b}:
				add item amount of loop-item to {_n}
		else if loop-item is {-hb::needitem::%{_id}%::%{_k}%}:
			if name of loop-item is not set:
				add item amount of loop-item to {_n}
	return {_n}

function hbCanMake(p: player, id: text) :: boolean:
	loop {-hb::needcount::%{_id}%::*}:
		if hbHas({_p}, {_id}, loop-index parsed as number) < loop-value:
			return false
	return true

function hbTake(p: player, id: text):
	loop {-hb::needcount::%{_id}%::*}:
		set {_k} to loop-index
		set {_left} to loop-value
		set {_b} to {-hb::needblock::%{_id}%::%{_k}%}
		loop items in {_p}'s inventory:
			if {_left} > 0:
				set {_ok} to false
				if {_b} is set:
					if hbIdOf(loop-item) is {_b}:
						set {_ok} to true
				else if loop-item is {-hb::needitem::%{_id}%::%{_k}%}:
					if name of loop-item is not set:
						set {_ok} to true
				if {_ok} is true:
					set {_a} to min(item amount of loop-item, {_left})
					set {_one} to 1 of loop-item
					remove {_a} of {_one} from {_p}'s inventory
					remove {_a} from {_left}

function hbIcon(p: player, id: text) :: item:
	set {_i} to hbItem({_id}, {-hb::count::%{_id}%})
	set {_lore::*} to lore of {_i}
	add "" to {_lore::*}
	add "&e재료 &7(만들면 %{-hb::count::%{_id}%}%개)" to {_lore::*}
	loop {-hb::needcount::%{_id}%::*}:
		set {_h} to hbHas({_p}, {_id}, loop-index parsed as number)
		set {_nm} to {-hb::needname::%{_id}%::%loop-index%}
		if {_h} >= loop-value:
			add "&a  ✔ %{_nm}% %{_h}%/%loop-value%" to {_lore::*}
		else:
			add "&c  ✘ %{_nm}% %{_h}%/%loop-value%" to {_lore::*}
	add "" to {_lore::*}
	if hbCanMake({_p}, {_id}) is true:
		add "&a▶ 눌러서 만들기 &7(웅크리고 누르면 여러 번)" to {_lore::*}
	else:
		add "&c재료가 모자라요" to {_lore::*}
	set lore of {_i} to {_lore::*}
	return {_i}

function hbMenu(p: player):
	set {_inv} to chest inventory with 4 rows named "천국 블록 만들기"
	set {_pane} to light blue stained glass pane named " "
	loop 36 times:
		set {_s} to loop-value - 1
		set {_id} to {-hb::slot::%{_s}%}
		if {_id} is set:
			set slot {_s} of {_inv} to hbIcon({_p}, {_id})
		else:
			set slot {_s} of {_inv} to {_pane}
	set {_info} to crafting table named "&b&l천국 블록"
	set lore of {_info} to "&7천국 섬을 꾸미는 건축 블록" and "&7작업대 근처({@table_radius}칸 안)에서 만들 수 있다" and "&7재료는 인벤토리에서 빠진다"
	set slot 4 of {_inv} to {_info}
	open {_inv} to {_p}
	set {-hbmenu::%uuid of {_p}%} to true

on inventory close:
	delete {-hbmenu::%uuid of player%}

on inventory click:
	{-hbmenu::%uuid of player%} is set
	cancel event
	event-inventory is not player's inventory
	set {_id} to {-hb::slot::%index of event-slot%}
	{_id} is set
	if hbNearTable(player) is false:
		send action bar "&c작업대 근처({@table_radius}칸 안)에서 만들 수 있어요" to player
		set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
		play sound "block.note_block.bass" to player
		stop
	if hbCanMake(player, {_id}) is false:
		send action bar "&c재료가 모자라요" to player
		set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
		play sound "block.note_block.bass" to player
		stop
	set {_times} to 1
	if player is sneaking:
		set {_times} to 64
	set {_made} to 0
	loop {_times} times:
		if hbCanMake(player, {_id}) is true:
			hbTake(player, {_id})
			hbGive(player, {_id}, {-hb::count::%{_id}%})
			add 1 to {_made}
	play sound "block.amethyst_block.chime" with volume 0.8 to player
	send action bar "&b%{-hb::name::%{_id}%}% &f%{_made} * {-hb::count::%{_id}%}%개를 만들었어요" to player
	set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
	set slot (index of event-slot) of event-inventory to hbIcon(player, {_id})


# ---------------------------------------------------------------- 명령어
command /천국블록 [<text>] [<text>] [<number>] [<player>]:
	aliases: /heavenblocks, /천국건축
	trigger:
		if arg-1 is not set:
			if sender is not a player:
				send "&c콘솔에서는 /천국블록 줘 <이름> [개수] <플레이어>"
				stop
			hbMenu(player)
			stop
		if arg-1 is "목록":
			send "&b&l[천국 블록] &f%size of {-hb::ids::*}%종 &7(/천국블록 으로 제작 메뉴)" to sender
			loop {-hb::ids::*}:
				send "&f- %{-hb::name::%loop-value%}% &8(%{-hb::desc::%loop-value%}%)" to sender
			stop
		if arg-1 is "줘":
			if sender is a player:
				if player is not op:
					send "&c오피만 쓸 수 있어요"
					stop
			if arg-2 is not set:
				send "&c/천국블록 줘 <이름> [개수] [플레이어]  (이름은 띄어쓰기 없이, 예: 천상대리석)"
				stop
			set {_key} to arg-2
			replace all " " in {_key} with ""
			set {_id} to {-hb::bykey::%{_key}%}
			if {_id} is not set:
				if {-hb::name::%{_key}%} is set:
					set {_id} to {_key}
			if {_id} is not set:
				send "&c그런 천국 블록이 없어요. /천국블록 목록"
				stop
			set {_n} to arg-3 ? 64
			if arg-4 is set:
				set {_p} to arg-4
			else if sender is a player:
				set {_p} to player
			else:
				send "&c플레이어를 적어 주세요"
				stop
			hbGive({_p}, {_id}, {_n})
			send "&b[천국 블록] &f%{_p}%에게 %{-hb::name::%{_id}%}% %{_n}%개를 줬어요"
			stop
		send "&c/천국블록, /천국블록 목록, /천국블록 줘 <이름> [개수] [플레이어]"
"""


# ---------------------------------------------------------------- README
def write_docs():
    a = []
    w = a.append
    w("# 천국 블록 (천국 섬 건축 블록)")
    w("")
    w("![미리보기](preview.png)")
    w("")
    w(f"천국 섬을 꾸미는 건축 블록 {len(BLOCKS)}종입니다. 플러그인 없이 **소리 블록의 상태**에 리소스팩으로 새 그림을 입힌 진짜 블록이라, 많이 깔아도 가볍습니다.")
    w("")
    w("| 블록 | 만들면 | 재료 (작업대 근처에서 `/천국블록`) | 모양 |")
    w("|---|---|---|---|")
    for b in BLOCKS:
        w(f"| {b[1]} | {b[3]}개 | {', '.join(f'{need_ko(i)} {n}' for i, n in b[4])} | {b[5]} |")
    w("")
    w("## 설치 (꼭 순서대로)")
    w("")
    w("1. **서버 설정**: `config/paper-global.yml`에서 아래 값을 `true`로 바꾸고 서버를 다시 켭니다.")
    w("   ```yaml")
    w("   block-updates:")
    w("     disable-noteblock-updates: true")
    w("   ```")
    w("   이걸 안 켜면 옆에 블록을 놓거나 레드스톤이 닿을 때 천국 블록이 다른 천국 블록이나 소리 블록으로 바뀝니다.")
    w("2. `skript/heaven_blocks.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload heaven_blocks`.")
    w("3. 플레이어는 리소스팩을 켭니다 (`downloads/플레이어용_통합_리소스팩.zip`에 들어 있음, 따로 쓸 때는 `천국블록_리소스팩.zip`).")
    w("")
    w("## 쓰는 법")
    w("")
    w("| 하는 것 | 방법 |")
    w("|---|---|")
    w("| 만들기 | `/천국블록` → 메뉴에서 누르기 (작업대 5칸 안). 웅크리고 누르면 재료가 있는 만큼 여러 번 |")
    w("| 목록 | `/천국블록 목록` |")
    w("| 오피 지급 | `/천국블록 줘 <이름> [개수] [플레이어]` (이름은 띄어쓰기 없이, 예: `/천국블록 줘 천상대리석 64`) |")
    w("| 놓기 | 아이템을 그냥 놓으면 됩니다. 놓은 다음 틱에 그 블록으로 바뀝니다 |")
    w("| 부수기 | 그 천국 블록 아이템이 떨어집니다 (크리에이티브는 안 떨어짐) |")
    w("")
    w("## 알아 둘 점")
    w("")
    w(f"- 소리 블록 중 악기가 **밴조**(`instrument={INSTRUMENT}`, 건초 더미 위의 소리 블록)이고 음이 1~{len(BLOCKS)}인 상태를 씁니다. 음 0(건초 더미 위에 막 놓은 소리 블록)은 그대로 소리 블록입니다.")
    w("- 그래서 **밴조 소리 블록은 우클릭으로 음을 바꿀 수 없게** 막았습니다 (음을 바꾸면 천국 블록이 되므로). 다른 악기의 소리 블록은 그대로 조율됩니다.")
    w("- `disable-noteblock-updates`를 켜면 서버 전체의 소리 블록이 **레드스톤으로 울리지 않고**, 아래 블록을 바꿔도 악기가 바뀌지 않습니다 (놓을 때 아래 블록으로 정해진 악기는 그대로). 손으로 치면 여전히 소리가 납니다.")
    w("- 천국 블록 옆에 블록을 붙이려면 **웅크리고** 놓으세요 (바닐라 소리 블록과 같음).")
    w("- 캐는 속도, 알맞은 도구(도끼), 밟는 소리는 소리 블록(나무)과 같습니다. 때리면 밴조 소리가 짧게 납니다.")
    w("- 기둥은 세워서만 놓입니다 (눕힐 수 없음).")
    w("- 빛을 내거나 반투명한 블록은 이 방식으로는 만들 수 없습니다.")
    w("- 폭발로 부서지면 천국 블록 대신 소리 블록이 떨어집니다.")
    w("- 크리에이티브에서 블록을 휠 클릭하면 소리 블록이 집힙니다. `/천국블록 줘`를 쓰세요.")
    w(f"- 새 블록은 `custom-items/tools/heaven_blocks.py`의 `BLOCKS` **맨 뒤에** 붙이고 다시 실행하세요. 순서를 바꾸면 이미 깔린 블록의 모양이 바뀝니다. 밴조 음은 24까지라 {24 - len(BLOCKS)}종을 더 넣을 수 있습니다.")
    w("")
    w("## 파일")
    w("")
    w("| 파일 | 넣을 곳 |")
    w("|---|---|")
    w("| `skript/heaven_blocks.sk` | `plugins/Skript/scripts/` |")
    w("| `천국블록_리소스팩.zip` | 플레이어 `resourcepacks` (통합 리소스팩에 들어 있음) |")
    w("| `resourcepack/` | (보기용, zip 안의 내용과 같음) |")
    w("| `preview.png` | (서버에 넣지 않음) 미리보기 |")
    write(os.path.join(OUT, "README.md"), "\n".join(a))


def main():
    assert len(BLOCKS) <= 24
    build_resources()
    write_skript()
    write_docs()
    preview(os.path.join(OUT, "preview.png"))
    zipdir(RP, os.path.join(OUT, "천국블록_리소스팩.zip"))
    print(f"heaven blocks: {len(BLOCKS)} -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "sheet":
    W = 8
    out = Image.new("RGB", (len(BLOCKS) * (N * W + 8) + 8 + N * W + 8, N * W * 2 + 24), (40, 44, 52))
    x = 8
    for b in BLOCKS:
        for i, (name, t) in enumerate(textures(b).items()):
            tile = Image.new("RGB", (N * 2, N * 2))
            img = t.image()
            for dx in (0, N):
                for dy in (0, N):
                    tile.paste(img, (dx, dy))
            out.paste(img.resize((N * W, N * W), Image.NEAREST), (x + (N * W + 8 if i else 0) * 0, 8 + i * (N * W + 8)))
        x += N * W + 8
    out.save(sys.argv[2])


elif __name__ == "__main__":
    main()
