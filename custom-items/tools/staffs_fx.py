"""지팡이 세트 스킬 이펙트 생성: python3 custom-items/tools/staffs_fx.py
(staff_set.py 로 지팡이 모델을 먼저 만든 뒤, 같은 리소스팩에 이펙트를 더하고 데이터팩을 만든다. 이것 하나만 실행하면 된다)

검 세트(swords_fx.py)와 같은 방식: 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워
커지고 / 돌고 / 깜빡이고 / 흐려지며 사라지게 한다.
엔티티 태그(staffs_fx, tfx_*)와 점수판(staffs_age)은 따로 써서 다른 이펙트(벚꽃 검, 검 세트, 무술)와 서로 건드리지 않는다.

결과 (custom-items/staffs/):
  resourcepack/                     지팡이 모델 + 이펙트 (staffs:*)
  지팡이세트_리소스팩.zip
  datapack/                         이펙트 데이터팩 (function staffs:*)
  지팡이세트_이펙트_데이터팩.zip
  fx_preview/                       이펙트 그림 미리보기

이펙트 (그림: 쓰는 곳)
  rune_a/f/i/l : 원소별 마법진 (비전 육망성, 화염 삼각, 서리 눈꽃, 뇌전 번개)  - 시전할 때 지팡이 끝, 천둥벼락 표시
  orb_a/f      : 빛 구슬, 불덩이                                                - 마법탄, 화염구 (날아가는 자취)
  burst        : 비전 충격 별                                                   - 마법탄 맞을 때
  boom         : 불꽃 폭발 / fring: 바닥에 퍼지는 불꽃 고리                       - 화염구 폭발
  spear        : 얼음 창 / shard: 튀는 얼음 조각                                 - 얼음 창
  frost        : 바닥 눈꽃 결계 / icespike: 땅에서 솟는 얼음 가시                 - 빙결
  zap          : 두 점을 잇는 번개 줄기 (길이를 그때그때 맞춘다)                  - 연쇄 번개, 감전
  thunder      : 하늘에서 내리꽂는 벼락 / scorch: 그을린 바닥 / spark: 전기 불꽃   - 천둥벼락

마법 수련 (엘프 전용, 어느 지팡이로든 쓰는 몸에 익힌 마법. 숲빛 초록)
  rune_n       : 숲의 마법진 (잎사귀 여섯 장 + 덩굴 고리)                     - 시전, 점멸 자리, 덩굴 속박, 숲의 심판 바닥
  leaf         : 빛나는 잎사귀                                                   - 점멸 잔상, 맞을 때 흩날림
  thorn        : 땅에서 솟는 가시덩굴                                            - 덩굴 속박
  star         : 별빛 화살 (빛살 여덟 갈래)                                      - 별빛 화살비
  beam         : 하늘로 솟는 빛기둥                                              - 숲의 심판 마지막

전설 성좌 지팡이 (별빛 보라·금)
  rune_c       : 성좌 마법진 (여덟 갈래 별 + 별자리 선)                         - 시전, 유성 떨어질 자리, 유성우 바닥
  meteor       : 꼬리 달린 유성 (그림 아래가 머리)                               - 유성, 유성우
  nova         : 유성이 떨어진 자리의 별빛 폭발 / cring: 바닥에 퍼지는 별 고리     - 유성 맞음
  star_c       : 작은 별 (빛살 여덟 갈래)                                        - 별똥 (때리기)
"""

import json
import math
import os
import random
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sakura_fx as sf  # noqa: E402  (glow, ring_line, plane_model, zipdir)
import swords_fx as wf  # noqa: E402  (paint, lens, rhombus, outline, poly_pts, 수정 가시·조각 그림)
import staff_set  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "staffs")
RP = os.path.join(OUT, "resourcepack")
DP = os.path.join(OUT, "datapack")
NS = "staffs"
S, C = sf.S, sf.C
FADES = sf.FADES
paint = wf.paint

ARC = ((40, 90, 215), (120, 190, 255), (236, 248, 255))       # 비전: 하늘빛
FIRE = ((210, 50, 10), (255, 140, 30), (255, 240, 190))
ICE = ((40, 130, 210), (140, 215, 255), (240, 255, 255))
VOLT = ((215, 150, 10), (255, 222, 70), (255, 255, 232))
LEAF = ((30, 150, 80), (130, 235, 150), (240, 255, 235))        # 엘프 마법: 숲빛 초록
STAR = ((70, 190, 140), (200, 255, 215), (255, 255, 240))
COSMO = ((110, 60, 210), (200, 170, 255), (255, 250, 236))       # 성좌: 별빛 보라
SUN = ((200, 140, 30), (255, 222, 120), (255, 252, 232))           # 지원 마법: 햇빛 금색


# ---------------------------------------------------------------- 그림
def radial(pal, core=0.22, edge=0.5, power=1.5):
    """가운데가 하얗고 바깥으로 색이 번지며 사라지는 동그란 빛."""
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.sqrt((xx - C) ** 2 + (yy - C) ** 2) / S
    a = np.clip(1 - r / edge, 0, 1) ** power
    w = np.clip(1 - r / core, 0, 1) ** 0.8
    m = np.clip((r - core) / (edge - core), 0, 1)
    rgb = np.zeros((S, S, 3))
    for i in range(3):
        col = pal[1][i] * (1 - m) + pal[0][i] * m
        rgb[..., i] = col * (1 - w) + pal[2][i] * w
    return Image.fromarray(np.dstack([rgb, a * 255]).astype("uint8"), "RGBA")


def tex_orb(pal, rays, flames=0):
    """날아가는 구슬: 동그란 빛 + 반짝이는 빛살 (불덩이는 빛살 대신 소용돌이치는 불꽃 혀)."""
    img = radial(pal, core=0.16, edge=0.42, power=1.3)
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(flames):
        flame_tongue(d, C, C, 2 * math.pi * k / flames, S * 0.12, S * (0.42 if k % 2 else 0.32), S * 0.03)
    for k in range(rays):                                      # 가운데를 지나는 빛살 (짝수 번째가 길다)
        a = math.pi * k / rays
        L = S * (0.46 if k % 2 == 0 else 0.3)
        wf.lens(d, C - L * math.cos(a), C - L * math.sin(a), C + L * math.cos(a), C + L * math.sin(a), S * 0.035, steps=40)
    img.alpha_composite(paint(m, pal, glow_r=6, mid_r=2, core_shrink=3, glow_a=0.6))
    return img


def flame_tongue(d, cx, cy, a, r0, r1, w):
    """가운데에서 바깥(a 방향)으로 뻗는 불꽃 혀 하나."""
    pts_l, pts_r = [], []
    for i in range(31):
        v = i / 30
        half = w * math.sin(math.pi * min(1, v * 1.3 + 0.1)) ** 0.6 * (1 - v) ** 0.6
        r = r0 + (r1 - r0) * v
        bend = 0.25 * v * v
        x, y = cx + r * math.cos(a + bend), cy + r * math.sin(a + bend)
        nx, ny = -math.sin(a + bend), math.cos(a + bend)
        pts_l.append((x + nx * half, y + ny * half))
        pts_r.append((x - nx * half, y - ny * half))
    d.polygon(pts_l + pts_r[::-1], fill=255)


def rune_base(d):
    """마법진 바깥 틀: 굵은 고리 + 가는 고리 + 그 사이의 눈금과 작은 마름모 (원소마다 같다)."""
    sf.ring_line(d, C, C, S * 0.475, 8)
    sf.ring_line(d, C, C, S * 0.405, 3)
    for k in range(24):
        a = 2 * math.pi * k / 24
        if k % 3 == 0:
            wf.rhombus(d, C + S * 0.44 * math.cos(a), C + S * 0.44 * math.sin(a), S * 0.028, a + math.pi / 2, thin=0.55)
        else:
            r0, r1 = S * 0.415, S * 0.455
            d.line((C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)), fill=255, width=4)


def tex_rune(kind):
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rune_base(d)
    if kind == "a":                                            # 비전: 육망성 + 안쪽 고리
        tri = wf.poly_pts(6, S * 0.4)
        wf.outline(d, tri[0::2], 6)
        wf.outline(d, tri[1::2], 6)
        sf.ring_line(d, C, C, S * 0.2, 4)
        wf.rhombus(d, C, C, S * 0.07, math.pi / 2, thin=0.6)
        pal = ARC
    elif kind == "f":                                          # 화염: 위를 향한 삼각형 두 겹 + 가운데 불꽃 + 세 꼭짓점의 불씨
        wf.outline(d, wf.poly_pts(3, S * 0.4), 7)
        sf.ring_line(d, C, C, S * 0.2, 4)
        flame_tongue(d, C, C + S * 0.1, -math.pi / 2, 0, S * 0.25, S * 0.075)
        for x, y in wf.poly_pts(3, S * 0.4):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=255)
        pal = FIRE
    elif kind == "i":                                          # 서리: 여섯 갈래 눈꽃
        for k in range(6):
            a = math.pi / 3 * k - math.pi / 2
            ex, ey = C + S * 0.37 * math.cos(a), C + S * 0.37 * math.sin(a)
            d.line((C, C, ex, ey), fill=255, width=7)
            for t, L in ((0.45, 0.09), (0.72, 0.065)):
                bx, by = C + S * 0.37 * t * math.cos(a), C + S * 0.37 * t * math.sin(a)
                for s in (-1, 1):
                    b = a + s * math.pi / 3.2
                    d.line((bx, by, bx + S * L * math.cos(b), by + S * L * math.sin(b)), fill=255, width=5)
            wf.rhombus(d, ex, ey, S * 0.03, a, thin=0.6)
        wf.outline(d, wf.poly_pts(6, S * 0.12), 4)
        pal = ICE
    else:                                                      # 뇌전: 마름모 두 겹 + 가운데 번개
        wf.outline(d, wf.poly_pts(4, S * 0.4), 6)
        wf.outline(d, wf.poly_pts(4, S * 0.4, math.pi / 4), 3)
        bolt = [(C + S * 0.06, C - S * 0.28), (C - S * 0.1, C + S * 0.02), (C + S * 0.02, C + S * 0.02),
                (C - S * 0.07, C + S * 0.28), (C + S * 0.12, C - S * 0.05), (C, C - S * 0.05)]
        d.polygon(bolt, fill=255)
        pal = VOLT
    return paint(m, pal, glow_r=10, mid_r=3, core_shrink=3)


def tex_burst():
    """비전 충격 별: 긴 살 넷 + 짧은 살 넷 + 가운데 빛 + 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(8):
        a = math.pi / 4 * k
        L = S * (0.47 if k % 2 == 0 else 0.3)
        wf.lens(d, C, C, C + L * math.cos(a), C + L * math.sin(a), S * (0.09 if k % 2 == 0 else 0.07), steps=40)
    sf.ring_line(d, C, C, S * 0.22, 5)
    d.ellipse((C - S * 0.08, C - S * 0.08, C + S * 0.08, C + S * 0.08), fill=255)
    return paint(m, ARC, glow_r=12, mid_r=3, core_shrink=5)


def tex_boom():
    """불꽃 폭발: 가운데 뜨거운 불덩이 + 사방으로 휘어 뻗는 불꽃 혀 + 튀는 불씨."""
    img = radial(FIRE, core=0.18, edge=0.36, power=1.0)
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(5)
    for k in range(16):
        a = 2 * math.pi * k / 16 + rnd.uniform(-0.1, 0.1)
        flame_tongue(d, C, C, a, S * 0.08, S * rnd.uniform(0.36, 0.49), S * rnd.uniform(0.05, 0.08))
    for _ in range(24):
        a, r = rnd.uniform(0, 2 * math.pi), S * rnd.uniform(0.3, 0.47)
        wf.rhombus(d, C + r * math.cos(a), C + r * math.sin(a), rnd.uniform(6, 12), a, thin=0.5)
    img.alpha_composite(paint(m, FIRE, glow_r=14, mid_r=4, core_shrink=5))
    return img


def tex_fring():
    """바닥에 퍼지는 불꽃 고리: 굵은 고리 + 바깥으로 솟는 불꽃 혀."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.36, 12)
    rnd = random.Random(8)
    for k in range(22):
        a = 2 * math.pi * k / 22
        flame_tongue(d, C, C, a, S * 0.33, S * rnd.uniform(0.43, 0.49), S * 0.035)
    return paint(m, FIRE, glow_r=12, mid_r=3, core_shrink=5)


def tex_spear():
    """얼음 창 (그림 위쪽이 창끝): 길고 뾰족한 날 + 가운데 면 선 + 뒤쪽 깃처럼 갈라진 얼음 조각."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    tip, wide, tail = S * 0.02, S * 0.3, S * 0.97
    body = [(C, tip), (C + S * 0.085, wide), (C + S * 0.035, tail), (C - S * 0.035, tail), (C - S * 0.085, wide)]
    d.polygon(body, fill=255)
    for s in (-1, 1):                                          # 뒤쪽 얼음 깃
        d.polygon([(C + s * S * 0.03, S * 0.55), (C + s * S * 0.13, S * 0.8), (C + s * S * 0.03, S * 0.72)], fill=255)
    d.line((C, tip + 20, C, tail - 10), fill=0, width=5)       # 면을 나누는 선
    d.line((C - S * 0.085, wide, C + S * 0.085, wide), fill=0, width=4)
    return paint(m, ICE, glow_r=10, mid_r=3, core_shrink=3)


def tex_frost():
    """바닥에 펼쳐지는 눈꽃 결계: 두 겹 고리 + 큰 눈꽃 + 육각형."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.47, 7)
    sf.ring_line(d, C, C, S * 0.41, 3)
    wf.outline(d, wf.poly_pts(6, S * 0.41), 4)
    for k in range(6):
        a = math.pi / 3 * k
        ex, ey = C + S * 0.39 * math.cos(a), C + S * 0.39 * math.sin(a)
        d.line((C, C, ex, ey), fill=255, width=6)
        for t in (0.35, 0.6, 0.82):
            bx, by = C + S * 0.39 * t * math.cos(a), C + S * 0.39 * t * math.sin(a)
            L = S * 0.08 * (1.1 - t)
            for s in (-1, 1):
                b = a + s * math.pi / 3.2
                d.line((bx, by, bx + L * 1.6 * math.cos(b), by + L * 1.6 * math.sin(b)), fill=255, width=4)
    d.ellipse((C - S * 0.05, C - S * 0.05, C + S * 0.05, C + S * 0.05), fill=255)
    return paint(m, ICE, glow_r=10, mid_r=3, core_shrink=3, glow_a=0.8)


def with_crystal(pal, fn):
    """swords_fx 의 수정 그림(가시 다발, 조각)을 다른 색으로."""
    old = wf.CRYSTAL
    wf.CRYSTAL = pal
    try:
        return fn()
    finally:
        wf.CRYSTAL = old


def lightning(d, x0, y0, x1, y1, width, seed, branches=4, jag=0.09):
    """(x0,y0) 에서 (x1,y1) 로 지그재그로 꺾이는 번개. 중간중간 가는 곁가지가 갈라진다."""
    rnd = random.Random(seed)
    n = 14
    pts = [(x0, y0)]
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    for i in range(1, n):
        u = i / n
        off = rnd.uniform(-1, 1) * L * jag * math.sin(math.pi * u) ** 0.5
        pts.append((x0 + (x1 - x0) * u + nx * off, y0 + (y1 - y0) * u + ny * off))
    pts.append((x1, y1))
    for i in range(n):
        w = max(3, int(width * (1 - 0.5 * i / n)))
        d.line((pts[i], pts[i + 1]), fill=255, width=w)
        d.ellipse((pts[i][0] - w / 2, pts[i][1] - w / 2, pts[i][0] + w / 2, pts[i][1] + w / 2), fill=255)
    for _ in range(branches):
        i = rnd.randint(2, n - 3)
        bx, by = pts[i]
        a = math.atan2(y1 - y0, x1 - x0) + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.9)
        bl = L * rnd.uniform(0.12, 0.22)
        q = [(bx, by)]
        for k in range(1, 5):
            q.append((bx + bl * k / 4 * math.cos(a) + rnd.uniform(-8, 8), by + bl * k / 4 * math.sin(a) + rnd.uniform(-8, 8)))
        for k in range(4):
            d.line((q[k], q[k + 1]), fill=255, width=max(2, int(width * 0.35)))


def tex_zap():
    """두 점을 잇는 번개 줄기 (그림 위에서 아래로, 가늘게)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    lightning(d, C, 0, C, S, 10, seed=3, branches=5, jag=0.07)
    return paint(m, VOLT, glow_r=9, mid_r=3, core_shrink=3)


def tex_thunder():
    """하늘에서 내리꽂는 굵은 벼락 (그림 위가 하늘). 아래로 갈수록 갈래가 많아진다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    lightning(d, C + S * 0.04, 0, C, S * 0.97, 18, seed=11, branches=7, jag=0.12)
    return paint(m, VOLT, glow_r=14, mid_r=4, core_shrink=5)


def tex_scorch():
    """벼락 맞은 바닥: 가운데 빛 + 사방으로 갈라지는 전기 금 + 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        lightning(d, C, C, C + S * 0.45 * math.cos(a), C + S * 0.45 * math.sin(a), 8, seed=20 + k, branches=1, jag=0.12)
    sf.ring_line(d, C, C, S * 0.3, 5)
    d.ellipse((C - S * 0.08, C - S * 0.08, C + S * 0.08, C + S * 0.08), fill=255)
    return paint(m, VOLT, glow_r=12, mid_r=3, core_shrink=3, glow_a=0.9)


def tex_spark():
    """전기 불꽃: 가운데에서 지그재그로 튀는 살 여섯 개 + 가운데 빛."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.2
        lightning(d, C, C, C + S * 0.46 * math.cos(a), C + S * 0.46 * math.sin(a), 9, seed=40 + k, branches=0, jag=0.15)
    d.ellipse((C - S * 0.1, C - S * 0.1, C + S * 0.1, C + S * 0.1), fill=255)
    return paint(m, VOLT, glow_r=12, mid_r=3, core_shrink=5)


# ---------------------------------------------------------------- 마법 수련 (엘프)
def leaf_shape(d, cx, cy, a, L, w):
    """잎사귀 한 장: (cx,cy) 에서 a 방향으로 길이 L, 가운데 잎맥은 비운다."""
    x1, y1 = cx + L * math.cos(a), cy + L * math.sin(a)
    wf.lens(d, cx, cy, x1, y1, w, steps=40)
    d.line((cx + L * 0.1 * math.cos(a), cy + L * 0.1 * math.sin(a), cx + L * 0.85 * math.cos(a),
            cy + L * 0.85 * math.sin(a)), fill=0, width=max(3, int(w * 0.18)))


def tex_rune_n():
    """숲의 마법진: 바깥 틀 + 가운데에서 뻗는 잎사귀 여섯 장 + 덩굴처럼 휘어 감기는 안쪽 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rune_base(d)
    for k in range(6):
        a = math.pi / 3 * k - math.pi / 2
        leaf_shape(d, C + S * 0.06 * math.cos(a), C + S * 0.06 * math.sin(a), a, S * 0.3, S * 0.075)
    for k in range(6):                                         # 잎 사이 덩굴 호
        a0 = 60 * k + 5
        d.arc((C - S * 0.37, C - S * 0.37, C + S * 0.37, C + S * 0.37), a0, a0 + 40, fill=255, width=6)
    d.ellipse((C - S * 0.05, C - S * 0.05, C + S * 0.05, C + S * 0.05), fill=255)
    return paint(m, LEAF, glow_r=10, mid_r=3, core_shrink=3)


def tex_leaf():
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    leaf_shape(d, C - S * 0.38, C + S * 0.3, -math.pi / 5, S * 0.85, S * 0.22)
    return paint(m, LEAF, glow_r=10, mid_r=3, core_shrink=5)


def tex_thorn():
    """땅에서 솟는 가시덩굴 (그림 아래가 땅): 휘며 가늘어지는 줄기 + 양옆 가시 + 잎 두 장."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    pts_l, pts_r, spine = [], [], []
    for i in range(41):
        v = i / 40
        y = S * (0.98 - 0.94 * v)
        x = C + S * 0.1 * math.sin(v * math.pi * 1.4)
        half = S * 0.07 * (1 - v) ** 0.8 + 2
        pts_l.append((x - half, y))
        pts_r.append((x + half, y))
        spine.append((x, y, half))
    d.polygon(pts_l + pts_r[::-1], fill=255)
    for k, i in enumerate(range(6, 36, 5)):                    # 양옆으로 번갈아 난 가시
        x, y, half = spine[i]
        s_ = 1 if k % 2 else -1
        d.polygon([(x + s_ * half * 0.8, y - 10), (x + s_ * (half + S * 0.07), y - S * 0.05), (x + s_ * half * 0.8, y + 12)],
                  fill=255)
    for i, a in ((14, -2.3), (26, -0.8)):
        x, y, _h = spine[i]
        leaf_shape(d, x, y, a, S * 0.2, S * 0.06)
    return paint(m, LEAF, glow_r=9, mid_r=3, core_shrink=3)


def tex_beam(pal=LEAF):
    """하늘로 솟는 빛기둥 (그림 위가 하늘): 가운데 밝은 기둥 + 감아 오르는 잎 줄기 두 가닥."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    d.polygon([(C - S * 0.11, S), (C - S * 0.06, 0), (C + S * 0.06, 0), (C + S * 0.11, S)], fill=255)
    for ph in (0, math.pi):
        pts = [(C + S * 0.2 * math.sin(v / 40 * math.pi * 3 + ph), S * (1 - v / 40)) for v in range(41)]
        d.line(pts, fill=255, width=6)
        for v in range(5, 40, 9):
            x, y = pts[v]
            leaf_shape(d, x, y, -math.pi / 2 + (0.8 if ph else -0.8), S * 0.08, S * 0.025)
    return paint(m, pal, glow_r=14, mid_r=4, core_shrink=5)


def star4(d, x, y, r, thin=0.3):
    """작은 네 갈래 별 (가로·세로 칼자국 두 개를 겹친다)."""
    wf.lens(d, x - r, y, x + r, y, r * thin, steps=30)
    wf.lens(d, x, y - r, x, y + r, r * thin, steps=30)


def tex_rune_c():
    """성좌 마법진: 바깥 틀 + 여덟 갈래 별 테두리 + 안쪽 고리 + 별자리 (네 갈래 별을 선으로 잇는다)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rune_base(d)
    pts = []
    for k in range(16):
        a = math.pi / 8 * k - math.pi / 2
        r = S * (0.37 if k % 2 == 0 else 0.22)
        pts.append((C + r * math.cos(a), C + r * math.sin(a)))
    wf.outline(d, pts, 5)
    sf.ring_line(d, C, C, S * 0.14, 4)
    star4(d, C, C, S * 0.09)
    cons = [[(0.62, 0.3), (0.7, 0.24), (0.76, 0.33)], [(0.25, 0.66), (0.33, 0.72), (0.3, 0.8)]]
    for chain in cons:
        xy = [(S * u, S * v) for u, v in chain]
        d.line(xy, fill=255, width=3)
        for x, y in xy:
            star4(d, x, y, S * 0.03)
    return paint(m, COSMO, glow_r=10, mid_r=3, core_shrink=3)


def tex_meteor():
    """유성 (그림 아래가 머리, 위로 꼬리): 둥근 머리에서 위로 가늘어지는 물방울 꼬리 + 양옆으로 갈라지는 가는 꼬리 넷."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    hx, hy, r = C, S * 0.8, S * 0.085
    left, right = [], []
    for i in range(41):
        v = i / 40
        y = hy - (hy - S * 0.03) * v
        w = r * (1 - v) ** 1.4
        left.append((hx - w, y))
        right.append((hx + w, y))
    d.polygon(left + right[::-1], fill=255)
    for dx, wd, top in ((-0.09, 0.022, 0.2), (0.09, 0.022, 0.24), (-0.16, 0.014, 0.42), (0.15, 0.014, 0.46)):
        wf.lens(d, hx + S * dx * 0.35, hy - r * 0.5, hx + S * dx, S * top, S * wd, steps=60)
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=255)
    return paint(m, COSMO, glow_r=14, mid_r=4, core_shrink=9)


def tex_nova():
    """별빛 폭발: 긴 살 넷 + 짧은 살 넷 + 고리 + 가운데 빛."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(8):
        a = math.pi / 4 * k + math.pi / 8
        L = S * (0.48 if k % 2 == 0 else 0.3)
        wf.lens(d, C, C, C + L * math.cos(a), C + L * math.sin(a), S * (0.035 if k % 2 == 0 else 0.025), steps=40)
    sf.ring_line(d, C, C, S * 0.26, 5)
    d.ellipse((C - S * 0.06, C - S * 0.06, C + S * 0.06, C + S * 0.06), fill=255)
    return paint(m, COSMO, glow_r=12, mid_r=3, core_shrink=3)


def tex_cring():
    """바닥에 퍼지는 별 고리: 굵은 고리 + 가는 고리 + 둘레의 네 갈래 별 여덟."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.44, 10)
    sf.ring_line(d, C, C, S * 0.36, 3)
    for k in range(8):
        a = math.pi / 4 * k
        star4(d, C + S * 0.4 * math.cos(a), C + S * 0.4 * math.sin(a), S * 0.05)
    return paint(m, COSMO, glow_r=8, mid_r=3, core_shrink=3)


def petal(d, a, r0, r1, w):
    """가운데에서 바깥으로 뻗는 꽃잎 하나 (양 끝이 뾰족한 잎 모양)."""
    leaf_shape(d, C + r0 * math.cos(a), C + r0 * math.sin(a), a, r1 - r0, w)


def tex_rune_s():
    """지원 마법진 (햇빛 금색): 바깥 틀 + 꽃잎 여섯 장 + 육각형 + 안쪽 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rune_base(d)
    for k in range(6):
        petal(d, math.pi / 3 * k - math.pi / 2, S * 0.13, S * 0.36, S * 0.08)
    wf.outline(d, wf.poly_pts(6, S * 0.34, math.pi / 6), 4)
    sf.ring_line(d, C, C, S * 0.12, 4)
    d.ellipse((C - S * 0.05, C - S * 0.05, C + S * 0.05, C + S * 0.05), fill=255)
    return paint(m, SUN, glow_r=10, mid_r=3, core_shrink=3)


def tex_sring():
    """바닥에서 퍼지는 꽃 고리: 굵은 고리 + 바깥을 향한 작은 꽃잎 열둘."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.38, 9)
    for k in range(12):
        petal(d, math.pi / 6 * k, S * 0.39, S * 0.48, S * 0.035)
    return paint(m, SUN, glow_r=8, mid_r=3, core_shrink=3)


def tex_hcross():
    """치유 표시: 둥근 십자 + 둘레 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    a, b = S * 0.08, S * 0.27
    d.rounded_rectangle((C - a, C - b, C + a, C + b), radius=int(a), fill=255)
    d.rounded_rectangle((C - b, C - a, C + b, C + a), radius=int(a), fill=255)
    sf.ring_line(d, C, C, S * 0.4, 7)
    return paint(m, SUN, glow_r=12, mid_r=3, core_shrink=5)


def tex_wind():
    """바람의 축복: 가운데에서 휘감겨 나가는 바람 줄기 세 개 (바닥에 깔고 돌린다)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(3):
        a0 = 2 * math.pi * k / 3
        pts = []
        for i in range(41):
            v = i / 40
            r = S * (0.06 + 0.4 * v)
            a = a0 + v * math.pi * 1.1
            pts.append((C + r * math.cos(a), C + r * math.sin(a)))
        for i in range(40):                                    # 바깥으로 갈수록 가늘어지는 줄기
            d.line((pts[i], pts[i + 1]), fill=255, width=max(3, int(16 * (1 - i / 40))))
    sf.ring_line(d, C, C, S * 0.08, 5)
    return paint(m, SUN, glow_r=10, mid_r=3, core_shrink=3)


def tex_bloom():
    """생명의 나무 마지막: 활짝 피는 꽃 (꽃잎 여덟 장 + 안쪽 꽃잎 여덟 장 + 고리)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(8):
        petal(d, math.pi / 4 * k, S * 0.08, S * 0.47, S * 0.12)
        petal(d, math.pi / 4 * k + math.pi / 8, S * 0.06, S * 0.26, S * 0.07)
    sf.ring_line(d, C, C, S * 0.3, 4)
    return paint(m, SUN, glow_r=12, mid_r=3, core_shrink=5)


TEXTURES = {
    "rune_a": lambda: tex_rune("a"), "rune_f": lambda: tex_rune("f"),
    "rune_i": lambda: tex_rune("i"), "rune_l": lambda: tex_rune("l"),
    "orb_a": lambda: tex_orb(ARC, 4), "orb_f": lambda: tex_orb(FIRE, 0, flames=14),
    "burst": tex_burst, "boom": tex_boom, "fring": tex_fring,
    "spear": tex_spear, "shard": lambda: with_crystal(ICE, wf.tex_shard),
    "frost": tex_frost, "icespike": lambda: with_crystal(ICE, wf.tex_spike),
    "zap": tex_zap, "thunder": tex_thunder, "scorch": tex_scorch, "spark": tex_spark,
    "rune_n": tex_rune_n, "leaf": tex_leaf, "thorn": tex_thorn, "star": lambda: tex_orb(STAR, 8), "beam": tex_beam,
    "rune_c": tex_rune_c, "meteor": tex_meteor, "nova": tex_nova, "cring": tex_cring, "star_c": lambda: tex_orb(COSMO, 8),
    "rune_s": tex_rune_s, "sring": tex_sring, "hcross": tex_hcross, "seed": lambda: tex_orb(SUN, 6), "wind": tex_wind,
    "sbeam": lambda: tex_beam(SUN), "bloom": tex_bloom,
}


# ---------------------------------------------------------------- 리소스팩 (staff_set.py 가 만든 폴더에 더한다)
write = sf.write


def plane_model(tex):
    m = sf.plane_model(tex)
    m["textures"] = {"0": f"{NS}:item/fx/{tex}", "particle": f"{NS}:item/fx/{tex}"}
    return m


def build_resources():
    tex_dir = os.path.join(RP, f"assets/{NS}/textures/item/fx")
    prev_dir = os.path.join(OUT, "fx_preview")
    if os.path.isdir(prev_dir):
        shutil.rmtree(prev_dir)
    os.makedirs(tex_dir, exist_ok=True)
    os.makedirs(prev_dir, exist_ok=True)
    for name, fn in TEXTURES.items():
        img = fn().resize((S // 2, S // 2), Image.LANCZOS)
        for i, a in enumerate(FADES):
            sfx = "" if i == 0 else f"_{i}"
            frame = img.copy()
            frame.putalpha(img.getchannel("A").point(lambda v, a=a: int(v * a)))
            frame.save(os.path.join(tex_dir, f"{name}{sfx}.png"))
            write(os.path.join(RP, f"assets/{NS}/models/item/fx_{name}{sfx}.json"),
                  json.dumps(plane_model(f"{name}{sfx}"), indent=1))
            write(os.path.join(RP, f"assets/{NS}/items/fx_{name}{sfx}.json"),
                  json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/fx_{name}{sfx}"}}, indent=2))
        img.save(os.path.join(prev_dir, f"{name}.png"))


# ---------------------------------------------------------------- 데이터팩
f, rot = sf.f, sf.rot
VX, Y, Z = sf.VX, sf.Y, sf.Z
BILL_V = 'billboard:"vertical",'                               # 세로로 서서 보는 사람 쪽을 향한다 (가시, 벼락)
BILL_C = 'billboard:"center",'                                 # 언제나 보는 사람을 정면으로 향한다 (구슬, 폭발, 불꽃)
TINY = (0.01, 0.01, 1)
TINY_FLAT = (0.01, 1, 0.01)


def summon(pos, kind, model, scale, left=None, right=None, extra="", trans=(0, 0, 0)):
    return ("summon minecraft:item_display %s {Tags:[\"staffs_fx\",\"tfx_%s\",\"tfx_new\"],"
            "brightness:{sky:15,block:15},view_range:2f,%s"
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s\"}},"
            "transformation:{left_rotation:%s,right_rotation:%s,translation:[%s],scale:[%s]}}"
            % (pos, kind, extra, NS, model, rot(left), rot(right), ",".join(f(t) for t in trans),
               ",".join(f(s) for s in scale)))


def merge(interp=None, scale=None, left=None, model=None, right=None, trans=None):
    return wf.merge(interp, scale, left, model, right, trans).replace("\"swords:fx_", f"\"{NS}:fx_")


NEW = "@e[type=minecraft:item_display,tag=tfx_new]"
UNTAG = f"tag {NEW} remove tfx_new"
# 새로 띄운 판을 지금 실행 방향(수평만 / 위아래까지)으로 돌린다
FACE = f"execute rotated ~ 0 as {NEW} positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1\n" + UNTAG
FACE3 = f"execute as {NEW} positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1\n" + UNTAG
TIP = "execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run "    # 지팡이 끝 (눈앞 조금 오른쪽 아래)
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"


def dust(r, g, b, s=1.2):
    return "minecraft:dust{color:[%sf,%sf,%sf],scale:%sf}" % (r, g, b, s)


D_ARC, D_FIRE, D_ICE, D_VOLT = dust(0.5, 0.78, 1.0), dust(1.0, 0.5, 0.1), dust(0.7, 0.92, 1.0), dust(1.0, 0.9, 0.3)


def fade(name, a, b, k):
    return [(a, merge(model=f"{name}_1")), (b, merge(model=f"{name}_2")), (k, "kill @s")]


def blink(name, steps, k):
    """깜빡임: (틱, 단계) 목록. 단계 0 = 진하게, 1, 2 = 옅게."""
    return [(t, merge(model=name + ("" if s == 0 else f"_{s}"))) for t, s in steps] + [(k, "kill @s")]


ANIM = {
    # 시전 마법진: 지팡이 끝에서 펼쳐지며 돌다 사라진다
    **{f"rune_{e}": [(1, merge(2, scale=(1.5, 1.5, 1))), (3, merge(6, left=(80, Z)))] + fade(f"rune_{e}", 6, 8, 10)
       for e in "afilncs"},
    # 날아가는 구슬 자취: 매 틱 새로 생겨 작아지며 사라진다 (이어 보면 꼬리 달린 구슬)
    "trail_a": [(1, merge(4, scale=(0.2, 0.2, 1)))] + fade("orb_a", 2, 3, 5),
    "trail_f": [(1, merge(5, scale=(0.3, 0.3, 1)))] + fade("orb_f", 3, 4, 6),
    "pop_a": [(1, merge(1, scale=(2.4, 2.4, 1)))] + fade("orb_a", 2, 3, 4),
    "pop_f": [(1, merge(1, scale=(3.6, 3.6, 1)))] + fade("orb_f", 2, 3, 5),
    "burst": [(1, merge(2, scale=(2.4, 2.4, 1), left=(30, Z)))] + fade("burst", 3, 5, 7),
    # 화염구 폭발: 불꽃 덩이가 부풀고, 바닥에 불꽃 고리가 퍼진다
    "boom": [(1, merge(3, scale=(5, 5, 1), left=(40, Z)))] + fade("boom", 5, 7, 10),
    "fring": [(1, merge(4, scale=(6.5, 1, 6.5), left=(30, Y)))] + fade("fring", 8, 11, 14),
    # 얼음 창: 매 틱 창이 새로 찍히고 바로 옅어진다 (잔상)
    "spear": fade("spear", 1, 2, 3),
    "shard": [(1, merge(2, scale=(2.2, 2.2, 1), left=(25, Z)))] + fade("shard", 3, 5, 7),
    # 빙결: 바닥 결계가 펼쳐져 천천히 돌고, 3틱 뒤 얼음 가시가 솟았다가 3초 뒤 가라앉는다
    "frost": [(1, merge(4, scale=(7.5, 1, 7.5), left=(40, Y))), (5, merge(20, left=(80, Y))), (25, merge(20, left=(120, Y))),
              (45, merge(15, left=(150, Y)))] + fade("frost", 52, 57, 62),
    "spike_r": [(3, merge(3, scale=(1.3, 2.2, 1), trans=(0, 1.05, 0))), (54, merge(4, scale=(1.3, 0.01, 1), trans=(0, 0, 0)))]
    + fade("icespike", 56, 58, 60),
    "spike_c": [(3, merge(3, scale=(2.4, 3.8, 1), trans=(0, 1.8, 0))), (54, merge(4, scale=(2.4, 0.01, 1), trans=(0, 0, 0)))]
    + fade("icespike", 56, 58, 60),
    # 번개 줄기: 길이는 띄울 때 정하고, 깜빡이며 사라진다
    "zap": blink("zap", [(2, 1), (3, 0), (4, 2)], 5),
    # 천둥벼락: 하늘에서 벼락이 깜빡이며 내리꽂히고 바닥이 그을린다
    "thunder": blink("thunder", [(2, 1), (3, 0), (4, 2), (5, 1), (6, 2)], 7),
    "scorch": [(1, merge(3, scale=(6, 1, 6)))] + fade("scorch", 12, 18, 24),
    "spark": [(1, merge(2, scale=(2.6, 2.6, 1), left=(45, Z)))] + fade("spark", 2, 4, 6),
    # 천둥벼락 표시: 바닥 마법진이 펼쳐져 돌다가 벼락이 끝나면 사라진다
    "storm": [(1, merge(4, scale=(6.5, 1, 6.5), left=(60, Y))), (5, merge(8, left=(150, Y))), (13, merge(8, left=(240, Y))),
              (21, merge(8, left=(330, Y)))] + fade("rune_l", 24, 27, 30),
    # ---- 마법 수련 (엘프)
    # 점멸: 떠난 자리·도착한 자리 바닥에 작은 숲 마법진이 번쩍 펴졌다 사라진다. 잎사귀가 흩날린다
    "blinkring": [(1, merge(3, scale=(2.6, 1, 2.6), left=(60, Y)))] + fade("rune_n", 5, 7, 9),
    "leafpop": [(1, merge(4, scale=(1.1, 1.1, 1), left=(70, Z), trans=(0, 0.5, 0)))] + fade("leaf", 5, 7, 9),
    # 덩굴 속박: 바닥 마법진이 3초 동안 천천히 돌고, 가시덩굴이 솟았다가 가라앉는다
    "bind": [(1, merge(4, scale=(7, 1, 7), left=(40, Y))), (5, merge(20, left=(100, Y))), (25, merge(20, left=(160, Y))),
             (45, merge(15, left=(200, Y)))] + fade("rune_n", 52, 57, 62),
    "thorn_r": [(2, merge(3, scale=(1.4, 2.4, 1), trans=(0, 1.15, 0))), (54, merge(4, scale=(1.4, 0.01, 1), trans=(0, 0, 0)))]
    + fade("thorn", 56, 58, 60),
    "thorn_c": [(2, merge(3, scale=(2.2, 3.6, 1), trans=(0, 1.75, 0))), (54, merge(4, scale=(2.2, 0.01, 1), trans=(0, 0, 0)))]
    + fade("thorn", 56, 58, 60),
    # 별빛 화살: 매 틱 새로 찍혀 작아지며 사라지는 자취 / 맞으면 번쩍
    "trail_s": [(1, merge(4, scale=(0.15, 0.15, 1)))] + fade("star", 2, 3, 5),
    "pop_s": [(1, merge(1, scale=(2.2, 2.2, 1), left=(30, Z)))] + fade("star", 2, 3, 4),
    # 숲의 심판: 큰 마법진이 1.5초 동안 돌며 커지고, 마지막에 빛기둥
    "grove": [(1, merge(6, scale=(12, 1, 12), left=(60, Y))), (7, merge(10, left=(150, Y))), (17, merge(10, left=(240, Y))),
              (27, merge(6, scale=(13.5, 1, 13.5), left=(330, Y)))] + fade("rune_n", 34, 38, 42),
    "beam": [(1, merge(3, scale=(5, 18, 1), trans=(0, 9, 0)))] + fade("beam", 6, 9, 12),
    # ---- 성좌 지팡이
    # 유성: 하늘 높이(앞쪽 위)에서 띄워 9틱 동안 노린 자리로 미끄러져 내려온다. 닿는 순간 사라지고 폭발이 대신한다
    "meteor": [(1, merge(9, trans=(0, 2.6, 0)))] + [(10, "kill @s")],
    "meteor_s": [(1, merge(7, trans=(0, 1.7, 0)))] + [(8, "kill @s")],
    # 떨어질 자리 표시: 작은 성좌 마법진이 펴져 돌다 사라진다
    "mmark": [(1, merge(3, scale=(3.4, 1, 3.4), left=(60, Y))), (4, merge(6, left=(170, Y)))] + fade("rune_c", 9, 11, 13),
    "nova": [(1, merge(3, scale=(6, 6, 1), left=(30, Z)))] + fade("nova", 4, 6, 8),
    "nova_s": [(1, merge(3, scale=(3.8, 3.8, 1), left=(30, Z)))] + fade("nova", 4, 6, 8),
    "cring": [(1, merge(5, scale=(8, 1, 8), left=(40, Y)))] + fade("cring", 7, 10, 13),
    "cring_s": [(1, merge(5, scale=(5, 1, 5), left=(40, Y)))] + fade("cring", 7, 10, 13),
    # 유성우: 바닥 큰 성좌 마법진이 2초 동안 돌다 사라진다
    "shower": [(1, merge(5, scale=(10.5, 1, 10.5), left=(60, Y))), (6, merge(10, left=(150, Y))), (16, merge(10, left=(240, Y))),
               (26, merge(10, left=(330, Y))), (36, merge(8, left=(420, Y)))] + fade("rune_c", 44, 47, 50),
    # 별똥 (때리기): 머리 위에서 작은 별이 떨어져 번쩍
    "mfall": [(1, merge(4, trans=(0, 0, 0)))] + fade("star_c", 5, 6, 7),
    "mpop": [(1, merge(2, scale=(1.9, 1.9, 1), left=(30, Z)))] + fade("star_c", 3, 4, 5),
    # ---- 지원 마법 (엘프, 햇빛 금색)
    # 치유의 잎: 날아가는 금빛 씨앗 자취 / 맞은 사람 머리 위 치유 십자와 발밑 꽃 고리
    "seed_t": [(1, merge(4, scale=(0.15, 0.15, 1)))] + fade("seed", 2, 3, 5),
    "hpop": [(1, merge(3, scale=(1.1, 1.1, 1), trans=(0, 0.5, 0)))] + fade("hcross", 8, 10, 12),
    "hring": [(1, merge(5, scale=(3, 1, 3), left=(60, Y)))] + fade("sring", 5, 7, 9),
    # 보호의 결계: 5초 동안 천천히 도는 금빛 마법진, 1초마다 꽃 고리가 솟아오른다
    "ward": [(1, merge(4, scale=(8.5, 1, 8.5), left=(40, Y)))]
    + [(5 + 20 * k, merge(20, left=(40 + 60 * (k + 1), Y))) for k in range(4)] + fade("rune_s", 90, 93, 96),
    "wpulse": [(1, merge(12, scale=(8, 1, 8), trans=(0, 1.6, 0)))] + fade("sring", 8, 11, 14),
    # 바람의 축복: 발밑에서 바람 줄기가 휘돌며 퍼져 올라간다
    "wind": [(1, merge(4, scale=(3.4, 1, 3.4), left=(150, Y))), (5, merge(10, left=(330, Y), trans=(0, 1.4, 0)))]
    + fade("wind", 10, 12, 15),
    "wind_big": [(1, merge(5, scale=(16, 1, 16), left=(150, Y))), (6, merge(10, left=(330, Y)))] + fade("wind", 11, 13, 16),
    # 오의 · 생명의 나무: 큰 금빛 마법진 + 4초 동안 서 있는 빛기둥, 마지막에 꽃이 핀다
    "tree": [(1, merge(6, scale=(14, 1, 14), left=(60, Y)))]
    + [(7 + 20 * k, merge(20, left=(60 + 80 * (k + 1), Y))) for k in range(4)] + fade("rune_s", 86, 89, 92),
    "sbeam": [(1, merge(6, scale=(4, 16, 1), trans=(0, 8, 0)))] + fade("sbeam", 82, 86, 90),
    "tpulse": [(1, merge(10, scale=(13, 1, 13), trans=(0, 0.8, 0)))] + fade("sring", 6, 8, 11),
    "bloom": [(1, merge(4, scale=(7, 7, 1), left=(40, Z)))] + fade("bloom", 6, 8, 11),
}

# 덩굴 속박 가시 자리: 가운데에서 (각도, 거리)
THORNS = [(a + 20, 2.1 if i % 2 == 0 else 1.4) for i, a in enumerate(range(0, 360, 60))]

# 빙결 가시 자리: 가운데에서 (각도, 거리)
SPIKES = [(a, 2.3 if i % 2 == 0 else 1.6) for i, a in enumerate(range(0, 360, 45))]


def cast(e, extra):
    """시전: 지팡이 끝 마법진 (보는 방향, 위아래까지) + 소리 + 입자."""
    return [f"# 시전 ({e}): 지팡이 끝에 마법진",
            TIP + summon("~ ~ ~", f"rune_{e}", f"rune_{e}", TINY, right=VX),
            FACE3] + extra


def zap_lines():
    """번개 줄기 (매크로): 지금 자리에서 (x, y, z) 까지. l = 거리, h = 거리 / 2.
    가로 판 한 장 + 세로 판 한 장을 엇갈려 어느 쪽에서 봐도 보인다."""
    tpl = summon("~ ~ ~", "zap", "zap", (0.7, 1, 9), trans=(0, 0, 9))
    tpl2 = summon("~ ~ ~", "zap", "zap", (1, 0.7, 9), right=(90, Z), trans=(0, 0, 9))
    fix = lambda s: "$" + s.replace("scale:[0.7f,1f,9f]", "scale:[0.7f,1f,$(l)f]").replace(
        "scale:[1f,0.7f,9f]", "scale:[1f,0.7f,$(l)f]").replace("translation:[0f,0f,9f]", "translation:[0f,0f,$(h)f]")
    return ["# 번개 줄기: function staffs:zap {x:..,y:..,z:..,l:..,h:..} (지금 자리 -> x y z)",
            fix(tpl), fix(tpl2),
            f"$execute as {NEW} positioned as @s run tp @s ~ ~ ~ facing $(x) $(y) $(z)",
            UNTAG,
            "particle minecraft:electric_spark ~ ~ ~ 0.15 0.15 0.15 0.3 6"]


D_LEAF = dust(0.45, 0.9, 0.5)
D_COSMO, D_GOLD = dust(0.72, 0.6, 1.0), dust(1.0, 0.85, 0.5)
D_SUN = dust(1.0, 0.86, 0.4)


FUNCS = {
    # ---- 견습 지팡이: 마법탄
    "cast_a": cast("a", [SND % ("entity.illusioner.cast_spell", 0.6, 1.6), SND % ("block.amethyst_block.chime", 1, 1.4),
                         TIP + f"particle {D_ARC} ~ ~ ~ 0.15 0.15 0.15 0 8"]),
    "bolt_trail": ["# 마법탄이 날아가는 중 (매 틱, 구슬 자리)",
                   summon("~ ~ ~", "trail_a", "orb_a", (0.9, 0.9, 1), right=VX, extra=BILL_C), UNTAG,
                   f"particle {D_ARC} ~ ~ ~ 0.08 0.08 0.08 0 3",
                   "particle minecraft:end_rod ~ ~ ~ 0.05 0.05 0.05 0.01 1"],
    "bolt_hit": ["# 마법탄 맞음 / 벽에 부딪힘: 빛 터짐 + 충격 별",
                 summon("~ ~ ~", "pop_a", "orb_a", (0.5, 0.5, 1), right=VX, extra=BILL_C),
                 summon("~ ~ ~", "burst", "burst", (0.4, 0.4, 1), right=VX, extra=BILL_C), UNTAG,
                 SND % ("entity.shulker_bullet.hit", 0.8, 1.5), SND % ("block.amethyst_block.break", 0.8, 1.6),
                 f"particle {D_ARC} ~ ~ ~ 0.3 0.3 0.3 0 14",
                 "particle minecraft:end_rod ~ ~ ~ 0.1 0.1 0.1 0.12 8"],
    # ---- 화염 지팡이: 화염구
    "cast_f": cast("f", [SND % ("entity.blaze.shoot", 0.8, 1.0), SND % ("item.firecharge.use", 0.6, 0.8),
                         TIP + "particle minecraft:flame ~ ~ ~ 0.15 0.15 0.15 0.02 10"]),
    "fire_trail": ["# 화염구가 날아가는 중 (매 틱)",
                   summon("~ ~ ~", "trail_f", "orb_f", (1.4, 1.4, 1), right=VX, extra=BILL_C), UNTAG,
                   "particle minecraft:flame ~ ~ ~ 0.15 0.15 0.15 0.02 6",
                   "particle minecraft:smoke ~ ~ ~ 0.1 0.1 0.1 0.01 3"],
    "fire_boom": ["# 화염구 폭발: 번쩍 + 불꽃 덩이 + 바닥 불꽃 고리",
                  summon("~ ~ ~", "pop_f", "orb_f", (0.5, 0.5, 1), right=VX, extra=BILL_C),
                  summon("~ ~ ~", "boom", "boom", (0.6, 0.6, 1), right=VX, extra=BILL_C),
                  summon("~ ~-0.4 ~", "fring", "fring", TINY_FLAT), UNTAG,
                  SND % ("entity.generic.explode", 0.9, 1.3), SND % ("item.firecharge.use", 1, 0.6),
                  "particle minecraft:explosion ~ ~ ~ 0.6 0.4 0.6 0 3",
                  "particle minecraft:flame ~ ~ ~ 0.3 0.3 0.3 0.2 40",
                  "particle minecraft:lava ~ ~ ~ 0.5 0.3 0.5 0 8",
                  "particle minecraft:large_smoke ~ ~0.5 ~ 0.8 0.4 0.8 0.03 20"],
    # ---- 서리 지팡이: 얼음 창, 빙결
    "cast_i": cast("i", [SND % ("block.glass.break", 0.5, 1.8), SND % ("entity.player.hurt_freeze", 0.6, 1.4),
                         TIP + "particle minecraft:snowflake ~ ~ ~ 0.15 0.15 0.15 0.02 10"]),
    "lance_trail": ["# 얼음 창이 날아가는 중 (매 틱, 날아가는 방향으로 누운 창 두 장)",
                    summon("~ ~ ~", "spear", "spear", (0.55, 1, 2.4)),
                    summon("~ ~ ~", "spear", "spear", (1, 0.55, 2.4), right=(90, Z)),
                    FACE3,
                    "particle minecraft:snowflake ~ ~ ~ 0.1 0.1 0.1 0.01 3",
                    f"particle {D_ICE} ~ ~ ~ 0.1 0.1 0.1 0 2"],
    "lance_hit": ["# 얼음 창에 꿰뚫림 / 벽에 부딪힘: 얼음 조각이 튄다",
                  summon("~ ~1 ~", "shard", "shard", (0.4, 0.4, 1), right=VX, extra=BILL_C), UNTAG,
                  SND % ("block.glass.break", 0.8, 1.3),
                  "particle minecraft:snowflake ~ ~1 ~ 0.3 0.4 0.3 0.08 14",
                  "particle minecraft:block{block_state:\"minecraft:ice\"} ~ ~1 ~ 0.3 0.4 0.3 0 16"],
    "glacier": ["# 빙결: 바닥 눈꽃 결계 + 둘레에 얼음 가시 여덟 개 + 가운데 큰 가시 (3틱 뒤 솟는다)",
                summon("~ ~0.06 ~", "frost", "frost", TINY_FLAT)]
    + [f"execute rotated {a} 0 run " + summon(f"^ ^ ^{r}", "spike_r", "icespike", (1.3, 0.01, 1), right=VX, extra=BILL_V)
       for a, r in SPIKES]
    + [summon("~ ~ ~", "spike_c", "icespike", (2.4, 0.01, 1), right=VX, extra=BILL_V), UNTAG,
       SND % ("block.glass.break", 1, 0.7), SND % ("block.powder_snow.place", 1, 0.6), SND % ("entity.player.hurt_freeze", 1, 0.8),
       "particle minecraft:snowflake ~ ~0.3 ~ 2.5 0.2 2.5 0.02 60",
       "particle minecraft:cloud ~ ~0.2 ~ 2 0.1 2 0.03 20",
       "particle minecraft:block{block_state:\"minecraft:packed_ice\"} ~ ~0.5 ~ 2 0.4 2 0 50"],
    "frozen": ["# 얼어붙은 대상 (0.5초마다)",
               "particle minecraft:snowflake ~ ~1 ~ 0.3 0.5 0.3 0.01 6",
               f"particle {D_ICE} ~ ~1 ~ 0.3 0.5 0.3 0 4"],
    # ---- 뇌전 지팡이: 연쇄 번개, 천둥벼락, 감전
    "cast_l": cast("l", [SND % ("block.respawn_anchor.charge", 0.6, 1.8), SND % ("entity.lightning_bolt.impact", 0.4, 1.8),
                         TIP + "particle minecraft:electric_spark ~ ~ ~ 0.2 0.2 0.2 0.1 12"]),
    "zap": zap_lines(),
    "zap_hit": ["# 번개에 맞음: 전기 불꽃",
                summon("~ ~1 ~", "spark", "spark", (0.4, 0.4, 1), right=VX, extra=BILL_C), UNTAG,
                SND % ("entity.lightning_bolt.impact", 0.5, 1.6), SND % ("block.beacon.deactivate", 0.4, 2),
                "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.5 0.3 0.3 14",
                f"particle {D_VOLT} ~ ~1 ~ 0.3 0.5 0.3 0 8"],
    "storm": ["# 천둥벼락 표시: 노린 자리 바닥에 번개 마법진",
              summon("~ ~0.08 ~", "storm", "rune_l", TINY_FLAT), UNTAG,
              SND % ("block.respawn_anchor.charge", 1, 0.8), SND % ("entity.evoker.prepare_attack", 0.6, 1.6),
              "particle minecraft:electric_spark ~ ~0.3 ~ 2 0.1 2 0.1 30"],
    "strike": ["# 벼락 한 번: 하늘에서 내리꽂는 벼락 + 그을린 바닥 + 전기 불꽃",
               summon("~ ~ ~", "thunder", "thunder", (2.2, 16, 1), right=VX, extra=BILL_V, trans=(0, 8, 0)),
               summon("~ ~0.07 ~", "scorch", "scorch", (1, 1, 1)),
               summon("~ ~0.6 ~", "spark", "spark", (0.6, 0.6, 1), right=VX, extra=BILL_C), UNTAG,
               SND % ("entity.lightning_bolt.thunder", 0.7, 1.3), SND % ("entity.lightning_bolt.impact", 1, 1),
               "particle minecraft:electric_spark ~ ~0.5 ~ 1.5 0.6 1.5 0.4 50",
               f"particle {D_VOLT} ~ ~0.5 ~ 1.5 0.4 1.5 0 20",
               "particle minecraft:large_smoke ~ ~0.3 ~ 1 0.2 1 0.02 10"],
    # ---- 마법 수련 (엘프): 점멸, 덩굴 속박, 별빛 화살비, 숲의 심판
    "cast_n": cast("n", [SND % ("block.azalea_leaves.break", 1, 1.2), SND % ("block.amethyst_block.chime", 0.8, 1.8),
                         TIP + f"particle {D_LEAF} ~ ~ ~ 0.15 0.15 0.15 0 8"]),
    "blink": ["# 점멸: 떠난 자리 / 도착한 자리 (같은 그림)",
              summon("~ ~0.06 ~", "blinkring", "rune_n", TINY_FLAT),
              summon("~ ~ ~", "leafpop", "leaf", (0.4, 0.4, 1), right=VX, extra=BILL_C), UNTAG,
              SND % ("entity.enderman.teleport", 0.6, 1.6), SND % ("block.azalea_leaves.break", 1, 1.4),
              f"particle {D_LEAF} ~ ~1 ~ 0.3 0.6 0.3 0 20",
              "particle minecraft:end_rod ~ ~1 ~ 0.2 0.5 0.2 0.04 6"],
    "blink_trail": ["# 점멸 자취 (지나간 길에 0.5칸마다)",
                    f"particle {D_LEAF} ~ ~1 ~ 0.1 0.3 0.1 0 2"],
    "bind": ["# 덩굴 속박: 노린 자리 바닥 숲 마법진 + 둘레 가시덩굴 여섯 개 + 가운데 큰 덩굴",
             summon("~ ~0.07 ~", "bind", "rune_n", TINY_FLAT)]
    + [f"execute rotated {a} 0 run " + summon(f"^ ^ ^{r_}", "thorn_r", "thorn", (1.4, 0.01, 1), right=VX, extra=BILL_V)
       for a, r_ in THORNS]
    + [summon("~ ~ ~", "thorn_c", "thorn", (2.2, 0.01, 1), right=VX, extra=BILL_V), UNTAG,
       SND % ("block.big_dripleaf.tilt_down", 1, 0.6), SND % ("block.azalea.break", 1, 0.7),
       SND % ("block.sweet_berry_bush.place", 1, 0.8),
       f"particle {D_LEAF} ~ ~0.4 ~ 2.2 0.3 2.2 0 50",
       "particle minecraft:block{block_state:\"minecraft:moss_block\"} ~ ~0.3 ~ 1.8 0.2 1.8 0 40"],
    "bound": ["# 덩굴에 묶인 대상 (0.5초마다)",
              f"particle {D_LEAF} ~ ~0.6 ~ 0.3 0.4 0.3 0 5",
              "particle minecraft:block{block_state:\"minecraft:moss_block\"} ~ ~0.2 ~ 0.3 0.1 0.3 0 3"],
    "star_trail": ["# 별빛 화살이 날아가는 중 (매 틱)",
                   summon("~ ~ ~", "trail_s", "star", (0.7, 0.7, 1), right=VX, extra=BILL_C), UNTAG,
                   "particle minecraft:end_rod ~ ~ ~ 0.04 0.04 0.04 0.01 1"],
    "star_hit": ["# 별빛 화살 맞음 / 벽에 부딪힘",
                 summon("~ ~ ~", "pop_s", "star", (0.4, 0.4, 1), right=VX, extra=BILL_C),
                 summon("~ ~ ~", "leafpop", "leaf", (0.3, 0.3, 1), right=VX, extra=BILL_C), UNTAG,
                 SND % ("block.amethyst_block.break", 0.7, 1.9), SND % ("entity.shulker_bullet.hit", 0.5, 1.8),
                 f"particle {D_LEAF} ~ ~ ~ 0.25 0.25 0.25 0 10",
                 "particle minecraft:end_rod ~ ~ ~ 0.1 0.1 0.1 0.1 6"],
    "grove": ["# 숲의 심판: 발밑에 큰 숲 마법진",
              summon("~ ~0.08 ~", "grove", "rune_n", TINY_FLAT), UNTAG,
              SND % ("block.beacon.power_select", 1, 1.4), SND % ("block.azalea_leaves.break", 1, 0.6),
              SND % ("entity.evoker.prepare_summon", 0.6, 1.6),
              f"particle {D_LEAF} ~ ~0.3 ~ 4 0.2 4 0 80"],
    "grove_pull": ["# 숲의 심판: 끌어당기는 동안 (0.25초마다)",
                   f"particle {D_LEAF} ~ ~0.5 ~ 4.5 0.4 4.5 0 30",
                   "particle minecraft:end_rod ~ ~0.5 ~ 3 0.3 3 0.02 6"],
    "grove_end": ["# 숲의 심판 마지막: 하늘로 솟는 빛기둥 + 사방으로 흩날리는 잎",
                  summon("~ ~ ~", "beam", "beam", (5, 0.01, 1), right=VX, extra=BILL_V),
                  summon("~ ~1 ~", "pop_s", "star", (1, 1, 1), right=VX, extra=BILL_C), UNTAG,
                  SND % ("entity.generic.explode", 0.6, 1.6), SND % ("block.beacon.activate", 1, 1.6),
                  SND % ("block.amethyst_cluster.break", 1, 0.8),
                  f"particle {D_LEAF} ~ ~1 ~ 4 1 4 0.1 120",
                  "particle minecraft:end_rod ~ ~3 ~ 0.6 3 0.6 0.05 50",
                  "particle minecraft:totem_of_undying ~ ~1 ~ 3 1 3 0.3 40"],
    # ---- 성좌 지팡이 (전설): 별똥, 유성, 유성우
    "cast_c": cast("c", [SND % ("block.amethyst_block.chime", 1, 1.2), SND % ("block.beacon.power_select", 0.5, 1.8),
                         TIP + "particle minecraft:end_rod ~ ~ ~ 0.15 0.15 0.15 0.02 8",
                         TIP + f"particle {D_COSMO} ~ ~ ~ 0.2 0.2 0.2 0 8"]),
    "meteor": ["# 유성: 노린 자리 앞쪽 하늘에서 비스듬히 떨어진다 (10틱 뒤 닿는다). 바닥에 떨어질 자리 표시",
               summon("~ ~ ~", "meteor", "meteor", (2.4, 5.5, 1), left=(29, (1, 0, 0)), right=VX, trans=(0, 15, 7)), FACE,
               summon("~ ~0.07 ~", "mmark", "rune_c", TINY_FLAT), UNTAG,
               SND % ("item.trident.riptide_3", 0.6, 0.7), SND % ("entity.phantom.swoop", 0.8, 0.6),
               "particle minecraft:end_rod ~ ~0.3 ~ 1.2 0.1 1.2 0.02 12"],
    "meteor_s": ["# 유성우의 작은 유성 한 개 (8틱 뒤 닿는다)",
                 summon("~ ~ ~", "meteor_s", "meteor", (1.6, 3.6, 1), left=(26, (1, 0, 0)), right=VX, trans=(0, 12, 5)), FACE,
                 SND % ("entity.phantom.swoop", 0.5, 1.0)],
    "meteor_hit": ["# 유성 떨어짐: 별빛 폭발 + 바닥에 퍼지는 별 고리",
                   summon("~ ~1 ~", "nova", "nova", (0.6, 0.6, 1), right=VX, extra=BILL_C),
                   summon("~ ~0.08 ~", "cring", "cring", TINY_FLAT), UNTAG,
                   SND % ("entity.generic.explode", 0.8, 1.3), SND % ("block.amethyst_cluster.break", 1, 0.7),
                   SND % ("entity.firework_rocket.blast", 1, 0.8),
                   "particle minecraft:end_rod ~ ~0.6 ~ 1.6 0.5 1.6 0.15 50",
                   f"particle {D_COSMO} ~ ~0.5 ~ 1.8 0.4 1.8 0 40",
                   f"particle {D_GOLD} ~ ~0.5 ~ 1.2 0.4 1.2 0 20",
                   "particle minecraft:explosion ~ ~0.5 ~ 0.4 0.2 0.4 0 2"],
    "meteor_hit_s": ["# 유성우 한 개 떨어짐",
                     summon("~ ~0.8 ~", "nova_s", "nova", (0.5, 0.5, 1), right=VX, extra=BILL_C),
                     summon("~ ~0.09 ~", "cring_s", "cring", TINY_FLAT), UNTAG,
                     SND % ("entity.firework_rocket.blast", 0.8, 1.1), SND % ("block.amethyst_block.break", 1, 0.8),
                     "particle minecraft:end_rod ~ ~0.5 ~ 1 0.4 1 0.12 24",
                     f"particle {D_COSMO} ~ ~0.4 ~ 1.2 0.3 1.2 0 20"],
    "shower": ["# 유성우: 노린 자리 바닥에 큰 성좌 마법진",
               summon("~ ~0.08 ~", "shower", "rune_c", TINY_FLAT), UNTAG,
               SND % ("block.beacon.activate", 1, 1.4), SND % ("block.amethyst_block.resonate", 1, 0.8),
               SND % ("entity.evoker.prepare_summon", 0.6, 1.4),
               "particle minecraft:end_rod ~ ~6 ~ 4 1 4 0.02 40",
               f"particle {D_COSMO} ~ ~0.3 ~ 4 0.2 4 0 60"],
    "mfall": ["# 별똥 (때리기): 맞은 적 머리 위에서 작은 별이 떨어진다",
              summon("~ ~1.2 ~", "mfall", "star_c", (0.9, 0.9, 1), right=VX, extra=BILL_V, trans=(0, 4, 0)),
              UNTAG, SND % ("block.amethyst_block.chime", 1, 1.6)],
    "mpop": ["# 별똥이 닿음",
             summon("~ ~1 ~", "mpop", "star_c", (0.5, 0.5, 1), right=VX, extra=BILL_C), UNTAG,
             SND % ("entity.shulker_bullet.hit", 0.6, 1.6),
             "particle minecraft:end_rod ~ ~1 ~ 0.2 0.3 0.2 0.08 8",
             f"particle {D_COSMO} ~ ~1 ~ 0.3 0.4 0.3 0 8"],
    # ---- 지원 마법 (엘프): 치유의 잎, 보호의 결계, 바람의 축복, 생명의 나무
    "cast_s": cast("s", [SND % ("block.amethyst_block.chime", 0.8, 1.5), SND % ("block.flowering_azalea.place", 1, 1.2),
                         TIP + f"particle {D_SUN} ~ ~ ~ 0.15 0.15 0.15 0 8"]),
    "seed_trail": ["# 치유의 잎: 금빛 씨앗이 날아가는 길",
                   summon("~ ~ ~", "seed_t", "seed", (0.6, 0.6, 1), right=VX, extra=BILL_C), UNTAG,
                   f"particle {D_SUN} ~ ~ ~ 0.05 0.05 0.05 0 2"],
    "heal_hit": ["# 치유받음: 머리 위 치유 십자 + 발밑 꽃 고리 + 하트",
                 summon("~ ~2 ~", "hpop", "hcross", (0.3, 0.3, 1), right=VX, extra=BILL_C),
                 summon("~ ~0.06 ~", "hring", "sring", TINY_FLAT), UNTAG,
                 SND % ("block.amethyst_block.chime", 1, 1.8), SND % ("entity.player.levelup", 0.4, 1.9),
                 "particle minecraft:heart ~ ~1.8 ~ 0.4 0.3 0.4 0 3",
                 "particle minecraft:happy_villager ~ ~1 ~ 0.4 0.6 0.4 0 10",
                 f"particle {D_SUN} ~ ~1 ~ 0.4 0.6 0.4 0 10"],
    "ward": ["# 보호의 결계: 노린 자리 바닥에 금빛 마법진 (5초)",
             summon("~ ~0.07 ~", "ward", "rune_s", TINY_FLAT), UNTAG,
             SND % ("block.beacon.activate", 1, 1.6), SND % ("block.amethyst_block.resonate", 1, 1.2),
             f"particle {D_SUN} ~ ~0.3 ~ 3 0.2 3 0 50"],
    "ward_pulse": ["# 보호의 결계: 1초마다 꽃 고리가 솟는다",
                   summon("~ ~0.1 ~", "wpulse", "sring", TINY_FLAT), UNTAG,
                   SND % ("block.amethyst_block.chime", 0.6, 1.4),
                   "particle minecraft:happy_villager ~ ~0.8 ~ 3 0.6 3 0 12",
                   f"particle {D_SUN} ~ ~0.6 ~ 3 0.5 3 0 16"],
    "bless": ["# 바람의 축복: 시전자 발밑에서 큰 바람 줄기",
              summon("~ ~0.1 ~", "wind_big", "wind", TINY_FLAT), UNTAG,
              SND % ("entity.breeze.wind_burst", 1, 1.2), SND % ("block.amethyst_block.chime", 0.8, 1.6),
              "particle minecraft:cloud ~ ~0.3 ~ 3 0.2 3 0.05 40",
              f"particle {D_SUN} ~ ~0.5 ~ 3 0.4 3 0 30"],
    "bless_on": ["# 바람의 축복을 받은 사람",
                 summon("~ ~0.1 ~", "wind", "wind", TINY_FLAT), UNTAG,
                 "particle minecraft:cloud ~ ~0.2 ~ 0.4 0.1 0.4 0.03 8",
                 f"particle {D_SUN} ~ ~1 ~ 0.3 0.6 0.3 0 8"],
    "tree": ["# 생명의 나무: 발밑 큰 금빛 마법진 + 하늘로 솟는 빛기둥 (4초)",
             summon("~ ~0.08 ~", "tree", "rune_s", TINY_FLAT),
             summon("~ ~ ~", "sbeam", "sbeam", (4, 0.01, 1), right=VX, extra=BILL_V), UNTAG,
             SND % ("block.beacon.power_select", 1, 1.2), SND % ("block.flowering_azalea.place", 1, 0.6),
             SND % ("entity.evoker.prepare_summon", 0.6, 1.8),
             f"particle {D_SUN} ~ ~0.3 ~ 4 0.2 4 0 80"],
    "tree_pulse": ["# 생명의 나무: 0.5초마다 꽃 고리와 하트",
                   summon("~ ~0.1 ~", "tpulse", "sring", TINY_FLAT), UNTAG,
                   SND % ("block.amethyst_block.chime", 0.6, 1.2),
                   "particle minecraft:heart ~ ~1.5 ~ 4 0.6 4 0 4",
                   "particle minecraft:happy_villager ~ ~1 ~ 4.5 1 4.5 0 20",
                   "particle minecraft:end_rod ~ ~3 ~ 0.4 2.5 0.4 0.03 8"],
    "tree_end": ["# 생명의 나무 마지막: 빛기둥 위로 꽃이 핀다",
                 summon("~ ~1.4 ~", "bloom", "bloom", (0.6, 0.6, 1), right=VX, extra=BILL_C), UNTAG,
                 SND % ("block.beacon.activate", 1, 1.8), SND % ("entity.player.levelup", 0.8, 1.4),
                 "particle minecraft:totem_of_undying ~ ~1 ~ 3 1 3 0.3 50",
                 f"particle {D_SUN} ~ ~1 ~ 4 1 4 0.1 80"],
    "cleanse": ["# 생명의 나무: @s 의 나쁜 효과를 지운다"]
    + [f"effect clear @s minecraft:{e}" for e in ['poison', 'wither', 'slowness', 'weakness', 'blindness', 'nausea', 'hunger', 'mining_fatigue', 'darkness', 'levitation', 'bad_omen']],
}


def build_datapack():
    if os.path.isdir(DP):
        shutil.rmtree(DP)
    write(os.path.join(DP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "지팡이 세트 스킬 이펙트 (staffs)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    fn = os.path.join(DP, f"data/{NS}/function")
    write(os.path.join(DP, "data/minecraft/tags/function/load.json"), json.dumps({"values": [f"{NS}:load"]}, indent=2))
    write(os.path.join(DP, "data/minecraft/tags/function/tick.json"), json.dumps({"values": [f"{NS}:tick"]}, indent=2))
    write(os.path.join(fn, "load.mcfunction"), "scoreboard objectives add staffs_age dummy")
    write(os.path.join(fn, "tick.mcfunction"),
          f"execute as @e[type=minecraft:item_display,tag=staffs_fx] run function {NS}:fx/age")
    age = ["scoreboard players add @s staffs_age 1"]
    for kind in ANIM:
        age.append(f"execute if entity @s[tag=tfx_{kind}] run function {NS}:fx/{kind}")
    age.append("kill @s[scores={staffs_age=100..}]")
    write(os.path.join(fn, "fx/age.mcfunction"), "\n".join(age))
    for kind, steps in ANIM.items():
        write(os.path.join(fn, f"fx/{kind}.mcfunction"),
              "\n".join(f"execute if score @s staffs_age matches {a} run {cmd}" for a, cmd in steps))
    for name, lines in FUNCS.items():
        write(os.path.join(fn, f"{name}.mcfunction"), "\n".join(lines))
    write(os.path.join(fn, "clear.mcfunction"), "kill @e[type=minecraft:item_display,tag=staffs_fx]")


def main():
    staff_set.main()
    build_resources()
    build_datapack()
    import hud                                          # 핫바 오른쪽 쿨타임 칸 (글꼴 staffs:hud)
    hud.build_set("staffs", RP)
    sf.zipdir(RP, os.path.join(OUT, "지팡이세트_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "지팡이세트_이펙트_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
