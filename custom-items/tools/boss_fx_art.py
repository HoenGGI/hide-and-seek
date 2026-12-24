"""보스 스킬 이펙트의 그림 (도트). boss_fx.py 가 불러다 쓴다.

모양은 512 칸 마스크로 그린 뒤 도트로 줄이고, 다섯 색 팔레트로 칠한다 (매화도·검 세트 이펙트와 같은 방식).
FX[이름] = 프레임 그림을 만드는 함수. 이름은 <모양>_<색>.
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sakura_fx as sf  # noqa: E402
import swords_fx as wf  # noqa: E402

S, C = sf.S, sf.C
# (바깥 반투명 테, 굵은 모양 테두리, 가는 선, 안쪽, 흰 심)
PAL = {
    "gold": ((140, 76, 8), (232, 156, 26), (255, 212, 84), (255, 240, 166), (255, 255, 240)),
    "volt": ((36, 64, 170), (84, 144, 255), (160, 210, 255), (222, 240, 255), (255, 255, 255)),
    "void": ((46, 8, 88), (126, 36, 208), (188, 88, 255), (226, 168, 255), (252, 240, 255)),
    "plum": sf.SAKURA_PAL,
    "lava": ((104, 16, 0), (222, 62, 8), (255, 136, 26), (255, 206, 88), (255, 250, 210)),
    "dust": ((78, 54, 32), (146, 108, 66), (192, 156, 104), (226, 200, 152), (250, 240, 216)),
    "ender": ((22, 20, 84), (72, 60, 204), (120, 130, 255), (176, 214, 255), (240, 250, 255)),
    "danger": ((96, 0, 10), (214, 26, 30), (255, 84, 64), (255, 168, 138), (255, 240, 230)),
    "cloud": ((38, 44, 70), (70, 78, 110), (108, 118, 150), (160, 170, 196), (214, 222, 238)),
}
BAYER = (np.array(sf.BAYER) + 0.5) / 16


# ---------------------------------------------------------------- 도트로 바꾸기
def grid(n):
    v, u = np.mgrid[0:n, 0:n]
    return (u + 0.5) / n, (v + 0.5) / n


def small(mask, n):
    return np.asarray(mask.resize((n, n), Image.BOX)) > 80


def near(a):
    """상하좌우 중 하나라도 켜져 있는지"""
    p = np.pad(a, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def erode(a):
    p = np.pad(a, 1)
    return a & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def levels(on):
    """안쪽 깊이 -> 색 단계 (테두리 0/1, 안으로 갈수록 밝게)"""
    lv = np.full(on.shape, -1)
    cur, dep = on, 0
    while cur.any() and dep < 6:
        inner = erode(cur)
        lv[cur & ~inner] = dep
        cur, dep = inner, dep + 1
    lv[cur] = 6
    p = np.pad(lv, 1, constant_values=-1)
    thick = np.zeros(on.shape, bool)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            thick |= p[dy:dy + on.shape[0], dx:dx + on.shape[1]] > 0
    out = np.take(np.array([0, 1, 1, 2, 2, 3, 3]), np.clip(lv, 0, 6))
    out[(lv == 0) & ~thick] = 1
    out[lv < 0] = -1
    return out


def dots(shape, n, prog, frames, pal, fill_a=56):
    """shape: (마스크, 옅게 채울 마스크 또는 None, [흰 심 마스크]). frames: (꼬리, 머리, 흩어짐)"""
    pal = PAL[pal]
    mask, fill, *core = shape
    on = small(mask, n)
    lv = levels(on)
    if core:
        lv[small(core[0], n) & on] = 3
    fon = small(fill, n) if fill is not None else np.zeros((n, n), bool)
    u, v = grid(n)
    pv = prog(u, v)
    b = np.tile(BAYER, (n // 4 + 1, n // 4 + 1))[:n, :n]
    out = []
    for tail, head, dis in frames:
        vis = (pv <= head + 1e-6) & (b >= dis)
        if tail > 0:
            vis &= pv >= tail + sf.TAIL_W * b
        img = np.zeros((n, n, 4), np.uint8)
        f = vis & fon
        img[f] = pal[1] + (fill_a,)
        q = lv.copy()
        if head < 1:
            q[pv > head - sf.HEAD_W] += 1
        solid = vis & on
        for k in range(4):
            img[solid & (np.clip(q, 0, 3) == k)] = pal[k + 1] + (255,)
        img[near(solid) & ~solid] = pal[0] + (150,)
        out.append(Image.fromarray(img, "RGBA"))
    return out


def rad(u, v):
    return np.clip(np.hypot(u - 0.5, v - 0.5) / 0.48, 0, 1)


def turn(u, v):
    """위에서부터 한 바퀴"""
    return ((np.degrees(np.arctan2(v - 0.5, u - 0.5)) + 90) % 360) / 360


def arc(u, v):
    """휘두르기: 왼쪽 끝에서 오른쪽 끝"""
    return np.clip(((np.degrees(np.arctan2(v - 0.89, u - 0.5)) - 215) % 360) / 110, 0, 1)


def down(u, v):
    return v


def up(u, v):
    return 1 - v


def flat(u, v):
    return np.zeros_like(u)


GROW = [(0, .4, 0), (0, .75, 0), (0, 1, 0), (0, 1, .3), (0, 1, .6), (0, 1, .86)]
DRAW = [(0, k / 6, 0) for k in range(1, 7)] + [(0, 1, .35), (0, 1, .65), (0, 1, .88)]
FADE = [(0, 1, 0), (0, 1, .25), (0, 1, .5), (0, 1, .72), (0, 1, .9)]
SLASH = sf.SLASH
HOLD = [(0, 1, 0), (0, 1, .4), (0, 1, .75)]


def new():
    m = sf.new_mask()
    return m, ImageDraw.Draw(m)


def P(r, a):
    return C + r * S * math.cos(a), C + r * S * math.sin(a)


def jag(d, a, b, w, seed, n=7, amp=0.06, taper=True):
    """두 점을 잇는 꺾인 번개·금 줄기"""
    rnd = random.Random(seed)
    L = math.dist(a, b)
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    pts = [a]
    for i in range(1, n):
        o = rnd.uniform(0.35, 1) * amp * S * (1 if i % 2 else -1)
        t = (i + rnd.uniform(-.2, .2)) / n
        pts.append((a[0] + (b[0] - a[0]) * t + nx * o, a[1] + (b[1] - a[1]) * t + ny * o))
    pts.append(b)
    for i in range(n):
        ww = max(2, w * (1 - i / n * 0.75) if taper else w)
        d.line((pts[i], pts[i + 1]), fill=255, width=int(ww))
        d.ellipse((pts[i][0] - ww / 2, pts[i][1] - ww / 2, pts[i][0] + ww / 2, pts[i][1] + ww / 2), fill=255)
    return pts


# ---------------------------------------------------------------- 마법진 (보스마다 다름)
def disc(r):
    m, d = new()
    d.ellipse((C - r * S, C - r * S, C + r * S, C + r * S), fill=255)
    return m


def circle_zeus():
    """뇌문 고리 + 여덟 갈래 번개 빛살 + 가운데 번개"""
    m, d = new()
    sf.ring_line(d, C, C, S * .485, 9)
    sf.ring_line(d, C, C, S * .385, 6)
    for k in range(20):                                    # 뇌문: 네모 소용돌이를 고리를 따라 두른다
        a = 2 * math.pi * k / 20
        w = 2 * math.pi / 20
        path = [(.40, 0), (.47, 0), (.47, .72), (.42, .72), (.42, .32), (.445, .32), (.445, .5)]
        pts = [P(r, a + q * w) for r, q in path]
        d.line(pts, fill=255, width=6, joint="curve")
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        jag(d, P(.17, a), P(.375 if k % 2 else .33, a), 13, k, 4, .02)
    sf.ring_line(d, C, C, S * .155, 6)
    b = [(.03, -.12), (-.05, .015), (.0, .015), (-.03, .12), (.055, -.03), (.005, -.03)]
    d.polygon([(C + x * S, C + y * S) for x, y in b], fill=255)
    return m, disc(.48)


def circle_void():
    """겹친 초승달 세 장 + 뾰족한 결정 여덟 + 부서진 바깥 고리"""
    m, d = new()
    for k in range(4):
        d.arc((C - .485 * S, C - .485 * S, C + .485 * S, C + .485 * S), k * 90 + 6, k * 90 + 78, fill=255, width=13)
    sf.ring_line(d, C, C, S * .43, 4)
    for k in range(8):
        a = 2 * math.pi * k / 8
        wf.rhombus(d, *P(.36, a), S * (.075 if k % 2 == 0 else .045), a, thin=.38)
    sf.ring_line(d, C, C, S * .275, 6)
    for k in range(3):
        sf.crescent(d, C, C, S * .235, k * 120, 104, S * .075)
    wf.rhombus(d, C, C, S * .1, math.pi / 2, thin=.45)
    return m, disc(.48)


def circle_plum():
    out = sf.tex_circle()
    return out[0], out[1]


def circle_lava():
    """거북 등딱지: 육각 판 일곱 장 + 바깥으로 이는 불꽃"""
    m, d = new()
    def hexa(cx, cy, r, w):
        wf.outline(d, [(cx + r * math.cos(math.pi / 3 * k + math.pi / 6), cy + r * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)], w)
    hexa(C, C, S * .125, 9)
    for k in range(6):
        hexa(*P(.225, math.pi / 3 * k), S * .115, 7)
    sf.ring_line(d, C, C, S * .375, 9)
    for k in range(18):
        a = 2 * math.pi * k / 18
        r1 = .485 if k % 2 == 0 else .44
        d.polygon([P(.385, a - .1), P(.41, a + .06), P(r1, a + .2), P(.385, a + .13)], fill=255)
    return m, disc(.39)


def circle_ender():
    """똬리 튼 뱀: 안으로 감기는 비늘 줄 + 별 가시"""
    m, d = new()
    sf.ring_line(d, C, C, S * .485, 6)
    pts = []
    for i in range(150):
        t = i / 149
        pts.append(P(.44 - .33 * t, t * 2 * math.pi * 2.15))
    for i in range(149):
        w = 26 * (1 - i / 150) + 5
        d.line((pts[i], pts[i + 1]), fill=255, width=int(w))
        d.ellipse((pts[i][0] - w / 2, pts[i][1] - w / 2, pts[i][0] + w / 2, pts[i][1] + w / 2), fill=255)
    for i in range(6, 140, 9):                             # 등가시
        r, a = .44 - .33 * i / 149, i / 149 * 2 * math.pi * 2.15
        wf.rhombus(d, *P(r + .035, a), S * .03, a, thin=.5)
    wf.rhombus(d, C, C, S * .06, math.pi / 2, thin=.5)
    return m, disc(.48)


# ---------------------------------------------------------------- 함께 쓰는 모양
def warn(pal, inner=0.0, n=128, k=8):
    """경고 원: 테두리는 처음부터 보이고, 안쪽부터 차오른다. 다 차면 터진다. inner: 가운데 안전한 부분의 비율"""
    p = PAL[pal]
    u, v = grid(n)
    r = np.hypot(u - .5, v - .5) / .485
    a = np.degrees(np.arctan2(v - .5, u - .5)) % 360
    px = 1 / (.485 * n)
    out = []
    for i in range(k):
        t = inner + (1 - inner) * (i + 1) / k
        img = np.zeros((n, n, 4), np.uint8)
        zone = (r <= 1) & (r >= inner)
        img[zone] = p[1] + (34,)
        img[zone & (r <= t)] = p[1] + (92 if i < k - 1 else 130,)
        ticks = zone & (r > .9) & ((a % 15) < 1.6)          # 테두리 안쪽 눈금
        img[ticks] = p[2] + (220,)
        front = zone & (np.abs(r - t) < 1.6 * px)
        img[front] = p[3] + (235,)
        for edge in (1 - 1.5 * px,) + ((inner,) if inner else ()):
            img[np.abs(r - edge) < 3.4 * px] = p[0] + (170,)
            img[np.abs(r - edge) < 1.9 * px] = p[2 if i < k - 2 else 3] + (255,)
        out.append(Image.fromarray(img, "RGBA"))
    return out


def shock():
    """충격 고리: 바깥으로 쏠린 물결날 + 안쪽 가는 고리"""
    m, d = new()
    pts = []
    for i in range(361):
        a = math.radians(i)
        s = (i % 20) / 20
        pts.append(P(.40 + .085 * s ** 2.2, a))
    d.polygon(pts, fill=255)
    d.ellipse((C - .375 * S, C - .375 * S, C + .375 * S, C + .375 * S), fill=0)
    sf.ring_line(d, C, C, S * .33, 5)
    return m, None


def ripple():
    """소리 물결: 끊어진 고리 세 겹"""
    m, d = new()
    for j, (r, w) in enumerate(((.47, 13), (.39, 9), (.31, 6))):
        for k in range(6):
            a0 = k * 60 + j * 20
            d.arc((C - r * S, C - r * S, C + r * S, C + r * S), a0, a0 + 44, fill=255, width=w)
    return m, None


def crack(seed=3):
    """갈라진 땅: 가운데에서 뻗는 금과 가지"""
    m, d = new()
    rnd = random.Random(seed)
    for k in range(9):
        a = 2 * math.pi * k / 9 + rnd.uniform(-.15, .15)
        r = rnd.uniform(.36, .48)
        pts = jag(d, P(.02, a), P(r, a), 22, seed * 31 + k, 6, .035)
        for j in (2, 3, 4):
            b = a + rnd.choice((-1, 1)) * rnd.uniform(.5, .9)
            x, y = pts[j]
            L = S * rnd.uniform(.06, .12)
            jag(d, (x, y), (x + L * math.cos(b), y + L * math.sin(b)), 9, seed * 77 + k * 5 + j, 3, .015)
    d.polygon([P(.075 if k % 2 else .045, 2 * math.pi * k / 14) for k in range(14)], fill=255)
    return m, disc(.17)


def burst(seed=5):
    """부딪히는 순간: 길고 짧은 빛살"""
    m, d = new()
    rnd = random.Random(seed)
    for k in range(14):
        a = 2 * math.pi * k / 14 + rnd.uniform(-.1, .1)
        r = .48 if k % 2 == 0 else rnd.uniform(.26, .36)
        w = .1 if k % 2 == 0 else .14
        d.polygon([P(.05, a - .9), P(r * .45, a - w), P(r, a), P(r * .45, a + w), P(.05, a + .9)], fill=255)
    d.ellipse((C - .1 * S, C - .1 * S, C + .1 * S, C + .1 * S), fill=255)
    return m, None


def bolt(seed):
    """하늘에서 땅까지 번개 한 줄기와 가지. 그림의 가운데 1/4 폭만 쓴다 (아래 = 땅)"""
    m, d = new()
    rnd = random.Random(seed)
    x, y, pts = C + rnd.uniform(-20, 20), 0, []
    side = 1
    while y < S:
        pts.append((x, y))
        side = -side
        y += rnd.uniform(.05, .095) * S
        x = C + side * rnd.uniform(8, 40) * (1 if y < S * .85 else .3)
    pts.append((C, S))
    for i in range(len(pts) - 1):
        d.line((pts[i], pts[i + 1]), fill=255, width=17)
        d.ellipse((pts[i][0] - 8, pts[i][1] - 8, pts[i][0] + 8, pts[i][1] + 8), fill=255)
    for i in range(2, len(pts) - 2, 2):
        s = 1 if pts[i][0] > C else -1
        jag(d, pts[i], (min(C + 60, max(C - 60, pts[i][0] + s * rnd.uniform(14, 34))), pts[i][1] + rnd.uniform(.07, .12) * S), 9, seed * 9 + i, 3, .012)
    return m, None


def pillar():
    """빛기둥: 가운데 굵은 줄 + 옆 가는 줄. 가운데 1/4 폭만 쓴다"""
    m, d = new()
    d.rectangle((C - 24, 0, C + 24, S), fill=255)
    for x, a, b in ((-46, .1, .8), (44, .2, .95), (-58, .5, 1), (57, .0, .5)):
        d.rectangle((C + x - 3, a * S, C + x + 3, b * S), fill=255)
    return m, None


def spiral(arms=4):
    """안으로 빨려 드는 소용돌이"""
    m, d = new()
    for k in range(arms):
        a0 = 2 * math.pi * k / arms
        pts = [(P(.485 * (1 - t) ** 1.15 + .03, a0 + t * 4.4), t) for t in [i / 70 for i in range(71)]]
        for (p, t), (q, _) in zip(pts, pts[1:]):
            w = 40 * math.sin(math.pi * min(1, t * 1.15 + .04)) ** .8 + 3
            d.line((p, q), fill=255, width=int(w))
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=255)
    return m, disc(.47)


def storm():
    """먹구름 소용돌이: 뭉게뭉게한 팔 여섯. 번개 심이 사이로 번쩍인다 (심은 따로 칠한다)"""
    m, d = new()
    for k in range(6):
        a0 = 2 * math.pi * k / 6
        for i in range(26):
            t = i / 25
            r = .43 * (1 - t) + .08
            x, y = P(r, a0 + t * 2.6)
            w = S * (.068 + .012 * math.sin(i * 1.3 + k)) * (1 - .45 * t)
            d.ellipse((x - w, y - w, x + w, y + w), fill=255)
    return m, disc(.44)


def storm_frames(n=160):
    base = dots(storm(), n, flat, [(0, 1, .55), (0, 1, 0), (0, 1, .3), (0, 1, .7)], "cloud", 120)
    m, d = new()
    for k in range(5):
        a = 2 * math.pi * k / 5
        jag(d, P(.08, a), P(.42, a + .9), 12, k + 40, 6, .04)
    vein = dots((m, None), n, flat, [(0, 1, 0)], "gold")[0]
    flash = base[1].copy()
    flash.alpha_composite(vein)
    return [base[0], base[1], flash, base[2], base[3]]


def portal():
    """세로 구멍: 일렁이는 타원 테 + 안으로 감기는 줄"""
    m, d = new()
    for j, (r, w) in enumerate(((.47, 20), (.36, 9), (.24, 6))):
        pts = [(C + r * .62 * S * (1 + .05 * math.sin(6 * a + j)) * math.cos(a), C + r * S * (1 + .03 * math.sin(5 * a + j)) * math.sin(a))
               for a in [2 * math.pi * i / 90 for i in range(91)]]
        d.line(pts, fill=255, width=w, joint="curve")
    f, e = new()
    e.ellipse((C - .3 * S, C - .47 * S, C + .3 * S, C + .47 * S), fill=255)
    return m, f


def lens_v(w, core=True):
    m, d = new()
    wf.lens(d, C, S * .98, C, S * .02, S * w)
    return m, d


def spear():
    """번개 창: 위쪽이 날아가는 방향"""
    m, d = new()
    d.polygon([(C, 4), (C + 34, 96), (C + 12, 84), (C + 12, 200), (C + 44, 184), (C + 8, 330), (C + 22, 322), (C - 6, 506),
               (C - 10, 350), (C - 30, 362), (C - 12, 214), (C - 40, 228), (C - 12, 100), (C - 34, 96)], fill=255)
    for s in (-1, 1):
        jag(d, (C + 30 * s, 120), (C + 92 * s, 330), 12, 7 + s, 5, .03)
    return m, None


def orb(tails=5):
    """날아가는 구슬: 위쪽이 머리, 아래로 꼬리"""
    m, d = new()
    d.ellipse((C - 74, 34, C + 74, 182), fill=255)
    for k in range(tails):
        x = (k - (tails - 1) / 2) * 34
        L = 500 - abs(x) * 2.6
        d.polygon([(C + x - 22, 120), (C + x + 22, 120), (C + x * 1.5 + 8, L * .75), (C + x * .7, L)], fill=255)
    return m, None


def shard():
    """떨어지는 결정: 아래가 뾰족하다. 가운데 1/4 폭만 쓴다"""
    m, d = new()
    d.polygon([(C, S - 4), (C - 52, 170), (C - 26, 20), (C + 20, 6), (C + 54, 150)], fill=255)
    e, g = new()
    g.polygon([(C, S - 40), (C - 12, 160), (C + 4, 40), (C + 18, 150)], fill=255)
    return m, None, e


def blade():
    """꽃잎 칼날: 아래가 칼끝. 가운데 1/4 폭만 쓴다"""
    m, d = new()
    d.polygon([(C, S - 4), (C - 26, 400), (C - 24, 120), (C + 24, 120), (C + 26, 400)], fill=255)
    d.rectangle((C - 56, 100, C + 56, 124), fill=255)
    d.rectangle((C - 11, 10, C + 11, 104), fill=255)
    e, g = new()
    g.rectangle((C - 5, 130, C + 5, 470), fill=255)
    return m, None, e


def plate_aegis():
    """이지스 방패 판: 뇌문 테두리의 방패와 가운데 번개"""
    m, d = new()
    out = [(70, 40), (442, 40), (456, 250), (400, 400), (256, 500), (112, 400), (56, 250)]
    wf.outline(d, out, 24)
    inn = [(C + (x - C) * .78, 260 + (y - 260) * .78) for x, y in out]
    wf.outline(d, inn, 8)
    d.polygon([(300, 110), (180, 270), (246, 270), (206, 420), (340, 230), (268, 230)], fill=255)
    f, e = new()
    e.polygon(out, fill=255)
    return m, f


def plate_shell():
    """등딱지 판: 육각 테두리 안에 달아오른 금"""
    m, d = new()
    wf.outline(d, wf.poly_pts(6, S * .45), 26)
    wf.outline(d, wf.poly_pts(6, S * .33), 8)
    for k in range(6):
        a = math.pi / 3 * k + math.pi / 6
        jag(d, (C, C), P(.3, a), 15, k + 3, 4, .03)
    f, e = new()
    e.polygon(wf.poly_pts(6, S * .45), fill=255)
    return m, f


def foot():
    """티렉스 발자국: 발가락 셋과 갈라진 테"""
    m, d = new()
    for a, L in ((-math.pi / 2, .40), (-math.pi / 2 - .75, .35), (-math.pi / 2 + .75, .35)):
        d.polygon([P(.07, a - 1.2), (C + L * .55 * S * math.cos(a - .24), C + .06 * S + L * .55 * S * math.sin(a - .24)), P(L, a),
                   (C + L * .55 * S * math.cos(a + .24), C + .06 * S + L * .55 * S * math.sin(a + .24)), P(.07, a + 1.2)], fill=255)
    d.ellipse((C - .11 * S, C - .06 * S, C + .11 * S, C + .2 * S), fill=255)
    for k in range(5):
        d.arc((C - .47 * S, C - .47 * S, C + .47 * S, C + .47 * S), k * 72 + 8, k * 72 + 58, fill=255, width=12)
    return m, disc(.46)


def flower():
    return sf.tex_flower()[:2]


def wave():
    out = sf.tex_wave()
    return out


# ---------------------------------------------------------------- 목록: 이름 -> 프레임을 만드는 함수
FX = {}


def reg(name, shape, n, prog, frames, pals, fill_a=56):
    for p in pals:
        FX[f"{name}_{p}"] = lambda p=p: dots(shape(), n, prog, frames, p, fill_a)


reg("circle_zeus", circle_zeus, 160, turn, DRAW, ["gold"])
reg("circle_void", circle_void, 144, turn, DRAW, ["void"])
reg("circle_plum", circle_plum, 128, turn, DRAW, ["plum"])
reg("circle_lava", circle_lava, 144, turn, DRAW, ["lava"])
reg("circle_ender", circle_ender, 144, turn, DRAW, ["ender"])
reg("foot", foot, 112, rad, DRAW, ["dust"])
for _p in ("gold", "volt", "void", "plum", "lava", "dust", "danger"):
    FX[f"warn_{_p}"] = lambda p=_p: warn(p)
FX["donut_volt"] = lambda: warn("volt", 6.5 / 14, 192)
reg("shock", shock, 128, flat, FADE, ["gold", "volt", "void", "plum", "lava", "dust", "ender"])
reg("ripple", ripple, 128, flat, FADE, ["dust", "ender", "danger"])
reg("crack", crack, 112, rad, DRAW, ["gold", "void", "lava", "dust"], 90)
reg("burst", burst, 64, rad, GROW, ["gold", "volt", "void", "plum", "lava", "dust", "ender"])
for _k in (1, 2, 3):
    reg(f"bolt{_k}", lambda k=_k: bolt(k * 11), 160, down, [(0, .55, 0), (0, 1, 0), (0, 1, .25), (0, 1, 0), (0, 1, .45), (0, 1, .8)], ["gold", "volt"])
reg("pillar", pillar, 128, up, [(0, .5, 0), (0, 1, 0), (0, 1, .3), (0, 1, .6), (0, 1, .85)], ["gold", "volt", "void", "lava"])
reg("spiral", spiral, 144, flat, [(0, 1, .6), (0, 1, 0), (0, 1, .4), (0, 1, .8)], ["void", "ender"])
FX["storm"] = storm_frames
reg("portal", portal, 72, rad, GROW, ["void", "plum", "ender"], 130)
reg("spear", spear, 64, up, HOLD, ["gold"])
reg("orb", orb, 48, down, HOLD, ["void", "lava", "ender"])
reg("shard", shard, 96, down, HOLD, ["void"])
reg("blade", blade, 96, down, HOLD, ["plum"])
reg("aegis", plate_aegis, 56, up, [(0, .4, 0), (0, .8, 0), (0, 1, 0), (0, 1, .4), (0, 1, .8)], ["gold"], 90)
reg("shell", plate_shell, 56, up, [(0, .4, 0), (0, .8, 0), (0, 1, 0), (0, 1, .4), (0, 1, .8)], ["lava"], 110)
reg("flower", flower, 40, rad, GROW, ["plum"])
reg("arc", wave, 96, arc, SLASH, ["void", "plum", "dust", "ender", "gold"])
NARROW = {n for n in FX if n.split("_")[0] in ("bolt1", "bolt2", "bolt3", "pillar", "shard", "blade")}     # 가운데 1/4 폭만 쓰는 그림
