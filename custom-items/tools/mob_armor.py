"""몹 갑옷 세트 만들기: python3 custom-items/tools/mob_armor.py

몹 전리품(custom-items/mob-loot)으로 만드는 갑옷 7벌 (투구·흉갑·각반·부츠).
세트마다 비슷한 몹 여러 마리의 재료를 섞어 쓴다. 세트와 재료는 armor_recipes.py 에 있다.
  - 부위마다: 방어력·방어 강도 (등급별) + 세트다운 작은 능력치 (예: 낙하 피해 감소, 물속 이동)
  - 네 부위를 다 입으면: 세트 효과 (mob_armor.sk 가 1초마다 확인해서 건다)
  - 제작: 대장장이 작업대 근처에서 /갑옷 (재료는 인벤토리에서 빠진다)

만드는 것
  custom-items/mob-armor/resourcepack/        아이콘(16x16), 입은 모습(64x32), 바닐라 갑옷과 같은 크기, 아이템·장비 정의 (네임스페이스 mobarmor:)
  custom-items/mob-armor/몹갑옷_리소스팩.zip
  custom-items/mob-armor/skript/mob_armor.sk   제작 명령어, 세트 효과
  custom-items/mob-armor/README.md, give_commands.txt, preview.png (아이콘), worn_*.png 는 render 스크립트가 따로
"""

import json
import os
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armor_recipes as AR                               # noqa: E402
import mob_loot as ml                                    # noqa: E402
from loot_icons import mix   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "mob-armor")
RP = os.path.join(OUT, "resourcepack")
NS = "mobarmor"

PIECES = [  # (아이디, 이름, 바탕 아이템, 장착 칸, 속성 칸)
    ("helmet", "투구", "leather_helmet", "head", "head"),
    ("chestplate", "흉갑", "leather_chestplate", "chest", "chest"),
    ("leggings", "각반", "leather_leggings", "legs", "legs"),
    ("boots", "부츠", "leather_boots", "feet", "feet"),
]
# 등급별 (투구, 흉갑, 각반, 부츠) 방어력, 부위당 방어 강도, 내구도 배수
TIER_STATS = {
    1: ((2, 4, 3, 1), 0.0, 10),
    2: ((2, 5, 4, 2), 0.0, 15),
    3: ((3, 6, 5, 2), 1.0, 22),
    4: ((3, 8, 6, 3), 2.0, 33),
    5: ((4, 8, 7, 3), 3.0, 40),
}
DURA = {"helmet": 11, "chestplate": 16, "leggings": 15, "boots": 13}
BONUS_TEXT = {
    "speed1": "신속 I", "jump1": "점프 강화 I", "fireres": "화염 저항", "venom": "때린 적을 40% 확률로 3초 동안 중독",
    "glide": "높은 곳에서 떨어지면 느린 낙하 (웅크리면 끔)", "water_breath": "물속에서 수중 호흡",
    "cold": "가루눈 추위 피해 없음", "sprint_strength": "달리는 동안 힘 I", "water_strength1": "물속에서 힘 I",
    "water_strength2": "물속에서 힘 II", "water_resist1": "물속에서 저항 I", "water_resist2": "물속에서 저항 II",
    "rage": "체력이 5칸 이하면 힘 II", "day_regen": "낮에 재생 I", "resist1": "저항 I", "strength1": "힘 I",
    "regen": "재생 I", "nolevi": "공중 부양에 걸리지 않음",
}
ATTR_TEXT = {
    "movement_speed": "이동 속도", "attack_damage": "공격력", "burning_time": "불타는 시간", "safe_fall_distance": "안전 낙하 높이",
    "fall_damage_multiplier": "낙하 피해", "water_movement_efficiency": "물속 이동", "oxygen_bonus": "숨 참기",
    "knockback_resistance": "밀치기 저항", "max_health": "최대 체력",
}

def all_sets():
    """armor_recipes.ARMOR_SETS 에 재료 이름, 재료를 주는 몹, 등급 이름·색을 붙인다."""
    names = {m[r][0]: m[r][1] for m in ml.MOBS for r in ("main", "core")}
    owner = {m[r][0]: m["name"] for m in ml.MOBS for r in ("main", "core")}
    tier_name = {v[1]: k for k, v in ml.TIERS.items()}
    used = [mid for st in AR.ARMOR_SETS for need in st["recipe"].values() for mid, _ in need]
    missing = sorted(set(names) - set(used))
    assert not missing, f"어느 세트에도 안 쓰이는 재료: {missing}"
    out = []
    for st in AR.ARMOR_SETS:
        s = dict(st)
        s["need"] = {pid: [(names[mid], n) for mid, n in st["recipe"][pid]] for pid, *_ in PIECES}
        mobs = []
        for pid, *_ in PIECES:
            for mid, _ in st["recipe"][pid]:
                if owner[mid] not in mobs:
                    mobs.append(owner[mid])
        tn = tier_name[st["tier"]]
        s.update(cmd=st["name"].replace(" ", ""), mobs=mobs, tier_name=tn, color=ml.TIERS[tn][0])
        out.append(s)
    return out


# ---------------------------------------------------------------- 아이템 컴포넌트
def attr_line(a, v, op):
    name = ATTR_TEXT[a]
    if a in ("burning_time", "fall_damage_multiplier"):
        return f"{name} {round(v * 100):+d}%"
    if op == "add_multiplied_base":
        return f"{name} {v * 100:+.1f}%".replace(".0%", "%")
    if a == "knockback_resistance":
        return f"{name} {round(v * 10, 2):+g}"
    if a == "max_health":
        return f"{name} {v / 2:+g}칸"
    if a == "safe_fall_distance":
        return f"{name} {v:+g}블록"
    if a == "oxygen_bonus":
        return f"{name} {v:+g}"
    return f"{name} {v:+g}"


def piece_name(s, p):
    return f"{s['name']} {p[1]}"


def lore(s, p):
    g = lambda t, c="gray", **kw: dict({"text": t, "color": c, "italic": False}, **kw)
    kv = lambda k, v, c="white": {"text": "", "italic": False, "extra": [g(k, "dark_gray"), g(v, c)]}
    out = [g(f"{s['tier_name']} 등급 · {s['name']} 갑옷", s["color"]), g("")]
    extras = list(s["attrs"]) + (list(s.get("helm", [])) if p[0] == "helmet" else [])
    out.append(g("부위 능력", "gold", bold=True))
    for a, v, op in extras:
        out.append(kv("  · ", attr_line(a, v, op), "white"))
    out.append(g(""))
    out.append(g("세트 효과 (네 부위 모두)", "gold", bold=True))
    for b in s["bonus"]:
        out.append(kv("  · ", BONUS_TEXT[b], "aqua"))
    out.append(g(""))
    out.append(g("재료", "yellow", bold=True))
    for name, n in s["need"][p[0]]:
        out.append(kv("  · ", f"{name} {n}", "white"))
    out.append({"text": s["flavor"], "color": "gray", "italic": True})
    return out


def components(s, p):
    pid, pname, base, slot, aslot = p
    armor, tough, mult = TIER_STATS[s["tier"]]
    idx = [q[0] for q in PIECES].index(pid)
    mods = [{"type": "minecraft:armor", "amount": float(armor[idx]), "operation": "add_value", "slot": aslot,
             "id": f"{NS}:{s['key']}_{pid}_armor"}]
    if tough:
        mods.append({"type": "minecraft:armor_toughness", "amount": tough, "operation": "add_value", "slot": aslot,
                     "id": f"{NS}:{s['key']}_{pid}_toughness"})
    if s["tier"] >= 5:
        mods.append({"type": "minecraft:knockback_resistance", "amount": 0.1, "operation": "add_value", "slot": aslot,
                     "id": f"{NS}:{s['key']}_{pid}_kb_tier"})
    for a, v, op in list(s["attrs"]) + (list(s.get("helm", [])) if pid == "helmet" else []):
        mods.append({"type": f"minecraft:{a}", "amount": v, "operation": op, "slot": aslot,
                     "id": f"{NS}:{s['key']}_{pid}_{a}"})
    comps = {
        "minecraft:item_model": f"{NS}:{s['key']}_{pid}",
        "minecraft:custom_name": {"text": piece_name(s, p), "color": s["color"], "italic": False},
        "minecraft:lore": lore(s, p),
        "minecraft:equippable": {"slot": slot, "asset_id": f"{NS}:{s['key']}",
                                 "equip_sound": "minecraft:item.armor.equip_leather"},
        "minecraft:attribute_modifiers": mods,
        "minecraft:max_damage": DURA[pid] * mult,
        # 모루에서 몹 재료(바탕 아이템 debug_stick)로 고칠 수 있다
        "minecraft:repairable": {"items": "minecraft:debug_stick"},
        "minecraft:enchantment_glint_override": False,
        "minecraft:custom_data": {"mob_armor": {"set": s["key"], "piece": pid, "tier": s["tier"]}},
        # 바닐라 능력치 줄(머리에 있을 때: ...)은 숨기고 설명에 정리해 둔다
        "minecraft:tooltip_display": {"hidden_components": ["minecraft:attribute_modifiers", "minecraft:dyed_color"]},
    }
    if s.get("fireproof"):                       # 불, 용암에 타 없어지지 않음
        comps["minecraft:damage_resistant"] = {"types": "#minecraft:is_fire"}
    return comps


def stat_lines(s, p):
    """설명 맨 위에 방어력 줄 (바닐라 줄을 숨겨서 직접 적는다)."""
    armor, tough, _ = TIER_STATS[s["tier"]]
    idx = [q[0] for q in PIECES].index(p[0])
    t = f"방어력 {armor[idx]}" + (f" · 방어 강도 {tough:g}" if tough else "") + \
        (" · 밀치기 저항 +1" if s["tier"] >= 5 else "")
    return {"text": "", "italic": False, "extra": [{"text": t, "color": "blue", "italic": False}]}


def full_components(s, p):
    c = components(s, p)
    c["minecraft:lore"] = [c["minecraft:lore"][0], stat_lines(s, p)] + c["minecraft:lore"][1:]
    return c


def give_command(s, p):
    comps = ",".join(f"{k}={ml.snbt(v)}" for k, v in full_components(s, p).items())
    return f"/give @s minecraft:{p[2]}[{comps}]"


# ---------------------------------------------------------------- 바닐라 느낌 색
# 바닐라 아이템처럼: 한 재료 색에서 뽑은 6단계 (테두리는 검정이 아니라 그 재료의 가장 어두운 색)
def ramp(base):
    r, g, b = base
    warm = (min(255, r + 40), min(255, g + 36), min(255, b + 24))
    cool = (max(0, r - 30), max(0, g - 22), max(0, b - 6))
    return {
        "o": mix(cool, (0, 0, 0), 0.62),       # 테두리
        "d": mix(cool, (0, 0, 0), 0.32),       # 그늘
        "m": mix(base, cool, 0.55),            # 반그늘
        "b": base,                             # 바탕
        "l": mix(base, warm, 0.6),             # 밝은 면
        "h": mix(warm, (255, 255, 255), 0.35),  # 반짝이는 모서리
    }


def palette(s):
    """템플릿 글자 -> 색. 소문자는 재료, 대문자/t/u 는 테두리 장식(trim)."""
    mat, tr = ramp(s["base"]), ramp(s["trim"])
    p = dict(mat)
    p.update({"t": tr["b"], "u": tr["l"], "T": tr["d"], "O": tr["o"]})
    return p, mat, ramp(s["accent"])


# ---------------------------------------------------------------- 아이콘 (16x16, 바닐라 갑옷 아이콘 같은 크기와 짜임)
# . 빈칸  o 테두리  d 그늘  m 반그늘  b 바탕(무늬가 들어가는 칸)  l 밝은 면  h 모서리 빛
# t/u/T 장식 띠 (바탕/밝게/어둡게)  a/A/x 문장·버클 (무늬색 바탕/밝게/어둡게)
ICONS = {
    "helmet": [
        "................",
        "................",
        "................",
        "....oooooooo....",
        "...ohhlhllbmo...",
        "..ohllbhmbbbmo..",
        "..olbbblmbbbmo..",
        "..olbbblmbbmdo..",
        "..ouuttAattTTo..",
        "..outooooootTo..",
        "..olbo....obdo..",
        "..olbo....omdo..",
        "..ouTo....otTo..",
        "..oooo....oooo..",
        "................",
        "................",
    ],
    "chestplate": [
        "................",
        "..oooo....oooo..",
        ".ohllbo..obbmdo.",
        "ohhllbuttTbbmmdo",
        "ohllbbbAabbbmmdo",
        "olbbbbbaxbbbmmdo",
        "outoobbdobbmooTo",
        "oooolbbbbbbmoooo",
        "...olbbbbbbmo...",
        "...omddddddmo...",
        "...olbbbbbmdo...",
        "...olbbbbbmdo...",
        "...ouuuAatTTo...",
        "...oooooooooo...",
        "................",
        "................",
    ],
    "leggings": [
        "................",
        "................",
        "...oooooooooo...",
        "...ouuuAatTTo...",
        "...olbbbbbbmo...",
        "...olbbbbbbmo...",
        "...olbbooobmo...",
        "...olbo..obmo...",
        "...ouuo..ouTo...",
        "...olbo..obdo...",
        "...olbo..omdo...",
        "...olbo..omdo...",
        "...outo..otTo...",
        "...oooo..oooo...",
        "................",
        "................",
    ],
    "boots": [
        "................",
        "................",
        "................",
        "................",
        ".ooooo...ooooo..",
        ".ouuTo...ouuTo..",
        ".oTTTo...oTTTo..",
        ".olbmo...olbmo..",
        ".olbmo...olbmo..",
        ".olbmo...olbmo..",
        "oolbmo..oolbmo..",
        "ohlbbmo.ohlbbmo.",
        "olbbbdo.olbbbdo.",
        "oTTTTTo.oTTTTTo.",
        "ooooooo.ooooooo.",
        "................",
    ],
}
# 투구 장식: (색 이름, 글자 템플릿). 색 이름: base/trim/accent 또는 (r,g,b). 템플릿의 o d b l 은 그 색의 단계
DECOS = {
    "antlers": ((196, 168, 124), [
        ".o..o......o..o.",
        ".lo.ol....lo.ol.",
        "..olo......olo..",
        "...o........o...",
    ]),
    "horns": ((70, 64, 60), [
        "................",
        "o..............o",
        "lo............ol",
        ".lo..........ol.",
    ]),
    "palm": ((196, 168, 124), [
        "o.o.o......o.o.o",
        "olbllo....olblbo",
        ".obbo......obbo.",
        "..oo........oo..",
    ]),
    "ears": ("base", [
        "................",
        "...o........o...",
        "..olo......olo..",
        "..obo......obo..",
    ]),
    "crest": ("trim", [
        "......o.o.......",
        ".....olobo......",
        "......olo.......",
        "......obo.......",
    ]),
    "fin": ("base", [
        "........o.......",
        ".......olo......",
        "......olbo......",
        ".....olbbo......",
    ]),
    "spikes": ("trim", [
        "................",
        ".......o........",
        ".....o.lo.o.....",
        "....olobolbo....",
    ]),
    "ridge": ("accent", [
        "................",
        "................",
        "......o.o.......",
        ".....olobo......",
    ]),
    "halo": ((240, 198, 80), [
        "....oooooooo....",
        "...ohllllllho...",
        "....oooooooo....",
        "................",
    ]),
    "wings": ("trim", [
        "................",
        "o..............o",
        "lo............ol",
        "blo..........olb",
    ]),
    "mane": ("accent", [
        "................",
        "................",
        "................",
        "................",
    ]),
    "fangs": None, "tusks": None, "none": None,
}


def motif(s, x, y, region=""):
    """재료 칸 (x, y) 의 무늬: None 이면 그대로, 아니면 'l' 'm' 'd' 'h' 'a'(무늬색) 'A'(무늬색 밝게)."""
    pt = s["pattern"]
    if pt == "hide":                                                        # 가죽 결: 짧은 가로 결
        return "l" if y % 4 == 1 and (x + y) % 6 < 3 else None
    if pt == "slick":
        return "l" if (x - y) % 9 == 0 else None                           # 젖은 광택 줄
    if pt == "fur" or pt == "fur_silver" or pt == "fur_hump":                # 엇갈린 짧은 털 가닥 (세로 두 칸)
        if x % 3 == (y // 3) % 3 and y % 3 != 2:
            return "l" if pt == "fur_silver" else "m"                     # 회색곰·눈표범: 밝은 털끝
        return None
    if pt == "fur_long":
        return "m" if x % 2 == 0 and (y + x // 2) % 5 != 0 else None
    if pt == "fur_rosette":                                                 # 눈표범: 작은 ㄱ자 무늬
        cx, cy = x % 5, (y + (x // 5) % 2 * 2) % 5
        return "a" if (cx, cy) in ((0, 0), (1, 0), (0, 1)) else None
    if pt == "diamond":
        return "a" if abs(x % 6 - 3) + abs(y % 6 - 3) == 3 else None        # 마름모 그물
    if pt == "gel":                                                         # 비스듬한 점액 광택 줄
        return "l" if (x + y) % 5 == 0 else None
    if pt == "feather":
        return "m" if (y + abs(x % 4 - 2)) % 3 == 0 else None
    if pt == "membrane":
        return "a" if (x + y) % 4 == 0 else None
    if pt == "shark":
        return "m" if (x + y) % 4 == 0 else None
    if pt == "grid":
        if x % 3 == 0 or y % 3 == 0:
            return "m"
        return "l" if x % 3 == 1 and y % 3 == 1 else None
    if pt == "mane":
        return "a" if (x + (y // 3) % 2) % 2 == 0 else None
    if pt == "wrinkle":
        return "m" if (y + (x // 3) % 2) % 3 == 0 else None
    if pt == "orca":
        return None
    if pt == "ridge":
        if y % 3 == 0:
            return "m"
        return "l" if (x + y) % 6 == 1 else None
    if pt == "void":                                                        # 빛나는 가로 이음매 + 어두운 세로 이음매
        if y % 4 == 3:
            return "a"
        return "d" if x % 4 == (0 if (y // 4) % 2 else 2) else None
    if pt == "baleen":
        return "d" if y % 3 == 0 else ("l" if y % 3 == 1 and x % 5 else None)
    return None


def _put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), tuple(c) + (255,))


def icon(s, pid):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    pal, mat, acc = palette(s)
    tpl = ICONS[pid]
    for y, row in enumerate(tpl):
        assert len(row) == 16, (pid, y, row)
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            c = {"a": acc["b"], "A": acc["h"], "x": acc["d"]}.get(ch) or pal[ch]
            if ch in "bml":
                mo = motif(s, x, y, pid) if ch == "b" else None
                if s["pattern"] == "fur_hump" and y < (6 if pid == "chestplate" else 5) and pid != "boots":
                    c = mat["d"] if ch != "l" else mat["m"]
                if s["pattern"] == "orca" and _orca_white(pid, x, y):
                    c = acc["b"] if ch != "m" else acc["m"]
                elif mo in ("l", "m", "d", "h"):
                    c = mat[mo] if not (mo == "m" and ch == "m") else mat["d"]
                elif mo == "a":
                    c = acc["b"]
                elif mo == "A":
                    c = acc["l"]
            _put(img, x, y, c)
    if pid == "helmet":
        _helmet_deco(img, s)
    return img


def _orca_white(pid, x, y):
    if pid == "chestplate":
        return 6 <= x <= 9 and y >= 7 + abs(x - 7.5) * 0.8
    if pid == "helmet":
        return y in (6, 7) and x in (4, 5, 10, 11)
    if pid == "boots":
        return False
    return False


def _helmet_deco(img, s):
    d = s["deco"]
    spec = DECOS.get(d)
    if d == "fangs":                       # 볼 보호대 끝에 하얀 독니
        for x in (5, 10):
            _put(img, x, 12, ramp((236, 232, 214))["l"])
            _put(img, x, 13, ramp((236, 232, 214))["m"])
        return
    if d == "tusks":                       # 볼 옆으로 휜 엄니
        t = ramp((238, 230, 206))
        for (x, y, k) in ((2, 13, "l"), (3, 14, "b"), (4, 14, "m"), (13, 13, "l"), (12, 14, "b"), (11, 14, "m")):
            _put(img, x, y, t[k])
        for (x, y) in ((1, 13), (2, 14), (3, 15), (4, 15), (5, 14), (14, 13), (13, 14), (12, 15), (11, 15), (10, 14),
                       (1, 12), (14, 12)):
            if img.getpixel((x, y))[3] == 0:
                _put(img, x, y, t["o"])
        return
    if d == "mane":                        # 투구 둘레로 늘어진 갈기
        a = ramp(s["accent"])
        for y in range(4, 13):
            for x in (0, 1, 14, 15):
                if (x in (1, 14)) or y > 5:
                    _put(img, x, y, a["l" if (x + y) % 3 == 0 else ("b" if x in (1, 14) else "m")])
        for x in range(4, 12):
            _put(img, x, 2, a["o"])
            _put(img, x, 3, a["l" if x % 2 else "b"])
        return
    if not spec:
        return
    colname, tpl = spec
    base = s[colname] if isinstance(colname, str) else colname
    r = ramp(base)
    for y, row in enumerate(tpl):
        assert len(row) == 16, (d, row)
        for x, ch in enumerate(row):
            if ch != "." and img.getpixel((x, y))[3] == 0:
                _put(img, x, y, r[ch])


# ---------------------------------------------------------------- 입은 모습 (바닐라 갑옷 텍스처 배치, 64x32)
def box_faces(u, v, w, h, d):
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + d + w + d, v + d, w, h)}


HEAD = box_faces(0, 0, 8, 8, 8)
BODY = box_faces(16, 16, 8, 12, 4)
ARM = box_faces(40, 16, 4, 12, 4)
LEG = box_faces(0, 16, 4, 12, 4)


# 면마다 "판 배치도"를 글자로 만들고 색으로 바꾼다.
#   재료: o d m b l h  (b 칸에만 세트 무늬가 들어간다)
#   장식 띠(trim): t u T O     문장·보석(accent): a A x
#   그 밖: (r, g, b) 튜플은 그 색 그대로, None 은 빈칸
def _grid(w, h, fill=None):
    return [[fill] * w for _ in range(h)]


def _plate(g, x0, y0, x1, y1, top="l", body="b", bottom="d", left="m", right="m", corner=None):
    """[x0, x1) x [y0, y1) 에 판 한 장: 윗모서리 밝게, 아랫모서리 어둡게, 옆모서리 반그늘."""
    for j in range(y0, y1):
        for i in range(x0, x1):
            c = body
            if x1 - x0 > 2 and i == x0:
                c = left
            elif x1 - x0 > 2 and i == x1 - 1:
                c = right
            if y1 - y0 > 1 and j == y0:
                c = top
            elif y1 - y0 > 2 and j == y1 - 1:
                c = bottom
            g[j][i] = c
    if corner:
        g[y0][x0] = corner


def _row(g, j, code, x0=0, x1=None):
    for i in range(x0, len(g[0]) if x1 is None else x1):
        g[j][i] = code


def _deco_ramp(s):
    spec = DECOS.get(s["deco"])
    if not spec:
        return None
    col = spec[0]
    return ramp(s[col] if isinstance(col, str) else col)


IVORY = ramp((238, 230, 206))


# ---- 투구
def _head_top(s):
    g = _grid(8, 8)
    _plate(g, 0, 0, 8, 8, top="m", bottom="u", body="b", left="m", right="m")   # j=7 이 앞(이마 쪽)
    _row(g, 7, "u")
    d, dr = s["deco"], _deco_ramp(s)
    if d in ("crest", "fin", "ridge", "spikes"):            # 정수리를 따라 앞에서 뒤로 볏
        for j in range(0, 7):
            g[j][3], g[j][4] = dr["l"], dr["m"]
        if d == "spikes":
            for j in range(1, 7, 2):
                g[j][3] = dr["h"]
    elif d in ("antlers", "palm", "horns"):                  # 뿔 뿌리 받침
        for x0 in (0, 6):
            for j in (3, 4, 5):
                for i in (x0, x0 + 1):
                    g[j][i] = dr["l"] if j == 3 else (dr["b"] if j == 4 else dr["d"])
    elif d == "ears":                                        # 귀 덮개 (세모)
        for (i, j) in ((0, 3), (0, 4), (1, 4), (7, 3), (7, 4), (6, 4)):
            g[j][i] = "l"
        for (i, j) in ((0, 5), (1, 5), (2, 5), (7, 5), (6, 5), (5, 5)):
            g[j][i] = "d"
    elif d == "halo":                                        # 머리 위 금빛 고리
        gold = ramp((240, 198, 80))
        for i in range(1, 7):
            g[1][i] = gold["h"]
            g[6][i] = gold["b"]
        for j in range(2, 6):
            g[j][1] = gold["l"]
            g[j][6] = gold["m"]
    elif d == "mane":
        a = ramp(s["accent"])
        for j in range(0, 3):
            for i in range(8):
                g[j][i] = a["b" if (i + j) % 3 else "l"]
    return g


def _head_front(s):
    g = _grid(8, 8)
    _plate(g, 0, 0, 8, 2, top="h", body="l", bottom="b")                 # 이마 판
    _row(g, 2, "t")
    g[2][0], g[2][7] = "T", "T"
    for i, side in ((0, "l"), (7, "m")):                                 # 볼 보호대
        for j in range(3, 8):
            g[j][i] = side
        g[7][i] = "T"
    if s["tier"] >= 3:                                                   # 코 보호대
        g[3][3], g[3][4] = "u", "t"
        g[4][3], g[4][4] = "t", "T"
    if s["tier"] >= 4:                                                   # 이마 문장
        g[0][3], g[0][4] = "A", "a"
        g[1][3], g[1][4] = "a", "x"
    if s["deco"] in ("fangs", "tusks"):
        for i in (0, 7):
            g[6][i], g[7][i] = IVORY["l"], IVORY["m"]
    if s["deco"] in ("crest", "fin", "ridge", "spikes"):
        dr = _deco_ramp(s)
        g[0][3], g[0][4] = dr["h"], dr["l"]
    return g


def _head_side(s, front_right):
    """옆면 8x8. front_right=True 면 오른쪽 끝(i=7)이 얼굴 쪽."""
    g = _grid(8, 8)
    _plate(g, 0, 0, 8, 6, top="l", bottom="d")
    _row(g, 6, "t")
    _row(g, 7, "T")
    f = (lambda i: 7 - i) if front_right else (lambda i: i)              # 앞에서부터 i 번째 칸
    # 볼 보호대: 얼굴 쪽 세 칸이 따로 솟은 판
    for j in range(2, 8):
        for k in range(3):
            g[j][f(k)] = "l" if j == 2 else ("m" if j == 7 else ("b" if k < 2 else "m"))
        g[j][f(3)] = "d" if j < 7 else "T"
    g[7][f(0)], g[7][f(1)], g[7][f(2)] = "T", "T", "T"
    g[2][f(3)] = "d"
    d = s["deco"]
    if d in ("antlers", "palm", "horns"):
        dr = _deco_ramp(s)
        g[0][f(2)], g[0][f(3)] = dr["l"], dr["b"]
        g[1][f(2)], g[1][f(3)] = dr["b"], dr["d"]
    elif d == "wings":                                                    # 뒤쪽으로 뻗은 날개깃 줄
        tr = ramp(s["trim"])
        for k, j in ((4, 1), (5, 2), (6, 3), (4, 3), (5, 4), (6, 5), (7, 4)):
            g[j][f(k)] = tr["l"]
    elif d == "mane":
        a = ramp(s["accent"])
        for j in range(0, 8):
            for k in range(3, 8):
                g[j][f(k)] = a["l" if (k + j) % 4 == 0 else ("b" if k % 2 else "m")]
    elif d == "tusks":
        g[6][f(0)], g[7][f(0)], g[7][f(1)] = IVORY["l"], IVORY["b"], IVORY["m"]
    elif d == "ears":
        g[0][f(3)], g[0][f(4)] = "h", "l"
    return g


def _head_back(s):
    g = _grid(8, 8)
    _plate(g, 0, 0, 8, 5, top="l", bottom="d")
    _plate(g, 0, 5, 8, 7, top="l", body="m", bottom="m")                 # 목 가리개
    _row(g, 7, "T")
    d = s["deco"]
    if d in ("crest", "fin", "ridge", "spikes"):
        dr = _deco_ramp(s)
        for j in range(0, 5):
            g[j][3], g[j][4] = dr["b"], dr["m"]
    elif d == "mane":
        a = ramp(s["accent"])
        for j in range(8):
            for i in range(8):
                g[j][i] = a["l" if (i + j) % 4 == 0 else ("b" if i % 2 else "m")]
    elif d == "wings":
        tr = ramp(s["trim"])
        for i in (1, 6):
            for j in range(1, 5):
                g[j][i] = tr["l" if j == 1 else "b"]
    return g


# ---- 흉갑
def _body_front(s):
    g = _grid(8, 12)
    _row(g, 0, "u")
    g[0][0], g[0][7] = "t", "t"
    _plate(g, 0, 1, 4, 6, top="l", bottom="d", left="l", right="m", corner="h")   # 왼 가슴판
    _plate(g, 4, 1, 8, 6, top="l", bottom="d", left="m", right="d")               # 오른 가슴판
    for j in range(1, 6):                                                           # 가운데 이음매 + 문장
        g[j][3], g[j][4] = "d", "o"
    g[2][3], g[2][4] = "A", "a"
    g[3][3], g[3][4] = "a", "x"
    g[4][3], g[4][4] = "x", "x"
    if s["tier"] >= 3:
        g[1][3], g[1][4] = "u", "t"
        g[5][3], g[5][4] = "t", "T"
    for y in (6, 8):                                                                # 배 쪽 겹판 두 장
        _plate(g, 0, y, 8, y + 2, top="b", bottom="d", left="m", right="m")
    _row(g, 10, "t")
    _row(g, 11, "T")
    g[10][3], g[10][4] = "u", "u"                                                   # 허리띠 버클
    g[11][3], g[11][4] = "t", "t"
    return g


def _body_back(s):
    g = _grid(8, 12)
    _row(g, 0, "u")
    _plate(g, 0, 1, 8, 7, top="l", bottom="d")
    for j in range(1, 7):                                                           # 등줄기
        g[j][3], g[j][4] = "l", "d"
    g[1][3] = "h"
    _plate(g, 0, 7, 8, 10, top="b", bottom="d")
    _row(g, 10, "t")
    _row(g, 11, "T")
    return g


def _body_side(s):
    g = _grid(4, 12)
    _plate(g, 0, 0, 4, 6, top="l", bottom="d")
    for y in (6, 8):
        _plate(g, 0, y, 4, y + 2, top="b", bottom="d")
    _row(g, 10, "t")
    _row(g, 11, "T")
    return g


def _body_top(s):
    g = _grid(8, 4)
    _plate(g, 0, 0, 8, 4, top="m", bottom="u", body="l", left="b", right="b")
    return g


def _arm(s, face):
    """어깨받이: 두 겹 판 (위 큰 판 + 아래 작은 판) + 끝 장식 띠."""
    g = _grid(4, 5)
    _plate(g, 0, 0, 4, 3, top="h" if face != "back" else "l", bottom="d", left="l", right="m")
    _plate(g, 0, 3, 4, 4, top="b", body="b")
    _row(g, 3, "m")
    _row(g, 4, "t" if s["tier"] < 4 else "u")
    return g


def _arm_top(s):
    g = _grid(4, 4)
    _plate(g, 0, 0, 4, 4, top="l", body="l", bottom="b", left="b", right="m", corner="h")
    return g


# ---- 각반 (humanoid_leggings): 허리 + 허벅지/무릎/정강이
def _waist(s, face):
    w = 8 if face in ("front", "back") else 4
    g = _grid(w, 5)
    _row(g, 0, "u")
    _row(g, 1, "T")
    if face == "front":
        g[0][3], g[0][4] = "A", "a"                     # 허리띠 버클
        g[1][3], g[1][4] = "a", "x"
        _plate(g, 0, 2, 4, 5, top="l", bottom="d")      # 앞 허리 판 두 장
        _plate(g, 4, 2, 8, 5, top="l", bottom="d")
        g[2][3] = g[3][3] = g[4][3] = "d"
    else:
        _plate(g, 0, 2, w, 5, top="l", bottom="d")
    return g


def _leg(s, face):
    g = _grid(4, 10)
    _plate(g, 0, 0, 4, 5, top="l", bottom="d", left="l" if face != "back" else "m")
    if face == "back":
        _plate(g, 0, 5, 4, 8, top="m", bottom="d")
    else:                                                  # 무릎 받이
        _row(g, 5, "u")
        _row(g, 6, "t")
        _row(g, 7, "T")
        if face == "front" and s["tier"] >= 3:
            g[6][1], g[6][2] = "A", "a"
    _plate(g, 0, 8, 4, 10, top="b", bottom="T")
    return g


# ---- 부츠: 다리 아래 다섯 줄 (위 발목 띠 + 신발 + 밑창)
def _boot(s, face):
    g = _grid(4, 5)
    _row(g, 0, "u")
    _row(g, 1, "T")
    _plate(g, 0, 2, 4, 4, top="l", bottom="b", left="l", right="m")
    if face == "front":                                    # 앞코
        _row(g, 3, "m")
        g[2][1], g[2][2] = "h", "l"
    _row(g, 4, "O")
    return g


def _paint(img, s, rect, g, face, j0=0):
    x0, y0, w, h = rect
    pal, mat, acc = palette(s)
    for j, row in enumerate(g):
        for i, c in enumerate(row):
            if c is None:
                continue
            gx, gy = x0 + i, y0 + j0 + j
            if isinstance(c, tuple):
                col = c
            elif c == "b":
                col = mat["b"]
                mo = motif(s, gx, gy, face)
                if mo in ("l", "m", "d", "h"):
                    col = mat[mo]
                elif mo == "a":
                    col = acc["b"]
                elif mo == "A":
                    col = acc["l"]
            elif c in "odmlh":
                col = mat[c]
            elif c in "tuTO":
                col = pal[c]
            else:
                col = {"a": acc["b"], "A": acc["h"], "x": acc["d"]}[c]
            if isinstance(c, str) and c in "odmblh":
                if s["pattern"] == "fur_hump" and (face.startswith(("head", "arm")) or
                                                   (face.startswith("body") and j0 + j < 5)):
                    col = mix(col, (0, 0, 0), 0.3)
                if s["pattern"] == "orca" and _orca_worn(face, i, j0 + j, w):
                    col = acc["b"] if c not in "dmo" else acc["m"]
            _put(img, gx, gy, col)


def _orca_worn(face, i, j, w):
    if face == "body_front":
        return 6 <= j <= 9 and abs(i - 3.5) <= 3.5 - (j - 6) * 0.8
    if face in ("head_right", "head_left"):
        cx = 5 if face == "head_right" else 2
        return abs(i - cx) <= 1 and j in (3, 4)
    return False


def worn_textures(s):
    """(humanoid, humanoid_leggings) 두 장. 투구·흉갑·부츠는 humanoid, 각반은 humanoid_leggings."""
    a = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    _paint(a, s, HEAD["top"], _head_top(s), "head_top")
    _paint(a, s, HEAD["front"], _head_front(s), "head_front")
    _paint(a, s, HEAD["right"], _head_side(s, True), "head_right")
    _paint(a, s, HEAD["left"], _head_side(s, False), "head_left")
    _paint(a, s, HEAD["back"], _head_back(s), "head_back")
    _paint(a, s, BODY["top"], _body_top(s), "body_top")
    _paint(a, s, BODY["front"], _body_front(s), "body_front")
    _paint(a, s, BODY["back"], _body_back(s), "body_back")
    for f in ("right", "left"):
        _paint(a, s, BODY[f], _body_side(s), "body_" + f)
    _paint(a, s, ARM["top"], _arm_top(s), "arm_top")
    for f in ("right", "front", "left", "back"):
        _paint(a, s, ARM[f], _arm(s, f), "arm_" + f)
    for f in ("right", "front", "left", "back"):
        _paint(a, s, LEG[f], _boot(s, f), "leg_" + f, j0=7)
    g = _grid(4, 4, "O")
    _paint(a, s, LEG["bottom"], g, "leg_bottom")
    b = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    for f in ("front", "back", "right", "left"):
        _paint(b, s, BODY[f], _waist(s, f), "waist", j0=7)
    for f in ("right", "front", "left", "back"):
        _paint(b, s, LEG[f], _leg(s, f), "leg_" + f)
    return a, b


# ---------------------------------------------------------------- 리소스팩
def write_pack(sets):
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    base = os.path.join(RP, "assets", NS)
    paths = {k: os.path.join(base, *v) for k, v in {
        "tex": ("textures", "item"), "mdl": ("models", "item"), "items": ("items",), "eq": ("equipment",),
        "hum": ("textures", "entity", "equipment", "humanoid"),
        "leg": ("textures", "entity", "equipment", "humanoid_leggings")}.items()}
    for p in paths.values():
        os.makedirs(p)
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"description": "몹 갑옷 세트 (mobarmor:*)", "pack_format": 46,
                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for s in sets:
        a, b = worn_textures(s)
        a.save(os.path.join(paths["hum"], s["key"] + ".png"))
        b.save(os.path.join(paths["leg"], s["key"] + ".png"))
        with open(os.path.join(paths["eq"], s["key"] + ".json"), "w") as f:
            json.dump({"layers": {"humanoid": [{"texture": f"{NS}:{s['key']}"}],
                                  "humanoid_leggings": [{"texture": f"{NS}:{s['key']}"}]}}, f, indent=2)
            f.write("\n")
        for p in PIECES:
            iid = f"{s['key']}_{p[0]}"
            icon(s, p[0]).save(os.path.join(paths["tex"], iid + ".png"))
            with open(os.path.join(paths["mdl"], iid + ".json"), "w") as f:
                json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{iid}"}}, f, indent=2)
                f.write("\n")
            with open(os.path.join(paths["items"], iid + ".json"), "w") as f:
                json.dump({"model": {"type": "minecraft:model", "model": f"{NS}:item/{iid}"}}, f, indent=2)
                f.write("\n")
    zp = os.path.join(OUT, "몹갑옷_리소스팩.zip")
    with zipfile.ZipFile(zp, "w") as z:
        for d, _, files in sorted(os.walk(RP)):
            for fn in sorted(files):
                full = os.path.join(d, fn)
                with open(full, "rb") as f:
                    z.writestr(ml.zinfo(os.path.relpath(full, RP).replace(os.sep, "/")), f.read())


# ---------------------------------------------------------------- Skript
def sk(s_):
    return s_.replace('"', '""').replace("%", "%%")


def write_skript(sets):
    L = []
    w = L.append
    w("# 몹 갑옷 세트 (Skript 2.17 이상, Paper 26.3). custom-items/tools/mob_armor.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.")
    w("# 넣을 곳: plugins/Skript/scripts/mob_armor.sk  ->  /sk reload mob_armor")
    w("# 모양은 몹 갑옷 리소스팩(mobarmor:*), 재료는 몹 전리품(loot:*) 이 있어야 한다.")
    w("#")
    w("#   /갑옷                       갑옷 세트 목록 (클릭하면 만들기)")
    w("#   /갑옷 <세트>                그 세트에 필요한 재료와 세트 효과")
    w("#   /갑옷 <세트> <부위>         만들기 (부위: 투구 흉갑 각반 부츠, 대장장이 작업대 근처에서)")
    w("#   /갑옷 <세트> 전부 <플레이어>  (오피) 재료 없이 한 벌 주기")
    w("")
    w("options:")
    w("\t# 대장장이 작업대 몇 칸 안에서만 만들 수 있나 (0 이면 아무 데서나)")
    w("\ttable_radius: 5")
    w("")
    w("# ---------------------------------------------------------------- 세트 정보")
    w("on load:")
    w("\tdelete {-mobarmor::*}")
    for s in sets:
        k = s["cmd"]
        w(f'\tadd "{k}" to {{-mobarmor::sets::*}}')
        w(f'\tset {{-mobarmor::title::{k}}} to "{s["name"]}"')
        w(f'\tset {{-mobarmor::color::{k}}} to "{ {"white": "&f", "green": "&a", "aqua": "&b", "light_purple": "&d", "gold": "&6"}[s["color"]] }"')
        w(f'\tset {{-mobarmor::tier::{k}}} to "{s["tier_name"]}"')
        w(f'\tset {{-mobarmor::mobs::{k}}} to "{", ".join(s["mobs"])}"')
        for p in PIECES:
            w(f'\tset {{-mobarmor::byname::{piece_name(s, p)}}} to "{k}"')
            # 재료: 이름 목록과 개수 목록 (같은 번호끼리 짝)
            for i, (name, n) in enumerate(s["need"][p[0]], 1):
                w(f'\tset {{-mobarmor::needname::{k}::{p[1]}::{i}}} to "{name}"')
                w(f'\tset {{-mobarmor::needcount::{k}::{p[1]}::{i}}} to {n}')
        for b in s["bonus"]:
            w(f'\tadd "{b}" to {{-mobarmor::bonus::{k}::*}}')
        w(f'\tset {{-mobarmor::bonustext::{k}}} to "{sk(", ".join(BONUS_TEXT[b] for b in s["bonus"]))}"')
    w("")
    w("# 몹 재료 세기: 바탕이 debug_stick 이고 이름이 같은 것")
    w("function mobArmorCount(p: player, name: text) :: number:")
    w("\tset {_n} to 0")
    w("\tloop items in {_p}'s inventory:")
    w("\t\tif loop-item is a debug stick:")
    w("\t\t\tif uncolored name of loop-item is {_name}:")
    w("\t\t\t\tadd item amount of loop-item to {_n}")
    w("\treturn {_n}")
    w("")
    w("function mobArmorTake(p: player, name: text, n: number):")
    w("\tset {_left} to {_n}")
    w("\tloop items in {_p}'s inventory:")
    # 조건 줄만 쓰면 맞지 않는 첫 칸에서 함수 전체가 멈추므로 if 로 감싼다
    w("\t\tif {_left} > 0:")
    w("\t\t\tif loop-item is a debug stick:")
    w("\t\t\t\tif uncolored name of loop-item is {_name}:")
    w("\t\t\t\t\tset {_a} to min(item amount of loop-item, {_left})")
    w("\t\t\t\t\tset {_one} to 1 of loop-item")
    w("\t\t\t\t\tremove {_a} of {_one} from {_p}'s inventory")
    w("\t\t\t\t\tremove {_a} from {_left}")
    w("")
    w("# 갑옷 주기 (부위: 투구 흉갑 각반 부츠)")
    w("function mobArmorGive(p: player, k: text, piece: text):")
    for s in sets:
        w(f'\tif {{_k}} is "{s["cmd"]}":')
        for p in PIECES:
            body = give_command(s, p)[len("/give @s "):]
            w(f'\t\tif {{_piece}} is "{p[1]}":')
            w(f'\t\t\texecute console command "give %{{_p}}% {sk(body)}"')
    w("")
    w("# 세트 이름 찾기 (띄어쓰기 없이, 앞부분만 써도 됨)")
    w("function mobArmorFind(t: text) :: text:")
    w('\treplace all " " in {_t} with ""')
    w("\tloop {-mobarmor::sets::*}:")
    w("\t\tif loop-value is {_t}:")
    w("\t\t\treturn loop-value")
    w("\tloop {-mobarmor::sets::*}:")
    w("\t\tif loop-value starts with {_t}:")
    w("\t\t\treturn loop-value")
    w('\treturn ""')
    w("")
    w("function mobArmorPiece(t: text) :: text:")
    w('\tif {_t} is "투구" or "머리" or "helmet":')
    w('\t\treturn "투구"')
    w('\tif {_t} is "흉갑" or "갑옷" or "몸통" or "chestplate" or "chest":')
    w('\t\treturn "흉갑"')
    w('\tif {_t} is "각반" or "바지" or "leggings" or "legs":')
    w('\t\treturn "각반"')
    w('\tif {_t} is "부츠" or "신발" or "boots":')
    w('\t\treturn "부츠"')
    w('\treturn ""')
    w("")
    w("# 그 부위 재료를 다 가졌나")
    w("function mobArmorCanMake(p: player, k: text, piece: text) :: boolean:")
    w("\tloop {-mobarmor::needname::%{_k}%::%{_piece}%::*}:")
    w("\t\tset {_n} to {-mobarmor::needcount::%{_k}%::%{_piece}%::%loop-index%}")
    w("\t\tif mobArmorCount({_p}, loop-value) < {_n}:")
    w("\t\t\treturn false")
    w("\treturn true")
    w("")
    w("# 재료 줄: 플레이어면 가진 개수/필요 개수 (모자라면 빨강)")
    w("function mobArmorNeedText(s: command sender, k: text, piece: text) :: text:")
    w('\tset {_t} to ""')
    w("\tloop {-mobarmor::needname::%{_k}%::%{_piece}%::*}:")
    w("\t\tset {_n} to {-mobarmor::needcount::%{_k}%::%{_piece}%::%loop-index%}")
    w('\t\tif {_t} is not "":')
    w('\t\t\tset {_t} to "%{_t}%&7, "')
    w("\t\tif {_s} is a player:")
    w("\t\t\tset {_h} to mobArmorCount({_s}, loop-value)")
    w("\t\t\tif {_h} >= {_n}:")
    w('\t\t\t\tset {_t} to "%{_t}%&f%loop-value% &a%{_h}%/%{_n}%"')
    w("\t\t\telse:")
    w('\t\t\t\tset {_t} to "%{_t}%&f%loop-value% &c%{_h}%/%{_n}%"')
    w("\t\telse:")
    w('\t\t\tset {_t} to "%{_t}%&f%loop-value% &7%{_n}%"')
    w("\treturn {_t}")
    w("")
    w("function mobArmorNearTable(p: player) :: boolean:")
    w("\tif {@table_radius} <= 0:")
    w("\t\treturn true")
    w("\tloop blocks in radius {@table_radius} around {_p}:")
    w("\t\tif loop-block is a smithing table:")
    w("\t\t\treturn true")
    w("\treturn false")
    w("")
    w("function mobArmorInfo(s: command sender, k: text):")
    w("\tset {_c} to {-mobarmor::color::%{_k}%}")
    w('\tsend "%{_c}%&l%{-mobarmor::title::%{_k}%}% 갑옷 &7(%{-mobarmor::tier::%{_k}%}% 등급)" to {_s}')
    w('\tsend "&7재료를 주는 몹: &f%{-mobarmor::mobs::%{_k}%}%" to {_s}')
    w('\tsend "&6세트 효과: &b%{-mobarmor::bonustext::%{_k}%}%" to {_s}')
    w("\tloop \"투구\", \"흉갑\", \"각반\" and \"부츠\":")
    w('\t\tset {_line} to "&e%loop-value%&7: %mobArmorNeedText({_s}, {_k}, loop-value)%"')
    w("\t\tif {_s} is a player:")
    w("\t\t\tif mobArmorCanMake({_s}, {_k}, loop-value) is true:")
    w('\t\t\t\tsend formatted "%{_line}%  <cmd:/갑옷 %{_k}% %loop-value%><tooltip:클릭해서 만들기>&a&l[만들기]<reset>" to {_s}')
    w("\t\t\t\tcontinue")
    w("\t\tsend {_line} to {_s}")
    w("")
    w("# ---------------------------------------------------------------- 명령어")
    w("command /갑옷 [<text>] [<text>] [<player>]:")
    w("\taliases: /mobarmor, /갑옷제작")
    w("\ttrigger:")
    w("\t\tif arg-1 is not set:")
    w('\t\t\tsend "&6&l[갑옷] &f몹 재료로 만드는 갑옷 &7(대장장이 작업대 근처에서, 이름을 누르면 재료 보기)" to sender')
    w("\t\t\tloop {-mobarmor::sets::*}:")
    w("\t\t\t\tset {_k} to loop-value")
    w('\t\t\t\tsend formatted "<cmd:/갑옷 %{_k}%><tooltip:%{-mobarmor::bonustext::%{_k}%}%>%{-mobarmor::color::%{_k}%}%%{-mobarmor::title::%{_k}%}% 갑옷<reset> &8- &7%{-mobarmor::bonustext::%{_k}%}%" to sender')
    w('\t\t\tsend "&7/갑옷 <세트> 로 재료 보기, /갑옷 <세트> <투구|흉갑|각반|부츠> 로 만들기" to sender')
    w("\t\t\tstop")
    w("\t\tset {_k} to mobArmorFind(arg-1)")
    w('\t\tif {_k} is "":')
    w('\t\t\tsend "&c[갑옷] 그런 세트가 없어요: %arg-1% &7(/갑옷 으로 목록 보기)" to sender')
    w("\t\t\tstop")
    w("\t\tif arg-2 is not set:")
    w("\t\t\tmobArmorInfo(sender, {_k})")
    w("\t\t\tstop")
    w("\t\t# 오피: 재료 없이 주기")
    w('\t\tif arg-2 is "전부" or "all" or "줘" or "give":')
    w('\t\t\tif sender does not have permission "customitems.give":')
    w('\t\t\t\tsend "&c[갑옷] 오피만 재료 없이 받을 수 있어요." to sender')
    w("\t\t\t\tstop")
    w("\t\t\tset {_p} to arg-3")
    w("\t\t\tif {_p} is not set:")
    w("\t\t\t\tif sender is a player:")
    w("\t\t\t\t\tset {_p} to player")
    w("\t\t\t\telse:")
    w('\t\t\t\t\tsend "&c받을 플레이어를 적어 주세요." to sender')
    w("\t\t\t\t\tstop")
    w('\t\t\tloop "투구", "흉갑", "각반" and "부츠":')
    w("\t\t\t\tmobArmorGive({_p}, {_k}, loop-value)")
    w('\t\t\tsend "&6[갑옷] &f%{_p}%에게 %{-mobarmor::title::%{_k}%}% 갑옷 한 벌을 줬어요." to sender')
    w("\t\t\tstop")
    w("\t\tif sender is not a player:")
    w('\t\t\tsend "&c[갑옷] 만들기는 플레이어만 할 수 있어요." to sender')
    w("\t\t\tstop")
    w("\t\tset {_piece} to mobArmorPiece(arg-2)")
    w('\t\tif {_piece} is "":')
    w('\t\t\tsend "&c[갑옷] 부위는 투구, 흉갑, 각반, 부츠 중 하나예요." to player')
    w("\t\t\tstop")
    w("\t\tif mobArmorNearTable(player) is false:")
    w('\t\t\tsend "&c[갑옷] 대장장이 작업대 근처({@table_radius}칸 안)에서 만들 수 있어요." to player')
    w("\t\t\tstop")
    w("\t\tif mobArmorCanMake(player, {_k}, {_piece}) is false:")
    w('\t\t\tsend "&c[갑옷] 재료가 모자라요: %mobArmorNeedText(player, {_k}, {_piece})%" to player')
    w("\t\t\tstop")
    w("\t\tloop {-mobarmor::needname::%{_k}%::%{_piece}%::*}:")
    w("\t\t\tmobArmorTake(player, loop-value, {-mobarmor::needcount::%{_k}%::%{_piece}%::%loop-index%})")
    w("\t\tmobArmorGive(player, {_k}, {_piece})")
    w("\t\tplay sound \"block.smithing_table.use\" with volume 1 and pitch 1 at player")
    w('\t\tsend "&6[갑옷] %{-mobarmor::color::%{_k}%}%%{-mobarmor::title::%{_k}%}% %{_piece}%&f을(를) 만들었어요!" to player')
    w("")
    w("# ---------------------------------------------------------------- 세트 효과")
    w("# 네 부위를 다 입었으면 세트 이름, 아니면 \"\"")
    w("function mobArmorWorn(p: player) :: text:")
    w("\tset {_h} to uncolored name of helmet of {_p}")
    w("\tset {_k} to {-mobarmor::byname::%{_h}%}")
    w("\tif {_k} is not set:")
    w('\t\treturn ""')
    w('\tif uncolored name of chestplate of {_p} is not "%{-mobarmor::title::%{_k}%}% 흉갑":')
    w('\t\treturn ""')
    w('\tif uncolored name of leggings of {_p} is not "%{-mobarmor::title::%{_k}%}% 각반":')
    w('\t\treturn ""')
    w('\tif uncolored name of boots of {_p} is not "%{-mobarmor::title::%{_k}%}% 부츠":')
    w('\t\treturn ""')
    w("\treturn {_k}")
    w("")
    w("function mobArmorHas(p: player, b: text) :: boolean:")
    w("\tset {_k} to {-mobarmor::cur::%uuid of {_p}%}")
    w("\tif {_k} is not set:")
    w("\t\treturn false")
    w("\tif {-mobarmor::bonus::%{_k}%::*} contains {_b}:")
    w("\t\treturn true")
    w("\treturn false")
    w("")
    w("every 1 second:")
    w("\tloop all players:")
    w("\t\tset {_p} to loop-player")
    w("\t\tset {_id} to uuid of {_p}")
    w("\t\tset {_k} to mobArmorWorn({_p})")
    w('\t\tif {_k} is "":')
    w("\t\t\tif {-mobarmor::cur::%{_id}%} is set:")
    w("\t\t\t\tdelete {-mobarmor::cur::%{_id}%}")
    w("\t\t\tcontinue")
    w("\t\tif {-mobarmor::cur::%{_id}%} is not {_k}:")
    w("\t\t\tset {-mobarmor::cur::%{_id}%} to {_k}")
    w('\t\t\tsend "&6[갑옷] %{-mobarmor::color::%{_k}%}%%{-mobarmor::title::%{_k}%}% 갑옷&f 세트 효과: &b%{-mobarmor::bonustext::%{_k}%}%" to {_p}')
    w("\t\tset {_w} to false")
    w("\t\tif {_p} is in water:")
    w("\t\t\tset {_w} to true")
    w("\t\tset {_str} to 0")
    w("\t\tset {_res} to 0")
    w('\t\tif mobArmorHas({_p}, "strength1") is true:')
    w("\t\t\tset {_str} to 1")
    w('\t\tif mobArmorHas({_p}, "sprint_strength") is true:')
    w("\t\t\tif {_p} is sprinting:")
    w("\t\t\t\tset {_str} to max({_str}, 1)")
    w('\t\tif mobArmorHas({_p}, "rage") is true:')
    w("\t\t\tif health of {_p} <= 5:")
    w("\t\t\t\tset {_str} to 2")
    w("\t\tif {_w} is true:")
    w('\t\t\tif mobArmorHas({_p}, "water_strength1") is true:')
    w("\t\t\t\tset {_str} to max({_str}, 1)")
    w('\t\t\tif mobArmorHas({_p}, "water_strength2") is true:')
    w("\t\t\t\tset {_str} to 2")
    w('\t\t\tif mobArmorHas({_p}, "water_resist1") is true:')
    w("\t\t\t\tset {_res} to max({_res}, 1)")
    w('\t\t\tif mobArmorHas({_p}, "water_resist2") is true:')
    w("\t\t\t\tset {_res} to 2")
    w('\t\t\tif mobArmorHas({_p}, "water_breath") is true:')
    w("\t\t\t\tapply potion effect of water breathing of tier 1 for 3 seconds to {_p}:")
    w("\t\t\t\t\thide the effect's particles")
    w('\t\tif mobArmorHas({_p}, "resist1") is true:')
    w("\t\t\tset {_res} to max({_res}, 1)")
    w("\t\tif {_str} > 0:")
    w("\t\t\tapply potion effect of strength of tier {_str} for 3 seconds to {_p}:")
    w("\t\t\t\thide the effect's particles")
    w("\t\tif {_res} > 0:")
    w("\t\t\tapply potion effect of resistance of tier {_res} for 3 seconds to {_p}:")
    w("\t\t\t\thide the effect's particles")
    w('\t\tif mobArmorHas({_p}, "speed1") is true:')
    w("\t\t\tapply potion effect of speed of tier 1 for 3 seconds to {_p}:")
    w("\t\t\t\thide the effect's particles")
    w('\t\tif mobArmorHas({_p}, "nolevi") is true:')
    w('\t\t\texecute console command "effect clear %{_p}% minecraft:levitation"')
    w('\t\tif mobArmorHas({_p}, "jump1") is true:')
    w("\t\t\tapply potion effect of jump boost of tier 1 for 3 seconds to {_p}:")
    w("\t\t\t\thide the effect's particles")
    w('\t\tif mobArmorHas({_p}, "fireres") is true:')
    w("\t\t\tapply potion effect of fire resistance of tier 1 for 3 seconds to {_p}:")
    w("\t\t\t\thide the effect's particles")
    w("\t\t# 재생은 걸려 있지 않을 때만 건다 (계속 새로 걸면 너무 빨리 찬다)")
    w("\t\tset {_regen} to false")
    w('\t\tif mobArmorHas({_p}, "regen") is true:')
    w("\t\t\tset {_regen} to true")
    w('\t\tif mobArmorHas({_p}, "day_regen") is true:')
    w("\t\t\tif time in world of {_p} is between 6:00 and 18:00:")
    w("\t\t\t\tset {_regen} to true")
    w("\t\t# 5초에 한 번만 6초짜리로 건다 (매초 새로 걸면 회복이 꼬인다)")
    w("\t\tif {_regen} is true:")
    w("\t\t\tset {_last} to {-mobarmor::regen::%{_id}%}")
    w("\t\t\tset {_go} to true")
    w("\t\t\tif {_last} is set:")
    w("\t\t\t\tif difference between {_last} and now < 5 seconds:")
    w("\t\t\t\t\tset {_go} to false")
    w("\t\t\tif {_go} is true:")
    w("\t\t\t\tset {-mobarmor::regen::%{_id}%} to now")
    w("\t\t\t\tapply potion effect of regeneration of tier 1 for 6 seconds to {_p}:")
    w("\t\t\t\t\thide the effect's particles")
    w("")
    w("# 느린 낙하: 높이 떨어지기 시작하면 (웅크리면 끔)")
    w("every 5 ticks:")
    w("\tloop all players:")
    # 조건 줄만 쓰면 첫 플레이어가 맞지 않을 때 나머지를 안 보므로 if 로 감싼다
    w('\t\tif mobArmorHas(loop-player, "glide") is true:')
    w("\t\t\tif loop-player is not sneaking:")
    w("\t\t\t\tif loop-player is not on ground:")
    w("\t\t\t\t\tif fall distance of loop-player > 3:")
    w("\t\t\t\t\t\tapply potion effect of slow falling of tier 1 for 1 second to loop-player:")
    w("\t\t\t\t\t\t\thide the effect's particles")
    w("")
    w("# 사냥꾼: 때린 적 중독")
    w("on damage:")
    w("\tattacker is a player")
    w("\tvictim is not attacker")
    w('\tmobArmorHas(attacker, "venom") is true')
    w("\tchance of 40%:")
    w("\t\tapply potion effect of poison of tier 1 for 3 seconds to victim")
    w("")
    w("# 설원 모피: 가루눈 추위 피해 없음")
    w("on damage:")
    w("\tvictim is a player")
    w("\tdamage cause is freeze")
    w('\tmobArmorHas(victim, "cold") is true')
    w("\tcancel event")
    w("")
    w("on quit:")
    w("\tdelete {-mobarmor::cur::%uuid of player%}")
    w("\tdelete {-mobarmor::regen::%uuid of player%}")
    w("")
    os.makedirs(os.path.join(OUT, "skript"), exist_ok=True)
    with open(os.path.join(OUT, "skript", "mob_armor.sk"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


# ---------------------------------------------------------------- 문서, 미리보기
def preview(sets, path):
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)
    cols = 3
    cw, ch = 420, 132
    rows = (len(sets) + cols - 1) // cols
    img = Image.new("RGB", (cols * cw + 20, rows * ch + 20), (34, 32, 40))
    d = ImageDraw.Draw(img)
    rgb = {"white": (240, 240, 240), "green": (85, 255, 85), "aqua": (85, 255, 255),
           "light_purple": (255, 85, 255), "gold": (255, 170, 0)}
    for i, s in enumerate(sets):
        x, y = 10 + (i % cols) * cw, 10 + (i // cols) * ch
        d.rectangle((x + 2, y + 2, x + cw - 6, y + ch - 6), fill=(46, 44, 54), outline=(70, 66, 80))
        for j, p in enumerate(PIECES):
            sx, sy = x + 14 + j * 98, y + 10
            d.rectangle((sx, sy, sx + 75, sy + 75), fill=(139, 139, 139), outline=(55, 55, 55))
            ic = icon(s, p[0]).resize((64, 64), Image.NEAREST)
            img.paste(ic, (sx + 6, sy + 6), ic)
        t = f"{s['name']} 갑옷 ({s['tier_name']})"
        d.text((x + 14, y + 90), t, font=font, fill=rgb[s["color"]])
        b = ", ".join(BONUS_TEXT[k] for k in s["bonus"])
        if len(b) > 24:
            b = b[:23] + "…"
        d.text((x + 14, y + 108), b, font=font, fill=(150, 200, 230))
    img.save(path)


def write_docs(sets):
    lines_give = []
    for s in sets:
        for p in PIECES:
            lines_give.append((piece_name(s, p), give_command(s, p)))
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for n, g in lines_give:
            f.write(f"# {n}\n{g}\n\n")
    w = []
    a = w.append
    a("# 몹 갑옷 세트")
    a("")
    a("![아이콘](preview.png)")
    a("")
    a("![입은 모습](worn_preview.png)")
    a("")
    a(f"커스텀 몹 {len(ml.MOBS)}종의 전리품(`../mob-loot`)으로 만드는 갑옷 {len(sets)}벌입니다. "
      "몹마다 한 벌이 아니라, 비슷한 몹 여러 마리의 재료를 섞어서 한 벌을 만듭니다. "
      "모든 몹의 재료가 어느 한 세트에 쓰입니다.")
    a("")
    a("- **부위 능력**: 부위마다 세트다운 작은 능력치가 붙습니다 (예: 천상은 낙하 피해 -20%, 심해는 물속 이동 +20%). 하나만 입어도 됩니다.")
    a("- **세트 효과**: 네 부위를 모두 입으면 세트 효과가 켜집니다 (예: 설원 모피는 달리는 동안 힘 I). 켜질 때 채팅으로 알려 줍니다.")
    a("- **등급**: 세트마다 정해져 있습니다 (사냥꾼 고급 → 설원 모피 희귀 → 심해·천상 영웅 → 용암·폭군 전설). "
      "등급이 높을수록 방어력·방어 강도·내구도가 높습니다.")
    a("- 모루에서 몹 재료(아무 전리품)로 고칠 수 있습니다. 바탕은 가죽 갑옷이라 갑옷 장식(트림)도 붙습니다.")
    a("")
    a("## 설치")
    a("")
    a("1. `skript/mob_armor.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload mob_armor`.")
    a("2. 몹이 재료를 떨구도록 몹 전리품 설치가 되어 있어야 합니다 (`../mob-loot/README.md`).")
    a("3. 플레이어는 `몹갑옷_리소스팩.zip`(또는 `downloads/플레이어용_통합_리소스팩.zip`)을 켭니다.")
    a("")
    a("## 만들기: `/갑옷`")
    a("")
    a("```")
    a("/갑옷                          세트 목록 (이름을 누르면 재료 보기)")
    a("/갑옷 <세트>                   필요한 재료, 가진 개수, 세트 효과 ([만들기]를 누르면 바로 만들기)")
    a("/갑옷 <세트> <투구|흉갑|각반|부츠>   만들기")
    a("/갑옷 <세트> 전부 [플레이어]     (오피) 재료 없이 한 벌 주기")
    a("```")
    a("")
    a("- 세트 이름은 띄어쓰기 없이 씁니다 (앞부분만 써도 됨): `/갑옷 사냥꾼 흉갑`, `/갑옷 설원모피 투구`, `/갑옷 천상 부츠`.")
    a("- **대장장이 작업대 5칸 안**에서만 만들 수 있습니다 (`mob_armor.sk`의 `table_radius`, 0이면 아무 데서나).")
    a("- **대장장이의 모루**(`../../smithing/`)를 우클릭해도 메뉴에서 같은 재료로 만들 수 있습니다 (작업대가 없어도 됨).")
    a("- 재료는 인벤토리에서 빠집니다. 오피는 `/무기 <갑옷 이름>`(예: `/무기 사냥꾼흉갑`)으로도 받을 수 있습니다.")
    a("")
    a("## 세트별 재료")
    a("")
    for s in sets:
        a(f"### {s['name']} 갑옷 ({s['tier_name']})")
        a("")
        a(f"재료를 주는 몹: {', '.join(s['mobs'])}")
        a("")
        a("| 부위 | 재료 |")
        a("|---|---|")
        for p in PIECES:
            a(f"| {p[1]} | {', '.join(f'{n} {c}' for n, c in s['need'][p[0]])} |")
        a("")
    a("")
    a("## 등급별 방어력")
    a("")
    a("| 등급 | 투구 | 흉갑 | 각반 | 부츠 | 합계 | 방어 강도 (부위당) | 내구도 (흉갑) |")
    a("|---|---|---|---|---|---|---|---|")
    names = {1: "일반", 2: "고급", 3: "희귀", 4: "영웅", 5: "전설"}
    for t, (arm, tough, mult) in TIER_STATS.items():
        extra = " (+밀치기 저항 0.1)" if t >= 5 else ""
        a(f"| {names[t]} | {arm[0]} | {arm[1]} | {arm[2]} | {arm[3]} | {sum(arm)} | {tough:g}{extra} | {DURA['chestplate'] * mult} |")
    a("")
    a("비교: 철 15, 다이아몬드 20 (+강도 2), 네더라이트 20 (+강도 3, 밀치기 저항 0.1).")
    a("")
    a("## 세트 목록")
    a("")
    a("| 세트 | 등급 | 재료를 주는 몹 | 부위 능력 (부위마다) | 세트 효과 (네 부위) |")
    a("|---|---|---|---|---|")
    for s in sets:
        attrs = ", ".join(attr_line(*x) for x in s["attrs"])
        if s.get("helm"):
            attrs += " / 투구: " + ", ".join(attr_line(*x) for x in s["helm"])
        a(f"| {s['name']} | {s['tier_name']} | {', '.join(s['mobs'])} | {attrs} | "
          f"{', '.join(BONUS_TEXT[b] for b in s['bonus'])} |")
    a("")
    a("용암 갑옷은 용암에 떨어져도 타 없어지지 않습니다 (네더라이트처럼).")
    a("")
    a("## 만든 방식")
    a("")
    a("- 아이템: 가죽 갑옷 바탕에 `item_model`(아이콘), `equippable`(입은 모습 `mobarmor:<세트>`), `attribute_modifiers`(방어력, 부위 능력), "
      "`max_damage`, `repairable`, `custom_data={mob_armor:{set,piece,tier}}`.")
    a("- 바닐라 능력치 줄은 숨기고 설명에 방어력, 부위 능력, 세트 효과, 재료를 정리했습니다.")
    a("- 입은 모습: `assets/mobarmor/equipment/<세트>.json` + `textures/entity/equipment/humanoid(_leggings)/<세트>.png` (바닐라 갑옷과 같은 64x32 배치). 아이콘은 바닐라 아이템처럼 16x16.")
    a("  투구 앞면은 이마 띠와 양 볼만 덮어서 얼굴이 보입니다.")
    a("- 다시 만들기: `python3 custom-items/tools/mob_armor.py` (아이콘, 입은 모습, 팩, 스크립트, 이 문서를 모두 새로 씀).")
    a("- 게임에서 아직 테스트하지 않았습니다. 특히 `mob_armor.sk`의 물약 효과 문법, 클릭 가능한 채팅(`send formatted`의 `<cmd:>`)은 Skript 버전에 따라 다를 수 있습니다.")
    a("")
    a("## /give 명령어")
    a("")
    a("`give_commands.txt`에도 있습니다 (256자보다 길어서 명령 블록이나 콘솔용).")
    a("")
    a("```")
    for _, g in lines_give:
        a(g)
    a("```")
    a("")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(w))


def main():
    os.makedirs(OUT, exist_ok=True)
    sets = all_sets()
    write_pack(sets)
    write_skript(sets)
    write_docs(sets)
    preview(sets, os.path.join(OUT, "preview.png"))
    print(f"{len(sets)} sets, {len(sets) * 4} pieces -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
