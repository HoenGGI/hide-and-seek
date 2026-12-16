"""무술(주먹) 스킬 이펙트 생성: python3 custom-items/tools/fist_fx.py

검 세트(swords_fx.py)와 같은 방식: 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워
커지고 / 돌고 / 움직이고 / 흐려지며 사라지게 한다. 색은 모두 보라색 기(오라).
엔티티 태그(fist_fx, ffx_*)와 점수판(fist_age)은 따로 써서 벚꽃 검, 검 세트 이펙트와 서로 건드리지 않는다.

결과 (custom-items/fist/):
  resourcepack/                     이펙트 텍스처와 모델 (fist:fx_*)
  주먹_리소스팩.zip
  datapack/                         이펙트 데이터팩 (function fist:*)
  주먹_이펙트_데이터팩.zip
  fx_preview/                       이펙트 그림 미리보기

이펙트 (그림: 쓰는 곳)
  aura   : 몸을 감싸고 타오르는 보라 불꽃 오라  - 모든 기술을 쓸 때 (항상 보는 사람 쪽을 향함)
  impact : 만화 같은 충격 별 + 고리            - 연타 강타, 돌진 정권, 백열권 마무리
  streak : 앞으로 뻗는 속도선                  - 돌진 정권, 백열권 마무리
  rise   : 아래에서 위로 올려치는 초승달       - 어퍼컷
  quake  : 바닥에 갈라지는 금 + 충격 고리      - 진각
  fist   : 주먹 모양 (앞에서 본 주먹)          - 백열권 난타
"""

import json
import math
import os
import random
import shutil
import sys

from PIL import ImageDraw, Image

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

AURA = ((95, 20, 170), (178, 92, 255), (246, 228, 255))       # 바깥 빛, 중간, 가운데 심
DEEP = ((70, 10, 130), (150, 60, 235), (235, 210, 255))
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


def tex_aura():
    """몸을 감싸는 오라: 가운데(몸 자리)는 비우고, 가늘고 긴 불꽃 여러 가닥이 양옆에서 위로 넘실대며 타오른다."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    rnd = random.Random(4)
    base = S * 0.98
    n = 17
    for k in range(n):
        u = k / (n - 1)                                        # 0 = 왼쪽 끝, 1 = 오른쪽 끝
        side = abs(u - 0.5) * 2                                # 가장자리일수록 1
        if side < 0.3:                                         # 몸 앞은 비운다
            continue
        x = S * (0.1 + 0.8 * u) + rnd.uniform(-6, 6)
        h = S * (0.35 + 0.55 * side ** 0.6) * rnd.uniform(0.75, 1.05)
        w = S * rnd.uniform(0.022, 0.034)
        lean = (u - 0.5) * -0.45 + rnd.uniform(-0.08, 0.08)
        flame(d, x, base, h, w, lean)
    for _ in range(22):                                        # 위로 튀는 작은 불씨
        x, y = rnd.uniform(0.1, 0.9) * S, rnd.uniform(0.04, 0.55) * S
        if 0.32 * S < x < 0.68 * S and y > 0.25 * S:
            continue
        wf.rhombus(d, x, y, rnd.uniform(5, 10), -math.pi / 2, thin=0.45)
    sf.GLOW, sf.MID, sf.CORE = AURA
    return sf.glow(m, glow_r=16, mid_r=3, core_shrink=9, glow_a=1.0)


def tex_impact():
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
    return paint(m, AURA, glow_r=12, mid_r=3, core_shrink=5)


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
    """앞에서 본 주먹: 손가락 네 마디가 둥글게 나란하고, 아래에 엄지가 가로지른다. 테두리만 굵게."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    w = 10
    for k in range(4):                                         # 손가락 마디
        x0 = S * (0.18 + 0.165 * k)
        d.rounded_rectangle((x0, S * 0.2, x0 + S * 0.16, S * 0.52), radius=S * 0.07, outline=255, width=w)
    d.rounded_rectangle((S * 0.2, S * 0.5, S * 0.68, S * 0.66), radius=S * 0.07, outline=255, width=w)   # 엄지
    d.rounded_rectangle((S * 0.15, S * 0.17, S * 0.85, S * 0.82), radius=S * 0.12, outline=255, width=w)  # 주먹 테
    for k in range(5):                                         # 마디 위 하이라이트
        x = S * (0.26 + 0.165 * k)
        if k < 4:
            d.line((x - 12, S * 0.27, x + 12, S * 0.27), fill=255, width=6)
    return paint(m, AURA, glow_r=10, mid_r=3, core_shrink=3)


TEXTURES = {"aura": tex_aura, "impact": tex_impact, "streak": tex_streak, "rise": tex_rise,
            "quake": tex_quake, "fist": tex_fist}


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
P_DUST = "minecraft:dust{color:[0.62f,0.22f,1.0f],scale:1.4f}"
FWD = "execute rotated ~ 0 run "                               # 플레이어 앞쪽 기준 (위아래 시선은 무시)


def fade(name, a, b, k):
    return [(a, merge(model=f"{name}_1")), (b, merge(model=f"{name}_2")), (k, "kill @s")]


ANIM = {
    # 오라: 발밑에서 솟아오르듯 세로로 커지고(바닥은 그대로) 잠깐 타오르다 사라진다
    "aura": [(1, merge(3, scale=(2.6, 3.2, 1), trans=(0, 1.55, 0)))] + fade("aura", 8, 11, 14),
    # 백열권 동안 계속 타오르는 오라 (조금 크게, 오래)
    "aura_long": [(1, merge(3, scale=(3, 3.6, 1), trans=(0, 1.75, 0))), (10, merge(3, scale=(3.2, 3.4, 1))),
                  (16, merge(3, scale=(3, 3.6, 1))), (22, merge(3, scale=(3.2, 3.4, 1)))] + fade("aura", 28, 31, 34),
    "impact": [(1, merge(2, scale=(2.6, 2.6, 1), left=(20, Z)))] + fade("impact", 4, 6, 8),
    "impact_big": [(1, merge(2, scale=(4.6, 4.6, 1), left=(25, Z)))] + fade("impact", 5, 7, 9),
    "streak": [(1, merge(2, scale=(1.4, 1, 5)))] + fade("streak", 4, 6, 8),
    # 어퍼컷: 초승달이 커지면서 위로 솟구친다
    "rise": [(1, merge(3, scale=(3.4, 3.4, 1), trans=(0, 1.6, 0)))] + fade("rise", 4, 6, 8),
    "quake": [(1, merge(4, scale=(10, 1, 10), left=(20, Y)))] + fade("quake", 10, 14, 18),
    # 백열권 주먹: 작게 나타나 커지며 앞으로 날아가고 금방 사라진다
    "fist": [(1, merge(2, scale=(1.1, 1.1, 1), trans=(0, 0, 0.9)))] + fade("fist", 3, 4, 5),
}

# 백열권 주먹이 나타나는 자리 (플레이어 앞, 좌우 x, 높이 y, 앞 z)
BARRAGE_SPOTS = [(-0.5, 1.5, 1.4), (0.45, 1.1, 1.5), (0, 1.7, 1.3), (-0.35, 0.9, 1.6), (0.55, 1.6, 1.35), (0.1, 1.2, 1.7)]


def barrage_hit():
    lines = ["# 백열권 한 번 (2틱마다): 앞쪽 여기저기에 주먹 두 개가 날아간다",
             "execute store result score #r fist_age run random value 0..5"]
    for i, (x, y, z) in enumerate(BARRAGE_SPOTS):
        j = (i + 3) % len(BARRAGE_SPOTS)
        x2, y2, z2 = BARRAGE_SPOTS[j]
        for (a, b, c) in ((x, y, z), (x2 * 0.8, y2, z2 + 0.2)):
            lines.append(f"execute if score #r fist_age matches {i} rotated ~ 0 run "
                         + summon(f"^{f(a)[:-1]} ^{f(b)[:-1]} ^{f(c)[:-1]}", "fist", "fist", (0.35, 0.35, 1),
                                  left=((i * 37) % 40 - 20, Z), right=VX))
    lines += [FACE,
              SND % ("entity.player.attack.strong", 0.7, 1.5),
              SND % ("entity.player.attack.knockback", 0.5, 1.8),
              FWD + f"particle {P_DUST} ^ ^1.3 ^1.8 0.5 0.4 0.3 0 6",
              FWD + "particle minecraft:crit ^ ^1.3 ^2 0.4 0.4 0.3 0.3 4"]
    return lines


FUNCS = {
    "aura": [
        "# 기술을 쓸 때 몸을 감싸는 보라 오라 (플레이어 자리)",
        summon("~ ~ ~", "aura", "aura", (1.6, 0.4, 1), right=VX, extra=BILL, trans=(0, 0.2, 0)),
        f"particle {P_DUST} ~ ~1 ~ 0.4 0.6 0.4 0 20",
        "particle minecraft:witch ~ ~1 ~ 0.4 0.6 0.4 0.1 12",
        "particle minecraft:reverse_portal ~ ~0.2 ~ 0.4 0.1 0.4 0.05 20",
        SND % ("block.beacon.power_select", 0.5, 1.8),
    ],
    "tap": [
        "# 맨손으로 보통 때릴 때: 맞은 자리에 보라 불티 조금",
        f"particle {P_DUST} ~ ~1.1 ~ 0.2 0.3 0.2 0 4",
    ],
    "strike": [
        "# 연타 강타 (3번째 주먹): 맞은 대상 앞, 가슴 높이에 충격 별",
        NEAR + "run " + summon("^ ^1.1 ^-0.6", "impact", "impact", (0.4, 0.4, 1), right=VX),
        FACE,
        SND % ("entity.player.attack.knockback", 1, 0.8),
        SND % ("entity.generic.explode", 0.25, 1.8),
        f"particle {P_DUST} ~ ~1.1 ~ 0.3 0.4 0.3 0 14",
        "particle minecraft:witch ~ ~1.1 ~ 0.3 0.4 0.3 0.2 8",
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
        "# 돌진 정권 꽂힘: 앞에 큰 충격 별 + 속도선",
        FWD + summon("^ ^1.2 ^1.4", "impact_big", "impact", (0.6, 0.6, 1), right=VX),
        FWD + summon("^ ^1.2 ^2.6", "streak", "streak", (0.6, 1, 2)),
        FACE,
        SND % ("entity.player.attack.knockback", 1.2, 0.6),
        SND % ("entity.generic.explode", 0.5, 1.5),
        FWD + f"particle {P_DUST} ^ ^1.2 ^1.8 0.6 0.5 0.6 0 25",
        FWD + "particle minecraft:sonic_boom ^ ^1.2 ^1.6 0 0 0 0 1",
    ],
    "upper": [
        "# 어퍼컷: 오라 + 앞에서 아래에서 위로 솟구치는 초승달",
        "function fist:aura",
        FWD + summon("^ ^0.4 ^1.2", "rise", "rise", (0.8, 0.8, 1), right=VX),
        FACE,
        SND % ("entity.player.attack.sweep", 1, 1.4),
        SND % ("entity.player.attack.knockback", 1, 0.9),
        FWD + f"particle {P_DUST} ^ ^1 ^1.4 0.4 0.8 0.4 0 18",
        FWD + "particle minecraft:witch ^ ^1.5 ^1.4 0.3 0.8 0.3 0.3 10",
    ],
    "slam_start": [
        "# 진각 시작 (공중): 오라 + 내려꽂는 보라 꼬리",
        "function fist:aura",
        "particle minecraft:reverse_portal ~ ~1 ~ 0.3 0.6 0.3 0.1 30",
    ],
    "slam_trail": [
        "# 진각으로 떨어지는 중 (매 틱)",
        f"particle {P_DUST} ~ ~1 ~ 0.2 0.5 0.2 0 6",
    ],
    "slam": [
        "# 진각 착지: 바닥에 갈라지는 금과 충격 고리 + 오라",
        summon("~ ~0.06 ~", "quake", "quake", (1.5, 1, 1.5)),
        "function fist:aura",
        SND % ("entity.generic.explode", 1, 0.7),
        SND % ("entity.warden.attack_impact", 1, 0.8),
        "particle minecraft:explosion ~ ~0.3 ~ 1.5 0.1 1.5 0 4",
        f"particle {P_DUST} ~ ~0.3 ~ 2.5 0.2 2.5 0 50",
        "particle minecraft:large_smoke ~ ~0.2 ~ 2 0.1 2 0.05 25",
    ],
    "barrage_start": [
        "# 오의 백열권 시작: 오래 타오르는 큰 오라",
        summon("~ ~ ~", "aura_long", "aura", (1.8, 0.4, 1), right=VX, extra=BILL, trans=(0, 0.2, 0)),
        f"particle {P_DUST} ~ ~1 ~ 0.5 0.8 0.5 0 30",
        "particle minecraft:witch ~ ~1 ~ 0.5 0.8 0.5 0.2 20",
        SND % ("block.beacon.activate", 0.8, 1.6),
        SND % ("entity.warden.sonic_charge", 0.6, 1.6),
    ],
    "barrage_hit": barrage_hit(),
    "barrage_end": [
        "# 백열권 마지막 한 방: 큰 충격 별 + 속도선",
        FWD + summon("^ ^1.2 ^1.6", "impact_big", "impact", (0.8, 0.8, 1), right=VX),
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
    sf.zipdir(RP, os.path.join(OUT, "주먹_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "주먹_이펙트_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
