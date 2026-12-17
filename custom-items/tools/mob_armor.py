"""몹 갑옷 세트 만들기: python3 custom-items/tools/mob_armor.py

몹 전리품(custom-items/mob-loot)으로 만드는 갑옷 21벌 (몹마다 한 벌, 투구·흉갑·각반·부츠).
  - 부위마다: 방어력·방어 강도 (등급별) + 그 몹다운 작은 능력치 (예: 낙하 피해 감소, 물속 이동)
  - 네 부위를 다 입으면: 세트 효과 (mob_armor.sk 가 1초마다 확인해서 건다)
  - 제작: 대장장이 작업대 근처에서 /갑옷 (재료는 인벤토리에서 빠진다)

만드는 것
  custom-items/mob-armor/resourcepack/        아이콘(32x32), 입은 모습(128x64), 아이템·장비 정의 (네임스페이스 mobarmor:)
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
import mob_loot as ml                                    # noqa: E402
from mob_loot import Canvas, poly, ellipse, shades, mix, curve, taper   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "mob-armor")
RP = os.path.join(OUT, "resourcepack")
NS = "mobarmor"
K = 2                                                    # 입은 모습 텍스처 배율 (64x32 -> 128x64)

PIECES = [  # (아이디, 이름, 바탕 아이템, 장착 칸, 속성 칸, 주재료 개수, 핵심 재료 개수)
    ("helmet", "투구", "leather_helmet", "head", "head", 5, 0),
    ("chestplate", "흉갑", "leather_chestplate", "chest", "chest", 8, 1),
    ("leggings", "각반", "leather_leggings", "legs", "legs", 7, 0),
    ("boots", "부츠", "leather_boots", "feet", "feet", 4, 0),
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
    "regen": "재생 I",
}
ATTR_TEXT = {
    "movement_speed": "이동 속도", "attack_damage": "공격력", "burning_time": "불타는 시간", "safe_fall_distance": "안전 낙하 높이",
    "fall_damage_multiplier": "낙하 피해", "water_movement_efficiency": "물속 이동", "oxygen_bonus": "숨 참기",
    "knockback_resistance": "밀치기 저항", "max_health": "최대 체력",
}

# 세트: 무늬(pattern), 색(base 바탕, trim 테두리, accent 무늬), 투구 장식(deco),
# attrs: 부위마다 붙는 능력치 [(속성, 값, 연산)], helm: 투구에만 더 붙는 능력치, bonus: 세트 효과
SETS = {
    "deer": dict(pattern="hide", base=(168, 112, 66), trim=(226, 206, 170), accent=(120, 80, 48), deco="antlers",
                 attrs=[("movement_speed", 0.025, "add_multiplied_base")], bonus=["speed1"],
                 flavor="숲을 뛰는 사슴처럼 가볍다"),
    "rattlesnake": dict(pattern="diamond", base=(204, 186, 140), trim=(132, 104, 66), accent=(150, 120, 70), deco="fangs",
                        attrs=[("attack_damage", 0.25, "add_value")], bonus=["venom"],
                        flavor="스칠 때마다 방울 소리가 난다"),
    "salamander": dict(pattern="gel", base=(226, 112, 40), trim=(70, 46, 34), accent=(255, 196, 90), deco="none",
                       attrs=[("burning_time", -0.25, "add_value")], bonus=["fireres"],
                       flavor="점액이 마르지 않아 불이 붙지 않는다"),
    "troodon": dict(pattern="feather", base=(150, 108, 70), trim=(96, 66, 42), accent=(220, 204, 170), deco="crest",
                    attrs=[("safe_fall_distance", 0.5, "add_value")], bonus=["jump1"],
                    flavor="작은 사냥꾼의 날렵함"),
    "eagle": dict(pattern="feather", base=(96, 66, 44), trim=(236, 232, 220), accent=(230, 196, 60), deco="crest",
                  attrs=[("fall_damage_multiplier", -0.2, "add_value")], bonus=["glide"],
                  flavor="바람을 타고 내려앉는다"),
    "sealion": dict(pattern="slick", base=(92, 70, 50), trim=(60, 48, 36), accent=(150, 130, 110), deco="none",
                    attrs=[("water_movement_efficiency", 0.15, "add_value")], helm=[("oxygen_bonus", 1.0, "add_value")],
                    bonus=["water_breath"], flavor="물을 튕겨 내는 매끈한 가죽옷"),
    "snowleopard": dict(pattern="fur_rosette", base=(214, 210, 200), trim=(110, 110, 118), accent=(70, 70, 76),
                        deco="ears", attrs=[("movement_speed", 0.025, "add_multiplied_base")], bonus=["speed1", "cold"],
                        flavor="눈보라 속에서도 발소리가 없다"),
    "skymanta": dict(pattern="membrane", base=(150, 200, 236), trim=(240, 248, 255), accent=(100, 150, 200),
                     deco="wings", attrs=[("fall_damage_multiplier", -0.2, "add_value")], bonus=["jump1", "glide"],
                     flavor="구름 위를 헤엄치듯"),
    "bison": dict(pattern="fur_hump", base=(140, 98, 60), trim=(64, 44, 30), accent=(104, 72, 44), deco="horns",
                  attrs=[("knockback_resistance", 0.05, "add_value")], bonus=["sprint_strength"],
                  flavor="한번 달리기 시작하면 멈추지 않는다"),
    "shark": dict(pattern="shark", base=(110, 128, 146), trim=(230, 232, 236), accent=(80, 94, 110), deco="fin",
                  attrs=[("water_movement_efficiency", 0.2, "add_value")], bonus=["water_strength1", "water_breath"],
                  flavor="피 냄새를 따라 헤엄친다"),
    "crocodile": dict(pattern="grid", base=(82, 110, 58), trim=(184, 170, 128), accent=(140, 162, 96), deco="ridge",
                      attrs=[("water_movement_efficiency", 0.15, "add_value"), ("knockback_resistance", 0.05, "add_value")],
                      bonus=["water_resist1", "water_breath"], flavor="물가의 매복자"),
    "grizzly": dict(pattern="fur_silver", base=(98, 72, 50), trim=(200, 190, 168), accent=(70, 50, 34), deco="ears",
                    attrs=[("attack_damage", 0.5, "add_value")], bonus=["rage"],
                    flavor="다칠수록 사나워진다"),
    "moose": dict(pattern="hide", base=(76, 52, 36), trim=(150, 120, 90), accent=(56, 38, 26), deco="palm",
                  attrs=[("knockback_resistance", 0.05, "add_value"), ("movement_speed", 0.015, "add_multiplied_base")],
                  bonus=["speed1", "jump1"], flavor="늪지도 성큼성큼 건넌다"),
    "skylion": dict(pattern="mane", base=(236, 186, 70), trim=(120, 160, 220), accent=(196, 140, 40), deco="mane",
                    attrs=[("max_health", 1.0, "add_value")], bonus=["day_regen"],
                    flavor="햇빛을 받으면 상처가 아문다"),
    "elephant": dict(pattern="wrinkle", base=(128, 126, 124), trim=(238, 230, 206), accent=(96, 94, 92), deco="tusks",
                     attrs=[("knockback_resistance", 0.1, "add_value"), ("max_health", 1.0, "add_value")],
                     bonus=["resist1"], flavor="무엇이 부딪혀도 꿈쩍하지 않는다"),
    "orca": dict(pattern="orca", base=(38, 40, 48), trim=(230, 234, 240), accent=(230, 234, 240), deco="fin",
                 attrs=[("water_movement_efficiency", 0.25, "add_value")], bonus=["water_strength2", "water_breath"],
                 flavor="바다의 지배자"),
    "mammoth": dict(pattern="fur_long", base=(134, 76, 42), trim=(226, 212, 176), accent=(90, 50, 28), deco="tusks",
                    attrs=[("knockback_resistance", 0.1, "add_value"), ("max_health", 1.0, "add_value")],
                    bonus=["resist1", "cold"], flavor="빙하기를 버틴 털옷"),
    "seraph": dict(pattern="feather", base=(240, 240, 236), trim=(240, 198, 80), accent=(250, 226, 140), deco="halo",
                   attrs=[("fall_damage_multiplier", -0.25, "add_value"), ("max_health", 1.0, "add_value")],
                   bonus=["regen", "glide"], flavor="천상의 수호자가 남긴 축복"),
    "trex": dict(pattern="ridge", base=(66, 88, 52), trim=(150, 120, 70), accent=(40, 56, 32), deco="spikes",
                 attrs=[("attack_damage", 1.0, "add_value"), ("knockback_resistance", 0.05, "add_value")],
                 bonus=["strength1", "rage"], flavor="폭군의 가죽을 두른 자"),
    "enderleviathan": dict(pattern="void", base=(52, 30, 72), trim=(28, 20, 40), accent=(210, 120, 255), deco="spikes",
                           attrs=[("fall_damage_multiplier", -0.25, "add_value"), ("attack_damage", 0.75, "add_value"),
                                  ("max_health", 1.0, "add_value")],
                           bonus=["strength1", "resist1"], flavor="공허의 비늘은 빛을 삼킨다"),
    "bluewhale": dict(pattern="baleen", base=(70, 100, 140), trim=(60, 58, 56), accent=(150, 176, 206), deco="fin",
                      attrs=[("water_movement_efficiency", 0.25, "add_value"), ("max_health", 2.0, "add_value")],
                      helm=[("oxygen_bonus", 2.0, "add_value")], bonus=["regen", "water_resist2", "water_breath"],
                      flavor="깊은 바다의 압력도 견딘다"),
}


def all_sets():
    out = []
    for m in MOBS_ORDER:
        s = dict(SETS[m["dir"]])
        s.update(key=m["dir"], mob=m, name=m["name"], cmd=m["name"].replace(" ", ""),
                 main=m["main"][1], core=m["core"][1], tier=ml.TIERS[m["main"][2]][1], tier_name=m["main"][2],
                 color=ml.TIERS[m["main"][2]][0])
        out.append(s)
    return out


MOBS_ORDER = ml.MOBS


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
    need = f"{s['main']} {p[5]}" + (f" + {s['core']} {p[6]}" if p[6] else "")
    out.append(kv("재료  ", need, "yellow"))
    out.append({"text": s["flavor"], "color": "gray", "italic": True})
    return out


def components(s, p):
    pid, pname, base, slot, aslot, _, _ = p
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
    if s["key"] == "salamander":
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


# ---------------------------------------------------------------- 아이콘 (32x32)
def pattern(c, pix, s, scale=1.0):
    """세트 무늬를 pix 안에 선으로 긋는다."""
    pal = shades(s["base"])
    acc, pt = s["accent"], s["pattern"]
    xs = [x for x, _ in pix]
    ys = [y for _, y in pix]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    segs = []
    col = pal["line"]
    if pt in ("hide", "slick"):
        segs = [[((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)]]
        segs += [[((x0 + x1) / 2 - 1, y), ((x0 + x1) / 2 + 1, y)] for y in range(y0 + 2, y1, 3)]
        if pt == "slick":
            c.lines(pix, [[(x0 + 2, y0 + 2), (x0 + 2, y1 - 3)]], pal["hi"])
    elif pt.startswith("fur"):
        for y in range(y0 + 1, y1, 3):
            for x in range(x0 + (y // 3) % 2 * 2, x1, 4):
                segs.append([(x, y), (x + 1, y + 2)])
        if pt == "fur_rosette":
            c.lines(pix, [[(x, y + 2), (x, y), (x + 2, y)] for x in range(x0 + 2, x1 - 1, 6)
                          for y in range(y0 + 3, y1 - 1, 6)], acc)
        if pt == "fur_silver":
            c.lines(pix, [[(x, y0 + 1), (x, y0 + 3)] for x in range(x0 + 1, x1, 2)], s["trim"])
        if pt == "fur_hump":
            c.fill({(x, y) for (x, y) in pix if y < y0 + (y1 - y0) * 0.35}, mix(s["base"], (0, 0, 0), 0.35))
        if pt == "fur_long":
            col = mix(s["base"], (0, 0, 0), 0.4)
            segs = [[(x, y0 + 1), (x - 1, y1)] for x in range(x0 + 1, x1, 2)]
    elif pt == "diamond":
        for y in range(y0 + 1, y1, 5):
            for x in range(x0 + (y // 5) % 2 * 3, x1, 6):
                segs.append([(x, y + 2), (x + 2, y), (x + 4, y + 2), (x + 2, y + 4), (x, y + 2)])
        col = acc
    elif pt == "gel":
        segs = [[(x, y0 + 2), (x, y0 + 4 + (x % 3))] for x in range(x0 + 2, x1, 3)]
        col = acc
        c.lines(pix, [[(x0 + 2, y0 + 1), (x0 + 6, y0 + 1)]], (255, 240, 200))
    elif pt == "feather":
        for y in range(y0 + 2, y1, 4):
            for x in range(x0 - 3 + (y // 4) % 2 * 3, x1 + 6, 6):
                segs.append([(x, y), (x + 3, y + 2), (x + 6, y)])
        c.lines(pix, segs, pal["line"])
        segs = [[(x0, y1 - 1), (x1, y1 - 1)]]
        col = acc
    elif pt == "membrane":
        segs = [[(x0, y1), (x1, y0 + k)] for k in range(0, y1 - y0, 4)]
        col = acc
    elif pt == "shark":
        segs = [[(x, y0), (x + 8, y1)] for x in range(x0 - 8, x1, 2)]
        col = pal["mid"]
    elif pt == "grid":
        segs = [[(x, y0), (x, y1)] for x in range(x0 + 2, x1, 4)] + [[(x0, y), (x1, y)] for y in range(y0 + 2, y1, 4)]
        c.lines(pix, segs, pal["line"])
        segs = [[(x + 1, y + 1), (x + 2, y + 1)] for x in range(x0 + 2, x1 - 2, 4) for y in range(y0 + 2, y1 - 2, 4)]
        col = acc
    elif pt == "mane":
        segs = [[(x, y0), (x - 1, (y0 + y1) / 2), (x, y1)] for x in range(x0 + 1, x1, 2)]
        col = acc
    elif pt == "wrinkle":
        segs = [[(x0, y), ((x0 + x1) / 2, y + 1), (x1, y)] for y in range(y0 + 2, y1, 3)]
    elif pt == "orca":
        patch = {(x, y) for (x, y) in pix if x > (x0 + x1) / 2 + 1 and y > (y0 + y1) / 2}
        c.fill(patch, acc)
        segs = [[(x0 + 2, y0 + 2), (x0 + 5, y0 + 2)]]
        col = acc
    elif pt == "ridge":
        mx = (x0 + x1) / 2
        segs = [[(mx, y0), (mx, y1)]] + [[(x0, y), (x1, y - 1)] for y in range(y0 + 3, y1, 4)]
        c.lines(pix, segs, pal["line"])
        segs = [[(mx - 1, y), (mx, y - 2), (mx + 1, y)] for y in range(y0 + 3, y1, 4)]
        col = s["trim"]
    elif pt == "void":
        for y in range(y0, y1, 5):
            off = (y // 5) % 2 * 3
            for x in range(x0 - 3 + off, x1, 6):
                segs.append([(x, y), (x + 3, y + 1), (x + 3, y + 4), (x, y + 5)])
        col = acc
    elif pt == "baleen":
        segs = [[(x0, y), (x1, y)] for y in range(y0 + 3, y1, 4)]
        c.lines(pix, segs, pal["line"])
        segs = [[(x0 + 1, y + 1), (x1 - 1, y + 1)] for y in range(y0 + 3, y1, 4)]
        col = acc
    if segs:
        c.lines(pix, segs, col)


def deco(c, s):
    """투구 장식 (아이콘에만)."""
    d = s["deco"]
    acc, trim = s["accent"], s["trim"]
    if d == "antlers":
        col = (196, 168, 124)
        for sgn in (-1, 1):
            cx = 16 + sgn * 5
            pix = set(taper(curve((cx, 9), (cx + sgn * 2, 6), (cx + sgn * 3, 3), (cx + sgn * 6, 1), 60), 1.2, 0.6, cut_root=False))
            pix |= set(taper(curve((cx + sgn * 2, 5), (cx, 3), (cx - sgn, 2), (cx - sgn, 0), 30), 0.9, 0.5, cut_root=False))
            c.layer(pix - c.occ, shades(col))
    elif d == "horns":
        for sgn in (-1, 1):
            cx = 16 + sgn * 8
            pix = set(taper(curve((cx, 12), (cx + sgn * 4, 11), (cx + sgn * 5, 7), (cx + sgn * 3, 4), 60), 2.0, 0.6, cut_root=False))
            c.layer(pix - c.occ, shades((52, 48, 46), hi_to=(170, 160, 150)))
    elif d == "palm":
        for sgn in (-1, 1):
            cx = 16 + sgn * 6
            pix = poly([(cx, 9), (cx + sgn * 4, 6), (cx + sgn * 6, 1), (cx + sgn * 7, 4), (cx + sgn * 9, 2),
                        (cx + sgn * 9, 6), (cx + sgn * 6, 9)])
            c.layer(pix - c.occ, shades((196, 168, 124)))
    elif d == "ears":
        for sgn in (-1, 1):
            cx = 16 + sgn * 6
            pix = poly([(cx - 3, 9), (cx + sgn * 1, 3), (cx + 3, 9)])
            c.layer(pix - c.occ, shades(s["base"]))
            c.fill(poly([(cx - 1, 9), (cx + sgn * 0.5, 6), (cx + 1, 9)]) - c.occ, acc)
    elif d == "crest":
        pix = set()
        for i, (a, b) in enumerate((((14, 8), (10, 1)), ((16, 8), (16, 0)), ((18, 8), (22, 1)))):
            pix |= set(taper(curve(a, a, b, b, 40), 1.6, 0.7, cut_root=False))
        c.layer(pix - c.occ, shades(trim))
        c.lines(pix, [[(16, 1), (16, 6)]], acc)
    elif d == "fin":
        pix = poly([(13, 8), (17, 1), (19, 2), (19, 8)])
        c.layer(pix - c.occ, shades(s["base"]))
        c.lines(pix, [[(14, 7), (18, 2)]], trim)
    elif d in ("ridge", "spikes"):
        pix = set()
        for x, h in ((11, 3), (16, 6), (21, 3)) if d == "spikes" else ((12, 2), (16, 3), (20, 2)):
            pix |= poly([(x - 2, 9), (x, 9 - h - 1), (x + 2, 9)])
        c.layer(pix - c.occ, shades(trim if d == "spikes" else acc))
    elif d == "fangs":
        for sgn in (-1, 1):
            x = 16 + sgn * 3
            pix = poly([(x - 1, 20), (x + 1, 20), (x, 24)])
            c.layer(pix - c.occ, shades((236, 232, 214)), sep=True)
    elif d == "tusks":
        for sgn in (-1, 1):
            cx = 16 + sgn * 7
            pix = set(taper(curve((cx, 20), (cx + sgn * 2, 25), (cx + sgn, 29), (cx - sgn * 3, 30), 60), 1.6, 0.6, cut_root=False))
            c.layer(pix - c.occ, shades((238, 230, 206)), sep=True)
    elif d == "wings":
        for sgn in (-1, 1):
            cx = 16 + sgn * 9
            pix = poly([(cx, 14), (cx + sgn * 6, 7), (cx + sgn * 6, 12), (cx + sgn * 2, 16)])
            c.layer(pix - c.occ, shades(s["base"]))
            c.lines(pix, [[(cx, 14), (cx + sgn * 6, 8)]], s["accent"])
    elif d == "halo":
        m, dr = Canvas.mask()
        dr.ellipse((8, 0, 24, 6), outline=255, width=2)
        pix = Canvas.pts(m) - c.occ
        c.layer(pix, shades((240, 198, 80), hi_to=(255, 250, 210)))
    elif d == "mane":
        pix = set()
        for i in range(-3, 4):
            x = 16 + i * 3.2
            pix |= set(taper(curve((x, 10), (x + i * 1.6, 14), (x + i * 2.4, 20), (x + i * 2.6, 26), 60), 1.6, 0.8,
                             cut_root=False))
        c.layer(pix, shades(s["accent"]))


def icon(s, pid):
    c = Canvas()
    pal = shades(s["base"])
    tp = shades(s["trim"])
    if pid == "helmet":
        if s["deco"] == "mane":
            deco(c, s)
        pix = poly([(7, 24), (7, 15), (9, 11), (13, 8), (19, 8), (23, 11), (25, 15), (25, 24), (21, 24), (21, 19),
                    (11, 19), (11, 24)])
        c.layer(pix, pal, split=lambda x, y: x > 16, sep=True)
        pattern(c, pix, s)
        rim = {(x, y) for (x, y) in pix if y >= 17 and (y <= 18 or x <= 8 or x >= 24 or y >= 23)}
        c.fill(rim, tp["base"])
        c.lines(pix, [[(8, 17), (24, 17)]], tp["hi"])
        if s["deco"] != "mane":
            deco(c, s)
    elif pid == "chestplate":
        pix = poly([(4, 7), (11, 4), (13, 7), (19, 7), (21, 4), (28, 7), (29, 15), (25, 15), (25, 28), (7, 28),
                    (7, 15), (3, 15)])
        c.layer(pix, pal, split=lambda x, y: x > 16)
        pattern(c, pix, s)
        collar = {(x, y) for (x, y) in pix if y <= 7 and 9 <= x <= 23}
        hem = {(x, y) for (x, y) in pix if y >= 26}
        cuffs = {(x, y) for (x, y) in pix if y >= 13 and (x <= 6 or x >= 26)}
        c.fill(collar | hem | cuffs, tp["base"])
        c.lines(pix, [[(16, 8), (16, 25)]], pal["out"])
    elif pid == "leggings":
        pix = poly([(8, 4), (24, 4), (25, 28), (18, 28), (16, 12), (14, 28), (7, 28)])
        c.layer(pix, pal, split=lambda x, y: x > 16)
        pattern(c, pix, s)
        belt = {(x, y) for (x, y) in pix if y <= 6}
        knee = {(x, y) for (x, y) in pix if y >= 26}
        c.fill(belt | knee, tp["base"])
        c.lines(pix, [[(10, 5), (22, 5)]], tp["hi"])
    else:
        pix = set()
        for ox in (0, 15):
            pix |= poly([(3 + ox, 11), (10 + ox, 11), (10 + ox, 20), (14 + ox, 22), (14 + ox, 28), (3 + ox, 28)])
        c.layer(pix, pal, split=lambda x, y: (x % 15) > 8)
        pattern(c, pix, s)
        cuff = {(x, y) for (x, y) in pix if y <= 13}
        sole = {(x, y) for (x, y) in pix if y >= 27}
        c.fill(cuff | sole, tp["base"])
    return c.finish()


# ---------------------------------------------------------------- 입은 모습 (바닐라 갑옷 텍스처 배치, 128x64)
# 상자 UV: (u, v, 너비, 높이, 깊이) -> 면 사각형 (64x32 기준)
def box_faces(u, v, w, h, d):
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + d + w + d, v + d, w, h)}


HEAD = box_faces(0, 0, 8, 8, 8)
BODY = box_faces(16, 16, 8, 12, 4)
ARM = box_faces(40, 16, 4, 12, 4)
LEG = box_faces(0, 16, 4, 12, 4)


def paint_region(img, s, rect, rows=None, trim_top=0, trim_bottom=0, light=0.0, mask=None, face=""):
    """한 면(rect, 64x32 기준)을 칠한다. rows: (시작 줄, 끝 줄) 만 칠하기. trim_*: 위/아래 테두리 줄 수."""
    x, y, w, h = rect
    r0, r1 = rows or (0, h)
    W, H = w * K, (r1 - r0) * K
    tile = Canvas.__new__(Canvas)
    tile.img = Image.new("RGBA", (max(W, 1), max(H, 1)), (0, 0, 0, 0))
    tile.px = tile.img.load()
    tile.occ = set()
    base = mix(s["base"], (255, 255, 255), light) if light > 0 else mix(s["base"], (0, 0, 0), -light)
    pal = shades(base)
    pix = {(i, j) for i in range(W) for j in range(H)}
    if mask:
        pix = {(i, j) for (i, j) in pix if mask(i / K, (j / K) + r0)}
    for (i, j) in pix:
        c = pal["base"]
        if j < 1:
            c = pal["hi"]
        elif j >= H - 1 or i >= W - 1 or i < 1:
            c = pal["dark"]
        tile.px[i, j] = c + (255,)
    # 무늬 (작은 캔버스에 맞춘 선 무늬)
    _tile_pattern(tile, pix, s, W, H, r0, face)
    tp = shades(s["trim"])
    for (i, j) in pix:
        if j < trim_top * K or j >= H - trim_bottom * K:
            tile.px[i, j] = (tp["hi"] if j % (trim_top * K or 99) == 0 and j < trim_top * K else tp["base"]) + (255,)
    img.alpha_composite(tile.img, (x * K, (y + r0) * K))


def _tile_pattern(t, pix, s, W, H, r0, face=""):
    """입은 모습용 무늬: 면 하나(W x H 픽셀, 2배) 안에 긋는다."""
    pal = shades(s["base"])
    acc, pt = s["accent"], s["pattern"]
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    col = pal["line"]
    oy = -(r0 * K) % 6
    if pt in ("hide", "slick"):
        for y in range(3 + oy, H, 6):
            d.line([(0, y), (W, y)], fill=255)
        for x in range(2, W, 6):
            d.line([(x, 0), (x, 1)], fill=255)
        col = pal["mid"]
        if pt == "slick":
            d2 = ImageDraw.Draw(t.img)
            d2.line([(1, 2), (1, H - 3)], fill=pal["hi"] + (255,))
    elif pt.startswith("fur"):
        for y in range(1 + oy, H, 4):
            for x in range((y // 4) % 2 * 2, W, 4):
                d.line([(x, y), (x + 1, y + 2)], fill=255)
        if pt == "fur_long":
            m = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(m)
            for x in range(0, W, 2):
                d.line([(x, 0), (x, H)], fill=255)
        if pt == "fur_rosette":       # 눈표범 무늬: 한쪽이 열린 고리 (털결 선은 빼고)
            m = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(m)
            mm = Image.new("L", (W, H), 0)
            dd = ImageDraw.Draw(mm)
            for y in range(1 - (r0 * K) % 9, H, 9):
                for x in range(1 + (y // 9) % 2 * 4, W, 8):
                    dd.arc((x, y, x + 5, y + 5), 200, 520, fill=255)
            mp2 = mm.load()
            for (i, j) in pix:
                if mp2[i, j]:
                    t.px[i, j] = acc + (255,)
        if pt == "fur_hump" and r0 == 0:
            for (i, j) in pix:
                if j < H * 0.4:
                    t.px[i, j] = mix(s["base"], (0, 0, 0), 0.35) + (255,)
        if pt == "fur_silver":
            for x in range(0, W, 2):
                d.line([(x, 0), (x, 1)], fill=128)
    elif pt == "diamond":
        for y in range(oy - 2, H, 6):
            for x in range(-3 + (y // 6) % 2 * 3, W, 6):
                d.line([(x, y + 3), (x + 3, y), (x + 6, y + 3), (x + 3, y + 6), (x, y + 3)], fill=255)
        col = acc
    elif pt == "gel":
        for x in range(1, W, 3):
            d.line([(x, 0), (x, 2 + (x * 7) % 4)], fill=255)
        col = mix(s["accent"], s["base"], 0.3)
    elif pt == "feather":
        for y in range(oy, H, 5):
            for x in range(-3 + (y // 5) % 2 * 3, W + 3, 6):
                d.line([(x, y), (x + 3, y + 3), (x + 6, y)], fill=255)
        col = pal["line"]
    elif pt == "membrane":
        for k in range(-H, W, 5):
            d.line([(k, H), (k + H, 0)], fill=255)
        col = acc
    elif pt == "shark":
        for k in range(-H, W, 3):
            d.line([(k, 0), (k + H // 2, H)], fill=255)
        col = pal["mid"]
    elif pt == "grid":
        for x in range(1, W, 4):
            d.line([(x, 0), (x, H)], fill=255)
        for y in range(1 + oy % 4, H, 4):
            d.line([(0, y), (W, y)], fill=255)
    elif pt == "mane":
        for x in range(0, W, 2):
            d.line([(x, 0), (x + (1 if x % 4 else -1), H // 2), (x, H)], fill=255)
        col = acc
    elif pt == "wrinkle":
        for y in range(2 + oy % 3, H, 3):
            d.line([(0, y), (W // 2, y + 1), (W, y)], fill=255)
    elif pt == "orca":             # 범고래: 배와 다리 앞은 흰색, 투구 옆에 눈 무늬
        white = set()
        if face == "body_front":
            white = {(i, j) for (i, j) in pix if j >= 6 + abs(i - W / 2) * 0.9 and 2 <= i < W - 2}
        elif face in ("head_right", "head_left"):
            cx = W * (0.7 if face == "head_right" else 0.3)
            white = {(i, j) for (i, j) in pix if ((i - cx) / 3.2) ** 2 + ((j - 7) / 2.2) ** 2 <= 1}
        for q in white:
            t.px[q] = acc + (255,)
        d.line([(0, H - 3), (W, H - 3)], fill=255)
        col = mix(s["base"], (255, 255, 255), 0.15)
    elif pt == "ridge":
        for y in range(2 + oy % 4, H, 4):
            d.line([(0, y), (W, y - 1)], fill=255)
        d.line([(W // 2, 0), (W // 2, H)], fill=255)
    elif pt == "void":
        for y in range(oy - 5, H, 5):
            off = (y // 5) % 2 * 3
            for x in range(-3 + off, W, 6):
                d.line([(x, y), (x + 3, y + 1), (x + 3, y + 4), (x, y + 5)], fill=255)
        col = acc
    elif pt == "baleen":
        for y in range(2 + oy % 4, H, 4):
            d.line([(0, y), (W, y)], fill=255)
        for x in range(1, W, 2):
            d.line([(x, 0), (x, 1)], fill=255)
        col = mix(acc, s["base"], 0.4)
    mp = m.load()
    for (i, j) in pix:
        if mp[i, j] == 255:
            t.px[i, j] = col + (255,)
        elif mp[i, j] == 128:
            t.px[i, j] = s["trim"] + (255,)


def _lines(t, pix, segs, color):
    W, H = t.img.size
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for sg in segs:
        d.line(sg, fill=255)
    mp = m.load()
    for (i, j) in pix:
        if mp[i, j]:
            t.px[i, j] = color + (255,)


def worn_textures(s):
    """(humanoid, humanoid_leggings) 두 장. 투구·흉갑·부츠는 humanoid, 각반은 humanoid_leggings."""
    a = Image.new("RGBA", (64 * K, 32 * K), (0, 0, 0, 0))
    # 투구: 위, 옆, 뒤는 다 덮고 앞은 이마 띠 + 양 볼만 (얼굴이 보이게)
    paint_region(a, s, HEAD["top"], light=0.12)
    for f in ("right", "left", "back"):
        paint_region(a, s, HEAD[f], trim_bottom=1, face="head_" + f)
    paint_region(a, s, HEAD["front"], trim_bottom=1,
                 mask=lambda x, y: y < 3 or x < 1 or x >= 7 or (s["tier"] >= 3 and 3.5 <= x < 4.5 and y < 5))
    # 흉갑: 몸통 전부 + 팔 위쪽(어깨받이)
    paint_region(a, s, BODY["top"], light=0.12)
    for f in ("front", "back"):
        paint_region(a, s, BODY[f], trim_top=1, trim_bottom=1, face="body_" + f)
    for f in ("right", "left"):
        paint_region(a, s, BODY[f], trim_bottom=1)
    paint_region(a, s, ARM["top"], light=0.12)
    for f in ("right", "front", "left", "back"):
        paint_region(a, s, ARM[f], rows=(0, 5), trim_bottom=1, face="arm_" + f)
    # 부츠: 다리 아래쪽 + 바닥
    for f in ("right", "front", "left", "back"):
        paint_region(a, s, LEG[f], rows=(7, 12), trim_top=1, face="leg_" + f)
    paint_region(a, s, LEG["bottom"], light=-0.3)
    b = Image.new("RGBA", (64 * K, 32 * K), (0, 0, 0, 0))
    # 각반: 허리(몸통 아래) + 다리 위쪽
    for f in ("front", "back", "right", "left"):
        paint_region(b, s, BODY[f], rows=(7, 12), trim_top=1, face="body_" + f)
    for f in ("right", "front", "left", "back"):
        paint_region(b, s, LEG[f], rows=(0, 10), trim_bottom=1, face="leg_" + f)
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
        w(f'\tset {{-mobarmor::main::{k}}} to "{s["main"]}"')
        w(f'\tset {{-mobarmor::core::{k}}} to "{s["core"]}"')
        for p in PIECES:
            w(f'\tset {{-mobarmor::byname::{piece_name(s, p)}}} to "{k}"')
        for b in s["bonus"]:
            w(f'\tadd "{b}" to {{-mobarmor::bonus::{k}::*}}')
        w(f'\tset {{-mobarmor::bonustext::{k}}} to "{sk(", ".join(BONUS_TEXT[b] for b in s["bonus"]))}"')
    for p in PIECES:
        w(f'\tset {{-mobarmor::need_main::{p[1]}}} to {p[5]}')
        w(f'\tset {{-mobarmor::need_core::{p[1]}}} to {p[6]}')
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
    w("\t\t{_left} > 0")
    w("\t\tloop-item is a debug stick")
    w("\t\tuncolored name of loop-item is {_name}")
    w("\t\tset {_a} to min(item amount of loop-item, {_left})")
    w("\t\tset {_one} to 1 of loop-item")
    w("\t\tremove {_a} of {_one} from {_p}'s inventory")
    w("\t\tremove {_a} from {_left}")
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
    w('\tsend "&6세트 효과: &b%{-mobarmor::bonustext::%{_k}%}%" to {_s}')
    w("\tloop \"투구\", \"흉갑\", \"각반\" and \"부츠\":")
    w("\t\tset {_m} to {-mobarmor::need_main::%loop-value%}")
    w("\t\tset {_r} to {-mobarmor::need_core::%loop-value%}")
    w('\t\tset {_line} to "&e%loop-value%&7: %{-mobarmor::main::%{_k}%}% %{_m}%"')
    w("\t\tif {_r} > 0:")
    w('\t\t\tset {_line} to "%{_line}% + %{-mobarmor::core::%{_k}%}% %{_r}%"')
    w("\t\tif {_s} is a player:")
    w("\t\t\tset {_hm} to mobArmorCount({_s}, {-mobarmor::main::%{_k}%})")
    w("\t\t\tset {_hr} to mobArmorCount({_s}, {-mobarmor::core::%{_k}%})")
    w("\t\t\tif {_hm} >= {_m}:")
    w("\t\t\t\tif {_hr} >= {_r}:")
    w('\t\t\t\t\tsend formatted "%{_line}%  <cmd:/갑옷 %{_k}% %loop-value%><tooltip:클릭해서 만들기>&a&l[만들기]<reset>" to {_s}')
    w("\t\t\t\t\tcontinue")
    w('\t\t\tset {_line} to "%{_line}%  &8(가진 것: %{_hm}%"')
    w("\t\t\tif {_r} > 0:")
    w('\t\t\t\tset {_line} to "%{_line}%, %{_hr}%"')
    w('\t\t\tset {_line} to "%{_line}%)"')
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
    w("\t\tset {_main} to {-mobarmor::main::%{_k}%}")
    w("\t\tset {_core} to {-mobarmor::core::%{_k}%}")
    w("\t\tset {_m} to {-mobarmor::need_main::%{_piece}%}")
    w("\t\tset {_r} to {-mobarmor::need_core::%{_piece}%}")
    w("\t\tset {_hm} to mobArmorCount(player, {_main})")
    w("\t\tset {_hr} to mobArmorCount(player, {_core})")
    w("\t\tif {_hm} < {_m}:")
    w('\t\t\tsend "&c[갑옷] %{_main}%이(가) 모자라요 (%{_hm}%/%{_m}%)" to player')
    w("\t\t\tstop")
    w("\t\tif {_hr} < {_r}:")
    w('\t\t\tsend "&c[갑옷] %{_core}%이(가) 모자라요 (%{_hr}%/%{_r}%)" to player')
    w("\t\t\tstop")
    w("\t\tmobArmorTake(player, {_main}, {_m})")
    w("\t\tif {_r} > 0:")
    w("\t\t\tmobArmorTake(player, {_core}, {_r})")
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
    w("\t\t\t\tapply potion of water breathing of tier 1 without any particles to {_p} for 3 seconds")
    w('\t\tif mobArmorHas({_p}, "resist1") is true:')
    w("\t\t\tset {_res} to max({_res}, 1)")
    w("\t\tif {_str} > 0:")
    w("\t\t\tapply potion of strength of tier {_str} without any particles to {_p} for 3 seconds")
    w("\t\tif {_res} > 0:")
    w("\t\t\tapply potion of resistance of tier {_res} without any particles to {_p} for 3 seconds")
    w('\t\tif mobArmorHas({_p}, "speed1") is true:')
    w("\t\t\tapply potion of speed of tier 1 without any particles to {_p} for 3 seconds")
    w('\t\tif mobArmorHas({_p}, "jump1") is true:')
    w("\t\t\tapply potion of jump boost of tier 1 without any particles to {_p} for 3 seconds")
    w('\t\tif mobArmorHas({_p}, "fireres") is true:')
    w("\t\t\tapply potion of fire resistance of tier 1 without any particles to {_p} for 3 seconds")
    w("\t\t# 재생은 걸려 있지 않을 때만 건다 (계속 새로 걸면 너무 빨리 찬다)")
    w("\t\tset {_regen} to false")
    w('\t\tif mobArmorHas({_p}, "regen") is true:')
    w("\t\t\tset {_regen} to true")
    w('\t\tif mobArmorHas({_p}, "day_regen") is true:')
    w("\t\t\tif time in world of {_p} is between 6:00 and 18:00:")
    w("\t\t\t\tset {_regen} to true")
    w("\t\tif {_regen} is true:")
    w("\t\t\tif {_p} does not have potion regeneration:")
    w("\t\t\t\tapply potion of regeneration of tier 1 without any particles to {_p} for 5 seconds")
    w("")
    w("# 느린 낙하: 높이 떨어지기 시작하면 (웅크리면 끔)")
    w("every 5 ticks:")
    w("\tloop all players:")
    w('\t\tmobArmorHas(loop-player, "glide") is true')
    w("\t\tloop-player is not sneaking")
    w("\t\tloop-player is not on ground")
    w("\t\tfall distance of loop-player > 3")
    w("\t\tapply potion of slow falling of tier 1 without any particles to loop-player for 1 second")
    w("")
    w("# 방울뱀: 때린 적 중독")
    w("on damage:")
    w("\tattacker is a player")
    w("\tvictim is not attacker")
    w('\tmobArmorHas(attacker, "venom") is true')
    w("\tchance of 40%:")
    w("\t\tapply potion of poison of tier 1 to victim for 3 seconds")
    w("")
    w("# 눈표범, 매머드: 가루눈 추위 피해 없음")
    w("on damage:")
    w("\tvictim is a player")
    w("\tdamage cause is freeze")
    w('\tmobArmorHas(victim, "cold") is true')
    w("\tcancel event")
    w("")
    w("on quit:")
    w("\tdelete {-mobarmor::cur::%uuid of player%}")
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
    a("커스텀 몹 21종의 전리품(`../mob-loot`)으로 만드는 갑옷 21벌입니다. 몹마다 투구·흉갑·각반·부츠 한 벌.")
    a("")
    a("- **부위 능력**: 부위마다 그 몹다운 작은 능력치가 붙습니다 (예: 독수리는 낙하 피해 -20%, 범고래는 물속 이동 +25%). 하나만 입어도 됩니다.")
    a("- **세트 효과**: 네 부위를 모두 입으면 세트 효과가 켜집니다 (예: 들소는 달리는 동안 힘 I). 켜질 때 채팅으로 알려 줍니다.")
    a("- **등급**: 재료 등급을 따라갑니다. 등급이 높을수록 방어력·방어 강도·내구도가 높습니다.")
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
    a("- 세트 이름은 몹 이름을 띄어쓰기 없이 씁니다 (앞부분만 써도 됨): `/갑옷 들소 흉갑`, `/갑옷 엔더레비아탄 투구`, `/갑옷 천상 부츠`.")
    a("- **대장장이 작업대 5칸 안**에서만 만들 수 있습니다 (`mob_armor.sk`의 `table_radius`, 0이면 아무 데서나).")
    a("- 재료는 인벤토리에서 빠집니다. 오피는 `/무기 <갑옷 이름>`(예: `/무기 들소흉갑`)으로도 받을 수 있습니다.")
    a("")
    a("| 부위 | 주재료 | 핵심 재료 |")
    a("|---|---|---|")
    for p in PIECES:
        a(f"| {p[1]} | {p[5]} | {p[6] or '-'} |")
    a("")
    a("한 벌에 주재료 24개 + 핵심 재료 1개가 듭니다.")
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
    a("| 세트 | 등급 | 재료 | 부위 능력 (부위마다) | 세트 효과 (네 부위) |")
    a("|---|---|---|---|---|")
    for s in sets:
        attrs = ", ".join(attr_line(*x) for x in s["attrs"])
        if s.get("helm"):
            attrs += " / 투구: " + ", ".join(attr_line(*x) for x in s["helm"])
        a(f"| {s['name']} | {s['tier_name']} | {s['main']}, {s['core']} | {attrs} | "
          f"{', '.join(BONUS_TEXT[b] for b in s['bonus'])} |")
    a("")
    a("불도롱뇽 갑옷은 용암에 떨어져도 타 없어지지 않습니다 (네더라이트처럼).")
    a("")
    a("## 만든 방식")
    a("")
    a("- 아이템: 가죽 갑옷 바탕에 `item_model`(아이콘), `equippable`(입은 모습 `mobarmor:<세트>`), `attribute_modifiers`(방어력, 부위 능력), "
      "`max_damage`, `repairable`, `custom_data={mob_armor:{set,piece,tier}}`.")
    a("- 바닐라 능력치 줄은 숨기고 설명에 방어력, 부위 능력, 세트 효과, 재료를 정리했습니다.")
    a("- 입은 모습: `assets/mobarmor/equipment/<세트>.json` + `textures/entity/equipment/humanoid(_leggings)/<세트>.png` (바닐라 갑옷 배치, 2배 해상도).")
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
