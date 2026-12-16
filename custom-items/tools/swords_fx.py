"""검 세트 스킬 이펙트 생성: python3 custom-items/tools/swords_fx.py
(먼저 sword_set.py 를 실행해 리소스팩 폴더를 만든 뒤 실행)

벚꽃 검(sakura_fx.py)과 같은 방식: 빛나는 그림을 붙인 납작한 모델을 '아이템 디스플레이' 엔티티로 띄워
커지고 / 돌고 / 흐려지며 사라지게 한다. 그리는 도구(빛나는 3겹 칠하기 등)는 sakura_fx 것을 빌려 쓰고,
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
  shard  : 사방으로 튀는 수정 조각        - 연속 찌르기 3단계, 수정 찌르기 도착
  claw   : 세 줄 핏빛 할퀸 자국           - 폭군 쌍검 때릴 때
  rend   : 크고 들쭉날쭉한 핏빛 베기      - 폭군 쌍검 X자 베기 (두 장을 엇갈려)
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
FADES = sf.FADES

# 색 (바깥 빛, 중간, 가운데 심)
STEEL = ((70, 120, 220), (170, 205, 255), (250, 252, 255))
CRYSTAL = ((20, 150, 190), (110, 230, 240), (235, 255, 255))
BLOOD = ((120, 8, 8), (215, 45, 35), (255, 205, 185))
ROAR = ((160, 50, 10), (240, 125, 45), (255, 230, 200))


def paint(mask, colors, **kw):
    sf.GLOW, sf.MID, sf.CORE = colors
    return sf.glow(mask, **kw)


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
               fill=255, width=4)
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
    sf.ring_line(d, C, C, S * 0.18, 5)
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


def tex_rend():
    """크게 찢는 베기: 위쪽이 톱니처럼 들쭉날쭉한 긴 자국 + 아래로 튀는 핏방울."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    lens(d, S * 0.04, C + S * 0.02, S * 0.96, C - S * 0.02, S * 0.15, jag=0.5, seed=4, steps=60)
    rnd = random.Random(8)
    for _ in range(14):
        x = rnd.uniform(0.15, 0.85) * S
        y = C + S * rnd.uniform(0.09, 0.2)
        r = rnd.uniform(5, 11)
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return paint(m, BLOOD, glow_r=14, mid_r=4, core_shrink=5)


def tex_roar():
    """바닥 충격파: 바깥으로 가시가 돋친 굵은 고리 + 안쪽 가는 고리."""
    m = sf.new_mask()
    d = ImageDraw.Draw(m)
    sf.ring_line(d, C, C, S * 0.4, 14)
    sf.ring_line(d, C, C, S * 0.3, 4)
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
    for r, w in ((0.46, 12), (0.35, 8), (0.24, 5)):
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
        q = rnd.uniform(4, 8)
        d.ellipse((C + r * math.cos(a) - q, C + r * math.sin(a) - q, C + r * math.cos(a) + q, C + r * math.sin(a) + q), fill=255)
    return paint(m, BLOOD, glow_r=12, mid_r=3, core_shrink=5)


TEXTURES = {"heavy": tex_heavy, "pierce": tex_pierce, "shard": tex_shard, "claw": tex_claw,
            "rend": tex_rend, "roar": tex_roar, "ripple": tex_ripple,
            "whirl": tex_whirl}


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


def summon(pos, kind, model, scale, left=None, right=None, extra=""):
    return ("summon minecraft:item_display %s {Tags:[\"swords_fx\",\"wfx_%s\",\"wfx_new\"],"
            "brightness:{sky:15,block:15},view_range:2f,%s"
            "item:{id:\"minecraft:paper\",count:1,components:{\"minecraft:item_model\":\"%s:fx_%s\"}},"
            "transformation:{left_rotation:%s,right_rotation:%s,translation:[0f,0f,0f],scale:[%s]}}"
            % (pos, kind, extra, NS, model, rot(left), rot(right), ",".join(f(s) for s in scale)))


def merge(interp=None, scale=None, left=None, model=None, right=None):
    return sf.merge(interp, scale, left, model, right).replace(f"\"{sf.NS}:fx_", f"\"{NS}:fx_")


# 새로 띄운 이펙트를 실행한 플레이어가 보는 방향(수평)으로 돌린다
FACE = ("execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s "
        "run tp @s ~ ~ ~ facing ^ ^ ^1\ntag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new")
VX, Y, Z = sf.VX, sf.Y, sf.Z
NEAR = "execute rotated as @s rotated ~ 0 "        # 맞은 대상에서 공격한 쪽으로 당겨 띄울 때
SND = "playsound minecraft:%s player @a ~ ~ ~ %s %s"
BLOOD_DUST = "minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f}"


def fade(name, a, b, k):
    return [(a, merge(model=f"{name}_1")), (b, merge(model=f"{name}_2")), (k, "kill @s")]


ANIM = {
    "heavy": [(1, merge(2, scale=(3.6, 3.6, 1)))] + fade("heavy", 4, 6, 8),
    "pierce": [(1, merge(2, scale=(0.9, 1, 3.2)))] + fade("pierce", 4, 6, 8),
    "beam": [(1, merge(2, scale=(1.2, 1, 7)))] + fade("pierce", 4, 6, 8),
    "shard": [(1, merge(3, scale=(3, 3, 1), left=(45, Z)))] + fade("shard", 5, 7, 9),
    "claw": [(1, merge(2, scale=(2.4, 2.4, 1)))] + fade("claw", 4, 6, 8),
    "rend": [(1, merge(2, scale=(5.5, 5.5, 1)))] + fade("rend", 5, 7, 9),
    "roar": [(1, merge(6, scale=(14, 1, 14), left=(40, Y)))] + fade("roar", 7, 10, 13),
    # 음파: 얼굴 앞에서 커지며 앞으로 0.5칸씩 나아간다
    "ripple": [(1, merge(6, scale=(4.5, 4.5, 1))), ("1..8", "execute at @s run tp @s ^ ^ ^0.5")] + fade("ripple", 6, 8, 10),
    # 회전베기: 바닥과 나란한 판이 커지면서 한 바퀴 돈다 (보간은 가까운 쪽으로 돌기 때문에 90도씩 나눠서)
    "whirl": [(1, merge(2, scale=(10, 1, 10), left=(-90, Y))), (3, merge(2, left=(-180, Y))),
              (5, merge(2, left=(-270, Y), model="whirl_1")), (7, merge(2, left=(-360, Y), model="whirl_2")), (9, "kill @s")],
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
    + hit_at_victim("heavy", "heavy", (0.5, 0.5, 1), (75, 85, 100)) + [
        FACE,
        SND % ("entity.player.attack.crit", 1, 0.8),
        SND % ("block.anvil.land", 0.35, 1.7),
        "particle minecraft:crit ~ ~1 ~ 0.3 0.5 0.3 0.25 14",
    ],
    # ---- 다이아 레이피어
    "pierce": [
        "# 찌를 때: 맞은 대상 앞, 가슴 높이에 짧은 찌르기 빔 (가로 + 세로 두 장)",
        NEAR + "run " + summon("^ ^1.2 ^-0.4", "pierce", "pierce", (0.3, 1, 0.6)),
        NEAR + "run " + summon("^ ^1.2 ^-0.4", "pierce", "pierce", (0.3, 1, 0.6), right=(90, Z)),
        FACE,
        SND % ("item.trident.hit", 0.6, 1.7),
    ],
    "pierce_max": [
        "# 연속 찌르기 3단계: 찌르기 빔 + 수정 조각",
        "function swords:pierce",
        NEAR + "run " + summon("^ ^1.2 ^-0.6", "shard", "shard", (0.4, 0.4, 1), right=VX),
        FACE,
        SND % ("block.amethyst_block.chime", 1.2, 1.6),
    ],
    "lunge": [
        "# 수정 찌르기 출발: 앞으로 길게 뻗는 찌르기 빔",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^3", "beam", "pierce", (0.4, 1, 1.5)),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^3", "beam", "pierce", (0.4, 1, 1.5), right=(90, Z)),
        FACE,
        SND % ("item.trident.riptide_1", 1, 1.8),
        SND % ("block.amethyst_block.resonate", 1, 1.6),
    ],
    "lunge_hit": [
        "# 수정 찌르기 도착: 앞에 수정 조각이 터진다",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^1", "shard", "shard", (0.5, 0.5, 1), right=VX),
        FACE,
        SND % ("block.amethyst_block.break", 1.2, 1.2),
        SND % ("entity.player.attack.strong", 0.8, 1.6),
        "execute rotated ~ 0 run particle minecraft:end_rod ^ ^1.2 ^1 0.4 0.4 0.4 0.08 12",
    ],
    # ---- 폭군 쌍검
    "claw": ["# 때릴 때: 맞은 대상 앞에 세 줄 할퀸 자국"]
    + hit_at_victim("claw", "claw", (0.4, 0.4, 1), (0, 30, -30)) + [
        FACE,
        SND % ("entity.ravager.attack", 0.35, 1.7),
        f"particle {BLOOD_DUST} ~ ~1 ~ 0.25 0.35 0.25 0 6",
    ],
    "bleed": [
        "# 출혈 피해 (1초마다, 출혈 걸린 대상 자리에서)",
        f"particle {BLOOD_DUST} ~ ~1 ~ 0.25 0.4 0.25 0 8",
        "particle minecraft:falling_lava ~ ~1.2 ~ 0.2 0.2 0.2 0 1",
    ],
    "xslash": [
        "# X자 베기: 앞 2.2칸에 크게 찢는 베기 두 장을 X 로 엇갈려 + 할퀸 자국",
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.2", "rend", "rend", (0.6, 0.6, 1), left=(40, Z), right=VX),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.2", "rend", "rend", (0.6, 0.6, 1), left=(-40, Z), right=VX),
        "execute rotated ~ 0 run " + summon("^ ^1.2 ^2.4", "claw", "claw", (0.4, 0.4, 1), right=VX),
        FACE,
        SND % ("entity.player.attack.sweep", 1.2, 0.7),
        SND % ("entity.ravager.attack", 0.8, 1.2),
        SND % ("entity.player.attack.strong", 1, 0.9),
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
        summon("~ ~0.8 ~", "whirl", "whirl", (1.5, 1, 1.5)),
        summon("~ ~1.3 ~", "whirl", "whirl", (1.2, 1, 1.2), right=(90, Y)),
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
    sf.zipdir(RP, os.path.join(OUT, "검세트_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "검세트_이펙트_데이터팩.zip"))
    print("saved fx:", ", ".join(TEXTURES), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
