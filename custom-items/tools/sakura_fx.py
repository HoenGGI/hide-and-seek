"""벚꽃 검 스킬 이펙트 생성: python3 custom-items/tools/sakura_fx.py
(먼저 cherry_sword.py 를 실행해 리소스팩 폴더를 만든 뒤 실행)

파티클 대신, 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워서
돌고 / 프레임을 넘기며 나타났다 사라지는 검기·마법진 연출을 만든다. 플러그인 없이 바닐라 기능만 쓴다.
그림은 도트(픽셀 아트)이고 이펙트마다 프레임 여러 장(fx_<이름>_0, _1, ...)을 만든다.
검기는 한쪽 끝에서 뻗어 나와 꼬리부터 지워지고, 마법진은 한 바퀴 그려진 뒤 도트가 흩어지며 사라진다.

결과 (custom-items/cherry-blossom-sword/):
  resourcepack/assets/sakura/...   이펙트 텍스처와 모델 추가 (sakura:fx_*)
  벚꽃검_리소스팩.zip               다시 압축
  datapack/                         이펙트를 띄우고 움직이는 데이터팩 (function sakura:*)
  벚꽃검_데이터팩.zip

이펙트 (모양 이름: 쓰는 곳)
  cut    : 대각선 한 줄 베기 자국           - 때릴 때
  flower : 벚꽃 문양                         - 꽃보라(25%)
  streak : 길게 뻗는 검기 빔 (가로+세로 두 장) - 벚꽃 돌진
  sweep  : 양쪽으로 휘어지는 큰 베기 궤적    - 돌진 도착
  ring   : 세 갈래로 도는 원형 베기          - 꽃보라 회오리 (한 번 벨 때마다)
  circle : 벚꽃 마법진                       - 꽃보라 회오리 (바닥 + 등 뒤)
  wave   : 앞으로 날아가는 초승달 검기       - 벚꽃 난무 마무리 (F키, 가로 한 장 + X자로 엇갈린 세로 두 장)
  arc_r / arc_l : wave 모양을 지름 11칸으로 키운 큰 휘두르기 궤적 (오른쪽으로 / 왼쪽으로 그려진다)
  (벚꽃 난무는 작은 마법진 circle_s 위에서 다섯 번 연속으로 크게 휘두른 뒤 wave 를 날린다)
wave 말고는 모두 앞뒤를 돌려도 같은 모양이라, 바라보는 방향이 뒤집혀도 이상해 보이지 않는다.
wave 는 볼록한 쪽이 날아가는 방향(그림 위쪽 = 앞)이다. 뒤집혀 보여도 검기로 읽히는 모양이다.
"""

import json
import math
import os
import random
import shutil
import zipfile

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cherry-blossom-sword")
RP = os.path.join(OUT, "resourcepack")
DP = os.path.join(OUT, "datapack")
NS = "sakura"

S = 512                       # 모양을 그릴 때 크기. 저장할 때 이펙트마다 정한 작은 크기(도트)로 줄인다

# 도트 팔레트: (바깥 반투명 테, 굵은 모양 테두리, 가는 선·바깥쪽, 안쪽, 가운데 흰 심)
SAKURA_PAL = ((150, 28, 108), (226, 54, 150), (255, 122, 190), (255, 196, 226), (255, 246, 250))

# 옛 부드러운 빛 칠하기 (fist_fx, staffs_fx 가 아직 쓴다)
FADES = (1.0, 0.6, 0.3)       # 사라질 때 바꿔 끼우는 투명도 단계 (fx_x, fx_x_1, fx_x_2)
GLOW = (226, 54, 150)         # 바깥 빛: 진한 분홍·자주
MID = (255, 122, 190)         # 중간: 벚꽃 분홍
CORE = (255, 238, 246)        # 가운데: 거의 흰색

# 4x4 바이어 행렬: 흩어지며 사라질 때 도트가 고르게 빠지게
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


# ---------------------------------------------------------------- 그리기 도구
def new_mask():
    return Image.new("L", (S, S), 0)


def glow(mask, glow_r=14, mid_r=4, core_shrink=5, glow_a=0.85, fill=None):
    """(옛 방식) 흰 마스크(모양)를 빛나는 3겹(바깥 빛 / 분홍 / 흰 심)으로 칠한다."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if fill is not None:                                   # 모양 안을 옅게 채우기
        col, a, m = fill
        out.alpha_composite(solid(col, m.point(lambda v: int(v * a))))
    g = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(glow_r))
    out.alpha_composite(solid(GLOW, g.point(lambda v: int(min(255, v * 1.4) * glow_a))))
    out.alpha_composite(solid(MID, mask.filter(ImageFilter.GaussianBlur(mid_r))))
    core = mask.filter(ImageFilter.MinFilter(core_shrink)) if core_shrink > 1 else mask
    out.alpha_composite(solid(CORE, core.filter(ImageFilter.GaussianBlur(1.2))))
    return out


def solid(color, alpha):
    img = Image.new("RGBA", (S, S), color + (0,))
    img.putalpha(alpha)
    return img


def crescent(draw, cx, cy, r, start, sweep, width, steps=90):
    """가운데가 두껍고 양 끝이 뾰족한 초승달 모양 호."""
    outer, inner = [], []
    for i in range(steps + 1):
        u = i / steps
        a = math.radians(start + sweep * u)
        w = width * math.sin(math.pi * u) ** 0.8
        outer.append((cx + (r + w / 2) * math.cos(a), cy + (r + w / 2) * math.sin(a)))
        inner.append((cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))
    draw.polygon(outer + inner[::-1], fill=255)


def ring_line(draw, cx, cy, r, w):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=int(w))


def sakura_points(cx, cy, R, rot=0.0, steps=360):
    """다섯 장 벚꽃 외곽선 (꽃잎 끝이 살짝 갈라짐)."""
    pts = []
    for i in range(steps):
        phi = 2 * math.pi * i / steps
        local = ((math.degrees(phi - rot) + 36) % 72) - 36          # 꽃잎 가운데 = 0
        r = R * (0.16 + 0.84 * abs(math.cos(math.radians(local) * 2.5)) ** 0.7)
        r -= 0.17 * R * math.exp(-(local / 5.0) ** 2)                # 끝의 홈
        pts.append((cx + r * math.cos(phi), cy + r * math.sin(phi)))
    return pts


def petal(draw, x, y, r, a):
    """작은 꽃잎 (마름모꼴)."""
    draw.polygon([(x + r * math.cos(a), y + r * math.sin(a)), (x + 0.5 * r * math.cos(a + 1.6), y + 0.5 * r * math.sin(a + 1.6)),
                  (x - r * math.cos(a), y - r * math.sin(a)), (x + 0.5 * r * math.cos(a - 1.6), y + 0.5 * r * math.sin(a - 1.6))],
                 fill=255)


# ---------------------------------------------------------------- 이펙트 모양 (흰 마스크, 안을 옅게 채울 마스크)
C = S / 2


def tex_cut():
    """길고 얇은 베기 자국: 양 끝이 바늘처럼 뾰족하고, 가운데에 흰 심 한 줄."""
    m, core = new_mask(), new_mask()
    d, dc = ImageDraw.Draw(m), ImageDraw.Draw(core)
    L, Hh, bow = S * 0.49, S * 0.04, S * 0.05
    for img_d, k in ((d, 1.0), (dc, 0.3)):
        top, bot = [], []
        for i in range(161):
            x = -L * k ** 0.25 + 2 * L * k ** 0.25 * i / 160
            t = x / L
            h = Hh * k * max(0.0, 1 - t * t) ** 1.6
            y = bow * t * t - bow * 0.5
            top.append((C + x, C + y - h))
            bot.append((C + x, C + y + h * 0.6))
        img_d.polygon(top + bot[::-1], fill=255)
    rnd = random.Random(3)
    for _ in range(6):                                         # 베기 자국 옆에 흩어지는 꽃잎
        x = C + rnd.uniform(-L, L) * 0.75
        y = C + rnd.choice((-1, 1)) * rnd.uniform(0.07, 0.12) * S
        petal(d, x, y, rnd.uniform(11, 15), rnd.uniform(0, math.pi))
    return m, None, core


def tex_flower():
    m = new_mask()
    d = ImageDraw.Draw(m)
    d.polygon(sakura_points(C, C, S * 0.44, rot=-math.pi / 2), outline=255, width=26)
    inner = new_mask()
    ImageDraw.Draw(inner).polygon(sakura_points(C, C, S * 0.44, rot=-math.pi / 2), fill=255)
    d.ellipse((C - 30, C - 30, C + 30, C + 30), fill=255)
    for k in range(5):                                       # 꽃술
        a = -math.pi / 2 + k * 2 * math.pi / 5 + math.pi / 5
        x, y = C + S * 0.17 * math.cos(a), C + S * 0.17 * math.sin(a)
        d.line((C, C, x, y), fill=255, width=14)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=255)
    return m, inner


def tex_streak():
    """세로로 긴 검기 빔 (양 끝이 뾰족한 렌즈) + 옆으로 뻗는 속도선과 꽃잎."""
    m = new_mask()
    d = ImageDraw.Draw(m)
    left, right = [], []
    for i in range(101):
        v = i / 100
        w = 0.2 * S * math.sin(math.pi * v) ** 0.9
        left.append((C - w, v * S))
        right.append((C + w, v * S))
    d.polygon(left + right[::-1], fill=255)
    rnd = random.Random(7)
    for _ in range(8):
        u = 0.5 + rnd.choice((-1, 1)) * rnd.uniform(0.3, 0.42)
        v0 = rnd.uniform(0.1, 0.5)
        d.line((u * S, v0 * S, u * S, (v0 + rnd.uniform(0.2, 0.4)) * S), fill=255, width=12)
    for _ in range(8):
        v = rnd.uniform(0.15, 0.85)
        u = 0.5 + rnd.choice((-1, 1)) * rnd.uniform(0.27, 0.42) * math.sin(math.pi * v) ** 0.5
        petal(d, u * S, v * S, rnd.uniform(16, 22), rnd.uniform(0, math.pi))
    return m, None


def tex_sweep():
    m = new_mask()
    d = ImageDraw.Draw(m)
    for base in (0, 180):                                      # 서로 마주 보는 두 호 (S 자)
        crescent(d, C, C, S * 0.36, base - 20, 150, S * 0.13)
        crescent(d, C, C, S * 0.445, base + 10, 110, S * 0.04)
    return m, None


def tex_ring():
    m = new_mask()
    d = ImageDraw.Draw(m)
    for k in range(3):                                         # 세 갈래로 도는 베기
        crescent(d, C, C, S * 0.40, k * 120, 105, S * 0.11)
        crescent(d, C, C, S * 0.29, k * 120 + 40, 70, S * 0.04)
    ring_line(d, C, C, int(S * 0.47), 8)
    return m, None


def tex_circle():
    """벚꽃 마법진: 이중 테 + 작은 벚꽃 띠 + 겹친 원호 + 가운데 큰 벚꽃과 별."""
    m = new_mask()
    d = ImageDraw.Draw(m)
    ring_line(d, C, C, S * 0.49, 12)
    ring_line(d, C, C, S * 0.445, 8)
    for k in range(12):                                        # 테 사이 작은 벚꽃
        a = 2 * math.pi * k / 12
        x, y = C + S * 0.40 * math.cos(a), C + S * 0.40 * math.sin(a)
        d.polygon(sakura_points(x, y, S * 0.04, rot=a), fill=255)
    ring_line(d, C, C, S * 0.355, 8)
    for k in range(8):                                         # 서로 겹치는 원호
        a = 2 * math.pi * k / 8
        x, y = C + S * 0.22 * math.cos(a), C + S * 0.22 * math.sin(a)
        ring_line(d, x, y, S * 0.13, 8)
    tips = []
    for k in range(5):                                         # 다섯 꽃잎 끝을 잇는 별
        a = -math.pi / 2 + 2 * math.pi * k / 5
        tips.append((C + S * 0.19 * math.cos(a), C + S * 0.19 * math.sin(a)))
    for k in range(5):
        d.line((tips[k], tips[(k + 2) % 5]), fill=255, width=8)
    d.polygon(sakura_points(C, C, S * 0.12, rot=-math.pi / 2), fill=255)
    for k in range(24):                                        # 바깥 테의 눈금
        a = 2 * math.pi * k / 24
        r0, r1 = S * 0.445, S * 0.49
        d.line((C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)), fill=255, width=8)
    inner = new_mask()
    ImageDraw.Draw(inner).ellipse((C - S * 0.49, C - S * 0.49, C + S * 0.49, C + S * 0.49), fill=255)
    return m, inner


def tex_wave():
    """초승달 검기: 그림 위쪽으로 볼록한 큰 호 + 안쪽 가는 호, 뒤쪽(아래)에 흩날리는 꽃잎."""
    m = new_mask()
    d = ImageDraw.Draw(m)
    cy = C + S * 0.39                                         # 호 전체가 그림 가운데쯤 오게
    crescent(d, C, cy, S * 0.5, 215, 110, S * 0.14)
    crescent(d, C, cy, S * 0.39, 225, 90, S * 0.045)
    rnd = random.Random(11)
    for _ in range(9):
        a = math.radians(rnd.uniform(228, 312))
        r = S * rnd.uniform(0.22, 0.32)
        petal(d, C + r * math.cos(a), cy + r * math.sin(a), rnd.uniform(14, 20), rnd.uniform(0, math.pi))
    return m, None


# ---------------------------------------------------------------- 나타나고 사라지는 순서 (진행도)
# 그림의 각 도트에 0~1 진행도를 매긴다. 검기는 진행도 0 쪽에서 나타나 1 쪽으로 뻗고,
# 사라질 때도 0 쪽(꼬리)부터 지워져서, 한쪽에서 휘둘러 나와 반대쪽으로 빠져나가는 것처럼 보인다.
def _ang(u, v, cx=0.5, cy=0.5):
    return math.degrees(math.atan2(v - cy, u - cx)) % 360


def _clip(x):
    return min(1.0, max(0.0, x))


PROGRESS = {
    "cut": lambda u, v: u,                                              # 왼쪽 -> 오른쪽
    "flower": lambda u, v: _clip(math.hypot(u - 0.5, v - 0.5) / 0.46),  # 가운데에서 피어난다
    "streak": lambda u, v: 1 - v,                                       # 플레이어 쪽 -> 앞
    "sweep": lambda u, v: _clip(((_ang(u, v) + 20) % 180) / 150),       # 두 호가 같은 방향으로 휘감긴다
    "ring": lambda u, v: _clip((_ang(u, v) % 120) / 105),
    "circle": lambda u, v: ((_ang(u, v) + 90) % 360) / 360,             # 위에서부터 한 바퀴 그려진다
    "arc_r": lambda u, v: _clip(((_ang(u, v, 0.5, 0.89) - 215) % 360) / 110),   # 왼쪽 끝 -> 오른쪽 끝
}
PROGRESS["arc_l"] = lambda u, v: 1 - PROGRESS["arc_r"](u, v)           # 오른쪽 끝 -> 왼쪽 끝
PROGRESS["wave"] = PROGRESS["arc_r"]

# 프레임: (꼬리, 머리, 흩어짐). 머리까지 보이고, 꼬리 앞은 지워지고, 흩어짐만큼 도트가 빠진다.
SLASH = [(0, .3, 0), (0, .65, 0), (0, 1, 0), (.2, 1, 0), (.45, 1, 0), (.7, 1, 0), (.9, 1, 0)]
DRAW = [(0, k / 6, 0) for k in range(1, 7)] + [(0, 1, .35), (0, 1, .65), (0, 1, .88)]
BLOOM = [(0, .35, 0), (0, .7, 0), (0, 1, 0), (0, 1, .35), (0, 1, .65), (0, 1, .88)]

# 이름: (모양, 도트 크기, 프레임)
FX = {
    "cut": (tex_cut, 72, SLASH),
    "flower": (tex_flower, 40, BLOOM),
    "streak": (tex_streak, 48, SLASH),
    "sweep": (tex_sweep, 96, SLASH),
    "ring": (tex_ring, 96, SLASH),
    "circle": (tex_circle, 128, DRAW),
    "wave": (tex_wave, 96, SLASH),
    "arc_r": (tex_wave, 96, SLASH),
    "arc_l": (tex_wave, 96, SLASH),
}
TEXTURES = list(FX)
TAIL_W, HEAD_W = 0.2, 0.1
DEEP = 5
DEPTH_LEVEL = [0, 1, 1, 2, 2, 3]          # 안쪽 깊이 -> 색 단계: 테두리 진분홍, 분홍 두 칸, 연분홍 두 칸, 가운데만 흰색


def pixelize(mask, n):
    """큰 마스크 -> n x n 도트 (켜짐/꺼짐)."""
    small = mask.resize((n, n), Image.BOX).load()
    return [[small[x, y] > 80 for x in range(n)] for y in range(n)]


def depth_map(on, n):
    """모양 안쪽으로 몇 칸 들어왔는지 (0 = 테두리). 굵기가 있는 곳만 안쪽이 밝아진다."""
    dep = [[-1] * n for _ in range(n)]
    cur = [[on[y][x] for x in range(n)] for y in range(n)]
    for level in range(DEEP):
        nxt = [[False] * n for _ in range(n)]
        for y in range(n):
            for x in range(n):
                if not cur[y][x]:
                    continue
                inside = all(0 <= x + dx < n and 0 <= y + dy < n and cur[y + dy][x + dx]
                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if inside:
                    nxt[y][x] = True
                else:
                    dep[y][x] = level
        cur = nxt
    for y in range(n):
        for x in range(n):
            if cur[y][x]:
                dep[y][x] = DEEP
    return dep


def color_of(dep, x, y, n):
    d = dep[y][x]
    if d == 0:                                    # 테두리: 안쪽이 있는 굵은 모양이면 진한색, 가는 선이면 분홍
        thick = any(0 <= x + dx < n and 0 <= y + dy < n and dep[y + dy][x + dx] > 0
                    for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        return 0 if thick else 1
    return DEPTH_LEVEL[min(d, DEEP)]


def frames_for(name):
    shape, n, frames = FX[name]
    return pixel_frames(shape(), n, PROGRESS[name], frames, SAKURA_PAL)


def pixel_frames(shape_out, n, prog, frames, pal):
    """모양 (마스크, 옅게 채울 마스크, [흰 심 마스크]) -> 도트 프레임 그림들.
    prog(u, v): 그림 각 점의 진행도 0~1. frames: (꼬리, 머리, 흩어짐) 목록. pal: SAKURA_PAL 같은 다섯 색."""
    outline_c, fill_c = pal[0], pal[1]
    levels = pal[1:]
    mask, fill, *rest = shape_out
    on = pixelize(mask, n)
    con = pixelize(rest[0], n) if rest else None                     # 흰 심 (따로 정한 모양만)
    fon = pixelize(fill, n) if fill is not None else None
    dep = depth_map(on, n)
    pv = [[prog((x + 0.5) / n, (y + 0.5) / n) for x in range(n)] for y in range(n)]
    out = []
    for tail, head, dis in frames:
        img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        px = img.load()
        vis = [[False] * n for _ in range(n)]
        for y in range(n):
            for x in range(n):
                p, b = pv[y][x], (BAYER[y % 4][x % 4] + 0.5) / 16
                if p > head + 1e-6:
                    continue
                if tail > 0 and p < tail + TAIL_W * b:              # 꼬리: 도트가 듬성듬성 빠지며 지워진다
                    continue
                if dis and b < dis:
                    continue
                vis[y][x] = True
        for y in range(n):
            for x in range(n):
                if vis[y][x] and on[y][x]:
                    lv = 3 if con and con[y][x] else color_of(dep, x, y, n)
                    if head < 1 and pv[y][x] > head - HEAD_W:       # 뻗어 나가는 머리는 한 단계 밝게
                        lv = min(3, lv + 1)
                    px[x, y] = levels[lv] + (255,)
                elif vis[y][x] and fon and fon[y][x]:
                    px[x, y] = fill_c + (56,)                        # 꽃·마법진 안을 옅게
        halo = []
        for y in range(n):                                           # 바깥 한 칸 반투명 테
            for x in range(n):
                if px[x, y][3] == 255:
                    continue
                if any(0 <= x + dx < n and 0 <= y + dy < n and px[x + dx, y + dy][3] == 255
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    halo.append((x, y))
        for x, y in halo:
            px[x, y] = outline_c + (150,)
        out.append(img)
    return out


# ---------------------------------------------------------------- 리소스팩
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def plane_model(tex):
    """1블록 크기의 납작한 판 (위·아래 두 면). 빛을 내고 그늘이 지지 않는다."""
    return {
        "textures": {"0": f"{NS}:item/fx/{tex}", "particle": f"{NS}:item/fx/{tex}"},
        "elements": [{
            "from": [0, 8, 0], "to": [16, 8, 16], "shade": False, "light_emission": 15,
            "faces": {"up": {"uv": [0, 0, 16, 16], "texture": "#0"},
                      "down": {"uv": [0, 0, 16, 16], "texture": "#0"}},
        }],
    }


def build_resources():
    if not os.path.isdir(RP):
        raise SystemExit("먼저 cherry_sword.py 를 실행하세요")
    tex_dir = os.path.join(RP, f"assets/{NS}/textures/item/fx")
    prev_dir = os.path.join(OUT, "fx_preview")
    for d in (tex_dir, prev_dir):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    for name in FX:
        frames = frames_for(name)
        for i, img in enumerate(frames):
            img.save(os.path.join(tex_dir, f"{name}_{i}.png"))
            write(os.path.join(RP, f"assets/{NS}/models/item/fx_{name}_{i}.json"),
                  json.dumps(plane_model(f"{name}_{i}"), indent=1))
            write(os.path.join(RP, f"assets/{NS}/items/fx_{name}_{i}.json"),
                  json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/fx_{name}_{i}"}}, indent=2))
        # 미리보기: 프레임을 가로로 늘어놓고 4배 (도트 그대로)
        n = frames[0].width
        sheet = Image.new("RGBA", (len(frames) * (n + 4), n), (40, 24, 44, 255))
        for i, img in enumerate(frames):
            sheet.alpha_composite(img, (i * (n + 4), 0))
        k = max(1, 192 // n)
        sheet.resize((sheet.width * k, n * k), Image.NEAREST).save(os.path.join(prev_dir, f"{name}.png"))


# ---------------------------------------------------------------- 데이터팩
def f(x):
    return f"{x:g}f"


def rot(r):
    """(각도[도], 축) -> 축-각 회전. None 이면 회전 없음."""
    if r is None:
        return "[0f,0f,0f,1f]"
    deg, axis = r
    return "{angle:%s,axis:[%s]}" % (f(round(math.radians(deg), 4)), ",".join(f(a) for a in axis))


def summon(pos, kind, model, scale, left=None, right=None, extra=""):
    return ("summon minecraft:item_display %s {Tags:[\"sakura_fx\",\"sfx_%s\",\"sfx_new\"],"
            "brightness:{sky:15,block:15},view_range:2f,%s"
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s_0\"}},"
            "transformation:{left_rotation:%s,right_rotation:%s,translation:[0f,0f,0f],scale:[%s]}}"
            % (pos, kind, extra, NS, model, rot(left), rot(right), ",".join(f(s) for s in scale)))


# 새로 띄운 이펙트를 실행한 플레이어가 보는 방향(수평)으로 돌린다
FACE = ("execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s "
        "run tp @s ~ ~ ~ facing ^ ^ ^1\ntag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new")


def merge(interp=None, scale=None, left=None, model=None, right=None):
    parts = []
    if interp is not None:
        parts.append(f"start_interpolation:0,interpolation_duration:{interp}")
    t = []
    if scale is not None:
        t.append("scale:[%s]" % ",".join(f(s) for s in scale))
    if left is not None:
        t.append("left_rotation:" + rot(left))
    if right is not None:
        t.append("right_rotation:" + rot(right))
    if t:
        parts.append("transformation:{%s}" % ",".join(t))
    if model is not None:
        parts.append("item:{components:{\"minecraft:item_model\":\"%s:fx_%s\"}}" % (NS, model))
    return "data merge entity @s {%s}" % ",".join(parts)


VX = (90, (1, 0, 0))          # 판을 세워서 앞(보는 방향)을 향하게
Y, Z = (0, 1, 0), (0, 0, 1)

def flip(tex, ticks):
    """프레임 넘기기: ticks[i] 틱에 그림을 tex_{i+1} 로 바꾼다 (소환할 때는 tex_0)."""
    return [(t, merge(model=f"{tex}_{i}")) for i, t in enumerate(ticks, 1)]


SLASH_TICKS = [1, 2, 3, 4, 5, 6]          # SLASH 7장: 0~2틱 뻗어 나오고 3~6틱 꼬리부터 지워진다

# 이펙트별 시간표: 나이(틱) -> 명령. 크기는 소환할 때 거의 다 커진 상태에서 살짝만 커진다.
ANIM = {
    "cut": [(1, merge(3, scale=(5.2, 5.2, 1)))] + flip("cut", SLASH_TICKS) + [(7, "kill @s")],
    "flower": [(1, merge(5, scale=(2.2, 2.2, 1), left=(72, Z)))] + flip("flower", [1, 2, 7, 9, 11]) + [(12, "kill @s")],
    "streak": [(1, merge(3, scale=(1.6, 1, 8)))] + flip("streak", SLASH_TICKS) + [(7, "kill @s")],
    "sweep": [(1, merge(3, scale=(7.5, 1, 7.5), left=(90, Y))), (4, merge(4, left=(150, Y)))]
             + flip("sweep", SLASH_TICKS) + [(7, "kill @s")],
    "ring": [(1, merge(3, scale=(13.5, 1, 13.5), left=(90, Y))), (4, merge(4, left=(180, Y)))]
            + flip("ring", SLASH_TICKS) + [(7, "kill @s")],
    # 마법진: 5틱 동안 위에서부터 한 바퀴 그려지고, 돌다가 마지막에 도트가 흩어지며 사라진다
    "circle": [(1, merge(6, scale=(13, 1, 13), left=(30, Y))), (11, merge(10, left=(60, Y))), (21, merge(10, left=(90, Y))),
               (31, merge(10, left=(120, Y)))] + flip("circle", [1, 2, 3, 4, 5, 36, 39, 42]) + [(44, "kill @s")],
    "circle_v": [(1, merge(6, scale=(3.6, 3.6, 1), left=(30, Z))), (11, merge(10, left=(60, Z))), (21, merge(10, left=(90, Z))),
                 (31, merge(10, left=(120, Z)))] + flip("circle", [1, 2, 3, 4, 5, 36, 39, 42]) + [(44, "kill @s")],
}

# 벚꽃 난무 마무리 검기: 1~14틱 동안 매 틱 앞으로 1.2칸씩 날아간다 (약 17칸).
# 처음 2틱에 한쪽 끝에서 반대쪽 끝으로 그려지고, 11틱부터 꼬리부터 지워진다.
# 벽에 닿으면 Skript 가 sakura:wave_end 로 먼저 없앤다. 피해 판정도 Skript 가 같은 경로로 계산한다.
WAVE_MOVE = ("1..14", "execute at @s run tp @s ^ ^ ^1.2")
WAVE_TICKS = [1, 2, 11, 12, 13, 14]
ANIM["wave"] = [(1, merge(3, scale=(6, 1, 4))), WAVE_MOVE,
                ("1..14", "execute at @s run particle minecraft:cherry_leaves ~ ~ ~ 1.2 0.3 0.6 0 3")] \
    + flip("wave", WAVE_TICKS) + [(15, "kill @s")]
ANIM["wave_v"] = [(1, merge(3, scale=(5.5, 3, 1))), WAVE_MOVE] + flip("wave", WAVE_TICKS) + [(15, "kill @s")]

# 벚꽃 난무 시작: 발밑에 작은 마법진이 그려지며 빠르게 돌다가 약 1초 뒤 흩어진다
ANIM["circle_s"] = [(1, merge(4, scale=(4.5, 1, 4.5), left=(45, Y))), (5, merge(10, left=(120, Y))),
                    (15, merge(8, left=(170, Y)))] + flip("circle", [1, 2, 3, 4, 5, 16, 18, 20]) + [(22, "kill @s")]

# 맞은 대상 몸에 가려지지 않게, 대상에서 공격한 쪽으로 0.7칸 당겨서 띄운다
NEAR = "execute rotated as @s rotated ~ 0 "

# 스킬 함수 (모두 '스킬을 쓴 플레이어로서' 실행한다. hit/proc 는 맞은 대상의 위치에서)
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"
FUNCS = {
    "hit": [
        "# 때릴 때: 맞은 대상 앞, 가슴 높이에 대각선 베기 자국 (방향 세 가지 중 무작위)",
        "execute store result score #r sakura_age run random value 0..2",
        NEAR + "if score #r sakura_age matches 0 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (4.4, 4.4, 1), left=(35, Z), right=VX),
        NEAR + "if score #r sakura_age matches 1 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (4.4, 4.4, 1), left=(-35, Z), right=VX),
        NEAR + "if score #r sakura_age matches 2 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (4.4, 4.4, 1), left=(10, Z), right=VX),
        FACE,
        "particle minecraft:cherry_leaves ~ ~1 ~ 0.3 0.4 0.3 0 6",
    ],
    "proc": [
        "# 꽃보라: X 자 두 줄 베기 + 벚꽃 문양",
        NEAR + "run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (4.4, 4.4, 1), left=(45, Z), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (4.4, 4.4, 1), left=(-45, Z), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.75", "flower", "flower", (1.8, 1.8, 1), right=VX),
        FACE,
        SND % ("block.amethyst_block.chime", 1.5, 1.4),
        SND % ("block.cherry_leaves.break", 1, 1.2),
        "particle minecraft:cherry_leaves ~ ~1 ~ 0.6 0.6 0.6 0 20",
    ],
    "dash": [
        "# 벚꽃 돌진 출발: 앞으로 길게 뻗는 검기 빔 (가로 한 장 + 세로 한 장을 엇갈려 입체로 보이게)",
        "execute rotated ~ 0 run " + summon("^ ^0.9 ^3", "streak", "streak", (1.4, 1, 6.8)),
        "execute rotated ~ 0 run " + summon("^ ^0.9 ^3", "streak", "streak", (1.4, 1, 6.8), right=(90, Z)),
        FACE,
        SND % ("item.trident.riptide_1", 1, 1.4),
        SND % ("entity.breeze.wind_burst", 0.8, 1.3),
    ],
    "dash_hit": [
        "# 벚꽃 돌진 도착: 양쪽으로 휘어지는 큰 베기 궤적",
        summon("~ ~1 ~", "sweep", "sweep", (6.4, 1, 6.4)),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 1.2),
        SND % ("entity.player.attack.strong", 1, 1.3),
        "particle minecraft:cherry_leaves ~ ~1 ~ 1.5 0.5 1.5 0 20",
    ],
    "storm": [
        "# 꽃보라 회오리 시작: 바닥 마법진 + 등 뒤에 세운 마법진",
        summon("~ ~0.06 ~", "circle", "circle", (11, 1, 11)),
        "execute rotated ~ 0 run " + summon("^ ^1.7 ^-1.3", "circle_v", "circle", (3, 3, 1), right=VX),
        FACE,
        SND % ("block.beacon.activate", 1, 1.8),
        SND % ("block.amethyst_block.resonate", 1.2, 1.2),
    ],
    "flurry_start": [
        "# 벚꽃 난무 시작: 발밑 작은 마법진 + 꽃잎",
        summon("~ ~0.06 ~", "circle_s", "circle", (3.8, 1, 3.8)),
        FACE,
        SND % ("block.beacon.power_select", 0.8, 2),
        "particle minecraft:cherry_leaves ~ ~0.5 ~ 1.5 0.3 1.5 0 40",
    ],
    "wave": [
        "# 벚꽃 난무 마무리: 앞 1칸, 가슴 높이에 초승달 검기 세 장 (가로 + X자로 엇갈린 세로 두 장).",
        "# 위치 이동이 부드럽게 teleport_duration:1",
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave", "wave", (5, 1, 3.4), extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave_v", "wave", (4.7, 2.6, 1), left=(30, Z), right=VX,
                                            extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave_v", "wave", (4.7, 2.6, 1), left=(-30, Z), right=VX,
                                            extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1.2", "flower", "flower", (1.8, 1.8, 1), right=VX),
        FACE,
        SND % ("entity.player.attack.sweep", 1.2, 0.6),
        SND % ("entity.breeze.shoot", 1, 1.2),
        SND % ("item.trident.thunder", 0.4, 2),
        SND % ("block.amethyst_block.chime", 1.2, 0.8),
        "execute rotated ~ 0 run particle minecraft:cherry_leaves ^ ^1.1 ^2 1.2 0.6 1.2 0 40",
    ],
    "wave_end": [
        "# 벚꽃 난무 검기가 벽에 부딪힘 (Skript 가 부딪힌 자리에서 실행): 가까운 검기를 지우고 벚꽃 문양으로 흩어진다",
        "kill @e[type=minecraft:item_display,tag=sfx_wave,distance=..3,sort=nearest,limit=1]",
        "kill @e[type=minecraft:item_display,tag=sfx_wave_v,distance=..3,sort=nearest,limit=2]",
        "execute rotated ~ 0 run " + summon("^ ^ ^-0.6", "flower", "flower", (1.8, 1.8, 1), right=VX),
        FACE,
        SND % ("block.cherry_leaves.break", 1.2, 0.9),
        SND % ("block.amethyst_block.break", 1, 1.2),
        "particle minecraft:cherry_leaves ~ ~ ~ 0.8 0.8 0.8 0 30",
    ],
    "storm_pulse": [
        "# 꽃보라 회오리 한 번 벨 때마다: 세 갈래로 도는 원형 베기",
        summon("~ ~1 ~", "ring", "ring", (11.5, 1, 11.5)),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 0.9),
        "particle minecraft:cherry_leaves ~ ~1 ~ 3.6 0.5 3.6 0 40",
    ],
}


# 벚꽃 난무 연속 베기 다섯 번: (앞뒤 어긋남 x, 높이, 기울기) 두 줄씩. 다섯 번째는 X 자 + 벚꽃 문양.
# 앞 2.2칸에 띄우고, 벨 때마다 소리가 조금씩 높아진다.
# 벚꽃 난무 휘두르기 궤적: 바닥과 나란한 판에 초승달(wave 그림)을 지름 약 11칸으로 키운다.
# 판 가운데를 앞 4.3칸에 두면 초승달의 원 중심이 플레이어 근처에 와서, 플레이어 둘레를 휘감는 궤적이 된다.
# right_rotation(판 안에서 도는 각)을 -25 -> 20 -> 40 도로 돌려 휘두르는 방향(arc_r: 오른쪽으로, arc_l: 왼쪽으로)을 보여 주고,
# left_rotation(앞뒤 축 기울기)으로 사선·가로 휘두르기를 만든다.
def arc_anim(sign):
    tex = "arc_r" if sign > 0 else "arc_l"
    return [(1, merge(2, scale=(11, 1, 11), right=(10 * sign, Y))), (3, merge(4, right=(30 * sign, Y)))] \
        + flip(tex, SLASH_TICKS) + [(7, "kill @s")]


ANIM["arc_r"] = arc_anim(1)
ANIM["arc_l"] = arc_anim(-1)

# 다섯 번 휘두르기: 궤적 (기울기, 방향) 과 베기 자국 (앞뒤 어긋남, 높이, 기울기). 다섯 번째는 X 자 + 벚꽃 문양.
FLURRY = [
    ([(20, "r")], [(0.4, 1.3, 35)]),
    ([(-25, "l")], [(-0.4, 1.0, -35)]),
    ([(0, "r")], [(0, 1.1, 0)]),
    ([(60, "l")], [(0, 1.1, 65)]),
    ([(45, "r"), (-45, "l")], [(0, 1.1, 50), (0, 1.1, -50)]),
]
for i, (arcs, cuts) in enumerate(FLURRY, 1):
    lines = [f"# 벚꽃 난무 {i}번째 휘두르기"]
    for roll, d in arcs:
        sign = 1 if d == "r" else -1
        lines.append("execute rotated ~ 0 run " + summon("^ ^1.1 ^4.3", f"arc_{d}", f"arc_{d}", (10, 1, 10), left=(roll, Z),
                                                       right=(-25 * sign, Y)))
    for dx, h, roll in cuts:
        lines.append("execute rotated ~ 0 run " + summon(f"^{dx:g} ^{h:g} ^2.5", "cut", "cut", (4.4, 4.4, 1), left=(roll, Z), right=VX))
    if i == len(FLURRY):
        lines.append("execute rotated ~ 0 run " + summon("^ ^1.1 ^2.6", "flower", "flower", (1.8, 1.8, 1), right=VX))
    lines += [FACE,
              SND % ("entity.player.attack.sweep", 1.2, round(0.8 + 0.15 * i, 2)),
              SND % ("entity.player.attack.strong", 0.7, round(1.0 + 0.1 * i, 2)),
              SND % ("block.amethyst_block.chime", 0.8, round(1.0 + 0.2 * i, 2)),
              "execute rotated ~ 0 run particle minecraft:cherry_leaves ^ ^1.1 ^3 3 0.8 3 0 30",
              "execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.1 ^2.5 2 0.4 2 0 5"]
    FUNCS[f"flurry_{i}"] = lines


def build_datapack():
    if os.path.isdir(DP):
        shutil.rmtree(DP)
    write(os.path.join(DP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "벚꽃 검 스킬 이펙트 (sakura)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    fn = os.path.join(DP, f"data/{NS}/function")
    write(os.path.join(DP, "data/minecraft/tags/function/load.json"), json.dumps({"values": [f"{NS}:load"]}, indent=2))
    write(os.path.join(DP, "data/minecraft/tags/function/tick.json"), json.dumps({"values": [f"{NS}:tick"]}, indent=2))
    write(os.path.join(fn, "load.mcfunction"), "scoreboard objectives add sakura_age dummy")
    write(os.path.join(fn, "tick.mcfunction"),
          "execute as @e[type=minecraft:item_display,tag=sakura_fx] run function sakura:fx/age")
    age = ["scoreboard players add @s sakura_age 1"]
    for kind in ANIM:
        age.append(f"execute if entity @s[tag=sfx_{kind}] run function sakura:fx/{kind}")
    age.append("kill @s[scores={sakura_age=100..}]")                 # 혹시 남은 것 정리
    write(os.path.join(fn, "fx/age.mcfunction"), "\n".join(age))
    for kind, steps in ANIM.items():
        write(os.path.join(fn, f"fx/{kind}.mcfunction"),
              "\n".join(f"execute if score @s sakura_age matches {a} run {cmd}" for a, cmd in steps))
    for name, lines in FUNCS.items():
        write(os.path.join(fn, f"{name}.mcfunction"), "\n".join(lines))
    write(os.path.join(fn, "clear.mcfunction"), "kill @e[type=minecraft:item_display,tag=sakura_fx]")


def zipdir(src, dst):
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(src):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, src))


def main():
    build_resources()
    build_datapack()
    import hud                                          # 핫바 오른쪽 쿨타임 칸 (글꼴 sakura:hud)
    hud.build_set("sakura", RP)
    zipdir(RP, os.path.join(OUT, "벚꽃검_리소스팩.zip"))
    zipdir(DP, os.path.join(OUT, "벚꽃검_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
