"""검 세트 스킬 이펙트 생성: python3 custom-items/tools/swords_fx.py
(먼저 sword_set.py 를 실행해 리소스팩 폴더를 만든 뒤 실행)

벚꽃 검(sakura_fx.py)과 같은 방식: 도트(픽셀 아트) 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄우고,
매 틱 그림을 다음 프레임으로 바꿔 끼워 한쪽에서 그어져 나왔다가 꼬리부터 지워지게 한다.
그리는 도구(도트 프레임 만들기 등)는 sakura_fx 것을 빌려 쓰고,
엔티티 태그(swords_fx, wfx_*)와 점수판(swords_age)은 따로 써서 벚꽃 검 이펙트와 서로 건드리지 않는다.

결과 (custom-items/swords/):
  resourcepack/assets/swords/...   이펙트 텍스처와 모델 추가 (swords:fx_*)
  검세트_리소스팩.zip               다시 압축
  datapack/                         이펙트 데이터팩 (function swords:*)
  검세트_이펙트_데이터팩.zip
  fx_preview/                       이펙트 그림 미리보기

이펙트 (그림: 쓰는 곳)
  heavy  : 강철빛 굵은 베기 자국          - 철 롱소드 내려베기
  pierce : 가늘고 긴 수정빛 찌르기 빔     - 다이아 레이피어 찌를 때, 수정 찌르기
  sigil  : 육각 수정 마법진              - 수정 찌르기 출발(세워서), 도착(바닥에 펼쳐)
  spike  : 땅에서 솟는 수정 가시 다발     - 수정 찌르기 도착 (주변 여섯 군데)
  gem    : 다이아몬드 보석 하나          - 수정 찌르기 돌진 자취
  shard  : 사방으로 튀는 수정 조각        - 연속 찌르기 3단계, 수정 찌르기 도착
  claw   : 세 줄 핏빛 할퀸 자국           - 폭군 쌍검 때릴 때
  jaw    : 송곳니가 난 턱 (뼈빛)           - 폭군 쌍검 X자 베기 처음의 이빨 임팩트 (위턱 + 뒤집은 아래턱이 다문다)
  slash  : 가늘고 날카로운 베기 한 획     - 폭군 쌍검 X자 베기 (두 획을 차례로 그어 X)
  roar   : 가시 돋친 충격파 고리          - 폭군의 포효 (바닥)
  ripple : 겹친 음파 고리                 - 폭군의 포효 (앞으로 퍼져 나감)
  whirl  : 마주 보는 두 줄 톱날 호         - 폭군의 포효 뒤 회전베기 (두 장을 겹쳐 빙글 돈다)
"""

import json
import math
import os
import random
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sakura_fx as sf  # noqa: E402  (glow, crescent 등 그리기 도구)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "swords")
RP = os.path.join(OUT, "resourcepack")
DP = os.path.join(OUT, "datapack")
NS = "swords"
S, C = sf.S, sf.C

# 도트 팔레트 (바깥 반투명 테, 굵은 테두리, 가는 선·바깥쪽, 안쪽, 가운데 심)
STEEL = ((30, 50, 120), (70, 120, 220), (170, 205, 255), (215, 232, 255), (250, 252, 255))
CRYSTAL = ((10, 80, 110), (20, 150, 190), (110, 230, 240), (180, 245, 250), (235, 255, 255))
BLOOD = ((60, 0, 0), (120, 8, 8), (215, 45, 35), (240, 130, 110), (255, 205, 185))
ROAR = ((90, 25, 5), (160, 50, 10), (240, 125, 45), (250, 180, 120), (255, 230, 200))
JAW = ((80, 5, 5), (150, 15, 15), (236, 222, 196), (246, 238, 222), (255, 253, 245))   # 붉은 테에 뼈빛 이빨


def paint(mask, colors, **kw):
    """다섯 색 도트 팔레트면 모양(마스크)을 그대로 돌려주고(도트 프레임은 build_resources 가 만든다),
    세 색(바깥 빛, 중간, 심)이면 옛 부드러운 빛으로 칠한 그림을 돌려준다 (fist_fx, staffs_fx 가 쓴다)."""
    if len(colors) == 5:
        return mask, None
    sf.GLOW, sf.MID, sf.CORE = colors
    return sf.glow(mask, **kw)


def _pixel():
    """수정 그림을 도트로 그리는 중인지 (staffs_fx 는 CRYSTAL 을 세 색 팔레트로 바꿔 옛 방식으로 쓴다)."""
    return len(CRYSTAL) == 5


def lens(d, x0, y0, x1, y1, width, jag=0.0, seed=0, steps=80):
    """(x0,y0) 에서 (x1,y1) 로 가는, 가운데가 두껍고 양 끝이 뾰족한 칼자국. jag 는 위쪽 가장자리 톱니."""
    rnd = random.Random(seed)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    top, bot = [], []
    for i in range(steps + 1):
        u = i / steps
        w = width * math.sin(math.pi * u) ** 0.8
        j = (rnd.uniform(0.3, 1.0) * jag * w) if (jag and i % 2) else 0
        px, py = x0 + dx * u, y0 + dy * u
        top.append((px + nx * (w / 2 + j), py + ny * (w / 2 + j)))
        bot.append((px - nx * w / 2 * 0.6, py - ny * w / 2 * 0.6))
    d.polygon(top + bot[::-1], fill=255)


def rhombus(d, x, y, r, a, thin=0.35):
    d.polygon([(x + r * math.cos(a), y + r * math.sin(a)),
               (x + thin * r * math.cos(a + math.pi / 2), y + thin * r * math.sin(a + math.pi / 2)),
               (x - r * math.cos(a), y - r * math.sin(a)),
               (x + thin * r * math.cos(a - math.pi / 2), y + thin * r * math.sin(a - math.pi / 2))], fill=255)


# ---------------------------------------------------------------- 그림
def tex_heavy():
    """굵고 살짝 휜 베기 자국 + 가운데에서 튀는 불똥 선."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    L, Hh, bow = S * 0.47, S * 0.085, S * 0.05
    top, bot = [], []
    for i in range(121):
        x = -L + 2 * L * i / 120
        t = x / L
        h = Hh * (1 - t * t) ** 1.2
        y = bow * t * t - bow * 0.5
        top.append((C + x, C + y - h))
        bot.append((C + x, C + y + h * 0.5))
    d.polygon(top + bot[::-1], fill=255)
    rnd = random.Random(5)
    for _ in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        r0, r1 = S * rnd.uniform(0.1, 0.16), S * rnd.uniform(0.22, 0.34)
        d.line((C + r0 * math.cos(a), C + r0 * math.sin(a) * 0.6, C + r1 * math.cos(a), C + r1 * math.sin(a) * 0.6),
               fill=255, width=10)
    return paint(m, STEEL, glow_r=12, mid_r=3, core_shrink=5)


def tex_pierce():
    """세로로 길고 가는 찌르기 빔 + 옆에 흩어지는 작은 수정 조각."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    pts_l, pts_r = [], []
    for i in range(101):
        v = i / 100
        w = S * 0.075 * math.sin(math.pi * v) ** 0.7
        pts_l.append((C - w, v * S))
        pts_r.append((C + w, v * S))
    d.polygon(pts_l + pts_r[::-1], fill=255)
    rnd = random.Random(9)
    for _ in range(14):
        v = rnd.uniform(0.15, 0.85)
        x = C + rnd.choice((-1, 1)) * S * rnd.uniform(0.12, 0.3)
        rhombus(d, x, v * S, rnd.uniform(9, 16), math.pi / 2 + rnd.uniform(-0.3, 0.3))
    return paint(m, CRYSTAL, glow_r=10, mid_r=3, core_shrink=3)


def tex_shard():
    """가운데에서 사방으로 튀는 길쭉한 수정 조각 + 가는 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(2)
    for k in range(12):
        a = 2 * math.pi * k / 12 + rnd.uniform(-0.12, 0.12)
        r = S * (0.3 if k % 2 else 0.38)
        rhombus(d, C + r * math.cos(a), C + r * math.sin(a), S * (0.08 if k % 2 else 0.11), a, thin=0.3)
    sf.ring_line(d, C, C, S * 0.18, 12 if _pixel() else 5)
    rhombus(d, C, C, S * 0.09, math.pi / 4, thin=0.9)
    return paint(m, CRYSTAL, glow_r=10, mid_r=3, core_shrink=3)


def tex_claw():
    """대각선으로 나란한 세 줄 할퀸 자국 (가운데가 가장 길다)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k, off in enumerate((-0.15, 0, 0.15)):
        L = S * (0.36 if k == 1 else 0.3)
        cx, cy = C + off * S * 0.7, C - off * S * 0.7           # 자국 방향(↘)과 수직(↗)으로 나란히
        a = -math.pi / 4
        lens(d, cx - L * math.cos(a), cy + L * math.sin(a), cx + L * math.cos(a), cy - L * math.sin(a),
             S * 0.07, jag=0.35, seed=k)
    return paint(m, BLOOD, glow_r=10, mid_r=3, core_shrink=3)


def tex_jaw():
    """이빨 임팩트: 위턱 하나 (아래로 향한 굵은 송곳니 여섯 개 + 잇몸 띠). 아래턱은 같은 그림을 뒤집어 쓴다.
    그림 가운데(판 가운데)보다 살짝 아래까지 이빨 끝이 내려와서, 두 턱이 다물면 이빨이 서로 엇갈려 맞물린다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    x0, x1 = 0.07 * S, 0.93 * S

    def gum(u):                                    # 잇몸 아래쪽 선: 양 끝이 조금 더 내려온 아치
        return 0.33 * S + 0.07 * S * (2 * u - 1) ** 2
    top, bot = [], []
    for i in range(61):
        u = i / 60
        x = x0 + (x1 - x0) * u
        top.append((x, gum(u) - 0.075 * S * math.sin(math.pi * u) ** 0.5 - 0.01 * S))
        bot.append((x, gum(u)))
    d.polygon(top + bot[::-1], fill=255)
    n = 6
    for k in range(n):
        u = (k + 0.5) / n
        x = x0 + (x1 - x0) * u
        y = gum(u) - 2
        half = 0.052 * S
        length = (0.25 if k in (1, 4) else 0.21) * S - 0.03 * S * (2 * u - 1) ** 2
        lean = (u - 0.5) * 0.06 * S                # 바깥쪽 이빨은 살짝 바깥으로 휜다
        pts = []
        for j in range(13):                        # 살짝 휜 송곳니: 바깥 선을 따라 내려갔다가 안쪽 선으로 올라온다
            v = j / 12
            pts.append((x - half * (1 - v) + lean * v * v, y + length * v))
        for j in range(12, -1, -1):
            v = j / 12
            pts.append((x + half * (1 - v) ** 1.2 + lean * v * v, y + length * v))
        d.polygon(pts, fill=255)
    return paint(m, JAW, glow_r=12, mid_r=4, core_shrink=7)


def tex_slash():
    """X자 베기 한 획: 가늘고 길게 뻗은 날카로운 베기 자국 (가로). 두 장을 ±45도로 겹쳐 X 를 만든다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    lens(d, S * 0.02, C, S * 0.98, C, S * 0.085, jag=0.25, seed=6, steps=70)
    rnd = random.Random(3)
    for _ in range(8):
        x = rnd.uniform(0.25, 0.75) * S
        y = C + S * rnd.uniform(0.06, 0.12) * rnd.choice((-1, 1))
        r = rnd.uniform(8, 12)
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return paint(m, BLOOD, glow_r=10, mid_r=3, core_shrink=3)


def tex_roar():
    """바닥 충격파: 바깥으로 가시가 돋친 굵은 고리 + 안쪽 가는 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.4, 18)
    sf.ring_line(d, C, C, S * 0.3, 9)
    for k in range(18):
        a = 2 * math.pi * k / 18
        r0, r1 = S * 0.4, S * (0.49 if k % 2 else 0.46)
        w = 0.09
        d.polygon([(C + r0 * math.cos(a - w), C + r0 * math.sin(a - w)), (C + r1 * math.cos(a), C + r1 * math.sin(a)),
                   (C + r0 * math.cos(a + w), C + r0 * math.sin(a + w))], fill=255)
    return paint(m, ROAR, glow_r=12, mid_r=3, core_shrink=5)


def tex_ripple():
    """포효 음파: 겹친 고리 세 개 (안쪽일수록 가늘다)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for r, w in ((0.46, 16), (0.35, 12), (0.24, 10)):
        sf.ring_line(d, C, C, S * r, w)
    return paint(m, ROAR, glow_r=10, mid_r=3, core_shrink=3, glow_a=0.75)


def jag_crescent(d, cx, cy, r, start, sweep, width, jag, seed, steps=90):
    """sf.crescent 와 같은 초승달 호인데 바깥쪽 가장자리가 톱니처럼 들쭉날쭉하다."""
    rnd = random.Random(seed)
    outer, inner = [], []
    for i in range(steps + 1):
        u = i / steps
        a = math.radians(start + sweep * u)
        w = width * math.sin(math.pi * u) ** 0.8
        j = rnd.uniform(0.3, 1.0) * jag * w if i % 2 else 0
        outer.append((cx + (r + w / 2 + j) * math.cos(a), cy + (r + w / 2 + j) * math.sin(a)))
        inner.append((cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))
    d.polygon(outer + inner[::-1], fill=255)


def tex_whirl():
    """회전베기: 쌍검 두 자루가 그리는, 서로 마주 보는 톱날 호 두 개 + 가는 잔상 호 + 바깥으로 튀는 핏방울."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k, base in enumerate((0, 180)):
        jag_crescent(d, C, C, S * 0.37, base - 15, 160, S * 0.12, 0.45, seed=k)
        sf.crescent(d, C, C, S * 0.27, base + 25, 110, S * 0.035)
    rnd = random.Random(12)
    for _ in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r = S * rnd.uniform(0.44, 0.48)
        q = rnd.uniform(8, 12)
        d.ellipse((C + r * math.cos(a) - q, C + r * math.sin(a) - q, C + r * math.cos(a) + q, C + r * math.sin(a) + q), fill=255)
    return paint(m, BLOOD, glow_r=12, mid_r=3, core_shrink=5)


def outline(d, pts, w):
    """닫힌 다각형 테두리 (모서리가 끊기지 않게 각 점에 동그라미)."""
    for i in range(len(pts)):
        d.line((pts[i], pts[(i + 1) % len(pts)]), fill=255, width=w)
        x, y = pts[i]
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)


def poly_pts(n, r, a0=-math.pi / 2):
    return [(C + r * math.cos(a0 + 2 * math.pi * k / n), C + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def tex_sigil():
    """수정 마법진: 바깥 원 + 육각형 + 육망성 + 꼭짓점마다 수정 + 가운데 큰 수정."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.48, 12)
    sf.ring_line(d, C, C, S * 0.43, 8)
    outline(d, poly_pts(6, S * 0.43), 9)
    hexa = poly_pts(6, S * 0.36, -math.pi / 2)
    outline(d, hexa[0::2], 8)
    outline(d, hexa[1::2], 8)
    sf.ring_line(d, C, C, S * 0.18, 8)
    for k, (x, y) in enumerate(poly_pts(6, S * 0.43)):
        rhombus(d, x, y, S * 0.05, -math.pi / 2 + 2 * math.pi * k / 6, thin=0.55)
    for k in range(12):                                         # 안쪽 원 둘레 작은 눈금
        a = 2 * math.pi * k / 12
        d.line((C + S * 0.2 * math.cos(a), C + S * 0.2 * math.sin(a), C + S * 0.25 * math.cos(a), C + S * 0.25 * math.sin(a)),
               fill=255, width=8)
    rhombus(d, C, C, S * 0.1, -math.pi / 2, thin=0.55)
    return paint(m, CRYSTAL, glow_r=10, mid_r=3, core_shrink=3)


def tex_spike():
    """땅에서 솟는 수정 가시 다발: 아래 가운데에 뿌리를 두고 부채꼴로 뻗은 길쭉한 수정 다섯 개."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    bx, by = C, S * 0.98
    tips = []
    for ang, L, w in ((-40, 0.5, 0.055), (40, 0.55, 0.055), (-20, 0.72, 0.065), (21, 0.66, 0.06), (0, 0.92, 0.08)):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)                      # 위쪽(바깥) 방향
        px, py = -uy, ux                                         # 옆 방향
        L, w = L * S, w * S
        pts = [(bx + px * w * 0.7, by + py * w * 0.7), (bx + px * w + ux * L * 0.72, by + py * w + uy * L * 0.72),
               (bx + ux * L, by + uy * L),
               (bx - px * w + ux * L * 0.72, by - py * w + uy * L * 0.72), (bx - px * w * 0.7, by - py * w * 0.7)]
        d.polygon(pts, fill=255)
        tips.append(((bx + ux * L, by + uy * L), (bx + ux * L * 0.1, by + uy * L * 0.1)))
    for tip, base in tips:                                  # 가운데 모서리를 파서 수정 면이 보이게
        d.line((tip, base), fill=0, width=10 if _pixel() else 5)
    return paint(m, CRYSTAL, glow_r=10, mid_r=3, core_shrink=3)


def tex_gem():
    """돌진 자취에 남는 다이아몬드 보석 하나 (면이 보이게 안쪽에 가는 선)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    top, mid, bot = S * 0.2, S * 0.4, S * 0.85
    pts = [(C - S * 0.3, mid), (C - S * 0.17, top), (C + S * 0.17, top), (C + S * 0.3, mid), (C, bot)]
    d.polygon(pts, fill=255)
    for a, b in (((C - S * 0.3, mid), (C + S * 0.3, mid)), ((C - S * 0.17, top), (C - S * 0.08, mid)),
                 ((C + S * 0.17, top), (C + S * 0.08, mid)), ((C - S * 0.08, mid), (C, bot)), ((C + S * 0.08, mid), (C, bot))):
        d.line((a, b), fill=0, width=16)                    # 보석 면을 나누는 선
    return paint(m, CRYSTAL, glow_r=14, mid_r=4, core_shrink=3)


# ---------------------------------------------------------------- 나타나고 사라지는 순서
def _ang(u, v):
    return math.degrees(math.atan2(v - 0.5, u - 0.5)) % 360


def _r(u, v):
    return min(1.0, math.hypot(u - 0.5, v - 0.5) / 0.5)


def _clip(x):
    return min(1.0, max(0.0, x))


SLASH = sf.SLASH                                       # 그어져 나왔다가 꼬리부터 지워진다 (7장)
DRAW = sf.DRAW                                         # 한 바퀴 그려지고 흩어진다 (9장)
BURST = [(0, .4, 0), (0, .8, 0), (0, 1, 0), (.3, 1, 0), (.6, 1, 0), (.85, 1, 0)]   # 가운데에서 바깥으로 터진다
WAVE = [(0, .6, 0), (0, 1, 0), (.35, 1, 0), (.6, 1, 0), (.85, 1, 0)]              # 퍼지며 안쪽부터 지워진다
BITE = [(0, .55, 0), (0, 1, 0), (0, 1, .35), (0, 1, .65), (0, 1, .88)]            # 이빨이 돋고 흩어진다
GROW = [(0, .4, 0), (0, .75, 0), (0, 1, 0), (0, 1, .4), (0, 1, .75)]              # 뿌리에서 솟고 흩어진다
SPARK = [(0, 1, 0), (0, 1, .4), (0, 1, .75)]                                       # 그대로 있다가 흩어진다

# 이름: (모양, 팔레트, 도트 크기, 진행도, 프레임)
FX = {
    "heavy": (tex_heavy, STEEL, 64, lambda u, v: u, SLASH),
    "pierce": (tex_pierce, CRYSTAL, 48, lambda u, v: 1 - v, SLASH),          # 플레이어 쪽 -> 앞
    "shard": (tex_shard, CRYSTAL, 64, _r, BURST),
    "claw": (tex_claw, BLOOD, 64, lambda u, v: _clip((u + v - 0.35) / 1.3), SLASH),   # 왼쪽 위 -> 오른쪽 아래로 할퀸다
    "jaw": (tex_jaw, JAW, 80, lambda u, v: _clip((v - 0.2) / 0.42), BITE),   # 잇몸에서 이빨 끝으로
    "slash": (tex_slash, BLOOD, 72, lambda u, v: u, SLASH),
    "roar": (tex_roar, ROAR, 128, _r, WAVE),
    "ripple": (tex_ripple, ROAR, 96, _r, WAVE),
    "whirl": (tex_whirl, BLOOD, 96, lambda u, v: _clip(((_ang(u, v) + 15) % 180) / 160), SLASH),
    "sigil": (tex_sigil, CRYSTAL, 128, lambda u, v: ((_ang(u, v) + 90) % 360) / 360, DRAW),
    "spike": (tex_spike, CRYSTAL, 64, lambda u, v: 1 - v, GROW),
    "gem": (tex_gem, CRYSTAL, 40, _r, SPARK),
}
TEXTURES = list(FX)


# ---------------------------------------------------------------- 리소스팩
write = sf.write


def plane_model(tex):
    m = sf.plane_model(tex)
    m["textures"] = {"0": f"{NS}:item/fx/{tex}", "particle": f"{NS}:item/fx/{tex}"}
    return m


def build_resources():
    if not os.path.isdir(RP):
        raise SystemExit("먼저 sword_set.py 를 실행하세요")
    tex_dir = os.path.join(RP, f"assets/{NS}/textures/item/fx")
    prev_dir = os.path.join(OUT, "fx_preview")
    for d in (tex_dir, prev_dir):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    for name, (shape, pal, n, prog, frames) in FX.items():
        imgs = sf.pixel_frames(shape(), n, prog, frames, pal)
        for i, img in enumerate(imgs):
            img.save(os.path.join(tex_dir, f"{name}_{i}.png"))
            write(os.path.join(RP, f"assets/{NS}/models/item/fx_{name}_{i}.json"),
                  json.dumps(plane_model(f"{name}_{i}"), indent=1))
            write(os.path.join(RP, f"assets/{NS}/items/fx_{name}_{i}.json"),
                  json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/fx_{name}_{i}"}}, indent=2))
        sheet = Image.new("RGBA", (len(imgs) * (n + 4), n), (24, 24, 32, 255))
        for i, img in enumerate(imgs):
            sheet.alpha_composite(img, (i * (n + 4), 0))
        k = max(1, 192 // n)
        sheet.resize((sheet.width * k, n * k), Image.NEAREST).save(os.path.join(prev_dir, f"{name}.png"))


# ---------------------------------------------------------------- 데이터팩
f, rot = sf.f, sf.rot


def summon(pos, kind, model, scale, left=None, right=None, extra="", trans=(0, 0, 0)):
    return ("summon minecraft:item_display %s {Tags:[\"swords_fx\",\"wfx_%s\",\"wfx_new\"],"
            "brightness:{sky:15,block:15},view_range:2f,%s"
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s_0\"}},"
            "transformation:{left_rotation:%s,right_rotation:%s,translation:[%s],scale:[%s]}}"
            % (pos, kind, extra, NS, model, rot(left), rot(right), ",".join(f(t) for t in trans), ",".join(f(s) for s in scale)))


def merge(interp=None, scale=None, left=None, model=None, right=None, trans=None):
    out = sf.merge(interp, scale, left, model, right).replace(f"\"{sf.NS}:fx_", f"\"{NS}:fx_")
    if trans is not None:                          # 위치 옮기기 (판 기준: x 오른쪽, y 위)
        t = "translation:[%s]" % ",".join(f(v) for v in trans)
        out = out.replace("transformation:{", "transformation:{" + t + ",", 1) if "transformation:{" in out \
            else out[:-1] + ",transformation:{" + t + "}}"
    return out


# 새로 띄운 이펙트를 실행한 플레이어가 보는 방향(수평)으로 돌린다
FACE = ("execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s "
        "run tp @s ~ ~ ~ facing ^ ^ ^1\ntag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new")
VX, Y, Z = sf.VX, sf.Y, sf.Z
NEAR = "execute rotated as @s rotated ~ 0 "        # 맞은 대상에서 공격한 쪽으로 당겨 띄울 때
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"
BLOOD_DUST = "minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f}"
CRYSTAL_DUST = "minecraft:dust{color:[0.55f,0.95f,1.0f],scale:1.3f}"


def flip(tex, ticks):
    """프레임 넘기기: ticks[i] 틱에 그림을 tex_{i+1} 로 바꾼다 (소환할 때는 tex_0)."""
    return [(t, merge(model=f"{tex}_{i}")) for i, t in enumerate(ticks, 1)]


SL = [1, 2, 3, 4, 5, 6]                    # SLASH 7장: 0~2틱 그어지고 3~6틱 꼬리부터 지워진다

ANIM = {
    "heavy": [(1, merge(3, scale=(3.6, 3.6, 1)))] + flip("heavy", SL) + [(7, "kill @s")],
    "pierce": [(1, merge(3, scale=(0.9, 1, 3.2)))] + flip("pierce", SL) + [(7, "kill @s")],
    "beam": [(1, merge(3, scale=(1.2, 1, 7)))] + flip("pierce", SL) + [(7, "kill @s")],
    "shard": [(1, merge(4, scale=(3, 3, 1), left=(45, Z)))] + flip("shard", [1, 2, 5, 6, 7]) + [(9, "kill @s")],
    "claw": [(1, merge(3, scale=(2.4, 2.4, 1)))] + flip("claw", SL) + [(7, "kill @s")],
    # 이빨: 위턱은 위에서, 아래턱은 아래에서 2틱 만에 다물고(3틱째 쾅) 살짝 커지며 흩어진다
    "jaw_t": [(1, merge(2, trans=(0, 0.15, 0))), (3, merge(1, scale=(4, 4, 1)))] + flip("jaw", [1, 4, 5, 6]) + [(7, "kill @s")],
    "jaw_b": [(1, merge(2, trans=(0.3, -0.15, 0))), (3, merge(1, scale=(4, 4, 1)))] + flip("jaw", [1, 4, 5, 6]) + [(7, "kill @s")],
    # X 두 획: 첫 획은 바로, 둘째 획은 2틱 뒤에 한쪽 끝에서 반대쪽 끝으로 그어진다. 잠깐 남아 있다가 꼬리부터 지워짐
    "slash_a": [(1, merge(2, scale=(5.5, 3.2, 1)))] + flip("slash", [1, 2, 7, 8, 9, 10]) + [(11, "kill @s")],
    "slash_b": [(3, merge(0, scale=(5.5, 3.2, 1)))] + flip("slash", [4, 5, 9, 10, 11, 12]) + [(13, "kill @s")],
    # 수정 찌르기: 출발 마법진(세움), 돌진 자취 보석, 도착 바닥 마법진, 솟아오르는 수정 가시
    "sigil_v": [(1, merge(3, scale=(3, 3, 1), left=(60, Z))), (4, merge(5, left=(120, Z)))]
    + flip("sigil", [1, 2, 3, 4, 5, 7, 9, 11]) + [(12, "kill @s")],
    "sigil_g": [(1, merge(3, scale=(7, 1, 7), left=(60, Y))), (4, merge(8, left=(120, Y)))]
    + flip("sigil", [1, 2, 3, 4, 5, 10, 12, 14]) + [(16, "kill @s")],
    "gem": [(1, merge(5, scale=(0.15, 0.15, 1), left=(170, Z)))] + flip("gem", [3, 5]) + [(7, "kill @s")],
    "spike": [(1, merge(2, scale=(1.8, 2.4, 1), trans=(0, 1.15, 0)))] + flip("spike", [1, 2, 8, 10])
    + [(10, merge(3, scale=(1.8, 0.05, 1), trans=(0, 0, 0))), (13, "kill @s")],
    "roar": [(1, merge(6, scale=(14, 1, 14), left=(40, Y)))] + flip("roar", [2, 7, 9, 11]) + [(13, "kill @s")],
    # 음파: 얼굴 앞에서 커지며 앞으로 0.5칸씩 나아간다
    "ripple": [(1, merge(6, scale=(4.5, 4.5, 1))), ("1..8", "execute at @s run tp @s ^ ^ ^0.5")]
    + flip("ripple", [2, 5, 7, 9]) + [(10, "kill @s")],
    # 회전베기: 바닥과 나란한 판이 커지면서 한 바퀴 돈다 (보간은 가까운 쪽으로 돌기 때문에 90도씩 나눠서)
    "whirl": [(1, merge(2, scale=(10, 1, 10), left=(-90, Y))), (3, merge(2, left=(-180, Y))),
              (5, merge(2, left=(-270, Y))), (7, merge(2, left=(-360, Y)))] + flip("whirl", [1, 2, 3, 5, 6, 7]) + [(9, "kill @s")],
}


def hit_at_victim(kind, model, scale, rolls, depth=-0.7):
    """맞은 대상 앞, 가슴 높이에 세운 그림 하나 (기울기 rolls 중 무작위)."""
    lines = [f"execute store result score #r swords_age run random value 0..{len(rolls) - 1}"]
    for i, r in enumerate(rolls):
        lines.append(NEAR + f"if score #r swords_age matches {i} run "
                     + summon(f"^ ^1.1 ^{depth}", kind, model, scale, left=(r, Z), right=VX))
    return lines


FUNCS = {
    # ---- 철 롱소드
    "heavy": ["# 내려베기 (철 롱소드 20%): 맞은 대상 앞에 세로로 굵은 베기 자국"]
    + hit_at_victim("heavy", "heavy", (3.1, 3.1, 1), (75, 85, 100)) + [
        FACE,
        SND % ("entity.player.attack.crit", 1, 0.8),
        SND % ("block.anvil.land", 0.35, 1.7),
        "particle minecraft:crit ~ ~1 ~ 0.3 0.5 0.3 0.25 14",
    ],
    # ---- 다이아 레이피어
    "pierce": [
        "# 찌를 때: 맞은 대상 앞, 가슴 높이에 짧은 찌르기 빔 (가로 + 세로 두 장)",
        NEAR + "run " + summon("^ ^1.2 ^-0.4", "pierce", "pierce", (0.8, 1, 2.8)),
        NEAR + "run " + summon("^ ^1.2 ^-0.4", "pierce", "pierce", (0.8, 1, 2.8), right=(90, Z)),
        FACE,
        SND % ("item.trident.hit", 0.6, 1.7),
    ],
    "pierce_max": [
        "# 연속 찌르기 3단계: 찌르기 빔 + 수정 조각",
        "function swords:pierce",
        NEAR + "run " + summon("^ ^1.2 ^-0.6", "shard", "shard", (2, 2, 1), right=VX),
        FACE,
        SND % ("block.amethyst_block.chime", 1.2, 1.6),
    ],
    "lunge": [
        "# 수정 찌르기 출발: 앞에 수정 마법진이 펼쳐지며 돌고, 그 사이로 길게 뻗는 찌르기 빔",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^0.8", "sigil_v", "sigil", (2.5, 2.5, 1), right=VX),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^3", "beam", "pierce", (1, 1, 6)),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^3", "beam", "pierce", (1, 1, 6), right=(90, Z)),
        FACE,
        SND % ("item.trident.riptide_1", 1, 1.8),
        SND % ("block.amethyst_block.resonate", 1, 1.6),
        SND % ("block.beacon.power_select", 0.6, 2),
        "execute rotated ~ 0 run particle minecraft:end_rod ^ ^1.2 ^0.8 0.5 0.5 0.1 0.05 15",
    ],
    "lunge_trail": [
        "# 수정 찌르기 돌진 중 (매 틱): 도는 보석 하나 + 반짝이",
        summon("~ ~1.1 ~", "gem", "gem", (0.7, 0.7, 1), right=VX),
        FACE,
        f"particle {CRYSTAL_DUST} ~ ~1 ~ 0.25 0.35 0.25 0 8",
        "particle minecraft:end_rod ~ ~1 ~ 0.2 0.3 0.2 0.02 3",
        "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.3 0.3 0.1 4",
    ],
    "lunge_hit": [
        "# 수정 찌르기 도착: 앞에 수정 조각이 터지고, 바닥에 마법진이 펼쳐지며 주변 여섯 군데에서 수정 가시가 솟는다",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^1", "shard", "shard", (2, 2, 1), right=VX),
        summon("~ ~0.05 ~", "sigil_g", "sigil", (6, 1, 6)),
    ] + ["execute rotated ~%d 0 run " % a + summon("^ ^ ^2.3", "spike", "spike", (1.8, 0.05, 1), right=VX,
                                                     extra="billboard:\"vertical\",") for a in range(0, 360, 60)] + [
        FACE,
        SND % ("block.amethyst_block.break", 1.2, 1.2),
        SND % ("block.amethyst_cluster.break", 1.2, 0.8),
        SND % ("block.glass.break", 0.6, 1.4),
        SND % ("entity.player.attack.strong", 0.8, 1.6),
        "execute rotated ~ 0 run particle minecraft:end_rod ^ ^1.2 ^1 0.4 0.4 0.4 0.08 12",
        "particle minecraft:end_rod ~ ~0.5 ~ 1.6 0.3 1.6 0.12 30",
        f"particle {CRYSTAL_DUST} ~ ~0.3 ~ 2 0.1 2 0 40",
        "particle minecraft:electric_spark ~ ~1 ~ 1.5 0.6 1.5 0.2 20",
    ],
    # ---- 폭군 쌍검
    "claw": ["# 때릴 때: 맞은 대상 앞에 세 줄 할퀸 자국"]
    + hit_at_victim("claw", "claw", (2.1, 2.1, 1), (0, 30, -30)) + [
        FACE,
        SND % ("entity.ravager.attack", 0.35, 1.7),
        f"particle {BLOOD_DUST} ~ ~1 ~ 0.25 0.35 0.25 0 6",
    ],
    "bleed": [
        "# 출혈 피해 (1초마다, 출혈 걸린 대상 자리에서)",
        f"particle {BLOOD_DUST} ~ ~1 ~ 0.25 0.4 0.25 0 8",
        "particle minecraft:falling_lava ~ ~1.2 ~ 0.2 0.2 0.2 0 1",
    ],
    "xbite": [
        "# X자 베기 1: 앞 2.2칸에 위턱과 아래턱이 나타나 콱 다문다 (3틱 뒤 Skript 가 xslash 를 부른다)",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.2", "jaw_t", "jaw", (3.6, 3.6, 1), right=VX, trans=(0, 1.3, 0)),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.2", "jaw_b", "jaw", (3.6, 3.6, 1), left=(180, Z), right=VX,
                                            trans=(0.3, -1.3, 0)),
        FACE,
        SND % ("entity.ravager.roar", 0.5, 1.6),
        SND % ("entity.evoker_fangs.attack", 1.2, 0.7),
    ],
    "xslash": [
        "# X자 베기 2: 이빨이 다문 자리에 쾅 + 가는 베기 두 획이 차례로 그어져 X",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.1", "slash_a", "slash", (5, 3.2, 1), left=(-45, Z), right=VX),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.15", "slash_b", "slash", (0, 3.2, 1), left=(45, Z), right=VX),
        FACE,
        SND % ("entity.ravager.attack", 1, 0.9),
        SND % ("entity.player.attack.sweep", 1.2, 0.7),
        SND % ("entity.player.attack.strong", 1, 0.9),
        "execute rotated ~ 0 run particle minecraft:crit ^ ^1.2 ^2.2 0.4 0.4 0.4 0.6 25",
        "execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.2 ^2.2 1 0.4 1 0 3",
        f"execute rotated ~ 0 run particle {BLOOD_DUST} ^ ^1.2 ^2.2 1.2 0.6 1.2 0 25",
    ],
    "roar": [
        "# 폭군의 포효: 바닥 충격파 + 얼굴 앞에서 퍼지는 음파",
        summon("~ ~0.06 ~", "roar", "roar", (1, 1, 1)),
        "execute rotated ~ 0 run " + summon("^ ^1.6 ^0.8", "ripple", "ripple", (0.5, 0.5, 1), right=VX,
                                            extra="teleport_duration:1,"),
        FACE,
        SND % ("entity.ravager.roar", 1.5, 0.7),
        SND % ("entity.ender_dragon.growl", 0.5, 1.3),
        "particle minecraft:large_smoke ~ ~0.2 ~ 2 0.1 2 0.05 30",
    ],
    "whirl": [
        "# 포효 뒤 회전베기: 허리 높이와 가슴 높이에 톱날 호 두 장이 엇갈려 돈다",
        summon("~ ~0.8 ~", "whirl", "whirl", (8.5, 1, 8.5)),
        summon("~ ~1.3 ~", "whirl", "whirl", (8.5, 1, 8.5), right=(90, Y)),
        SND % ("entity.player.attack.sweep", 1.2, 0.6),
        SND % ("entity.ravager.attack", 0.8, 1.0),
        SND % ("item.trident.riptide_1", 0.6, 0.7),
        "particle minecraft:sweep_attack ~ ~1 ~ 2 0.3 2 0 8",
        f"particle {BLOOD_DUST} ~ ~1 ~ 2.5 0.4 2.5 0 40",
    ],
    "roar_ripple": [
        "# 포효 음파 한 겹 더",
        "execute rotated ~ 0 run " + summon("^ ^1.6 ^0.8", "ripple", "ripple", (0.5, 0.5, 1), right=VX,
                                            extra="teleport_duration:1,"),
        FACE,
    ],
}


def build_datapack():
    if os.path.isdir(DP):
        shutil.rmtree(DP)
    write(os.path.join(DP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "검 세트 스킬 이펙트 (swords)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    fn = os.path.join(DP, f"data/{NS}/function")
    write(os.path.join(DP, "data/minecraft/tags/function/load.json"), json.dumps({"values": [f"{NS}:load"]}, indent=2))
    write(os.path.join(DP, "data/minecraft/tags/function/tick.json"), json.dumps({"values": [f"{NS}:tick"]}, indent=2))
    write(os.path.join(fn, "load.mcfunction"), "scoreboard objectives add swords_age dummy")
    write(os.path.join(fn, "tick.mcfunction"),
          f"execute as @e[type=minecraft:item_display,tag=swords_fx] run function {NS}:fx/age")
    age = ["scoreboard players add @s swords_age 1"]
    for kind in ANIM:
        age.append(f"execute if entity @s[tag=wfx_{kind}] run function {NS}:fx/{kind}")
    age.append("kill @s[scores={swords_age=100..}]")
    write(os.path.join(fn, "fx/age.mcfunction"), "\n".join(age))
    for kind, steps in ANIM.items():
        write(os.path.join(fn, f"fx/{kind}.mcfunction"),
              "\n".join(f"execute if score @s swords_age matches {a} run {cmd}" for a, cmd in steps))
    for name, lines in FUNCS.items():
        write(os.path.join(fn, f"{name}.mcfunction"), "\n".join(lines))
    write(os.path.join(fn, "clear.mcfunction"), "kill @e[type=minecraft:item_display,tag=swords_fx]")


def main():
    build_resources()
    build_datapack()
    import hud                                          # 핫바 오른쪽 쿨타임 칸 (글꼴 swords:hud)
    hud.build_set("swords", RP)
    sf.zipdir(RP, os.path.join(OUT, "검세트_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "검세트_이펙트_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
