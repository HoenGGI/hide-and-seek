"""몹 전리품 (갑옷 재료) 만들기: python3 custom-items/tools/mob_loot.py

커스텀 몹들이 죽을 때 떨구는 재료 아이템을 만든다. 나중에 커스텀 갑옷을 만들 때 쓰도록
몹마다 두 가지를 떨군다.
  주재료   갑옷 몸체 (가죽, 털가죽, 비늘, 깃털, 막 ...). 죽이면 거의 항상 나온다
  핵심 재료 세트 효과용 (뿔, 발톱, 이빨, 심장, 결정 ...). 낮은 확률

만드는 것
  custom-items/mob-loot/resourcepack/            텍스처(16x16, 바닐라 아이템 느낌, loot_icons.py)와 아이템 모델 (네임스페이스 loot:)
  custom-items/mob-loot/몹전리품_리소스팩.zip
  custom-items/mob-loot/README.md, give_commands.txt, preview.png
  mythicmobs-<몹>/MythicMobs/Skills/<몹>Loot.yml  죽을 때 재료를 떨구는 스킬
  mythicmobs-<몹>/MythicMobs/Mobs/*.yml         ~onDeath 로 위 스킬을 부르는 줄 (없을 때만 넣는다)

아이템 바탕은 debug_stick (서바이벌에서 구할 수 없고 써도 아무 일이 없다. 티렉스 이빨과 같은 방식).
모든 재료에 minecraft:custom_data={mob_loot:{id,mob,role,tier}} 가 붙어서 나중에 갑옷 제작 스크립트가
이름 대신 이 값으로 재료를 알아볼 수 있다.
"""

import json
import math
import os
import re
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armor_recipes  # noqa: E402
import loot_icons  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "mob-loot")
RP = os.path.join(OUT, "resourcepack")
NS = "loot"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

TIERS = {"일반": ("white", 1), "고급": ("green", 2), "희귀": ("aqua", 3), "영웅": ("light_purple", 4), "전설": ("gold", 5)}

# ---------------------------------------------------------------- 몹과 재료
# dir: mythicmobs-<dir>, mobs: 이 재료를 떨구는 MythicMobs 내부 이름 (무리 따라다니는 몹 포함)
# main / core: (아이디, 이름, 등급, 종류, 설명, 그림)
# drops: 한 개씩 나올 확률 목록 (1 은 항상). 예) [1, 1, 0.5] = 2개 + 50% 로 1개 더
MOBS = [
    {"dir": "deer", "name": "사슴", "mobs": ["Deer", "DeerFollower"], "skill": "Deer",
     "main": ("deer_hide", "사슴 가죽", "일반", "가죽", "얇고 부드러워 움직임을 막지 않는다", "hide_deer"),
     "core": ("deer_antler", "사슴 뿔", "고급", "뿔", "해마다 새로 돋는 가지 뿔", "antler"),
     "main_drops": [1, 0.5], "core_drops": [0.15]},
    {"dir": "rattlesnake", "name": "방울뱀", "mobs": ["Rattlesnake"], "skill": "Snake",
     "main": ("snake_shed", "방울뱀 허물", "일반", "비늘", "벗어 놓은 허물. 마름모 무늬가 그대로 남았다", "snake_shed"),
     "core": ("snake_fang", "방울뱀 독니", "고급", "이빨", "끝에 아직 독이 맺혀 있다", "venom_fang"),
     "main_drops": [1, 0.4], "core_drops": [0.2]},
    {"dir": "salamander", "name": "불도롱뇽", "mobs": ["Salamander"], "skill": "Salamander",
     "main": ("salamander_slime", "불도롱뇽 점액", "일반", "점액", "불에 닿아도 마르지 않는 끈적한 점액", "vial"),
     "core": ("salamander_gland", "불꽃 분비샘", "고급", "분비샘", "손에 쥐면 미지근한 열이 돈다", "fire_gland"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "troodon", "name": "트로오돈", "mobs": ["Troodon", "TroodonFollower"], "skill": "Troodon",
     "main": ("troodon_feather", "트로오돈 깃털", "일반", "깃털", "작은 공룡의 줄무늬 깃털", "feather_troodon"),
     "core": ("troodon_claw", "트로오돈 낫발톱", "고급", "발톱", "뒷발 둘째 발가락의 낫처럼 휜 발톱", "sickle_claw"),
     "main_drops": [1, 0.5], "core_drops": [0.15]},
    {"dir": "eagle", "name": "독수리", "mobs": ["Eagle"], "skill": "Eagle",
     "main": ("eagle_feather", "독수리 칼깃", "고급", "깃털", "바람을 가르는 날개 끝 깃털", "feather_eagle"),
     "core": ("eagle_talon", "독수리 발톱", "희귀", "발톱", "먹이를 놓치지 않는 갈고리 발톱", "talon"),
     "main_drops": [1, 0.6], "core_drops": [0.2]},
    {"dir": "sealion", "name": "바다사자", "mobs": ["SeaLion", "SeaLionFollower"], "skill": "SeaLion",
     "main": ("sealion_hide", "바다사자 가죽", "일반", "가죽", "물을 튕겨 내는 매끈한 가죽", "hide_sealion"),
     "core": ("sealion_whisker", "바다사자 수염", "고급", "수염", "물속의 작은 떨림까지 느끼는 수염", "whiskers"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "snowleopard", "name": "눈표범", "mobs": ["SnowLeopard"], "skill": "SnowLeopard",
     "main": ("snowleopard_fur", "눈표범 모피", "고급", "모피", "눈보라 속에서도 체온을 지키는 두툼한 털", "fur_snowleopard"),
     "core": ("snowleopard_fang", "눈표범 송곳니", "희귀", "이빨", "설원의 사냥꾼이 남긴 송곳니", "fang_white"),
     "main_drops": [1, 0.6], "core_drops": [0.2]},
    {"dir": "skymanta", "name": "하늘가오리", "mobs": ["SkyManta"], "skill": "SkyManta",
     "main": ("skymanta_membrane", "하늘가오리 날개막", "희귀", "막", "구름 위를 헤엄치던 얇고 질긴 막", "membrane"),
     "core": ("cloud_crystal", "구름 결정", "영웅", "결정", "하늘가오리 몸속에서 굳은 구름", "cloud_crystal"),
     "main_drops": [1, 0.6], "core_drops": [0.15]},
    {"dir": "bison", "name": "들소", "mobs": ["Bison", "BisonFollower"], "skill": "Bison",
     "main": ("bison_hide", "들소 털가죽", "고급", "털가죽", "앞쪽은 덥수룩하고 뒤쪽은 짧은 묵직한 가죽", "fur_bison"),
     "core": ("bison_horn", "들소 뿔", "희귀", "뿔", "들이받기를 견뎌 온 짧고 굵은 뿔", "bison_horn"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.2]},
    {"dir": "shark", "name": "상어", "mobs": ["Shark"], "skill": "Shark",
     "main": ("shark_skin", "상어 가죽", "고급", "비늘", "결 반대로 쓸면 줄처럼 거친 가죽", "shark_skin"),
     "core": ("shark_tooth", "상어 이빨", "희귀", "이빨", "톱날이 선 세모 이빨", "shark_tooth"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "crocodile", "name": "악어", "mobs": ["Crocodile"], "skill": "Croc",
     "main": ("croc_scale", "악어 비늘", "희귀", "비늘", "단단한 네모 비늘이 줄지어 붙은 가죽", "croc_scale"),
     "core": ("croc_osteoderm", "악어 골판", "영웅", "골판", "등 비늘 속에 박힌 뼈 판", "osteoderm"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "grizzly", "name": "회색곰", "mobs": ["Grizzly"], "skill": "Grizzly",
     "main": ("grizzly_fur", "회색곰 털가죽", "고급", "털가죽", "끝이 은빛으로 센 두꺼운 털", "fur_grizzly"),
     "core": ("grizzly_claw", "회색곰 발톱", "희귀", "발톱", "땅을 파헤치던 길고 곧은 발톱", "bear_claw"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "moose", "name": "말코손바닥사슴", "mobs": ["Moose"], "skill": "Moose",
     "main": ("moose_hide", "말코손바닥사슴 가죽", "고급", "가죽", "두껍고 질겨 화살도 잘 박히지 않는다", "hide_moose"),
     "core": ("moose_antler", "손바닥 뿔", "희귀", "뿔", "손바닥처럼 넓게 펼쳐진 뿔", "palm_antler"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "skylion", "name": "하늘사자", "mobs": ["SkyLion"], "skill": "SkyLion",
     "main": ("skylion_mane", "하늘사자 갈기", "희귀", "갈기", "햇빛을 머금은 금빛 갈기", "mane"),
     "core": ("skylion_heart", "금빛 사자 심장", "영웅", "심장", "아직도 천천히 고동친다", "heart_gold"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.2]},
    {"dir": "elephant", "name": "코끼리", "mobs": ["Elephant"], "skill": "Elephant",
     "main": ("elephant_hide", "코끼리 가죽", "희귀", "가죽", "깊은 주름이 충격을 흩어 버리는 두꺼운 가죽", "hide_elephant"),
     "core": ("elephant_tusk", "코끼리 상아", "영웅", "상아", "매끈하고 단단한 흰 상아", "tusk"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "orca", "name": "범고래", "mobs": ["Orca", "OrcaFollower"], "skill": "Orca",
     "main": ("orca_hide", "범고래 가죽", "희귀", "가죽", "검은 바탕에 흰 무늬가 선명한 가죽", "hide_orca"),
     "core": ("orca_fin", "범고래 등지느러미", "영웅", "지느러미", "바다의 지배자가 세우던 큰 지느러미", "fin"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "mammoth", "name": "매머드", "mobs": ["Mammoth"], "skill": "Mammoth",
     "main": ("mammoth_fur", "매머드 털가죽", "희귀", "털가죽", "빙하기를 버틴 길고 거친 털", "fur_mammoth"),
     "core": ("mammoth_tusk", "매머드 엄니", "영웅", "상아", "크게 휘어 감긴 엄니", "mammoth_tusk"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.4]},
    {"dir": "seraph", "name": "천상의 수호자", "mobs": ["SeraphGuardian"], "skill": "Seraph",
     "main": ("seraph_feather", "수호자의 깃털", "영웅", "깃털", "끝이 금빛으로 물든 순백의 깃털", "feather_seraph"),
     "core": ("halo_shard", "후광 조각", "전설", "후광", "깨진 후광. 아직 빛이 꺼지지 않았다", "halo"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "trex", "name": "티라노사우루스", "mobs": ["TRex"], "skill": "TRex",
     "main": ("trex_scale", "티렉스 비늘가죽", "영웅", "비늘", "폭군의 등을 덮던 울퉁불퉁한 비늘", "trex_scale"),
     "core": ("trex_heart", "폭군의 심장", "전설", "심장", "멈춘 뒤에도 뜨겁다", "heart_red"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [0.5]},
    {"dir": "enderleviathan", "name": "엔더 레비아탄", "mobs": ["EnderLeviathan"], "skill": "Leviathan",
     "main": ("leviathan_scale", "레비아탄 비늘", "전설", "비늘", "공허를 헤엄치던 거대한 비늘", "leviathan_scale"),
     "core": ("void_core", "공허의 핵", "전설", "핵", "들여다보면 끝이 없다", "void_core"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [1, 0.3]},
    {"dir": "voidstalker", "name": "공허 추적자", "mobs": ["VoidStalker"], "skill": "VoidStalker",
     "main": ("stalker_hide", "공허 추적자 가죽", "희귀", "가죽", "빛을 삼키는 검보라 가죽", "hide_stalker"),
     "core": ("phase_fang", "위상 송곳니", "영웅", "이빨", "물린 자리의 공간이 잠깐 일그러진다", "fang_phase"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "chorusgolem", "name": "코러스 골렘", "mobs": ["ChorusGolem"], "skill": "ChorusGolem",
     "main": ("purpur_plate", "퍼퍼 갑판", "희귀", "판", "코러스 줄기가 엉겨 굳은 보랏빛 판", "purpur_plate"),
     "core": ("chorus_heart", "코러스 심장", "영웅", "심장", "꽃봉오리처럼 오므렸다 피었다 한다", "chorus_heart"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "voidjelly", "name": "공허 해파리", "mobs": ["VoidJelly"], "skill": "VoidJelly",
     "main": ("jelly_membrane", "공허 해파리 갓", "고급", "막", "차갑고 말랑한 보랏빛 막", "membrane_void"),
     "core": ("jelly_crystal", "해파리 결정", "희귀", "결정", "갓 꼭대기에서 자라던 작은 결정", "jelly_crystal"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "bluewhale", "name": "대왕고래", "mobs": ["BlueWhale"], "skill": "Whale",
     "main": ("baleen_plate", "고래수염 판", "영웅", "판", "휘어도 부러지지 않는 질긴 수염 판", "baleen"),
     "core": ("abyss_pearl", "심해 진주", "전설", "진주", "깊은 바다의 압력이 빚은 진주", "pearl"),
     "main_drops": [1, 1, 1, 1, 1, 0.5], "core_drops": [0.6]},
    {"dir": "volcanotortoise", "name": "화산 거북", "mobs": ["VolcanoTortoise"], "skill": "VolcanoTortoise",
     "main": ("volcano_shell", "화산 등껍질 조각", "전설", "판", "판 사이 틈으로 아직 용암이 흐른다", "volcano_shell"),
     "core": ("magma_core", "분화구 핵", "전설", "핵", "식지 않는 화산의 심장", "magma_core"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [0.6]},
]


# ---------------------------------------------------------------- 그림 (16x16, 바닐라 아이템 느낌)
def render(art):
    return loot_icons.render(art)


# ---------------------------------------------------------------- 아이템
def all_items():
    out = []
    for m in MOBS:
        for role in ("main", "core"):
            iid, name, tier, kind, desc, art = m[role]
            out.append({"id": iid, "name": name, "tier": tier, "kind": kind, "desc": desc, "art": art,
                        "role": role, "mob": m, "drops": m[role + "_drops"]})
    return out


def lore(it):
    color, _ = TIERS[it["tier"]]
    g = lambda t, c="gray": {"text": t, "color": c, "italic": False}
    role = "주재료 · 갑옷 몸체" if it["role"] == "main" else "핵심 재료"
    use = " / ".join(f"{name} 갑옷 " + " · ".join(f"{pn} {n}" for pn, n in parts)
                     for name, parts in armor_recipes.uses(it["id"])) or "-"
    return [g(f"{it['tier']} 등급 · 갑옷 재료", color), g(""),
            {"text": "", "italic": False, "extra": [g("종류  ", "dark_gray"), g(it["kind"], "white")]},
            {"text": "", "italic": False, "extra": [g("역할  ", "dark_gray"), g(role, "white")]},
            {"text": "", "italic": False, "extra": [g("쓰임  ", "dark_gray"), g(use, "white")]},
            g(""), {"text": it["desc"], "color": "gray", "italic": True},
            {"text": "", "italic": False, "extra": [g("얻는 곳  ", "dark_gray"), g(it["mob"]["name"], "yellow")]}]


def components(it):
    color, level = TIERS[it["tier"]]
    return {
        "minecraft:item_model": f"{NS}:{it['id']}",
        "minecraft:custom_name": {"text": it["name"], "color": color, "italic": False},
        "minecraft:lore": lore(it),
        "minecraft:enchantment_glint_override": it["tier"] == "전설",
        "minecraft:max_stack_size": 64,
        "minecraft:custom_data": {"mob_loot": {"id": it["id"], "mob": it["mob"]["dir"], "role": it["role"],
                                               "tier": level}},
    }


def snbt(v, q='"'):
    """SNBT. q: 문자열 따옴표 (MythicMobs 명령어 안에서는 작은따옴표)."""
    if isinstance(v, dict):
        return "{" + ",".join(f"{k if re.fullmatch(r'[A-Za-z0-9_]+', k) else q + k + q}:{snbt(x, q)}"
                              for k, x in v.items()) + "}"
    if isinstance(v, list):
        return "[" + ",".join(snbt(x, q) for x in v) + "]"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v).replace("\\", "\\\\").replace(q, "\\" + q)
    return q + s + q


def give_command(it, count=1):
    comps = ",".join(f"{k}={snbt(v)}" for k, v in components(it).items())
    return f"/give @s minecraft:debug_stick[{comps}]" + (f" {count}" if count > 1 else "")


def summon_command(it, count):
    comps = "{" + ",".join(f"'{k}':{snbt(v, chr(39))}" for k, v in components(it).items()) + "}"
    return ("summon minecraft:item <caster.l.x> <caster.l.y> <caster.l.z> "
            f"{{Item:{{id:'minecraft:debug_stick',count:{count},components:{comps}}},Motion:[0.0,0.25,0.0]}}")


# ---------------------------------------------------------------- MythicMobs
def drop_lines(it):
    lines = []
    sure = sum(1 for p in it["drops"] if p >= 1)
    if sure:
        lines.append(f'  - command{{c="{summon_command(it, sure)}"}} @self')
    for p in it["drops"]:
        if p < 1:
            lines.append(f'  - command{{c="{summon_command(it, 1)}"}} @self {p}')
    return lines


def chance_text(drops):
    sure = sum(1 for p in drops if p >= 1)
    extra = [p for p in drops if p < 1]
    parts = []
    if sure:
        parts.append(f"{sure}개")
    for p in extra:
        parts.append(f"{round(p * 100)}%로 1개{' 더' if sure or len(parts) else ''}")
    return ", ".join(parts)


def write_mythic(m):
    d = os.path.join(ROOT, f"mythicmobs-{m['dir']}", "MythicMobs")
    skill = f"{m['skill']}_Loot"
    items = [it for it in all_items() if it["mob"] is m]
    out = [f"# {m['name']} 전리품 (갑옷 재료). custom-items/tools/mob_loot.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.",
           "# 모양은 몹 전리품 리소스팩(custom-items/mob-loot)이 입힌다.",
           f"# 몹 설정의 '- skill{{s={skill}}} @self ~onDeath' 줄이 이 스킬을 부른다.",
           "# 줄 끝 숫자는 확률 (없으면 항상).", f"{skill}:", "  Skills:"]
    for it in items:
        out.append(f"  # {it['name']} ({it['tier']}, {'주재료' if it['role'] == 'main' else '핵심 재료'}): "
                   f"{chance_text(it['drops'])}")
        out += drop_lines(it)
    path = os.path.join(d, "Skills", f"{m['skill']}Loot.yml")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    # 몹 설정에 부르는 줄 넣기
    for yml in os.listdir(os.path.join(d, "Mobs")):
        p = os.path.join(d, "Mobs", yml)
        with open(p, encoding="utf-8") as f:
            lines = f.read().split("\n")
        call = f"  - skill{{s={skill}}} @self ~onDeath   # 갑옷 재료 전리품 ({m['skill']}Loot.yml)"
        cur, res = None, []
        for ln in lines:
            mm = re.match(r"^([A-Za-z][A-Za-z0-9_]*):\s*$", ln)
            if mm:
                cur = mm.group(1)
            if ln.startswith("  Drops:") and cur in m["mobs"]:
                block_start = max(i for i, l in enumerate(res) if re.match(r"^[A-Za-z]", l))
                if not any(f"s={skill}}}" in l for l in res[block_start:]):
                    res.append(call)
            res.append(ln)
        if res != lines:
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(res))
    # 몹 README 표에 한 줄
    rd = os.path.join(ROOT, f"mythicmobs-{m['dir']}", "README.md")
    with open(rd, encoding="utf-8") as f:
        text = f.read()
    row = (f"| `MythicMobs/Skills/{m['skill']}Loot.yml` | `plugins/MythicMobs/Skills/` | "
           f"갑옷 재료 전리품 ({', '.join(it['name'] for it in items)}). 모양은 `custom-items/mob-loot` 리소스팩 |")
    if f"{m['skill']}Loot.yml" not in text:
        lines = text.split("\n")
        idx = max(i for i, l in enumerate(lines) if l.startswith("| `MythicMobs/"))
        lines.insert(idx + 1, row)
        with open(rd, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))


# ---------------------------------------------------------------- 리소스팩, 문서, 미리보기
def zinfo(name):
    zi = zipfile.ZipInfo(name, FIXED_TIME)
    zi.compress_type = zipfile.ZIP_DEFLATED
    return zi


def write_pack(items):
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    tex = os.path.join(RP, "assets", NS, "textures", "item")
    mdl = os.path.join(RP, "assets", NS, "models", "item")
    defs = os.path.join(RP, "assets", NS, "items")
    for p in (tex, mdl, defs):
        os.makedirs(p)
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"description": "몹 전리품 (loot:*)", "pack_format": 46,
                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for it in items:
        render(it["art"]).save(os.path.join(tex, it["id"] + ".png"))
        with open(os.path.join(mdl, it["id"] + ".json"), "w") as f:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{it['id']}"}}, f, indent=2)
            f.write("\n")
        with open(os.path.join(defs, it["id"] + ".json"), "w") as f:
            json.dump({"model": {"type": "minecraft:model", "model": f"{NS}:item/{it['id']}"}}, f, indent=2)
            f.write("\n")
    zp = os.path.join(OUT, "몹전리품_리소스팩.zip")
    with zipfile.ZipFile(zp, "w") as z:
        for base, _, files in sorted(os.walk(RP)):
            for fn in sorted(files):
                full = os.path.join(base, fn)
                with open(full, "rb") as f:
                    z.writestr(zinfo(os.path.relpath(full, RP).replace(os.sep, "/")), f.read())


def preview(items, path):
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)
    cols, cw, ch = 6, 210, 132
    mobs_n = len(MOBS)
    rows = math.ceil(mobs_n / 3)
    W, H = cols * cw + 20, rows * ch + 20
    img = Image.new("RGB", (W, H), (34, 32, 40))
    d = ImageDraw.Draw(img)
    rgb = {"white": (240, 240, 240), "green": (85, 255, 85), "aqua": (85, 255, 255),
           "light_purple": (255, 85, 255), "gold": (255, 170, 0)}
    for i, it in enumerate(items):
        col, row = i % cols, i // cols
        x, y = 10 + col * cw, 10 + row * ch
        if col % 2 == 0:
            d.rectangle((x + 2, y + 2, x + 2 * cw - 6, y + ch - 6), fill=(46, 44, 54), outline=(70, 66, 80))
        icon = render(it["art"]).resize((64, 64), Image.NEAREST)
        slot = (x + cw // 2 - 38, y + 10)
        d.rectangle((slot[0], slot[1], slot[0] + 75, slot[1] + 75), fill=(139, 139, 139), outline=(55, 55, 55))
        img.paste(icon, (slot[0] + 6, slot[1] + 6), icon)
        name = it["name"]
        tw = d.textlength(name, font=font)
        d.text((x + (cw - tw) / 2, y + 90), name, font=font, fill=rgb[TIERS[it["tier"]][0]])
        sub = ("주재료" if it["role"] == "main" else "핵심") + " · " + it["mob"]["name"]
        tw = d.textlength(sub, font=font)
        d.text((x + (cw - tw) / 2, y + 108), sub, font=font, fill=(150, 146, 160))
    img.save(path)


def write_docs(items):
    gives = [give_command(it) for it in items]
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for it, g in zip(items, gives):
            f.write(f"# {it['name']} ({it['mob']['name']})\n{g}\n\n")
    w = []
    w.append("# 몹 전리품 (갑옷 재료)")
    w.append("")
    w.append("![미리보기](preview.png)")
    w.append("")
    w.append(f"커스텀 몹 {len(MOBS)}종이 죽을 때 떨구는 재료입니다. **몹 갑옷**(`/갑옷`)을 만들 때 쓰고, 몹마다 두 가지를 떨굽니다.")
    w.append("")
    w.append("- **주재료**: 갑옷 몸체가 되는 가죽, 털가죽, 비늘, 깃털, 막. 죽이면 거의 항상 나옵니다.")
    w.append("- **핵심 재료**: 세트 효과를 넣을 뿔, 발톱, 이빨, 심장, 결정. 낮은 확률로 나옵니다.")
    w.append("- 등급 (이름 색): 일반(흰색) < 고급(초록) < 희귀(하늘) < 영웅(보라) < 전설(금색, 반짝임). 센 몹일수록 높습니다.")
    w.append("- 몹이 원래 떨구던 바닐라 아이템(가죽, 뼈 등)은 그대로 나옵니다.")
    w.append("")
    w.append("## 설치")
    w.append("")
    w.append("1. 몹 폴더(`mythicmobs-*/MythicMobs/`)를 서버에 다시 넣습니다. 몹마다 `Skills/<몹>Loot.yml`이 새로 생겼고,")
    w.append("   `Mobs/*.yml`에 `- skill{s=<몹>_Loot} @self ~onDeath` 줄이 들어갔습니다. 그다음 `/mm reload`.")
    w.append("2. 플레이어는 `몹전리품_리소스팩.zip`(또는 `downloads/플레이어용_통합_리소스팩.zip`)을 켭니다.")
    w.append("3. 오피는 `/무기 <재료 이름>`으로 바로 받을 수 있습니다 (예: `/무기 들소털가죽`).")
    w.append("")
    w.append("## 재료 목록")
    w.append("")
    w.append("| 몹 | 주재료 (종류, 등급) | 나오는 양 | 핵심 재료 (종류, 등급) | 나오는 양 |")
    w.append("|---|---|---|---|---|")
    for m in MOBS:
        a, b = m["main"], m["core"]
        w.append(f"| {m['name']} | {a[1]} ({a[3]}, {a[2]}) | {chance_text(m['main_drops'])} | "
                 f"{b[1]} ({b[3]}, {b[2]}) | {chance_text(m['core_drops'])} |")
    w.append("")
    w.append("티라노사우루스는 이것과 따로 **티렉스 이빨**(폭군 쌍검 재료, `custom-items/swords`)도 그대로 떨굽니다.")
    w.append("")
    w.append("## 갑옷 만들기")
    w.append("")
    w.append(f"갑옷은 몹마다 한 벌이 아니라, 비슷한 몹 여러 마리의 재료를 섞어 만드는 **세트 {len(armor_recipes.ARMOR_SETS)}벌**입니다: "
             "대장장이 작업대 근처에서 `/갑옷`. 자세한 내용은 `../mob-armor/README.md`.")
    w.append("")
    w.append("| 세트 | 등급 | 재료를 주는 몹 |")
    w.append("|---|---|---|")
    owner = {m[r][0]: m["name"] for m in MOBS for r in ("main", "core")}
    tier_name = {v[1]: k for k, v in TIERS.items()}
    for st in armor_recipes.ARMOR_SETS:
        mobs = []
        for need in st["recipe"].values():
            for mid, _ in need:
                if owner[mid] not in mobs:
                    mobs.append(owner[mid])
        w.append(f"| {st['name']} | {tier_name[st['tier']]} | {', '.join(mobs)} |")
    w.append("")
    w.append("재료마다 어느 세트의 어느 부위에 몇 개 드는지는 아이템 설명의 **쓰임** 줄에 적혀 있습니다.")
    w.append("")
    w.append("### 재료 데이터")
    w.append("")
    w.append("모든 재료에 `minecraft:custom_data={mob_loot:{id:\"...\",mob:\"...\",role:\"main|core\",tier:1~5}}`가 붙어 있습니다.")
    w.append("다른 플러그인(SkBee 등)으로 재료를 알아볼 때 이 값을 쓰면 됩니다. `/갑옷`(mob_armor.sk)은 바탕 아이템과 이름으로 셉니다.")
    w.append("")
    w.append("- `id`: 재료 아이디 (아래 표), `mob`: 몹 폴더 이름, `role`: `main` 주재료 / `core` 핵심 재료")
    w.append("- `tier`: 1 일반, 2 고급, 3 희귀, 4 영웅, 5 전설")

    w.append("")
    w.append("| 아이디 | 이름 | 역할 | 등급 |")
    w.append("|---|---|---|---|")
    for it in items:
        w.append(f"| `{it['id']}` | {it['name']} | {'주재료' if it['role'] == 'main' else '핵심'} | "
                 f"{it['tier']} ({TIERS[it['tier']][1]}) |")
    w.append("")
    w.append("## 아이템 모양")
    w.append("")
    w.append("- 16x16 바닐라 아이템 느낌의 평면 아이템 (`loot:<아이디>`). 재료 색의 가장 어두운 색으로 테두리를 두르고 왼쪽 위에서 빛이 드는 명암입니다. 바탕 아이템은 `debug_stick`이라 서바이벌에서 다른 아이템과 헷갈리지 않고, 64개까지 쌓입니다.")
    w.append("- 점 무늬 대신 밝은 면/그늘 면으로 나눈 판과 선(털결, 비늘 줄, 주름, 깃 사이 틈)으로 그렸습니다.")
    w.append("- 다시 만들기: `python3 custom-items/tools/mob_loot.py` (텍스처, 팩, 이 문서, 몹 스킬 파일을 모두 새로 씀)")
    w.append("")
    w.append("## /give 명령어")
    w.append("")
    w.append("`give_commands.txt`에도 있습니다.")
    w.append("")
    w.append("```")
    for g in gives:
        w.append(g)
    w.append("```")
    w.append("")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(w))


def main():
    os.makedirs(OUT, exist_ok=True)
    items = all_items()
    ids = [it["id"] for it in items]
    assert len(ids) == len(set(ids))
    write_pack(items)
    for m in MOBS:
        write_mythic(m)
    write_docs(items)
    preview(items, os.path.join(OUT, "preview.png"))
    print(f"{len(items)} items, {len(MOBS)} mobs -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
