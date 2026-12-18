"""무술(주먹) 스킬 이펙트 생성: python3 custom-items/tools/fist_fx.py

검 세트(swords_fx.py)와 같은 방식: 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워
커지고 / 돌고 / 움직이고 / 흐려지며 사라지게 한다. 색은 모두 하얀색 기(오라).
엔티티 태그(fist_fx, ffx_*)와 점수판(fist_age)은 따로 써서 벚꽃 검, 검 세트 이펙트와 서로 건드리지 않는다.

결과 (custom-items/fist/):
  resourcepack/                     이펙트 텍스처와 모델 (fist:fx_*)
  주먹_리소스팩.zip
  datapack/                         이펙트 데이터팩 (function fist:*)
  주먹_이펙트_데이터팩.zip
  fx_preview/                       이펙트 그림 미리보기

이펙트 (그림: 쓰는 곳)
  aura0~2 : 몸을 감싸고 타오르는 하얀 불꽃 (세 장을 2틱마다 번갈아 끼워 일렁임) - 모든 기술 (항상 보는 사람 쪽)
  haze    : 오라 뒤에 깔리는 은은한 빛무리
  kiring  : 발밑에서 돌며 퍼지는 기(氣) 고리
  flash   : 맞는 순간 하얗게 번쩍이는 섬광
  impact  : 만화 같은 충격 별                      - 연타 강타, 돌진 정권, 백열권 마무리
  shock   : 퍼져 나가는 충격파 고리                - 강타, 음속 원뿔(돌진 정권, 백열권), 진각 바닥, 백열권 난타
  streak  : 앞으로 뻗는 속도선                      - 돌진 정권, 백열권 마무리
  rise    : 아래에서 위로 올려치는 초승달           - 어퍼컷 (두 겹)
  pillar  : 솟아오르는 빛기둥                       - 어퍼컷, 진각
  quake   : 바닥에 갈라지는 금 + 충격 고리          - 진각
  fist    : 주먹 모양 (앞에서 본 주먹)              - 백열권 난타
  over_*  : 보라색 섬광 / 충격 별 / 충격파 고리     - 극복의 힘(realm.sk) 3배 피해가 들어갈 때 (function fist:over)
"""

import json
import math
import os
import random
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sakura_fx as sf  # noqa: E402  (glow, ring_line, crescent, plane_model, zipdir)
import swords_fx as wf  # noqa: E402  (paint, lens, rhombus, outline 같은 그리기 도구)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "fist")
RP = os.path.join(OUT, "resourcepack")
DP = os.path.join(OUT, "datapack")
NS = "fist"
S, C = sf.S, sf.C
FADES = sf.FADES

AURA = ((140, 160, 196), (226, 234, 248), (255, 255, 255))     # 바깥 빛(옅은 푸른 회색), 중간, 가운데 심
DEEP = ((112, 128, 162), (206, 216, 236), (255, 255, 255))
VIOLET = ((112, 30, 188), (186, 104, 255), (246, 228, 255))    # 극복의 힘: 짙은 보라 빛, 밝은 보라, 연한 심
paint = wf.paint


# ---------------------------------------------------------------- 그림
def flame(d, x, base, h, w, lean=0.0, steps=40):
    """아래가 둥글고 위로 가늘게 타오르는 불꽃 한 가닥."""
    left, right = [], []
    for i in range(steps + 1):
        v = i / steps                                          # 0 = 아래, 1 = 끝
        half = w * (math.sin(math.pi * min(1, v * 1.25 + 0.05)) ** 0.6) * (1 - v) ** 0.5
        cx = x + lean * v * v * h
        y = base - h * v
        left.append((cx - half, y))
        right.append((cx + half, y))
    d.polygon(left + right[::-1], fill=255)


def mul_alpha(img, mask):
    """알파에 다른 그레이 마스크(0~255)를 곱한다."""
    out = img.copy()
    a = np.asarray(img.getchannel("A"), dtype=np.uint16) * np.asarray(mask, dtype=np.uint16) // 255
    out.putalpha(Image.fromarray(a.astype(np.uint8), "L"))
    return out


def tex_aura(seed, pal=AURA, sparks=True):
    """몸을 감싸는 오라 한 장면. 씨앗(seed)마다 불꽃 높이와 휘어짐이 달라서, 세 장을 번갈아 끼우면 일렁인다.
    가운데(몸 자리)는 비우고 양옆에서 가늘고 긴 불꽃이 위로 넘실댄다. 아래가 진하고 끝으로 갈수록 옅다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(seed)
    base = S * 0.98
    n = 19
    for k in range(n):
        u = k / (n - 1)                                        # 0 = 왼쪽 끝, 1 = 오른쪽 끝
        side = abs(u - 0.5) * 2                                # 가장자리일수록 1
        if side < 0.32:                                        # 몸 앞은 비운다
            continue
        x = S * (0.08 + 0.84 * u) + rnd.uniform(-8, 8)
        h = S * (0.3 + 0.6 * side ** 0.6) * rnd.uniform(0.7, 1.08)
        w = S * rnd.uniform(0.02, 0.034)
        lean = (u - 0.5) * -0.5 + rnd.uniform(-0.12, 0.12)
        flame(d, x, base, h, w, lean)
    for _ in range(26 if sparks else 0):                       # 위로 튀는 작은 불씨 (보라 오라는 없음)
        x, y = rnd.uniform(0.08, 0.92) * S, rnd.uniform(0.03, 0.6) * S
        if 0.33 * S < x < 0.67 * S and y > 0.25 * S:
            continue
        wf.rhombus(d, x, y, rnd.uniform(4, 10), -math.pi / 2, thin=0.45)
    sf.GLOW, sf.MID, sf.CORE = pal
    img = sf.glow(m, glow_r=16, mid_r=3, core_shrink=9, glow_a=1.0)
    grad = Image.linear_gradient("L").resize((S, S)).point(lambda v: int(255 * (0.4 + 0.6 * (v / 255) ** 0.8)))
    return mul_alpha(img, grad)


def tex_haze(pal=AURA):
    """오라 뒤에 깔리는 은은한 하얀 빛무리 (세로로 긴 타원, 가장자리로 갈수록 사라짐)."""
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((S * 0.18, S * 0.08, S * 0.82, S * 1.05), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(40))
    img = Image.new("RGBA", (S, S), pal[1] + (0,))
    img.putalpha(m.point(lambda v: int(v * 0.55)))
    core = Image.new("L", (S, S), 0)
    ImageDraw.Draw(core).ellipse((S * 0.33, S * 0.35, S * 0.67, S * 1.0), fill=255)
    core = core.filter(ImageFilter.GaussianBlur(45))
    hot = Image.new("RGBA", (S, S), pal[2] + (0,))
    hot.putalpha(core.point(lambda v: int(v * 0.35)))
    img.alpha_composite(hot)
    return img


def tex_kiring(pal=AURA):
    """발밑의 기(氣) 고리: 굵은 고리 + 바깥 가는 고리 + 바깥을 향한 작은 수정 여덟 개 + 안쪽 눈금."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.4, 9)
    sf.ring_line(d, C, C, S * 0.46, 3)
    for k in range(8):
        a = 2 * math.pi * k / 8
        wf.rhombus(d, C + S * 0.46 * math.cos(a), C + S * 0.46 * math.sin(a), S * 0.035, a, thin=0.5)
    for k in range(24):
        a = 2 * math.pi * k / 24
        r0, r1 = S * 0.31, S * (0.35 if k % 3 == 0 else 0.33)
        d.line((C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)), fill=255, width=4)
    return paint(m, pal, glow_r=10, mid_r=3, core_shrink=3)


def tex_flash(pal=AURA):
    """맞는 순간의 섬광: 가운데가 하얗게 터지고 바깥으로 색이 사라지는 원."""
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.sqrt((xx - C) ** 2 + (yy - C) ** 2) / (S * 0.5)
    a = np.clip(1 - r, 0, 1) ** 1.6
    w = np.clip(1 - r / 0.45, 0, 1) ** 1.2                        # 하얀 심
    rgb = np.zeros((S, S, 3))
    for i in range(3):
        rgb[..., i] = pal[1][i] * (1 - w) + pal[2][i] * w
    arr = np.dstack([rgb, a * 255]).astype("uint8")
    return Image.fromarray(arr, "RGBA")


def tex_shock(pal=AURA):
    """퍼져 나가는 충격파 고리: 선명한 굵은 고리 + 안쪽에 옅은 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.45, 12)
    sf.ring_line(d, C, C, S * 0.38, 3)
    return paint(m, pal, glow_r=10, mid_r=3, core_shrink=5, glow_a=0.9)


def tex_pillar():
    """빛기둥: 아래가 넓고 위로 가늘어지는 기둥 + 안쪽 세로 줄무늬, 위로 갈수록 사라짐."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    d.polygon([(C - S * 0.2, S), (C - S * 0.08, 0), (C + S * 0.08, 0), (C + S * 0.2, S)], fill=150)
    for k, dx in enumerate((-0.11, -0.04, 0.03, 0.1)):
        d.line((C + S * dx * 1.2, S, C + S * dx * 0.5, S * 0.05), fill=255, width=6 if k in (1, 2) else 4)
    sf.GLOW, sf.MID, sf.CORE = AURA
    img = sf.glow(m, glow_r=14, mid_r=4, core_shrink=5, glow_a=0.9)
    grad = Image.linear_gradient("L").resize((S, S)).point(lambda v: int(255 * (v / 255) ** 0.9))
    return mul_alpha(img, grad)


def tex_impact(pal=AURA):
    """충격 별: 가운데 큰 원 + 길고 짧은 뾰족한 살 열두 개 + 바깥 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    for k in range(12):
        a = 2 * math.pi * k / 12 + (0.13 if k % 2 else 0)
        r1 = S * (0.47 if k % 2 == 0 else 0.33)
        w = 0.11 if k % 2 == 0 else 0.15
        d.polygon([(C + S * 0.1 * math.cos(a - w * 2), C + S * 0.1 * math.sin(a - w * 2)),
                   (C + r1 * math.cos(a), C + r1 * math.sin(a)),
                   (C + S * 0.1 * math.cos(a + w * 2), C + S * 0.1 * math.sin(a + w * 2))], fill=255)
    d.ellipse((C - S * 0.12, C - S * 0.12, C + S * 0.12, C + S * 0.12), fill=255)
    sf.ring_line(d, C, C, S * 0.27, 6)
    return paint(m, pal, glow_r=12, mid_r=3, core_shrink=5)


def tex_over_crack():
    """극복의 힘: 가운데에서 사방으로 번개처럼 꺾이며 뻗는 굵은 금 여덟 갈래 (뒤에서 크게 터진다)."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(5)
    for k in range(8):
        a = 2 * math.pi * k / 8 + rnd.uniform(-0.2, 0.2)
        r, x, y, w = S * 0.08, C + S * 0.08 * math.cos(a), C + S * 0.08 * math.sin(a), 22
        while r < S * 0.44:
            r = min(r + rnd.uniform(30, 52), S * 0.44)
            a2 = a + rnd.uniform(-0.3, 0.3) * (1 - r / (S * 0.5))
            nx, ny = C + r * math.cos(a2), C + r * math.sin(a2)
            d.line((x, y, nx, ny), fill=255, width=max(4, int(w)))
            x, y, w = nx, ny, w * 0.72
    d.ellipse((C - S * 0.1, C - S * 0.1, C + S * 0.1, C + S * 0.1), fill=255)
    return paint(m, VIOLET, glow_r=14, mid_r=4, core_shrink=5)


def tex_streak():
    """속도선: 길고 가는 선 여러 줄. 세로로 길게 그려서, 바닥과 나란히 눕히면 앞(돌진 방향)으로 뻗는다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(7)
    for k in range(9):
        x = C + (k - 4) * S * 0.07 + rnd.uniform(-6, 6)
        L = S * (0.9 - abs(k - 4) * 0.08) * rnd.uniform(0.85, 1)
        y0 = C - L / 2 + rnd.uniform(-20, 20)
        wf.lens(d, x, y0, x, y0 + L, S * (0.045 - abs(k - 4) * 0.006), seed=k, steps=40)
    return paint(m, AURA, glow_r=8, mid_r=3, core_shrink=3)


def tex_rise():
    """어퍼컷: 아래에서 위로 쓸어 올리는 두꺼운 초승달 + 안쪽 가는 호 + 위로 튀는 불씨."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.crescent(d, C + S * 0.05, C, S * 0.36, 100, 160, S * 0.15)
    sf.crescent(d, C + S * 0.05, C, S * 0.25, 115, 130, S * 0.045)
    rnd = random.Random(2)
    for _ in range(10):
        x, y = C + rnd.uniform(-0.1, 0.35) * S, rnd.uniform(0.05, 0.3) * S
        wf.rhombus(d, x, y, rnd.uniform(7, 13), -math.pi / 2, thin=0.4)
    return paint(m, AURA, glow_r=12, mid_r=4, core_shrink=5)


def tex_quake():
    """진각: 가운데에서 사방으로 갈라지는 금 + 두 겹 충격 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(11)
    for k in range(9):
        a = 2 * math.pi * k / 9 + rnd.uniform(-0.15, 0.15)
        r, x, y = 0, C, C
        w = 16
        while r < S * 0.46:                                    # 지그재그로 뻗는 금 (가다가 한 번 갈라짐)
            r += rnd.uniform(18, 34)
            a += rnd.uniform(-0.25, 0.25)
            nx, ny = C + r * math.cos(a), C + r * math.sin(a)
            d.line((x, y, nx, ny), fill=255, width=max(3, int(w)))
            if rnd.random() < 0.15:
                b = a + rnd.choice((-0.6, 0.6))
                d.line((nx, ny, nx + 40 * math.cos(b), ny + 40 * math.sin(b)), fill=255, width=5)
            x, y, w = nx, ny, w * 0.9
    sf.ring_line(d, C, C, S * 0.47, 8)
    sf.ring_line(d, C, C, S * 0.3, 4)
    d.ellipse((C - S * 0.07, C - S * 0.07, C + S * 0.07, C + S * 0.07), fill=255)
    return paint(m, DEEP, glow_r=12, mid_r=3, core_shrink=5)


def tex_fist():
    """앞에서 본 주먹: 손가락 네 마디가 둥글게 나란하고, 아래에 엄지가 가로지른다. 안은 반투명하게 채운다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    body = sf.new_mask()
    ImageDraw.Draw(body).rounded_rectangle((S * 0.15, S * 0.17, S * 0.85, S * 0.82), radius=S * 0.12, fill=255)
    w = 10
    for k in range(4):                                         # 손가락 마디
        x0 = S * (0.18 + 0.165 * k)
        d.rounded_rectangle((x0, S * 0.2, x0 + S * 0.16, S * 0.52), radius=S * 0.07, outline=255, width=w)
        d.line((x0 + S * 0.05, S * 0.27, x0 + S * 0.11, S * 0.27), fill=255, width=7)     # 마디 위 하이라이트
    d.rounded_rectangle((S * 0.2, S * 0.5, S * 0.68, S * 0.66), radius=S * 0.07, outline=255, width=w)   # 엄지
    d.rounded_rectangle((S * 0.15, S * 0.17, S * 0.85, S * 0.82), radius=S * 0.12, outline=255, width=w + 2)  # 주먹 테
    sf.GLOW, sf.MID, sf.CORE = AURA
    return sf.glow(m, glow_r=10, mid_r=3, core_shrink=3, fill=(AURA[1], 0.38, body))


TEXTURES = {"aura0": lambda: tex_aura(4), "aura1": lambda: tex_aura(9), "aura2": lambda: tex_aura(17),
            "haze": tex_haze, "kiring": tex_kiring, "impact": tex_impact, "flash": tex_flash, "shock": tex_shock,
            "streak": tex_streak, "rise": tex_rise, "pillar": tex_pillar, "quake": tex_quake, "fist": tex_fist,
            "over_flash": lambda: tex_flash(VIOLET), "over_impact": lambda: tex_impact(VIOLET),
            "over_shock": lambda: tex_shock(VIOLET), "over_crack": tex_over_crack,
            "over_aura0": lambda: tex_aura(4, VIOLET, sparks=False), "over_aura1": lambda: tex_aura(9, VIOLET, sparks=False),
            "over_aura2": lambda: tex_aura(17, VIOLET, sparks=False), "over_haze": lambda: tex_haze(VIOLET),
            "over_kiring": lambda: tex_kiring(VIOLET)}


# ---------------------------------------------------------------- 리소스팩
write = sf.write


def plane_model(tex):
    m = sf.plane_model(tex)
    m["textures"] = {"0": f"{NS}:item/fx/{tex}", "particle": f"{NS}:item/fx/{tex}"}
    return m


def build_resources():
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    write(os.path.join(RP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "무술(주먹) 스킬 이펙트",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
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
    over_preview(prev_dir)


def over_preview(prev_dir, W=256):
    """극복의 힘 그림 미리보기: 임팩트 네 장 + 겹친 임팩트 / 오라 세 장 + 빛무리 + 고리 + 겹친 오라"""
    def load(n, size):
        return Image.open(os.path.join(prev_dir, f"{n}.png")).convert("RGBA").resize(size, Image.LANCZOS)
    out = Image.new("RGBA", (W * 5, W * 2), (30, 32, 40, 255))
    for i, n in enumerate(("over_flash", "over_impact", "over_crack", "over_shock")):
        out.alpha_composite(load(n, (W, W)), (i * W, 0))
    for n, sc in (("over_crack", 1.0), ("over_flash", 0.8), ("over_impact", 0.75), ("over_shock", 0.95)):
        im = load(n, (int(W * sc), int(W * sc)))
        out.alpha_composite(im, (4 * W + (W - im.width) // 2, (W - im.height) // 2))
    for i, n in enumerate(("over_aura0", "over_aura1", "over_aura2", "over_haze")):
        out.alpha_composite(load(n, (W, W)), (i * W, W))
    comb = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ring = load("over_kiring", (W, W // 3))
    comb.alpha_composite(ring, (0, W - ring.height))
    for n in ("over_haze", "over_aura1"):
        comb.alpha_composite(load(n, (W, W)))
    out.alpha_composite(comb, (4 * W, W))
    out.save(os.path.join(prev_dir, "over_preview.png"))


# ---------------------------------------------------------------- 데이터팩
f, rot = sf.f, sf.rot
VX, Y, Z = sf.VX, sf.Y, sf.Z
BILL = 'billboard:"vertical",'                                 # 항상 보는 사람 쪽을 향한다 (오라)


def summon(pos, kind, model, scale, left=None, right=None, extra="", trans=(0, 0, 0)):
    return ("summon minecraft:item_display %s {Tags:[\"fist_fx\",\"ffx_%s\",\"ffx_new\"],"
            "brightness:{sky:15,block:15},view_range:2f,%s"
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s\"}},"
            "transformation:{left_rotation:%s,right_rotation:%s,translation:[%s],scale:[%s]}}"
            % (pos, kind, extra, NS, model, rot(left), rot(right), ",".join(f(t) for t in trans),
               ",".join(f(s) for s in scale)))


def merge(interp=None, scale=None, left=None, model=None, right=None, trans=None):
    return wf.merge(interp, scale, left, model, right, trans).replace("\"swords:fx_", f"\"{NS}:fx_")


FACE = ("execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s "
        "run tp @s ~ ~ ~ facing ^ ^ ^1\ntag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new")
NEAR = "execute rotated as @s rotated ~ 0 "
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"
P_DUST = "minecraft:dust{color:[0.94f,0.96f,1.0f],scale:1.4f}"
FWD = "execute rotated ~ 0 run "                               # 플레이어 앞쪽 기준 (위아래 시선은 무시)


def fade(name, a, b, k):
    return [(a, merge(model=f"{name}_1")), (b, merge(model=f"{name}_2")), (k, "kill @s")]


def flicker(t0, t_end, f1, f2, pre=""):
    """오라 불꽃: 2틱마다 aura0 -> aura1 -> aura2 그림을 번갈아 끼워 일렁이게 하고, f1 / f2 틱부터는 옅은 그림으로."""
    out = []
    for i, t in enumerate(range(t0, t_end, 2)):
        sfx = "" if t < f1 else "_1" if t < f2 else "_2"
        out.append((t, merge(model=f"{pre}aura{(i + 1) % 3}{sfx}")))
    return out + [(t_end, "kill @s")]


def grow(delay, interp, scale, name, f1, f2, k, trans=None, left=None):
    """delay 틱 뒤에 (아주 작은 크기에서) interp 틱 동안 scale 까지 커지고, f1 / f2 에 옅어져 k 에 사라진다."""
    return [(1 + delay, merge(interp, scale=scale, trans=trans, left=left))] + fade(name, f1, f2, k)


ANIM = {
    # ---- 오라 (세 겹: 일렁이는 불꽃 + 뒤에 깔리는 빛무리 + 발밑 기 고리)
    # 불꽃: 발밑에서 솟아오르듯 세로로 커지고(바닥은 그대로), 2틱마다 그림이 바뀌며 일렁이다 사라진다
    "aura": [(1, merge(3, scale=(2.6, 3.2, 1), trans=(0, 1.55, 0)))] + flicker(3, 15, 9, 12),
    "haze": [(1, merge(3, scale=(2.4, 3.0, 1), trans=(0, 1.45, 0)))] + fade("haze", 9, 12, 15),
    "kiring": [(1, merge(3, scale=(3.2, 1, 3.2), left=(60, Y))), (4, merge(8, left=(150, Y)))] + fade("kiring", 8, 11, 14),
    # 백열권 동안 계속 타오르는 큰 오라 (크기가 숨 쉬듯 커졌다 작아졌다)
    "aura_long": [(1, merge(3, scale=(3, 3.6, 1), trans=(0, 1.75, 0))), (10, merge(3, scale=(3.2, 3.4, 1))),
                  (16, merge(3, scale=(3, 3.6, 1))), (22, merge(3, scale=(3.2, 3.4, 1)))] + flicker(3, 35, 28, 31),
    "haze_long": [(1, merge(3, scale=(2.8, 3.4, 1), trans=(0, 1.65, 0)))] + fade("haze", 29, 32, 35),
    "kiring_long": [(1, merge(3, scale=(3.6, 1, 3.6), left=(60, Y))), (4, merge(8, left=(150, Y))),
                    (12, merge(8, left=(240, Y))), (20, merge(8, left=(330, Y)))] + fade("kiring", 28, 31, 34),
    # ---- 타격 (섬광 + 충격 별 + 퍼지는 충격파 고리)
    "flash": [(1, merge(1, scale=(1.8, 1.8, 1)))] + fade("flash", 2, 3, 4),
    "flash_big": [(1, merge(1, scale=(3.2, 3.2, 1)))] + fade("flash", 2, 3, 5),
    "impact": [(1, merge(2, scale=(2.6, 2.6, 1), left=(20, Z)))] + fade("impact", 4, 6, 8),
    "impact_big": [(1, merge(2, scale=(4.6, 4.6, 1), left=(25, Z)))] + fade("impact", 5, 7, 9),
    "shock": grow(0, 4, (3.6, 3.6, 1), "shock", 3, 5, 7),
    "shock_s": grow(0, 3, (1.8, 1.8, 1), "shock", 2, 4, 5),
    # 돌진 정권 / 백열권 마무리: 앞으로 고리 세 개가 1틱씩 늦게 터지는 음속 원뿔
    "cone1": grow(0, 3, (2.4, 2.4, 1), "shock", 3, 5, 7),
    "cone2": grow(1, 3, (3.2, 3.2, 1), "shock", 4, 6, 8),
    "cone3": grow(2, 3, (4.2, 4.2, 1), "shock", 5, 7, 9),
    # 진각: 바닥에 퍼지는 충격파 두 겹 (두 번째는 3틱 늦게)
    "shock_g": grow(0, 4, (12, 1, 12), "shock", 3, 5, 7),
    "shock_g2": grow(3, 4, (9, 1, 9), "shock", 6, 8, 10),
    "streak": [(1, merge(2, scale=(1.4, 1, 5)))] + fade("streak", 4, 6, 8),
    # 어퍼컷: 초승달이 커지면서 위로 솟구치고, 2틱 뒤 조금 작은 초승달이 한 번 더 / 빛기둥이 솟는다
    "rise": [(1, merge(3, scale=(3.4, 3.4, 1), trans=(0, 1.6, 0)))] + fade("rise", 4, 6, 8),
    "rise2": grow(2, 3, (2.6, 2.6, 1), "rise", 6, 8, 10, trans=(0, 1.3, 0)),
    "pillar": [(1, merge(3, scale=(1.5, 5.5, 1), trans=(0, 2.75, 0)))] + fade("pillar", 5, 7, 9),
    "quake": [(1, merge(4, scale=(10, 1, 10), left=(20, Y)))] + fade("quake", 10, 14, 18),
    # 백열권 주먹: 작게 나타나 커지며 앞으로 날아가고 금방 사라진다
    "fist": [(1, merge(2, scale=(1.1, 1.1, 1), trans=(0, 0, 0.9)))] + fade("fist", 3, 4, 5),
    # 극복의 힘: 보라 섬광 -> 충격 별이 돌며 커짐 -> 뒤에서 번개 금이 크게 터짐 -> 고리가 퍼짐
    "over_flash": [(1, merge(1, scale=(2.4, 2.4, 1)))] + fade("over_flash", 2, 3, 5),
    "over_impact": [(1, merge(2, scale=(2.8, 2.8, 1), left=(30, Z)))] + fade("over_impact", 4, 6, 8),
    "over_crack": [(1, merge(2, scale=(3.6, 3.6, 1)))] + fade("over_crack", 5, 7, 9),
    "over_shock": grow(1, 4, (4.2, 4.2, 1), "over_shock", 4, 6, 8),
    # 극복의 힘이 켜질 때 몸에서 확 타오르는 보라 오라 (약 1.5초, 크기가 한 번 숨 쉬듯 출렁)
    "over_aura": [(1, merge(3, scale=(3.0, 3.7, 1), trans=(0, 1.8, 0))), (10, merge(4, scale=(3.3, 3.4, 1))),
                  (16, merge(4, scale=(3.0, 3.7, 1)))] + flicker(3, 30, 22, 26, "over_"),
    "over_haze": [(1, merge(3, scale=(2.9, 3.5, 1), trans=(0, 1.7, 0)))] + fade("over_haze", 23, 26, 30),
    "over_kiring": [(1, merge(3, scale=(3.8, 1, 3.8), left=(60, Y))), (4, merge(8, left=(150, Y))),
                    (12, merge(8, left=(240, Y))), (20, merge(8, left=(330, Y)))] + fade("over_kiring", 22, 25, 28),
}

TINY = (0.01, 0.01, 1)
TINY_FLAT = (0.01, 1, 0.01)

# 백열권 주먹이 나타나는 자리 (플레이어 앞, 좌우 x, 높이 y, 앞 z)
BARRAGE_SPOTS = [(-0.5, 1.5, 1.4), (0.45, 1.1, 1.5), (0, 1.7, 1.3), (-0.35, 0.9, 1.6), (0.55, 1.6, 1.35), (0.1, 1.2, 1.7)]


def loc(x, y, z):
    return "^%s ^%s ^%s" % tuple(f(v)[:-1] for v in (x, y, z))


def barrage_hit():
    lines = ["# 백열권 한 번 (2틱마다): 앞쪽 여기저기에 주먹 두 개가 날아가고, 그 자리에 작은 충격파",
             "execute store result score #r fist_age run random value 0..5"]
    for i, (x, y, z) in enumerate(BARRAGE_SPOTS):
        j = (i + 3) % len(BARRAGE_SPOTS)
        x2, y2, z2 = BARRAGE_SPOTS[j]
        pre = f"execute if score #r fist_age matches {i} rotated ~ 0 run "
        for (a, b, c) in ((x, y, z), (x2 * 0.8, y2, z2 + 0.2)):
            lines.append(pre + summon(loc(a, b, c), "fist", "fist", (0.35, 0.35, 1), left=((i * 37) % 40 - 20, Z), right=VX))
        lines.append(pre + summon(loc(x, y, z + 0.5), "shock_s", "shock", TINY, right=VX))
    lines += [FACE,
              SND % ("entity.player.attack.strong", 0.7, 1.5),
              SND % ("entity.player.attack.knockback", 0.5, 1.8),
              FWD + f"particle {P_DUST} ^ ^1.3 ^1.8 0.5 0.4 0.3 0 6",
              FWD + "particle minecraft:crit ^ ^1.3 ^2 0.4 0.4 0.3 0.3 4"]
    return lines


def aura_layers(long=False):
    """오라 세 겹 (플레이어 자리, 보는 사람 쪽을 향함)."""
    k = "_long" if long else ""
    return [
        summon("~ ~ ~", "haze" + k, "haze", (1.5, 0.5, 1), right=VX, extra=BILL, trans=(0, 0.25, 0)),
        summon("~ ~ ~", "aura" + k, "aura0", (1.8 if long else 1.6, 0.4, 1), right=VX, extra=BILL, trans=(0, 0.2, 0)),
        summon("~ ~0.05 ~", "kiring" + k, "kiring", (0.5, 1, 0.5)),
    ]


def cone(dist0=1.4):
    """앞으로 음속 원뿔 (고리 세 개)."""
    return [FWD + summon(f"^ ^1.2 ^{dist0 + 0.8 * i:.1f}", f"cone{i + 1}", "shock", TINY, right=VX) for i in range(3)]


FUNCS = {
    "aura": ["# 기술을 쓸 때 몸을 감싸는 하얀 오라 (일렁이는 불꽃 + 빛무리 + 발밑 기 고리)"] + aura_layers() + [
        f"particle {P_DUST} ~ ~1 ~ 0.4 0.6 0.4 0 20",
        "particle minecraft:firework ~ ~1 ~ 0.4 0.6 0.4 0.1 12",
        "particle minecraft:end_rod ~ ~0.2 ~ 0.4 0.1 0.4 0.05 20",
        SND % ("block.beacon.power_select", 0.5, 1.8),
    ],
    "tap": [
        "# 맨손으로 보통 때릴 때: 맞은 자리에 하얀 불티 조금",
        f"particle {P_DUST} ~ ~1.1 ~ 0.2 0.3 0.2 0 4",
    ],
    "strike": [
        "# 연타 강타 (3번째 주먹): 맞은 대상 앞, 가슴 높이에 섬광 + 충격 별 + 퍼지는 고리",
        NEAR + "run " + summon("^ ^1.1 ^-0.65", "flash", "flash", (0.3, 0.3, 1), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.6", "impact", "impact", (0.4, 0.4, 1), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.55", "shock", "shock", TINY, right=VX),
        FACE,
        SND % ("entity.player.attack.knockback", 1, 0.8),
        SND % ("entity.generic.explode", 0.25, 1.8),
        f"particle {P_DUST} ~ ~1.1 ~ 0.3 0.4 0.3 0 14",
        "particle minecraft:firework ~ ~1.1 ~ 0.3 0.4 0.3 0.2 8",
    ],
    "dash": [
        "# 돌진 정권 출발: 오라 + 앞으로 속도선",
        "function fist:aura",
        FWD + summon("^ ^1.2 ^1.5", "streak", "streak", (0.5, 1, 1.5)),
        FWD + summon("^ ^1.2 ^1.5", "streak", "streak", (0.5, 1, 1.5), right=(90, Z)),
        FACE,
        SND % ("entity.breeze.wind_burst", 0.8, 1.4),
    ],
    "dash_hit": [
        "# 돌진 정권 꽂힘: 섬광 + 큰 충격 별 + 앞으로 터지는 음속 원뿔 + 속도선",
        FWD + summon("^ ^1.2 ^1.3", "flash_big", "flash", (0.5, 0.5, 1), right=VX),
        FWD + summon("^ ^1.2 ^1.4", "impact_big", "impact", (0.6, 0.6, 1), right=VX),
    ] + cone(1.6) + [
        FWD + summon("^ ^1.2 ^2.6", "streak", "streak", (0.6, 1, 2)),
        FACE,
        SND % ("entity.player.attack.knockback", 1.2, 0.6),
        SND % ("entity.generic.explode", 0.5, 1.5),
        FWD + f"particle {P_DUST} ^ ^1.2 ^1.8 0.6 0.5 0.6 0 25",
        FWD + "particle minecraft:sonic_boom ^ ^1.2 ^1.6 0 0 0 0 1",
    ],
    "upper": [
        "# 어퍼컷: 오라 + 아래에서 위로 솟구치는 초승달 두 겹 + 앞에 빛기둥 + 섬광",
        "function fist:aura",
        FWD + summon("^ ^0.4 ^1.2", "rise", "rise", (0.8, 0.8, 1), right=VX),
        FWD + summon("^ ^0.5 ^1.3", "rise2", "rise", TINY, left=(25, Z), right=VX),
        FWD + summon("^ ^ ^1.7", "pillar", "pillar", (0.6, 0.2, 1), right=VX, extra=BILL, trans=(0, 0.1, 0)),
        FWD + summon("^ ^1.1 ^1.3", "flash", "flash", (0.3, 0.3, 1), right=VX),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 1.4),
        SND % ("entity.player.attack.knockback", 1, 0.9),
        SND % ("entity.breeze.wind_burst", 0.6, 1.8),
        FWD + f"particle {P_DUST} ^ ^1 ^1.4 0.4 0.8 0.4 0 18",
        FWD + "particle minecraft:firework ^ ^1.5 ^1.4 0.3 0.8 0.3 0.3 10",
        FWD + "particle minecraft:end_rod ^ ^0.5 ^1.6 0.2 0.1 0.2 0.25 8",
    ],
    "slam_start": [
        "# 진각 시작 (공중): 오라 + 내려꽂는 하얀 꼬리",
        "function fist:aura",
        "particle minecraft:end_rod ~ ~1 ~ 0.3 0.6 0.3 0.1 30",
    ],
    "slam_trail": [
        "# 진각으로 떨어지는 중 (매 틱)",
        f"particle {P_DUST} ~ ~1 ~ 0.2 0.5 0.2 0 6",
        "particle minecraft:end_rod ~ ~1 ~ 0.2 0.4 0.2 0 6",
    ],
    "slam": [
        "# 진각 착지: 갈라지는 바닥 + 충격파 두 겹 + 빛기둥 + 오라 + 튀는 돌 조각",
        summon("~ ~0.06 ~", "quake", "quake", (1.5, 1, 1.5)),
        summon("~ ~0.1 ~", "shock_g", "shock", TINY_FLAT),
        summon("~ ~0.12 ~", "shock_g2", "shock", TINY_FLAT),
        summon("~ ~ ~", "pillar", "pillar", (0.8, 0.2, 1), right=VX, extra=BILL, trans=(0, 0.1, 0)),
        "function fist:aura",
        SND % ("entity.generic.explode", 1, 0.7),
        SND % ("entity.warden.attack_impact", 1, 0.8),
        SND % ("block.deepslate.break", 1, 0.6),
        "particle minecraft:explosion ~ ~0.3 ~ 1.5 0.1 1.5 0 4",
        f"particle {P_DUST} ~ ~0.3 ~ 2.5 0.2 2.5 0 50",
        "particle minecraft:large_smoke ~ ~0.2 ~ 2 0.1 2 0.05 25",
        "particle minecraft:block{block_state:\"minecraft:deepslate\"} ~ ~0.2 ~ 2 0.2 2 0.5 80",
    ],
    "barrage_start": ["# 오의 백열권 시작: 오래 타오르는 큰 오라 (세 겹)"] + aura_layers(long=True) + [
        f"particle {P_DUST} ~ ~1 ~ 0.5 0.8 0.5 0 30",
        "particle minecraft:firework ~ ~1 ~ 0.5 0.8 0.5 0.2 20",
        SND % ("block.beacon.activate", 0.8, 1.6),
        SND % ("entity.warden.sonic_charge", 0.6, 1.6),
    ],
    "barrage_hit": barrage_hit(),
    "over_on": [
        "# 극복의 힘이 켜질 때 (realm.sk, 체력이 30% 이하로 떨어진 순간): 몸에서 보라 오라가 확 타오른다",
        "# execute as <플레이어> at @s run function fist:over_on",
        summon("~ ~ ~", "over_haze", "over_haze", (1.5, 0.5, 1), right=VX, extra=BILL, trans=(0, 0.25, 0)),
        summon("~ ~ ~", "over_aura", "over_aura0", (1.8, 0.4, 1), right=VX, extra=BILL, trans=(0, 0.2, 0)),
        summon("~ ~0.05 ~", "over_kiring", "over_kiring", (0.5, 1, 0.5)),
        "tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new",
        "particle minecraft:dust{color:[0.72f,0.35f,1.0f],scale:1.6f} ~ ~1 ~ 0.5 0.9 0.5 0 40",
        "particle minecraft:reverse_portal ~ ~1 ~ 0.4 0.8 0.4 0.3 40",
        "particle minecraft:dragon_breath{power:1.0f} ~ ~0.3 ~ 0.6 0.1 0.6 0.02 20",
        SND % ("entity.warden.heartbeat", 1.2, 0.9),
        SND % ("block.beacon.activate", 0.7, 0.7),
        SND % ("entity.wither.ambient", 0.35, 1.6),
    ],
    "over_tick": [
        "# 극복의 힘이 켜져 있는 동안 (realm.sk 가 0.25초마다): 몸을 따라 피어오르는 보라 기운",
        "particle minecraft:dust_color_transition{from_color:[0.78f,0.42f,1.0f],to_color:[0.32f,0.06f,0.55f],scale:1.3f} ~ ~0.9 ~ 0.28 0.55 0.28 0 4",
        "particle minecraft:witch ~ ~1.2 ~ 0.3 0.5 0.3 0 1",
        "particle minecraft:reverse_portal ~ ~0.1 ~ 0.25 0.05 0.25 0.02 2",
    ],
    "over": [
        "# 극복의 힘 (realm.sk): 3배 피해가 들어갈 때 맞은 대상 앞, 가슴 높이에 보라색 임팩트",
        "# execute as <때린 플레이어> at <맞은 대상> run function fist:over",
        NEAR + "run " + summon("^ ^1 ^-0.75", "over_crack", "over_crack", (0.5, 0.5, 1), right=VX),
        NEAR + "run " + summon("^ ^1 ^-0.7", "over_flash", "over_flash", (0.4, 0.4, 1), right=VX),
        NEAR + "run " + summon("^ ^1 ^-0.65", "over_impact", "over_impact", (0.45, 0.45, 1), right=VX),
        NEAR + "run " + summon("^ ^1 ^-0.6", "over_shock", "over_shock", TINY, right=VX),
        FACE,
        SND % ("entity.warden.attack_impact", 0.7, 1.5),
        SND % ("block.amethyst_block.break", 1, 0.6),
        SND % ("entity.player.attack.crit", 1, 0.8),
        "particle minecraft:dust{color:[0.72f,0.35f,1.0f],scale:1.5f} ~ ~1 ~ 0.35 0.45 0.35 0 14",
        "particle minecraft:reverse_portal ~ ~1 ~ 0.2 0.3 0.2 0.4 18",
    ],
    "barrage_end": [
        "# 백열권 마지막 한 방: 섬광 + 큰 충격 별 + 음속 원뿔 + 속도선",
        FWD + summon("^ ^1.2 ^1.5", "flash_big", "flash", (0.5, 0.5, 1), right=VX),
        FWD + summon("^ ^1.2 ^1.6", "impact_big", "impact", (0.8, 0.8, 1), right=VX),
    ] + cone(1.8) + [
        FWD + summon("^ ^1.2 ^3", "streak", "streak", (0.7, 1, 2.5)),
        FWD + summon("^ ^1.2 ^3", "streak", "streak", (0.7, 1, 2.5), right=(90, Z)),
        FACE,
        SND % ("entity.generic.explode", 0.8, 1.2),
        SND % ("entity.player.attack.knockback", 1.2, 0.5),
        FWD + "particle minecraft:sonic_boom ^ ^1.2 ^1.8 0 0 0 0 1",
        FWD + f"particle {P_DUST} ^ ^1.2 ^2.2 0.7 0.6 0.7 0 40",
    ],
}


def build_datapack():
    if os.path.isdir(DP):
        shutil.rmtree(DP)
    write(os.path.join(DP, "pack.mcmeta"), json.dumps({"pack": {
        "description": "무술(주먹) 스킬 이펙트 (fist)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    fn = os.path.join(DP, f"data/{NS}/function")
    write(os.path.join(DP, "data/minecraft/tags/function/load.json"), json.dumps({"values": [f"{NS}:load"]}, indent=2))
    write(os.path.join(DP, "data/minecraft/tags/function/tick.json"), json.dumps({"values": [f"{NS}:tick"]}, indent=2))
    write(os.path.join(fn, "load.mcfunction"), "scoreboard objectives add fist_age dummy")
    write(os.path.join(fn, "tick.mcfunction"),
          f"execute as @e[type=minecraft:item_display,tag=fist_fx] run function {NS}:fx/age")
    age = ["scoreboard players add @s fist_age 1"]
    for kind in ANIM:
        age.append(f"execute if entity @s[tag=ffx_{kind}] run function {NS}:fx/{kind}")
    age.append("kill @s[scores={fist_age=100..}]")
    write(os.path.join(fn, "fx/age.mcfunction"), "\n".join(age))
    for kind, steps in ANIM.items():
        write(os.path.join(fn, f"fx/{kind}.mcfunction"),
              "\n".join(f"execute if score @s fist_age matches {a} run {cmd}" for a, cmd in steps))
    for name, lines in FUNCS.items():
        write(os.path.join(fn, f"{name}.mcfunction"), "\n".join(lines))
    write(os.path.join(fn, "clear.mcfunction"), "kill @e[type=minecraft:item_display,tag=fist_fx]")


def main():
    build_resources()
    build_datapack()
    import hud                                          # 핫바 오른쪽 쿨타임 칸 (글꼴 fist:hud)
    hud.build_set("fist", RP)
    sf.zipdir(RP, os.path.join(OUT, "주먹_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "주먹_이펙트_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
