"""벚꽃 검 스킬 이펙트 생성: python3 custom-items/tools/sakura_fx.py
(먼저 cherry_sword.py 를 실행해 리소스팩 폴더를 만든 뒤 실행)

파티클 대신, 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워서
커지고 / 돌고 / 흐려지며 사라지는 검기·마법진 연출을 만든다. 플러그인 없이 바닐라 기능만 쓴다.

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
  (벚꽃 난무는 작은 마법진 circle_s 위에서 다섯 번 연속으로 크게 휘두른 뒤 wave 를 날린다.
   한 번 휘두를 때마다 wave 그림을 지름 11칸으로 키운 큰 궤적 arc_l / arc_r 과 베기 자국 cut 이 생긴다)
wave 말고는 모두 앞뒤를 돌려도 같은 모양이라, 바라보는 방향이 뒤집혀도 이상해 보이지 않는다.
wave 는 볼록한 쪽이 날아가는 방향(그림 위쪽 = 앞)이다. 뒤집혀 보여도 검기로 읽히는 모양이다.
"""

import json
import math
import os
import random
import shutil
import zipfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cherry-blossom-sword")
RP = os.path.join(OUT, "resourcepack")
DP = os.path.join(OUT, "datapack")
NS = "sakura"

S = 512                       # 그릴 때 크기. 저장할 때 반으로 줄여 부드럽게
FADES = (1.0, 0.6, 0.3)       # 사라질 때 바꿔 끼우는 투명도 단계 (fx_x, fx_x_1, fx_x_2)

GLOW = (226, 54, 150)         # 바깥 빛: 진한 분홍·자주
MID = (255, 122, 190)         # 중간: 벚꽃 분홍
CORE = (255, 238, 246)        # 가운데: 거의 흰색


# ---------------------------------------------------------------- 그리기 도구
def new_mask():
    return Image.new("L", (S, S), 0)


def glow(mask, glow_r=14, mid_r=4, core_shrink=5, glow_a=0.85, fill=None):
    """흰 마스크(모양)를 빛나는 3겹(바깥 빛 / 분홍 / 흰 심)으로 칠한다."""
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
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=w)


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


# ---------------------------------------------------------------- 이펙트 그림
C = S / 2


def tex_cut():
    m = new_mask()
    d = ImageDraw.Draw(m)
    L, Hh, bow = S * 0.46, S * 0.05, S * 0.06
    top, bot = [], []
    for i in range(121):
        x = -L + 2 * L * i / 120
        t = x / L
        h = Hh * (1 - t * t) ** 1.4
        y = bow * t * t - bow * 0.5
        top.append((C + x, C + y - h))
        bot.append((C + x, C + y + h * 0.55))
    d.polygon(top + bot[::-1], fill=255)
    rnd = random.Random(3)
    for _ in range(9):                                         # 베기 자국 옆에 흩어지는 작은 꽃잎
        x = C + rnd.uniform(-L, L) * 0.85
        y = C + rnd.choice((-1, 1)) * rnd.uniform(0.07, 0.13) * S
        r, a = rnd.uniform(6, 10), rnd.uniform(0, math.pi)
        d.polygon([(x + r * math.cos(a), y + r * math.sin(a)), (x + 0.45 * r * math.cos(a + 1.6), y + 0.45 * r * math.sin(a + 1.6)),
                   (x - r * math.cos(a), y - r * math.sin(a)), (x + 0.45 * r * math.cos(a - 1.6), y + 0.45 * r * math.sin(a - 1.6))], fill=255)
    return glow(m, glow_r=10, mid_r=3, core_shrink=3)


def tex_flower():
    m = new_mask()
    d = ImageDraw.Draw(m)
    d.polygon(sakura_points(C, C, S * 0.42, rot=-math.pi / 2), outline=255, width=9)
    inner = new_mask()
    ImageDraw.Draw(inner).polygon(sakura_points(C, C, S * 0.42, rot=-math.pi / 2), fill=255)
    ring_line(d, C, C, S * 0.07, 7)
    for k in range(5):                                       # 꽃술
        a = -math.pi / 2 + k * 2 * math.pi / 5 + math.pi / 5
        x, y = C + S * 0.15 * math.cos(a), C + S * 0.15 * math.sin(a)
        d.line((C, C, x, y), fill=255, width=5)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=255)
    return glow(m, glow_r=12, mid_r=3, core_shrink=3, fill=(MID, 0.28, inner))


def tex_streak():
    """세로로 긴 검기 빔: 가운데 흰 심, 분홍, 자주 가장자리. 양 끝은 가늘어진다. 옆에 꽃잎."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = img.load()
    rnd = random.Random(7)
    for y in range(S):
        v = y / (S - 1)
        taper = math.sin(math.pi * v) ** 0.9                  # 양 끝 뾰족하게
        w = max(0.0001, 0.62 * taper)
        for x in range(S):
            q = abs(x / (S - 1) - 0.5) * 2 / w                 # 0 = 가운데, 1 = 가장자리
            if q > 1:
                continue
            if q < 0.18:
                col = CORE
            elif q < 0.5:
                t = (q - 0.18) / 0.32
                col = tuple(int(CORE[i] + (MID[i] - CORE[i]) * t) for i in range(3))
            else:
                t = (q - 0.5) / 0.5
                col = tuple(int(MID[i] + (GLOW[i] - MID[i]) * t) for i in range(3))
            alpha = (1 - q) ** 0.55 * (0.6 + 0.4 * taper)
            px[x, y] = col + (int(255 * min(1, alpha)),)
    m = new_mask()
    d = ImageDraw.Draw(m)
    for _ in range(12):                                        # 바깥으로 뻗는 속도선
        side = rnd.choice((-1, 1))
        u = 0.5 + side * rnd.uniform(0.2, 0.4)
        v0 = rnd.uniform(0.08, 0.45)
        d.line((u * S, v0 * S, u * S, (v0 + rnd.uniform(0.2, 0.45)) * S), fill=255, width=3)
    for _ in range(16):                                        # 흩날리는 꽃잎
        v = rnd.uniform(0.15, 0.85)
        side = rnd.choice((-1, 1))
        u = 0.5 + side * rnd.uniform(0.3, 0.44) * math.sin(math.pi * v) ** 0.5
        r = rnd.uniform(8, 13)
        a = rnd.uniform(0, math.pi)
        x, y = u * S, v * S
        d.polygon([(x + r * math.cos(a), y + r * math.sin(a)), (x + 0.5 * r * math.cos(a + 1.6), y + 0.5 * r * math.sin(a + 1.6)),
                   (x - r * math.cos(a), y - r * math.sin(a)), (x + 0.5 * r * math.cos(a - 1.6), y + 0.5 * r * math.sin(a - 1.6))], fill=255)
    img.alpha_composite(glow(m, glow_r=4, mid_r=1, core_shrink=1, glow_a=0.7))
    return img


def tex_sweep():
    m = new_mask()
    d = ImageDraw.Draw(m)
    for base in (0, 180):                                      # 서로 마주 보는 두 호 (S 자)
        crescent(d, C, C, S * 0.36, base - 20, 150, S * 0.11)
        crescent(d, C, C, S * 0.43, base + 10, 110, S * 0.035)
    return glow(m, glow_r=14, mid_r=4, core_shrink=7)


def tex_ring():
    m = new_mask()
    d = ImageDraw.Draw(m)
    for k in range(3):                                         # 세 갈래로 도는 베기
        crescent(d, C, C, S * 0.40, k * 120, 105, S * 0.09)
        crescent(d, C, C, S * 0.30, k * 120 + 40, 70, S * 0.03)
    ring_line(d, C, C, int(S * 0.465), 3)
    return glow(m, glow_r=12, mid_r=3, core_shrink=5)


def tex_circle():
    """벚꽃 마법진: 이중 테 + 작은 벚꽃 띠 + 겹친 원호 + 가운데 큰 벚꽃과 별."""
    m = new_mask()
    d = ImageDraw.Draw(m)
    ring_line(d, C, C, S * 0.485, 6)
    ring_line(d, C, C, S * 0.455, 3)
    for k in range(12):                                        # 테 사이 작은 벚꽃
        a = 2 * math.pi * k / 12
        x, y = C + S * 0.42 * math.cos(a), C + S * 0.42 * math.sin(a)
        d.polygon(sakura_points(x, y, S * 0.028, rot=a), fill=255)
    ring_line(d, C, C, S * 0.385, 4)
    for k in range(10):                                        # 서로 겹치는 원호 (참고 사진의 무늬)
        a = 2 * math.pi * k / 10
        x, y = C + S * 0.24 * math.cos(a), C + S * 0.24 * math.sin(a)
        ring_line(d, x, y, S * 0.145, 4)
    ring_line(d, C, C, S * 0.20, 3)
    tips = []
    for k in range(5):                                         # 다섯 꽃잎 끝을 잇는 별
        a = -math.pi / 2 + 2 * math.pi * k / 5
        tips.append((C + S * 0.19 * math.cos(a), C + S * 0.19 * math.sin(a)))
    for k in range(5):
        d.line((tips[k], tips[(k + 2) % 5]), fill=255, width=4)
    d.polygon(sakura_points(C, C, S * 0.13, rot=-math.pi / 2), outline=255, width=5)
    ring_line(d, C, C, S * 0.03, 4)
    # 바깥 테의 눈금
    for k in range(48):
        a = 2 * math.pi * k / 48
        r0, r1 = S * 0.455, S * (0.47 if k % 4 else 0.485)
        d.line((C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)), fill=255, width=3)
    inner = new_mask()
    ImageDraw.Draw(inner).ellipse((C - S * 0.485, C - S * 0.485, C + S * 0.485, C + S * 0.485), fill=255)
    return glow(m, glow_r=8, mid_r=2, core_shrink=3, glow_a=0.9, fill=(GLOW, 0.12, inner))


def tex_wave():
    """초승달 검기: 그림 위쪽으로 볼록한 큰 호 + 안쪽 가는 호, 뒤쪽(아래)에 흩날리는 꽃잎."""
    m = new_mask()
    d = ImageDraw.Draw(m)
    cy = C + S * 0.39                                         # 호 전체가 그림 가운데쯤 오게
    crescent(d, C, cy, S * 0.5, 215, 110, S * 0.13)
    crescent(d, C, cy, S * 0.4, 225, 90, S * 0.035)
    rnd = random.Random(11)
    for _ in range(12):
        a = math.radians(rnd.uniform(225, 315))
        r = S * rnd.uniform(0.24, 0.36)
        x, y = C + r * math.cos(a), cy + r * math.sin(a)
        pr, pa = rnd.uniform(7, 12), rnd.uniform(0, math.pi)
        d.polygon([(x + pr * math.cos(pa), y + pr * math.sin(pa)), (x + 0.45 * pr * math.cos(pa + 1.6), y + 0.45 * pr * math.sin(pa + 1.6)),
                   (x - pr * math.cos(pa), y - pr * math.sin(pa)), (x + 0.45 * pr * math.cos(pa - 1.6), y + 0.45 * pr * math.sin(pa - 1.6))], fill=255)
    return glow(m, glow_r=14, mid_r=4, core_shrink=7)


TEXTURES = {"cut": tex_cut, "flower": tex_flower, "streak": tex_streak, "sweep": tex_sweep,
            "ring": tex_ring, "circle": tex_circle, "wave": tex_wave}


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
    os.makedirs(tex_dir, exist_ok=True)
    os.makedirs(prev_dir, exist_ok=True)
    for name, fn in TEXTURES.items():
        big = fn()
        img = big.resize((S // 2, S // 2), Image.LANCZOS)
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
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s\"}},"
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

# 이펙트별 시간표: 나이(틱) -> 명령
ANIM = {
    "cut": [(1, merge(2, scale=(3.8, 3.8, 1))), (4, merge(model="cut_1")), (6, merge(model="cut_2")), (8, "kill @s")],
    "flower": [(1, merge(4, scale=(2.2, 2.2, 1), left=(72, Z))), (6, merge(model="flower_1")),
               (9, merge(model="flower_2")), (12, "kill @s")],
    "streak": [(1, merge(2, scale=(1.6, 1, 8))), (4, merge(model="streak_1")), (6, merge(model="streak_2")), (8, "kill @s")],
    "sweep": [(1, merge(3, scale=(7.5, 1, 7.5), left=(90, Y))), (4, merge(3, left=(150, Y), model="sweep_1")),
              (7, merge(model="sweep_2")), (9, "kill @s")],
    "ring": [(1, merge(3, scale=(9.5, 1, 9.5), left=(90, Y))), (4, merge(3, left=(180, Y), model="ring_1")),
             (7, merge(model="ring_2")), (9, "kill @s")],
    "circle": [(1, merge(6, scale=(9, 1, 9), left=(30, Y))), (11, merge(10, left=(60, Y))), (21, merge(10, left=(90, Y))),
               (31, merge(10, left=(120, Y))), (36, merge(model="circle_1")), (40, merge(model="circle_2")), (44, "kill @s")],
    "circle_v": [(1, merge(6, scale=(3.6, 3.6, 1), left=(30, Z))), (11, merge(10, left=(60, Z))), (21, merge(10, left=(90, Z))),
                 (31, merge(10, left=(120, Z))), (36, merge(model="circle_1")), (40, merge(model="circle_2")), (44, "kill @s")],
}

# 벚꽃 난무 마무리 검기: 1~14틱 동안 매 틱 앞으로 1.2칸씩 날아간다 (약 17칸).
# 벽에 닿으면 Skript 가 sakura:wave_end 로 먼저 없앤다. 피해 판정도 Skript 가 같은 경로로 계산한다.
WAVE_MOVE = ("1..14", "execute at @s run tp @s ^ ^ ^1.2")
ANIM["wave"] = [(1, merge(3, scale=(6, 1, 4))), WAVE_MOVE,
                ("1..14", "execute at @s run particle minecraft:cherry_leaves ~ ~ ~ 1.2 0.3 0.6 0 3"),
                (11, merge(model="wave_1")), (13, merge(model="wave_2")), (15, "kill @s")]
ANIM["wave_v"] = [(1, merge(3, scale=(5.5, 3, 1))), WAVE_MOVE,
                  (11, merge(model="wave_1")), (13, merge(model="wave_2")), (15, "kill @s")]

# 벚꽃 난무 시작: 발밑에 작은 마법진이 빠르게 돌다가 약 1초 뒤 사라진다
ANIM["circle_s"] = [(1, merge(4, scale=(4.5, 1, 4.5), left=(45, Y))), (5, merge(10, left=(120, Y))),
                    (15, merge(8, left=(170, Y))), (16, merge(model="circle_1")), (19, merge(model="circle_2")), (22, "kill @s")]

# 맞은 대상 몸에 가려지지 않게, 대상에서 공격한 쪽으로 0.7칸 당겨서 띄운다
NEAR = "execute rotated as @s rotated ~ 0 "

# 스킬 함수 (모두 '스킬을 쓴 플레이어로서' 실행한다. hit/proc 는 맞은 대상의 위치에서)
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"
FUNCS = {
    "hit": [
        "# 때릴 때: 맞은 대상 앞, 가슴 높이에 대각선 베기 자국 (방향 세 가지 중 무작위)",
        "execute store result score #r sakura_age run random value 0..2",
        NEAR + "if score #r sakura_age matches 0 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (0.5, 0.5, 1), left=(35, Z), right=VX),
        NEAR + "if score #r sakura_age matches 1 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (0.5, 0.5, 1), left=(-35, Z), right=VX),
        NEAR + "if score #r sakura_age matches 2 run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (0.5, 0.5, 1), left=(10, Z), right=VX),
        FACE,
        "particle minecraft:cherry_leaves ~ ~1 ~ 0.3 0.4 0.3 0 6",
    ],
    "proc": [
        "# 꽃보라: X 자 두 줄 베기 + 벚꽃 문양",
        NEAR + "run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (0.5, 0.5, 1), left=(45, Z), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.7", "cut", "cut", (0.5, 0.5, 1), left=(-45, Z), right=VX),
        NEAR + "run " + summon("^ ^1.1 ^-0.75", "flower", "flower", (0.3, 0.3, 1), right=VX),
        FACE,
        SND % ("block.amethyst_block.chime", 1.5, 1.4),
        SND % ("block.cherry_leaves.break", 1, 1.2),
        "particle minecraft:cherry_leaves ~ ~1 ~ 0.6 0.6 0.6 0 20",
    ],
    "dash": [
        "# 벚꽃 돌진 출발: 앞으로 길게 뻗는 검기 빔 (가로 한 장 + 세로 한 장을 엇갈려 입체로 보이게)",
        "execute rotated ~ 0 run " + summon("^ ^0.9 ^3", "streak", "streak", (0.4, 1, 1.5)),
        "execute rotated ~ 0 run " + summon("^ ^0.9 ^3", "streak", "streak", (0.4, 1, 1.5), right=(90, Z)),
        FACE,
        SND % ("item.trident.riptide_1", 1, 1.4),
        SND % ("entity.breeze.wind_burst", 0.8, 1.3),
    ],
    "dash_hit": [
        "# 벚꽃 돌진 도착: 양쪽으로 휘어지는 큰 베기 궤적",
        summon("~ ~1 ~", "sweep", "sweep", (1.5, 1, 1.5)),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 1.2),
        SND % ("entity.player.attack.strong", 1, 1.3),
        "particle minecraft:cherry_leaves ~ ~1 ~ 1.5 0.5 1.5 0 20",
    ],
    "storm": [
        "# 꽃보라 회오리 시작: 바닥 마법진 + 등 뒤에 세운 마법진",
        summon("~ ~0.06 ~", "circle", "circle", (0.5, 1, 0.5)),
        "execute rotated ~ 0 run " + summon("^ ^1.7 ^-1.3", "circle_v", "circle", (0.3, 0.3, 1), right=VX),
        FACE,
        SND % ("block.beacon.activate", 1, 1.8),
        SND % ("block.amethyst_block.resonate", 1.2, 1.2),
    ],
    "flurry_start": [
        "# 벚꽃 난무 시작: 발밑 작은 마법진 + 꽃잎",
        summon("~ ~0.06 ~", "circle_s", "circle", (0.5, 1, 0.5)),
        FACE,
        SND % ("block.beacon.power_select", 0.8, 2),
        "particle minecraft:cherry_leaves ~ ~0.5 ~ 1.5 0.3 1.5 0 40",
    ],
    "wave": [
        "# 벚꽃 난무 마무리: 앞 1칸, 가슴 높이에 초승달 검기 세 장 (가로 + X자로 엇갈린 세로 두 장).",
        "# 위치 이동이 부드럽게 teleport_duration:1",
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave", "wave", (1.5, 1, 1), extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave_v", "wave", (1.4, 0.8, 1), left=(30, Z), right=VX,
                                            extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1", "wave_v", "wave", (1.4, 0.8, 1), left=(-30, Z), right=VX,
                                            extra="teleport_duration:1,"),
        "execute rotated ~ 0 run " + summon("^ ^1.1 ^1.2", "flower", "flower", (0.4, 0.4, 1), right=VX),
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
        "execute rotated ~ 0 run " + summon("^ ^ ^-0.6", "flower", "flower", (0.4, 0.4, 1), right=VX),
        FACE,
        SND % ("block.cherry_leaves.break", 1.2, 0.9),
        SND % ("block.amethyst_block.break", 1, 1.2),
        "particle minecraft:cherry_leaves ~ ~ ~ 0.8 0.8 0.8 0 30",
    ],
    "storm_pulse": [
        "# 꽃보라 회오리 한 번 벨 때마다: 세 갈래로 도는 원형 베기",
        summon("~ ~1 ~", "ring", "ring", (2, 1, 2)),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 0.9),
        "particle minecraft:cherry_leaves ~ ~1 ~ 2.5 0.5 2.5 0 25",
    ],
}


# 벚꽃 난무 연속 베기 다섯 번: (앞뒤 어긋남 x, 높이, 기울기) 두 줄씩. 다섯 번째는 X 자 + 벚꽃 문양.
# 앞 2.2칸에 띄우고, 벨 때마다 소리가 조금씩 높아진다.
# 벚꽃 난무 휘두르기 궤적: 바닥과 나란한 판에 초승달(wave 그림)을 지름 약 11칸으로 키운다.
# 판 가운데를 앞 4.3칸에 두면 초승달의 원 중심이 플레이어 근처에 와서, 플레이어 둘레를 휘감는 궤적이 된다.
# right_rotation(판 안에서 도는 각)을 -25 -> 20 -> 40 도로 돌려 휘두르는 방향(arc_r: 오른쪽으로, arc_l: 왼쪽으로)을 보여 주고,
# left_rotation(앞뒤 축 기울기)으로 사선·가로 휘두르기를 만든다.
def arc_anim(sign):
    return [(1, merge(2, scale=(11, 1, 11), right=(20 * sign, Y))), (3, merge(4, right=(40 * sign, Y))),
            (5, merge(model="wave_1")), (7, merge(model="wave_2")), (9, "kill @s")]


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
        lines.append("execute rotated ~ 0 run " + summon("^ ^1.1 ^4.3", f"arc_{d}", "wave", (5, 1, 5), left=(roll, Z),
                                                       right=(-25 * sign, Y)))
    for dx, h, roll in cuts:
        lines.append("execute rotated ~ 0 run " + summon(f"^{dx:g} ^{h:g} ^2.5", "cut", "cut", (0.6, 0.6, 1), left=(roll, Z), right=VX))
    if i == len(FLURRY):
        lines.append("execute rotated ~ 0 run " + summon("^ ^1.1 ^2.6", "flower", "flower", (0.3, 0.3, 1), right=VX))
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
    zipdir(RP, os.path.join(OUT, "벚꽃검_리소스팩.zip"))
    zipdir(DP, os.path.join(OUT, "벚꽃검_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
