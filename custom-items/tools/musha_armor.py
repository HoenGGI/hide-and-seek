"""매화 무사 갑옷 만들기: python3 custom-items/tools/musha_armor.py

벚꽃 신사 보스 '매화 검령'(mythicmobs-plumwraith)이 떨어뜨리는 무사 갑옷 한 벌.
바닐라 갑옷 틀을 조금 벗어난다.
  - 투구: 납작한 갑옷 그림이 아니라 3D 모델 (투구 사발, 앞 장식 초승달과 매화, 넓게 퍼지는 목가리개 4단, 양옆 날개).
          장착 칸은 머리지만 장비 그림(asset_id)을 안 주면 게임이 아이템 모델을 머리에 씌워 그린다 (조각한 호박처럼).
  - 흉갑·각반·부츠: 바닐라(64x32)보다 4배 촘촘한 256x128 장비 그림. 옻칠한 검은 미늘 판을 분홍 끈으로 엮은 줄무늬.
  - 네 부위를 다 입으면 세트 효과 (musha_armor.sk 가 1초마다 확인)
  - 얻는 곳: 매화 검령 처치 시 한 부위 확정 + 35% 로 한 부위 더 (MythicMobs 스킬 PlumWraith_ArmorLoot)

만드는 것
  custom-items/musha-armor/resourcepack/          모델, 그림, 장비 정의 (네임스페이스 musha:)
  custom-items/musha-armor/매화무사갑옷_리소스팩.zip
  custom-items/musha-armor/skript/musha_armor.sk   세트 효과
  custom-items/musha-armor/README.md, preview.png (아이콘), kabuto_preview.png, worn_preview.png 는 render 스크립트가 따로
  mythicmobs-plumwraith/MythicMobs/Skills/PlumWraithLoot.yml   보스 전리품 스킬
"""

import json
import math
import os
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mob_loot as ml                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "musha-armor")
RP = os.path.join(OUT, "resourcepack")
LOOT_YML = os.path.join(ROOT, "mythicmobs-plumwraith", "MythicMobs", "Skills", "PlumWraithLoot.yml")
NS = "musha"
SET = "매화 무사"
KEY = "musha"

# (아이디, 이름, 바탕 아이템, 장착 칸, 방어력, 내구도, 부위 능력 [(속성, 값, 방식)])
PIECES = [
    ("helmet", "투구", "leather_helmet", "head", 3, 450, [("knockback_resistance", 0.1, "add_value")]),
    ("chestplate", "흉갑", "leather_chestplate", "chest", 8, 650,
     [("knockback_resistance", 0.1, "add_value"), ("attack_damage", 1.0, "add_value")]),
    ("leggings", "각반", "leather_leggings", "legs", 6, 610,
     [("knockback_resistance", 0.1, "add_value"), ("movement_speed", 0.05, "add_multiplied_base")]),
    ("boots", "부츠", "leather_boots", "feet", 3, 530,
     [("knockback_resistance", 0.1, "add_value"), ("safe_fall_distance", 2.0, "add_value")]),
]
TOUGH = 3.0
ATTR_TEXT = {"knockback_resistance": "밀치기 저항", "attack_damage": "공격력", "movement_speed": "이동 속도",
             "safe_fall_distance": "안전 낙하 높이"}
BONUS = ["힘 I", "매화도 스킬 쿨타임 20% 감소", "무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)"]
FLAVOR = {
    "helmet": "초승달 아래 핀 매화. 검령이 쓰던 투구",
    "chestplate": "분홍 끈 한 올 한 올이 아직 풀리지 않았다",
    "leggings": "꽃잎이 질 때도 걸음은 흐트러지지 않는다",
    "boots": "눈 덮인 신사 돌계단을 오르던 발걸음",
}
DROP_TEXT = "매화 검령 (벚꽃 신사 보스)"


def piece_name(p):
    return f"{SET} {p[1]}"


def attr_line(a, v, op):
    n = ATTR_TEXT[a]
    if a == "knockback_resistance":
        return f"{n} {round(v * 10, 2):+g}"
    if op == "add_multiplied_base":
        return f"{n} {v * 100:+g}%"
    if a == "safe_fall_distance":
        return f"{n} {v:+g}블록"
    return f"{n} {v:+g}"


def lore(p):
    g = lambda t, c="gray", **kw: dict({"text": t, "color": c, "italic": False}, **kw)
    kv = lambda k, v, c="white": {"text": "", "italic": False, "extra": [g(k, "dark_gray"), g(v, c)]}
    kb = sum(v for a, v, _ in p[6] if a == "knockback_resistance")
    out = [g(f"전설 등급 · {SET} 갑옷", "gold"),
           g(f"방어력 {p[4]} · 방어 강도 {TOUGH:g}", "blue"),
           g("")]
    extra = [x for x in p[6] if x[0] != "knockback_resistance"]
    out.append(g("부위 능력", "gold", bold=True))
    out.append(kv("  · ", attr_line("knockback_resistance", kb, "add_value")))
    for a, v, op in extra:
        out.append(kv("  · ", attr_line(a, v, op)))
    out.append(g(""))
    out.append(g("세트 효과 (네 부위 모두)", "gold", bold=True))
    for b in BONUS:
        out.append(kv("  · ", b, "aqua"))
    out.append(g(""))
    out.append({"text": "", "italic": False, "extra": [g("얻는 곳  ", "dark_gray"), g(DROP_TEXT, "yellow")]})
    out.append({"text": FLAVOR[p[0]], "color": "gray", "italic": True})
    return out


def components(p):
    pid, _, _, slot, armor, dura, extras = p
    mods = [{"type": "minecraft:armor", "amount": float(armor), "operation": "add_value", "slot": slot,
             "id": f"{NS}:{pid}_armor"},
            {"type": "minecraft:armor_toughness", "amount": TOUGH, "operation": "add_value", "slot": slot,
             "id": f"{NS}:{pid}_toughness"}]
    for a, v, op in extras:
        mods.append({"type": f"minecraft:{a}", "amount": v, "operation": op, "slot": slot, "id": f"{NS}:{pid}_{a}"})
    eq = {"slot": slot, "equip_sound": "minecraft:item.armor.equip_netherite"}
    if pid != "helmet":                      # 투구는 장비 그림 없이 -> 아이템 3D 모델을 머리에 씌운다
        eq["asset_id"] = f"{NS}:{KEY}"
    return {
        "minecraft:item_model": f"{NS}:{pid}",
        "minecraft:custom_name": {"text": piece_name(p), "color": "light_purple", "italic": False},
        "minecraft:lore": lore(p),
        "minecraft:equippable": eq,
        "minecraft:attribute_modifiers": mods,
        "minecraft:max_damage": dura,
        "minecraft:repairable": {"items": "minecraft:netherite_ingot"},
        "minecraft:damage_resistant": {"types": "#minecraft:is_fire"},
        "minecraft:enchantment_glint_override": False,
        "minecraft:custom_data": {"musha_armor": {"piece": pid}},
        "minecraft:tooltip_display": {"hidden_components": ["minecraft:attribute_modifiers", "minecraft:dyed_color"]},
    }


def give_command(p, q='"'):
    comps = ",".join(f"{k}={ml.snbt(v, q)}" for k, v in components(p).items())
    return f"/give @s minecraft:{p[2]}[{comps}]"


# ---------------------------------------------------------------- 색 (검정 옻칠 + 금 + 진홍)
def mixc(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + ((255,) if len(a) == 3 else ())


LAC = {"o": (8, 6, 10), "d": (16, 13, 19), "b": (28, 23, 32), "m": (42, 35, 48), "l": (66, 56, 74), "h": (98, 86, 106)}
RED = {"d": (98, 12, 22), "b": (168, 28, 38), "l": (214, 64, 60), "h": (255, 130, 110)}
GLD = {"o": (84, 50, 14), "d": (140, 92, 28), "b": (212, 158, 58), "l": (244, 202, 104), "h": (255, 240, 170)}
GEM = {"d": (90, 30, 110), "b": (170, 70, 200), "l": (220, 150, 240)}
CLO = {"o": (10, 8, 12), "d": (20, 16, 24), "b": (34, 28, 40), "l": (52, 44, 60)}


# ---------------------------------------------------------------- 입은 모습 (256x128, 64x32 자리표의 4배)
S = 4


class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (64 * S, 32 * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, c):
        a, b, cc, dd = round(x0 * S), round(y0 * S), round(x1 * S) - 1, round(y1 * S) - 1
        if cc >= a and dd >= b:
            self.d.rectangle([a, b, cc, dd], fill=c)

    def hline(self, x0, x1, y, c, px=1):
        yy = round(y * S)
        self.d.rectangle([round(x0 * S), yy, round(x1 * S) - 1, yy + px - 1], fill=c)

    def vline(self, x, y0, y1, c, px=1):
        xx = round(x * S)
        self.d.rectangle([xx, round(y0 * S), xx + px - 1, round(y1 * S) - 1], fill=c)


def lamellar(cv, x0, x1, y0, y1, rows, step=1.5, phase=0.0, lace=True):
    """검은 미늘 판 rows 단 + 위에서 아래로 끊기지 않는 진홍 끈 (점 없이 줄만)."""
    h = (y1 - y0) / rows
    for r in range(rows):
        a, b = y0 + r * h, y0 + (r + 1) * h
        cv.rect(x0, a, x1, b, LAC["b"])
        cv.rect(x0, a + h * 0.6, x1, b, LAC["d"])
    if lace:
        x = x0 + step * 0.5 + phase
        while x < x1 - 0.2:
            cv.vline(x, y0, y1, RED["b"], 1)
            cv.vline(x + 0.25, y0, y1, RED["d"], 1)
            x += step
    for r in range(rows):                       # 판 윗 가장자리 금줄 (끈 위로)
        a = y0 + r * h
        cv.hline(x0, x1, a, GLD["l"], 1)
        cv.hline(x0, x1, a + 0.25, GLD["d"], 1)


def gold_band(cv, x0, x1, y0, y1):
    cv.rect(x0, y0, x1, y1, GLD["b"])
    cv.hline(x0, x1, y0, GLD["h"], 1)
    cv.hline(x0, x1, y0 + 0.25, GLD["l"], 1)
    cv.hline(x0, x1, y1 - 0.25, GLD["d"], 1)


def red_cord(cv, x0, x1, y0, y1):
    cv.rect(x0, y0, x1, y1, RED["b"])
    cv.hline(x0, x1, y0, RED["h"], 1)
    cv.hline(x0, x1, y1 - 0.25, RED["d"], 1)


def splints(cv, x0, x1, y0, y1, n, gold=False):
    """세로로 길쭉한 판 n 장 (판 사이 가는 금줄). gold=True 면 금판"""
    w = (x1 - x0) / n
    cv.rect(x0, y0, x1, y1, GLD["o"] if gold else GLD["d"])
    for i in range(n):
        a = x0 + i * w
        R_ = GLD if gold else LAC
        cv.rect(a + 0.25, y0, a + w, y1, R_["b"])
        cv.rect(a + w * 0.6, y0, a + w, y1, R_["d"])
        cv.vline(a + 0.25, y0, y1, R_["l"] if not gold else GLD["h"], 1)
    cv.hline(x0, x1, y0, GLD["h"], 1)


def scroll(img, x0, x1, yc, amp, period, col=GLD, width=1, phase=0.0):
    """당초 무늬 (金 덩굴): 물결 줄기 + 마루마다 안으로 말리는 소용돌이. 픽셀 좌표."""
    d = ImageDraw.Draw(img)
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, yc + amp * math.sin((x - x0) / period * 2 * math.pi + phase)))
        x += 0.5
    for off, c in ((1, col["o"] if "o" in col else col["d"]), (0, col["l"])):
        d.line([(p[0], p[1] + off) for p in pts], fill=c, width=width)
    k = 0
    while True:
        # 마루(위)와 골(아래)마다 소용돌이
        t = (k + 0.25) * period / 2 - phase / (2 * math.pi) * period
        cx = x0 + t
        k += 1
        if cx > x1:
            break
        if cx < x0:
            continue
        up = (k % 2 == 1)
        sy = yc + (-amp if up else amp)
        s = -1 if up else 1
        spiral = []
        for i in range(40):
            a = i / 39 * 1.7 * math.pi
            r = amp * 0.95 * (1 - i / 46)
            spiral.append((cx + r * math.sin(a) * (1 if up else -1), sy - s * r + s * r * math.cos(a) * 0 + s * (r - r * math.cos(a)) * 0.9 - s * r * 0.0))
        for off, c in ((1, col["o"] if "o" in col else col["d"]), (0, col["l"])):
            d.line([(p[0], p[1] + off) for p in spiral], fill=c, width=width)


def blossom(img, cx, cy, r, petal=GLD, core=GEM, outline=None):
    """다섯 잎 매화 (픽셀 좌표)"""
    d = ImageDraw.Draw(img)
    outline = outline or tuple(max(0, c - 60) for c in petal["d"])
    pr = r * 0.46
    for col, grow in ((outline, 1.2), (petal["b"], 0)):
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
            d.ellipse([px - pr - grow, py - pr - grow, px + pr + grow, py + pr + grow], fill=col)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        d.line([cx + math.cos(a) * r * 0.25, cy + math.sin(a) * r * 0.25,
                cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8], fill=petal["h"] if "h" in petal else petal["l"], width=1)
    cr = r * 0.28
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=core["b"], outline=core["d"])
    d.ellipse([cx - cr * 0.45, cy - cr * 0.55, cx, cy - cr * 0.05], fill=core["l"])


def cape(cv, x0, x1, y0, y1, top=True, bottom=False):
    """등 망토: 검정 천 + 양옆, 아래 금 당초 테"""
    cv.rect(x0, y0, x1, y1, CLO["b"])
    for i, x in enumerate(range(round(x0 * S) + 5, round(x1 * S) - 4, 7)):   # 세로 주름
        cv.d.line([x, round(y0 * S), x, round(y1 * S) - 1], fill=CLO["d"])
        cv.d.line([x + 1, round(y0 * S), x + 1, round(y1 * S) - 1], fill=CLO["l"])
    for x in (x0, x1 - 0.75):
        cv.rect(x, y0, x + 0.75, y1, GLD["b"])
        cv.vline(x, y0, y1, GLD["h"], 1)
        cv.vline(x + 0.5, y0, y1, GLD["d"], 1)
    if top:
        gold_band(cv, x0, x1, y0, y0 + 0.75)
    if bottom:
        gold_band(cv, x0, x1, y1 - 1.25, y1)
        cv.hline(x0, x1, y1 - 0.75, GLD["d"], 1)


def worn_humanoid():
    """흉갑(몸통, 팔) + 부츠(다리)"""
    cv = Canvas()
    im = cv.im
    # --- 몸통: 옆 16-20, 앞 20-28, 옆 28-32, 뒤 32-40 / y 20-32
    lamellar(cv, 16, 32, 20, 29, 5)
    # 앞 금 가슴판 (검은 안판 + 금 당초 + 매화 문장)
    cv.rect(20, 20, 28, 25, GLD["d"])
    cv.rect(20.25, 20, 27.75, 24.75, GLD["b"])
    cv.hline(20, 28, 20, GLD["h"], 1)
    cv.rect(20.75, 21, 27.25, 24.25, LAC["b"])
    cv.hline(20.75, 27.25, 21, LAC["l"], 1)
    scroll(im, 20.9 * S, 23.2 * S, 22.6 * S, 2.6, 9)
    scroll(im, 24.8 * S, 27.1 * S, 22.6 * S, 2.6, 9, phase=math.pi)
    blossom(im, 24 * S - 0.5, 22.6 * S, 1.75 * S)
    # 배: 미늘 3단 (앞)
    lamellar(cv, 20, 28, 25, 29, 3)
    cv.vline(20, 25, 29, GLD["b"], 1)
    cv.vline(27.75, 25, 29, GLD["d"], 1)
    red_cord(cv, 16, 32, 29, 30.25)                     # 허리 끈
    cv.hline(16, 32, 29.5, GLD["b"], 1)
    lamellar(cv, 16, 32, 30.25, 32, 1)
    # 뒤: 망토
    cape(cv, 32, 40, 20, 32)
    blossom(im, 36 * S - 0.5, 23.6 * S, 1.6 * S, core=RED)
    scroll(im, 32.9 * S, 39.1 * S, 27.2 * S, 2.2, 11)
    # 어깨 위 (20-28 x 16-20): 금 + 검정 + 진홍 어깨끈
    cv.rect(20, 16, 28, 20, GLD["b"])
    cv.rect(20.75, 16.75, 27.25, 19.25, LAC["b"])
    for x in (21.5, 26):
        cv.rect(x, 16, x + 0.5, 20, RED["b"])
    cv.rect(28, 16, 36, 20, LAC["d"])
    # --- 팔: 바깥 40-44, 앞 44-48, 안 48-52, 뒤 52-56 / y 20-32
    cv.rect(40, 20, 56, 32, CLO["b"])
    # 소데 (어깨 큰 판): 금 관판 + 검은 미늘 + 진홍 끈, 아래 금 테
    for x0, x1 in ((40, 48), (52, 56)):
        cv.rect(x0, 20, x1, 22, GLD["b"])
        cv.hline(x0, x1, 20, GLD["h"], 1)
        cv.hline(x0, x1, 21.75, GLD["d"], 1)
        cv.hline(x0, x1, 20.75, GLD["d"], 1)                # 가운데 홈
        cv.hline(x0, x1, 21, GLD["l"], 1)
        lamellar(cv, x0, x1, 22, 26.25, 3, step=1.33)
        gold_band(cv, x0, x1, 26.25, 27)
    cape(cv, 52, 56, 27, 32, top=False)                   # 팔 뒤: 망토 자락
    # 토시: 금 세로판 + 손목 진홍 끈
    splints(cv, 40, 48, 27, 31, 6, gold=True)
    red_cord(cv, 40, 56, 31, 32)
    cv.rect(44, 16, 48, 20, GLD["b"])                      # 어깨 위
    cv.rect(44.5, 16.5, 47.5, 19.5, LAC["b"])
    cv.rect(48, 16, 52, 20, CLO["d"])
    # --- 부츠: 금 정강이받이 + 검은 옆판 + 진홍 끈 + 검은 버선
    splints(cv, 0, 4, 24.5, 30.5, 3)                       # 바깥 옆
    splints(cv, 8, 12, 24.5, 30.5, 3)                      # 안 옆
    cv.rect(4, 24.5, 8, 30.5, GLD["d"])                    # 앞: 금판 + 검은 당초 새김
    cv.rect(4.25, 24.5, 7.75, 30.5, GLD["b"])
    cv.rect(4.25, 24.5, 5.25, 30.5, GLD["l"])
    cv.vline(5.9, 24.75, 30.5, GLD["h"], 1)                # 가운데 세운 등 (밝은 줄 + 그늘 줄)
    cv.vline(6.15, 24.75, 30.5, GLD["d"], 1)
    for y in (25.75, 28.25):                                # 가로 홈
        cv.hline(4.25, 7.75, y, GLD["o"], 1)
        cv.hline(4.25, 7.75, y + 0.25, GLD["l"], 1)
    cv.rect(12, 24.5, 16, 30.5, CLO["b"])                  # 뒤: 검은 천
    gold_band(cv, 0, 16, 24, 24.75)
    for y in (26.75, 29.25):
        cv.hline(0, 16, y, RED["b"], 2)
        cv.hline(0, 16, y + 0.5, RED["d"], 1)
    cv.rect(0, 30.5, 16, 32, LAC["d"])                     # 버선
    cv.hline(0, 16, 30.5, GLD["b"], 1)
    cv.hline(0, 16, 31.75, GLD["d"], 1)
    cv.rect(8, 16, 12, 20, LAC["o"])                       # 발바닥
    return im


def worn_leggings():
    """각반: 허리 진홍 띠 + 다리 위 미늘 치마 + 검은 하카마 + 뒤 망토 자락"""
    cv = Canvas()
    cv.rect(16, 27, 40, 32, CLO["b"])
    red_cord(cv, 16, 40, 27.5, 29)
    cv.hline(16, 40, 28.25, GLD["b"], 1)
    cv.rect(28, 16, 36, 20, CLO["d"])
    # 다리: 바깥 0-4, 앞 4-8, 안 8-12, 뒤 12-16
    cv.rect(0, 20, 16, 32, CLO["b"])
    for x in range(1, 12, 2):                              # 하카마 주름
        cv.vline(x, 25.5, 32, CLO["d"], 1)
        cv.vline(x + 0.25, 25.5, 32, CLO["l"], 1)
    lamellar(cv, 0, 12, 20, 25, 3, step=1.33)
    gold_band(cv, 0, 12, 25, 25.75)
    cv.hline(0, 12, 25.375, GLD["d"], 1)
    cape(cv, 12, 16, 20, 32, top=False, bottom=True)        # 뒤: 망토 자락
    cv.rect(4, 16, 8, 20, CLO["b"])
    cv.rect(8, 16, 12, 20, CLO["d"])
    return cv.im


# ---------------------------------------------------------------- 투구 3D 모델
TS = 8                                # 투구 그림 128x128, uv 한 칸 = 8픽셀
UV = {  # 이름: (u0, v0, u1, v1) uv 단위 (0-16)
    "bowl": (0, 0, 8, 4), "bowltop": (8, 0, 12, 4), "gold": (12, 0, 14, 2), "lacq": (14, 0, 16, 2),
    "visor": (12, 2, 16, 4), "lace": (0, 4, 8, 6), "lace2": (0, 6, 8, 8), "fuki": (8, 4, 12, 8),
    "red": (12, 4, 14, 6), "lacq_in": (14, 4, 16, 6), "plume": (12, 6, 16, 8),
    "maedate": (0, 8.0625, 16, 16),
}
HALO_UV = (0, 0, 16, 16)              # 후광은 따로 256x256 그림 (#1)
HELM_K = 0.8                          # 투구 모양 배율 (머리에 쓸 때 1단위 = 0.625픽셀, 0.8 배면 머리 0-16 칸)


def kabuto_texture():
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(name):
        u0, v0, u1, v1 = UV[name]
        return round(u0 * TS), round(v0 * TS), round(u1 * TS), round(v1 * TS)

    # 사발 옆면: 옻칠 + 세로 금줄 + 아래 금 띠에 당초
    x0, y0, x1, y1 = box("bowl")
    for y in range(y0, y1):
        d.line([x0, y, x1 - 1, y], fill=mixc(LAC["l"], LAC["d"], (y - y0) / (y1 - y0)))
    for x in range(x0 + 4, x1, 9):
        d.line([x, y0, x, y1 - 9], fill=GLD["b"])
        d.line([x + 1, y0, x + 1, y1 - 9], fill=GLD["o"])
    d.rectangle([x0, y1 - 9, x1 - 1, y1 - 1], fill=GLD["b"])
    d.line([x0, y1 - 9, x1 - 1, y1 - 9], fill=GLD["h"])
    d.line([x0, y1 - 1, x1 - 1, y1 - 1], fill=GLD["o"])
    d.line([x0, y1 - 5, x1 - 1, y1 - 5], fill=GLD["d"])
    d.line([x0, y1 - 4, x1 - 1, y1 - 4], fill=GLD["l"])
    # 사발 윗면
    x0, y0, x1, y1 = box("bowltop")
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=LAC["m"])
    cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
    for k in range(16):
        a = k * math.pi / 8
        d.line([cx, cy, cx + math.cos(a) * 24, cy + math.sin(a) * 24], fill=GLD["d"] if k % 2 else GLD["b"])
    # 금, 진홍, 옻칠 바탕
    for name, ramp_ in (("gold", GLD), ("red", RED)):
        x0, y0, x1, y1 = box(name)
        for y in range(y0, y1):
            t = (y - y0) / (y1 - y0 - 1)
            d.line([x0, y, x1 - 1, y], fill=mixc(ramp_["h"], ramp_["l"], t * 4) if t < 0.25 else mixc(ramp_["l"], ramp_["d"], t))
    for name, a, b in (("lacq", LAC["m"], LAC["d"]), ("lacq_in", RED["d"], (40, 6, 12))):
        x0, y0, x1, y1 = box(name)
        for y in range(y0, y1):
            d.line([x0, y, x1 - 1, y], fill=mixc(a, b, (y - y0) / (y1 - y0 - 1)))
    # 챙: 옻칠 + 앞 금 테
    x0, y0, x1, y1 = box("visor")
    for y in range(y0, y1):
        d.line([x0, y, x1 - 1, y], fill=mixc(LAC["l"], LAC["d"], (y - y0) / (y1 - y0)))
    d.rectangle([x0, y1 - 6, x1 - 1, y1 - 1], fill=GLD["b"])
    d.line([x0, y1 - 6, x1 - 1, y1 - 6], fill=GLD["h"])
    d.line([x0, y1 - 1, x1 - 1, y1 - 1], fill=GLD["o"])
    # 목가리개 판: 검은 미늘 + 끊기지 않는 진홍 끈 + 금 윗테
    for name, ph in (("lace", 0), ("lace2", 4)):
        x0, y0, x1, y1 = box(name)
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=LAC["b"])
        d.rectangle([x0, y0 + 9, x1 - 1, y1 - 1], fill=LAC["d"])
        for x in range(x0 + 3 + ph, x1, 8):
            d.line([x, y0, x, y1 - 1], fill=RED["b"])
            d.line([x + 1, y0, x + 1, y1 - 1], fill=RED["d"])
        d.line([x0, y0, x1 - 1, y0], fill=GLD["h"])
        d.line([x0, y0 + 1, x1 - 1, y0 + 1], fill=GLD["b"])
        d.line([x0, y0 + 2, x1 - 1, y0 + 2], fill=GLD["d"])
        d.line([x0, y1 - 2, x1 - 1, y1 - 2], fill=GLD["b"])
        d.line([x0, y1 - 1, x1 - 1, y1 - 1], fill=GLD["o"])
    # 양옆 날개: 금판 + 검은 당초 새김 + 매화
    x0, y0, x1, y1 = box("fuki")
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=GLD["o"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 2, y1 - 2], fill=GLD["b"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 2, y0 + 2], fill=GLD["h"])
    d.rectangle([x0 + 4, y0 + 4, x1 - 5, y1 - 5], outline=GLD["d"])
    blossom(im, (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5, 8, core=RED)
    # 깃털 장식 (진홍 말총): 길이 방향 줄
    x0, y0, x1, y1 = box("plume")
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0 - 1)
        d.line([x0, y, x1 - 1, y], fill=mixc(RED["l"], RED["d"], t))
    for i, y in enumerate(range(y0 + 1, y1, 3)):
        d.line([x0 + (i * 5) % 7, y, x1 - 1 - (i * 3) % 5, y], fill=RED["h"] if i % 2 else RED["d"])
    # 앞 장식: 위로 휜 금 초승달 + 가운데 진홍 매화 (빈 곳은 투명)
    x0, y0, x1, y1 = 0, 64, 128, 128
    W, H = x1 - x0, y1 - y0
    mask = Image.new("L", (W * 4, H * 4), 0)
    md = ImageDraw.Draw(mask)
    k = 4
    md.ellipse([(64 - 62) * k, (-4 - 62) * k, (64 + 62) * k, (-4 + 62) * k], fill=255)
    md.ellipse([(64 - 59) * k, (-13 - 59) * k, (64 + 59) * k, (-13 + 59) * k], fill=0)
    mask = mask.resize((W, H), Image.LANCZOS).point(lambda v: 255 if v > 110 else 0)
    cres = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cres)
    for y in range(H):
        cd.line([0, y, W - 1, y], fill=mixc(GLD["l"], GLD["b"], y / H))
    for y in range(H):
        for x in range(W):
            if mask.getpixel((x, y)) and (y + 1 >= H or not mask.getpixel((x, y + 1))):
                cres.putpixel((x, y), GLD["o"] + (255,))
            elif mask.getpixel((x, y)) and (y == 0 or not mask.getpixel((x, y - 1))):
                cres.putpixel((x, y), GLD["h"] + (255,))
    cres.putalpha(mask)
    blossom(cres, 64, 46, 17, petal=RED, core=GLD)
    im.alpha_composite(cres, (x0, y0))
    return im


def halo_texture():
    """등 뒤 금 햇살 후광 (256x256): 고리 + 창날 16개. 창날은 가운데 줄을 기준으로 밝은 면/어두운 면."""
    N = 256
    big = Image.new("RGBA", (N * 2, N * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    c = N  # 중심 (2배 그림)

    def P(r, a, side=0.0):
        """중심에서 r, 각도 a, 옆으로 side 만큼"""
        return (c + math.cos(a) * r - math.sin(a) * side, c + math.sin(a) * r + math.cos(a) * side)

    def spear(a, r0, r1, w, head):
        # 자루
        for s_, col in ((1, GLD["d"]), (-1, GLD["l"])):
            d.polygon([P(r0, a, 0), P(r0, a, s_ * w * 0.3), P(r1 - head, a, s_ * w * 0.3), P(r1 - head, a, 0)], fill=col)
        # 날밑 (가로대)
        d.polygon([P(r1 - head - 6, a, -w * 1.1), P(r1 - head - 6, a, w * 1.1), P(r1 - head + 4, a, w * 1.1),
                   P(r1 - head + 4, a, -w * 1.1)], fill=GLD["o"])
        d.polygon([P(r1 - head - 4, a, -w * 1.0), P(r1 - head - 4, a, w * 1.0), P(r1 - head + 2, a, w * 1.0),
                   P(r1 - head + 2, a, -w * 1.0)], fill=GLD["b"])
        # 창날 (마름모): 한쪽 밝게, 한쪽 어둡게, 테두리
        tip, base, wide = P(r1, a), P(r1 - head, a), r1 - head * 0.62
        d.polygon([base, P(wide, a, w), tip, P(wide, a, -w)], fill=GLD["o"])
        d.polygon([base, P(wide, a, w - 3), tip], fill=GLD["d"])
        d.polygon([base, P(wide, a, -(w - 3)), tip], fill=GLD["h"])
        d.line([base, tip], fill=GLD["l"], width=2)

    for i in range(16):                      # 작은 창 (사이사이) 먼저
        if i % 2:
            spear(i * math.pi / 8 - math.pi / 2, 70, 196, 17, 62)
    for i in range(16):                      # 큰 창
        if i % 2 == 0:
            spear(i * math.pi / 8 - math.pi / 2, 70, 254, 25, 92)
    # 고리: 바깥 금테, 안에 검은 띠와 금 덩굴
    for r, col in ((104, GLD["o"]), (100, GLD["b"]), (95, GLD["l"]), (89, LAC["b"]), (73, GLD["l"]),
                   (69, GLD["b"]), (64, GLD["o"])):
        d.ellipse([c - r, c - r, c + r, c + r], fill=col)
    d.arc([c - 99, c - 99, c + 99, c + 99], 200, 340, fill=GLD["h"], width=3)
    for k in range(12):                      # 검은 띠 안 금 덩굴 (호 + 말린 끝)
        a0 = k * 30
        d.arc([c - 81, c - 81, c + 81, c + 81], a0, a0 + 20, fill=GLD["b"], width=4)
        ax = math.radians(a0 + 24)
        px, py = c + math.cos(ax) * 79, c + math.sin(ax) * 79
        d.arc([px - 7, py - 7, px + 7, py + 7], (a0 + 24 + 100) % 360, (a0 + 24 + 340) % 360, fill=GLD["d"], width=3)
    d.ellipse([c - 63, c - 63, c + 63, c + 63], fill=(0, 0, 0, 0))      # 가운데는 비어 있음
    return big.resize((N, N), Image.LANCZOS).point(lambda v: v) if False else _crisp(big.resize((N, N), Image.LANCZOS))


def _crisp(im):
    """알파는 딱 잘라서 (마인크래프트는 반투명 가장자리를 잘라 그린다)"""
    r, g, b, a = im.split()
    a = a.point(lambda v: 255 if v >= 128 else 0)
    return Image.merge("RGBA", (r, g, b, a))


def el(fr, to, faces, rot=None, tex="#0"):
    e = {"from": [round(v, 3) for v in fr], "to": [round(v, 3) for v in to], "faces": {}}
    for f, t in faces.items():
        if t is None:
            continue
        name, flip = t if isinstance(t, tuple) else (t, False)
        u0, v0, u1, v1 = UV[name]
        e["faces"][f] = {"uv": [u1, v0, u0, v1] if flip else [u0, v0, u1, v1], "texture": tex}
    if rot:
        e["rotation"] = {"angle": rot[0], "axis": rot[1], "origin": [round(v, 3) for v in rot[2]]}
    return e


def all6(t, **over):
    f = {k: t for k in ("north", "south", "east", "west", "up", "down")}
    f.update(over)
    return f


def kabuto_model():
    E = []
    B0, B1 = -1.25, 17.25                          # 사발 (머리 0-16 보다 조금 크게)
    E.append(el([B0, 10, B0], [B1, 16.6, B1], all6("bowl", up="bowltop", down="lacq_in")))
    for y0, y1, ins in ((16.6, 17.5, 0.6), (17.5, 18.3, 2.2), (18.3, 18.9, 4.2)):   # 둥근 사발
        E.append(el([B0 + ins, y0, B0 + ins], [B1 - ins, y1, B1 - ins], all6("lacq", up="bowltop", down=None)))
    E.append(el([6.9, 18.9, 6.9], [9.1, 19.5, 9.1], all6("gold", down=None)))          # 꼭대기 금 받침
    # 진홍 말총 장식: 꼭대기에서 뒤로 솟았다가 늘어진다
    E.append(el([6.6, 19.2, 7.2], [9.4, 22.4, 10.2], all6("plume", up="red", down="red")))
    E.append(el([6.8, 20.4, 9.6], [9.2, 22.8, 17.6], all6("plume", north="red", south="red"),
                (-22.5, "x", [8, 21.6, 9.6])))
    E.append(el([7.0, 23.5, 16.2], [9.0, 25.7, 24.2], all6("plume", north="red", south="red"),
                (22.5, "x", [8, 24.6, 16.2])))
    E.append(el([7.3, 20.4, 23.0], [8.7, 22.4, 29.5], all6("plume", north="red", south="red"),
                (45, "x", [8, 21.4, 23.0])))
    # 챙
    E.append(el([-1.6, 9.4, -4.4], [17.6, 10.4, B0], all6("gold", up="visor", down="lacq", south=None),
                (-22.5, "x", [8, 10.4, B0])))
    E.append(el([5.6, 10.2, -1.8], [10.4, 13.4, B0], all6("gold", south=None)))         # 장식 받침
    E.append({"from": [-2.5, 11.2, -2.05], "to": [18.5, 21.7, -2.05],                   # 앞 장식 (두께 없는 판)
              "faces": {"north": {"uv": list(UV["maedate"]), "texture": "#0"},
                        "south": {"uv": [UV["maedate"][2], UV["maedate"][1], UV["maedate"][0], UV["maedate"][3]],
                                  "texture": "#0"}}})
    # 목가리개 4단
    for i in range(4):
        top = 10.4 - 2.15 * i
        h = 2.8
        off = 0.7 + 0.55 * i
        t = 0.7
        z0 = 1.6 + 0.8 * i
        lace = "lace" if i % 2 == 0 else "lace2"
        zb = B1 + off
        E.append(el([B0 - off - t, top - h, z0], [B0 - off, top, zb + t + 0.6],
                    {"west": lace, "east": "lacq_in", "north": "gold", "south": "gold", "up": "lacq", "down": "red"},
                    (-22.5, "z", [B0 - off, top, 8])))
        E.append(el([B1 + off, top - h, z0], [B1 + off + t, top, zb + t + 0.6],
                    {"east": lace, "west": "lacq_in", "north": "gold", "south": "gold", "up": "lacq", "down": "red"},
                    (22.5, "z", [B1 + off, top, 8])))
        E.append(el([B0 - off - t - 0.6, top - h, zb], [B1 + off + t + 0.6, top, zb + t],
                    {"south": lace, "north": "lacq_in", "east": "gold", "west": "gold", "up": "lacq", "down": "red"},
                    (-22.5, "x", [8, top, zb])))
    # 양옆 날개
    E.append(el([-4.6, 5.8, -1.7], [B0, 10.6, -0.9], all6("gold", north="fuki", south="lacq_in"),
                (22.5, "y", [B0, 8, -1.3])))
    E.append(el([B1, 5.8, -1.7], [20.6, 10.6, -0.9], all6("gold", north=("fuki", True), south="lacq_in"),
                (-22.5, "y", [B1, 8, -1.3])))
    # 투구는 0.8 배로 줄여 그린다 (머리 표시 배율을 1 로 두고, 그 대신 후광을 모델 한계 48칸까지 크게)
    k = HELM_K
    for e in E:
        e["from"] = [round(8 + (v - 8) * k, 3) for v in e["from"]]
        e["to"] = [round(8 + (v - 8) * k, 3) for v in e["to"]]
        if "rotation" in e:
            e["rotation"]["origin"] = [round(8 + (v - 8) * k, 3) for v in e["rotation"]["origin"]]
    # 등 뒤 금 햇살 후광: 두께 없는 판 두 장 (살짝 띄워 두께가 있어 보이게). 머리 중심에 맞춘 48칸 = 30픽셀
    for z in (19.6, 20.2):
        E.append({"from": [-16, -16, z], "to": [32, 32, z],
                  "faces": {"north": {"uv": [16, 0, 0, 16], "texture": "#1"},
                            "south": {"uv": [0, 0, 16, 16], "texture": "#1"}}})
    return {
        "credit": "hide-and-seek musha_armor.py",
        "texture_size": [128, 128],
        "textures": {"0": f"{NS}:item/kabuto", "1": f"{NS}:item/kabuto_halo", "particle": f"{NS}:item/kabuto"},
        "elements": E,
        "display": {
            "gui": {"rotation": [10, 155, 0], "translation": [0, 0, 0], "scale": [0.32, 0.32, 0.32]},
            "ground": {"translation": [0, 2, 0], "scale": [0.22, 0.22, 0.22]},
            "fixed": {"rotation": [0, 180, 0], "scale": [0.32, 0.32, 0.32]},
            "thirdperson_righthand": {"rotation": [10, 180, 0], "translation": [0, 2.5, 2], "scale": [0.3, 0.3, 0.3]},
            "thirdperson_lefthand": {"rotation": [10, 180, 0], "translation": [0, 2.5, 2], "scale": [0.3, 0.3, 0.3]},
            "firstperson_righthand": {"rotation": [0, 150, 0], "translation": [1, 3, 0], "scale": [0.3, 0.3, 0.3]},
            "firstperson_lefthand": {"rotation": [0, 210, 0], "translation": [1, 3, 0], "scale": [0.3, 0.3, 0.3]},
        },
    }


KABUTO_ICON_DISPLAY = {
    "gui": {"rotation": [15, 155, 0], "translation": [0, -1, 0], "scale": [0.66, 0.66, 0.66]},
    "ground": {"translation": [0, 2, 0], "scale": [0.4, 0.4, 0.4]},
    "fixed": {"rotation": [0, 180, 0], "translation": [0, -1, 0], "scale": [0.66, 0.66, 0.66]},
    "thirdperson_righthand": {"rotation": [10, 180, 0], "translation": [0, 2, 2], "scale": [0.45, 0.45, 0.45]},
    "thirdperson_lefthand": {"rotation": [10, 180, 0], "translation": [0, 2, 2], "scale": [0.45, 0.45, 0.45]},
    "firstperson_righthand": {"rotation": [0, 150, 0], "translation": [1, 3, 0], "scale": [0.45, 0.45, 0.45]},
    "firstperson_lefthand": {"rotation": [0, 210, 0], "translation": [1, 3, 0], "scale": [0.45, 0.45, 0.45]},
}


# ---------------------------------------------------------------- 아이콘 (32x32)
def icon(pid):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    O = LAC["o"]
    if pid == "chestplate":
        d.polygon([(6, 4), (11, 4), (13, 7), (19, 7), (21, 4), (26, 4), (27, 9), (25, 12), (25, 28), (7, 28), (7, 12), (5, 9)],
                  fill=O)
        d.polygon([(7, 5), (11, 5), (13, 8), (19, 8), (21, 5), (25, 5), (26, 9), (24, 12), (24, 27), (8, 27), (8, 12), (6, 9)],
                  fill=LAC["b"])
        for r in range(5):
            y = 12 + r * 2.6
            d.line([8, y, 23, y], fill=LAC["l"])
            d.line([8, y + 1.8, 23, y + 1.8], fill=LAC["o"])
        for x in range(9, 24, 3):
            d.line([x, 12, x, 23], fill=RED["b"])
        d.rectangle([8, 24, 23, 25], fill=RED["b"])
        d.line([8, 24, 23, 24], fill=RED["h"])
        d.line([8, 11, 23, 11], fill=GLD["b"])
        for x in (8, 23):
            d.line([x, 5 if x == 8 else 5, x, 11], fill=GLD["d"])
        blossom(im, 16, 16.5, 4)
    elif pid == "leggings":
        d.rectangle([7, 4, 25, 7], fill=RED["d"])
        d.rectangle([7, 4, 25, 6], fill=RED["b"])
        d.line([7, 4, 25, 4], fill=RED["h"])
        for i, x0 in enumerate((6, 13, 20)):
            d.rectangle([x0, 7, x0 + 6, 17], fill=O)
            d.rectangle([x0 + 1, 7, x0 + 5, 16], fill=LAC["b"])
            for y in (7, 10, 13):
                d.line([x0 + 1, y, x0 + 5, y], fill=GLD["b"] if y == 7 else LAC["l"])
            for x in (x0 + 2, x0 + 4):
                d.line([x, 8, x, 16], fill=RED["b"])
            d.line([x0 + 1, 16, x0 + 5, 16], fill=RED["l"])
        d.polygon([(8, 17), (15, 17), (15, 29), (7, 29)], fill=CLO["o"])
        d.polygon([(17, 17), (24, 17), (25, 29), (17, 29)], fill=CLO["o"])
        d.polygon([(9, 17), (14, 17), (14, 28), (8, 28)], fill=CLO["b"])
        d.polygon([(18, 17), (23, 17), (24, 28), (18, 28)], fill=CLO["b"])
        for x in (11, 20):
            d.line([x, 18, x, 28], fill=CLO["l"])
    elif pid == "boots":
        for x0 in (5, 18):
            d.rectangle([x0, 6, x0 + 9, 24], fill=O)
            d.rectangle([x0 + 1, 7, x0 + 8, 23], fill=GLD["d"])
            for i in range(3):
                a = x0 + 1 + i * 2.6
                d.rectangle([a + 0.6, 8, a + 2.2, 22], fill=GLD["b"] if i == 1 else LAC["b"])
                d.line([a + 0.6, 8, a + 0.6, 22], fill=GLD["h"] if i == 1 else LAC["l"])
            d.line([x0 + 1, 7, x0 + 8, 7], fill=GLD["h"])
            for y in (11, 19):
                d.line([x0, y, x0 + 9, y], fill=RED["b"], width=2)
            d.rectangle([x0, 24, x0 + 11, 28], fill=O)
            d.rectangle([x0 + 1, 24, x0 + 10, 26], fill=CLO["b"])
            d.rectangle([x0 + 1, 27, x0 + 11, 27], fill=GLD["d"])
    return im


# ---------------------------------------------------------------- 리소스팩
def write_pack():
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    base = os.path.join(RP, "assets", NS)
    P = {k: os.path.join(base, *v) for k, v in {
        "tex": ("textures", "item"), "mdl": ("models", "item"), "items": ("items",), "eq": ("equipment",),
        "hum": ("textures", "entity", "equipment", "humanoid"),
        "leg": ("textures", "entity", "equipment", "humanoid_leggings")}.items()}
    for p in P.values():
        os.makedirs(p)

    def wj(path, obj):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")

    wj(os.path.join(RP, "pack.mcmeta"), {"pack": {"description": "매화 무사 갑옷 (musha:*)", "pack_format": 46,
                                                  "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                                                  "min_format": 46, "max_format": 999}})
    worn_humanoid().save(os.path.join(P["hum"], KEY + ".png"))
    worn_leggings().save(os.path.join(P["leg"], KEY + ".png"))
    wj(os.path.join(P["eq"], KEY + ".json"), {"layers": {"humanoid": [{"texture": f"{NS}:{KEY}"}],
                                                         "humanoid_leggings": [{"texture": f"{NS}:{KEY}"}]}})
    kabuto_texture().save(os.path.join(P["tex"], "kabuto.png"))
    halo_texture().save(os.path.join(P["tex"], "kabuto_halo.png"))
    full = kabuto_model()
    wj(os.path.join(P["mdl"], "kabuto.json"), full)
    # 인벤토리, 손, 땅에서는 후광 없는 투구만 (후광이 너무 커서 아이콘이 안 보인다). 머리에 쓸 때만 후광까지.
    icon_m = dict(full, elements=[e for e in full["elements"] if all(f["texture"] == "#0" for f in e["faces"].values())],
                  textures={"0": f"{NS}:item/kabuto", "particle": f"{NS}:item/kabuto"}, display=KABUTO_ICON_DISPLAY)
    wj(os.path.join(P["mdl"], "kabuto_icon.json"), icon_m)
    wj(os.path.join(P["items"], "helmet.json"), {"model": {
        "type": "minecraft:select", "property": "minecraft:display_context",
        "cases": [{"when": "head", "model": {"type": "minecraft:model", "model": f"{NS}:item/kabuto"}}],
        "fallback": {"type": "minecraft:model", "model": f"{NS}:item/kabuto_icon"}}})
    for pid in ("chestplate", "leggings", "boots"):
        icon(pid).save(os.path.join(P["tex"], pid + ".png"))
        wj(os.path.join(P["mdl"], pid + ".json"), {"parent": "minecraft:item/generated",
                                                   "textures": {"layer0": f"{NS}:item/{pid}"}})
        wj(os.path.join(P["items"], pid + ".json"), {"model": {"type": "minecraft:model", "model": f"{NS}:item/{pid}"}})
    zp = os.path.join(OUT, "매화무사갑옷_리소스팩.zip")
    with zipfile.ZipFile(zp, "w") as z:
        for d, _, files in sorted(os.walk(RP)):
            for fn in sorted(files):
                full = os.path.join(d, fn)
                with open(full, "rb") as f:
                    z.writestr(ml.zinfo(os.path.relpath(full, RP).replace(os.sep, "/")), f.read())


# ---------------------------------------------------------------- MythicMobs 전리품 스킬
def write_loot():
    L = ["# 매화 검령 전리품: 매화 무사 갑옷. custom-items/tools/musha_armor.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.",
         "# 모양은 매화 무사 갑옷 리소스팩(custom-items/musha-armor)이 입힌다.",
         "# 몹 설정의 '- skill{s=PlumWraith_ArmorLoot} @self ~onDeath' 줄이 이 스킬을 부른다.",
         "# 한 부위는 꼭 나오고, 35% 로 한 부위가 더 나온다 (같은 부위가 겹칠 수 있음).",
         "PlumWraith_ArmorLoot:",
         "  Skills:",
         "  - randomskill{skills=Musha_Drop_Helmet,Musha_Drop_Chestplate,Musha_Drop_Leggings,Musha_Drop_Boots} @self",
         "  - randomskill{skills=Musha_Drop_Helmet,Musha_Drop_Chestplate,Musha_Drop_Leggings,Musha_Drop_Boots} @self 0.35",
         ""]
    for p in PIECES:
        item = {"id": f"minecraft:{p[2]}", "count": 1, "components": components(p)}
        nbt = ml.snbt({"Item": item, "Motion": [0.0, 0.3, 0.0], "Glowing": True}, "'")
        L += [f"# {piece_name(p)}",
              f"Musha_Drop_{p[0].capitalize()}:",
              "  Skills:",
              f"  - command{{c=\"summon minecraft:item <caster.l.x> <caster.l.y> <caster.l.z> {nbt}\"}} @self",
              ""]
    with open(LOOT_YML, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


# ---------------------------------------------------------------- Skript
def write_skript():
    names = {p[0]: piece_name(p) for p in PIECES}
    sk = f"""# 매화 무사 갑옷 세트 효과 (Skript 2.17 이상, Paper 26.3). custom-items/tools/musha_armor.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.
# 넣을 곳: plugins/Skript/scripts/musha_armor.sk  ->  /sk reload musha_armor
# 모양은 매화 무사 갑옷 리소스팩(musha:*). 갑옷은 매화 검령(벚꽃 신사 보스)이 떨어뜨린다.
#
# 네 부위({names['helmet']}, {names['chestplate']}, {names['leggings']}, {names['boots']})를 다 입으면
#   - 힘 I
#   - 매화도 스킬 쿨타임 20% 감소 (cherry_sword.sk 가 {{-musha::set::<uuid>}} 를 본다)
#   - 무사의 각오: 체력이 30% 아래로 떨어지면 저항 II, 신속 II 6초 (60초에 한 번)
#   - 달릴 때 매화 꽃잎이 흩날린다

options:
\t# 무사의 각오가 켜지는 체력 비율과 다시 켜지기까지 걸리는 초
\tlast_stand_hp: 0.3
\tlast_stand_cd: 60

function mushaWorn(p: player) :: boolean:
\tif uncolored name of helmet of {{_p}} is not "{names['helmet']}":
\t\treturn false
\tif uncolored name of chestplate of {{_p}} is not "{names['chestplate']}":
\t\treturn false
\tif uncolored name of leggings of {{_p}} is not "{names['leggings']}":
\t\treturn false
\tif uncolored name of boots of {{_p}} is not "{names['boots']}":
\t\treturn false
\treturn true

every 1 second:
\tloop all players:
\t\tset {{_p}} to loop-player
\t\tset {{_id}} to uuid of {{_p}}
\t\tif mushaWorn({{_p}}) is false:
\t\t\tif {{-musha::set::%{{_id}}%}} is set:
\t\t\t\tdelete {{-musha::set::%{{_id}}%}}
\t\t\tcontinue
\t\tif {{-musha::set::%{{_id}}%}} is not set:
\t\t\tset {{-musha::set::%{{_id}}%}} to true
\t\t\tsend "&d[매화 무사] &f세트 효과: &b힘 I, 매화도 스킬 쿨타임 -20%%, 무사의 각오" to {{_p}}
\t\t\texecute console command "execute at %{{_p}}% run playsound minecraft:block.cherry_leaves.place player @a ~ ~ ~ 1 0.7"
\t\tapply potion effect of strength of tier 1 for 3 seconds to {{_p}}:
\t\t\thide the effect's particles
\t\t# 무사의 각오
\t\tif health of {{_p}} <= max health of {{_p}} * {{@last_stand_hp}}:
\t\t\tset {{_now}} to unix timestamp of now
\t\t\tif {{-musha::stand::%{{_id}}%}} is not set:
\t\t\t\tset {{-musha::stand::%{{_id}}%}} to 0
\t\t\tif {{_now}} - {{-musha::stand::%{{_id}}%}} >= {{@last_stand_cd}}:
\t\t\t\tset {{-musha::stand::%{{_id}}%}} to {{_now}}
\t\t\t\tapply potion effect of resistance of tier 2 for 6 seconds to {{_p}}
\t\t\t\tapply potion effect of speed of tier 2 for 6 seconds to {{_p}}
\t\t\t\tsend title "&d무사의 각오" with subtitle "&f꽃은 져도 칼은 꺾이지 않는다" to {{_p}} for 2 seconds
\t\t\t\texecute console command "execute at %{{_p}}% run particle minecraft:cherry_leaves ~ ~1 ~ 1 1 1 0 80 normal"
\t\t\t\texecute console command "execute at %{{_p}}% run playsound minecraft:item.trident.return player @a ~ ~ ~ 1 0.6"
\t\t# 달릴 때 꽃잎
\t\tif {{_p}} is sprinting:
\t\t\texecute console command "execute at %{{_p}}% run particle minecraft:cherry_leaves ~ ~0.8 ~ 0.3 0.4 0.3 0 3 normal"

on quit:
\tdelete {{-musha::set::%uuid of player%}}
"""
    os.makedirs(os.path.join(OUT, "skript"), exist_ok=True)
    with open(os.path.join(OUT, "skript", "musha_armor.sk"), "w", encoding="utf-8") as f:
        f.write(sk)


# ---------------------------------------------------------------- README, 아이콘 미리보기
def write_readme():
    L = [f"# {SET} 갑옷 (벚꽃 신사 보스 전리품)", "",
         "벚꽃 신사 보스 **매화 검령**(`mythicmobs-plumwraith`)을 쓰러뜨리면 떨어지는 무사 갑옷 한 벌입니다.",
         "바닐라 갑옷 틀을 조금 벗어났습니다.", "",
         "- **투구**: 평평한 갑옷 그림이 아니라 **3D 모델**입니다. 투구 사발, 이마 위 금 초승달과 분홍 매화 장식, "
         "아래로 갈수록 넓게 벌어지는 목가리개 4단, 얼굴 양옆에서 뒤로 젖혀진 날개판.",
         "  (장착 칸은 머리인데 장비 그림을 주지 않으면 게임이 아이템 모델을 그대로 머리에 씌웁니다. 조각한 호박과 같은 방식)",
         "- **흉갑·각반·부츠**: 바닐라 갑옷(64x32)보다 4배 촘촘한 256x128 그림. 옻칠한 검은 미늘 판을 분홍 끈으로 엮은 줄무늬, "
         "금 테, 가슴의 금 매화 문장, 등의 분홍 매듭, 어깨 큰 판(소데), 미늘 치마(쿠사즈리), 정강이받이와 짚신.",
         "", "![아이콘](preview.png)", "", "![입은 모습](worn_preview.png)", "", "![투구](kabuto_preview.png)", "",
         "## 능력치", "",
         "| 부위 | 방어력 | 방어 강도 | 부위 능력 | 내구도 |", "|---|---|---|---|---|"]
    for p in PIECES:
        ex = ", ".join(attr_line(a, v, op) for a, v, op in p[6])
        L.append(f"| {piece_name(p)} | {p[4]} | {TOUGH:g} | {ex} | {p[5]} |")
    L += ["", "네더라이트 갑옷과 같은 방어력에 부위마다 작은 능력이 붙어 있습니다. 불·용암에 타서 없어지지 않고, "
          "모루에서 네더라이트 주괴로 고칠 수 있습니다. 마법 부여도 됩니다.", "",
          "### 세트 효과 (네 부위 모두, `musha_armor.sk`)", ""]
    L += [f"- {b}" for b in BONUS]
    L += ["- 달릴 때 매화 꽃잎이 흩날림", "",
          "매화도 쿨타임 감소는 `cherry_sword.sk`가 세트 효과를 보고 줄입니다 (경지·언데드 감소와 곱해짐).", "",
          "## 얻는 법", "",
          "매화 검령을 쓰러뜨리면 네 부위 중 **한 부위는 꼭**, **35% 확률로 한 부위 더** 떨어집니다 (같은 부위가 겹칠 수 있음).",
          "MythicMobs 스킬 `PlumWraith_ArmorLoot` (`mythicmobs-plumwraith/MythicMobs/Skills/PlumWraithLoot.yml`)이 떨어뜨립니다.", "",
          "## 서버에 넣기", "",
          "- 리소스팩: `매화무사갑옷_리소스팩.zip` (통합 리소스팩 `downloads/플레이어용_통합_리소스팩.zip`에 들어 있음)",
          "- Skript: `skript/musha_armor.sk` -> `plugins/Skript/scripts/` (세트 효과)",
          "- MythicMobs: `mythicmobs-plumwraith/MythicMobs/` 의 `Mobs`, `Skills` 폴더 (전리품 스킬 포함)", "",
          "## 오피용 /give", "",
          "`give_items.sk`가 있으면 `/무기 매화무사투구` 처럼 받을 수 있습니다.", ""]
    for p in PIECES:
        L += [f"{piece_name(p)}:", "```", give_command(p), "```", ""]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def preview_icons(kabuto_gui=None):
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)
    W = 4 * 150
    im = Image.new("RGBA", (W, 190), (40, 36, 48, 255))
    d = ImageDraw.Draw(im)
    for i, p in enumerate(PIECES):
        x = i * 150 + 11
        d.rectangle([x, 14, x + 128, 142], fill=(58, 54, 68, 255))
        if p[0] == "helmet":
            if kabuto_gui is not None:
                im.alpha_composite(kabuto_gui.resize((128, 128), Image.LANCZOS).convert("RGBA"), (x, 14))
        else:
            im.alpha_composite(icon(p[0]).resize((128, 128), Image.NEAREST), (x, 14))
        t = piece_name(p)
        tw = d.textlength(t, font=font)
        d.text((x + 64 - tw / 2, 156), t, font=font, fill=(255, 140, 220))
    im.save(os.path.join(OUT, "preview.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    write_pack()
    write_loot()
    write_skript()
    write_readme()
    # 아이콘 미리보기: 투구는 3D 라서 렌더한 그림이 있어야 한다 (python3 musha_armor.py <투구_gui.png>)
    if len(sys.argv) > 1:
        preview_icons(Image.open(sys.argv[1]))
    elif not os.path.exists(os.path.join(OUT, "preview.png")):
        preview_icons(None)
    print("musha armor:", OUT)


if __name__ == "__main__":
    main()
