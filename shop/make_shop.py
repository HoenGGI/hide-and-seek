"""상점·판매 시스템 만들기: python3 shop/make_shop.py

결과
  shop/skript/shop.sk   Skript (돈, 상점 8곳, 상인 NPC, 판매함)
  shop/README.md        가격표와 쓰는 법

커스텀 아이템(목도, 지팡이, 장갑, 커스텀 음식, 몹 전리품)의 모양·이름·지급 명령은
custom-items/tools/make_give.py 가 읽는 각 README 의 /give 줄에서 가져온다 (아이템을 고치면 이것도 다시 실행).
"""

import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "custom-items", "tools"))
import make_give  # noqa: E402

OUT_SK = os.path.join(HERE, "skript", "shop.sk")
OUT_MD = os.path.join(HERE, "README.md")

UNIT = "G"
START_MONEY = 100
LOOT_PRICE = {1: 10, 2: 25, 3: 60, 4: 150, 5: 400}     # 몹 전리품 등급별 판매가
FOOD_SELL = 20                                       # 커스텀 음식 판매가
FOOD_BUY = 60                                        # 커스텀 음식 구매가
MC_COLOR = {"white": "&f", "green": "&a", "aqua": "&b", "light_purple": "&d", "gold": "&6", "yellow": "&e",
            "red": "&c", "gray": "&7", "blue": "&9", "dark_purple": "&5"}


def sk(s):
    """Skript 문자열 안: 큰따옴표 두 번, % 두 번"""
    return s.replace('"', '""').replace("%", "%%")


# ---------------------------------------------------------------- 커스텀 아이템 (README /give 줄)
CUSTOM = {}
for name, group, body, count in make_give.read_gives():
    base = body.split("[")[0].replace("minecraft:", "")
    model = re.search(r'item_model="([^"]+)"', body)
    col = re.search(r'(?:custom_name|item_name)=\{text:"[^"]+",color:"([a-z_]+)"', body)
    tier = re.search(r"tier:(\d)", body)
    CUSTOM[name] = dict(group=group, base=base, model=model.group(1) if model else None,
                        color=MC_COLOR.get(col.group(1) if col else "white", "&f"), body=body, count=count,
                        tier=int(tier.group(1)) if tier else None)


# ---------------------------------------------------------------- 상점 목록
# V(아이디, 한글, 가격, 개수, 묶음 구매)   바닐라 아이템
# C(커스텀 이름, 가격, 엘프만)              커스텀 아이템 (README /give 줄 그대로 지급)
# K(아이콘, 한글, 가격, 명령, 묶음)         명령으로 주는 것 (물약, 마법서, 설치 기구). 명령 안 @p = 산 사람
# S(아이콘, 한글, 가격, 서비스, 설명)       서비스 (여관)
# NL                                        다음 줄로
def V(i, ko, price, n=1, bulk=None):
    return dict(kind="v", id=i, ko=ko, price=price, n=n, bulk=(n > 1) if bulk is None else bulk)


def C(name, price, elf=False):
    return dict(kind="c", name=name, price=price, elf=elf)


def K(icon, ko, price, cmd, bulk=False, desc=None):
    return dict(kind="k", icon=icon, ko=ko, price=price, cmd=cmd, bulk=bulk, desc=desc)


def S(icon, ko, price, svc, desc):
    return dict(kind="s", icon=icon, ko=ko, price=price, svc=svc, desc=desc)


NL = "NL"


def potion(pid, ko, price, splash=False):
    item = "splash_potion" if splash else "potion"
    return K(item, ko, price, f'give @p minecraft:{item}[potion_contents={{potion:"minecraft:{pid}"}}] 1')


def book(ench, lvl, ko, price):
    return K("enchanted_book", f"마법서: {ko}", price,
             f'give @p minecraft:enchanted_book[stored_enchantments={{"minecraft:{ench}":{lvl}}}] 1')


SHOPS = [
    ("weapon", "무기점", "weaponsmith", [
        V("stone_sword", "돌 검", 20), V("iron_sword", "철 검", 60), V("diamond_sword", "다이아몬드 검", 400),
        C("목도", 80), C("철 롱소드", 300), C("다이아 레이피어", 1500), NL,
        V("bow", "활", 50), V("crossbow", "쇠뇌", 80), V("arrow", "화살", 20, 16), V("spectral_arrow", "분광 화살", 40, 8),
        V("shield", "방패", 40), NL,
        V("iron_axe", "철 도끼", 70), V("diamond_axe", "다이아몬드 도끼", 450), C("검은 가죽 장갑", 120),
    ]),
    ("armor", "방어구점", "armorer", [
        V("leather_helmet", "가죽 모자", 15), V("leather_chestplate", "가죽 튜닉", 25),
        V("leather_leggings", "가죽 바지", 20), V("leather_boots", "가죽 장화", 15), NL,
        V("chainmail_helmet", "사슬 투구", 40), V("chainmail_chestplate", "사슬 흉갑", 70),
        V("chainmail_leggings", "사슬 레깅스", 60), V("chainmail_boots", "사슬 부츠", 40), NL,
        V("iron_helmet", "철 투구", 80), V("iron_chestplate", "철 흉갑", 140),
        V("iron_leggings", "철 레깅스", 120), V("iron_boots", "철 부츠", 80), NL,
        V("diamond_helmet", "다이아몬드 투구", 500), V("diamond_chestplate", "다이아몬드 흉갑", 900),
        V("diamond_leggings", "다이아몬드 레깅스", 800), V("diamond_boots", "다이아몬드 부츠", 500), NL,
        V("shield", "방패", 40), V("turtle_helmet", "거북 등딱지", 300),
        V("iron_horse_armor", "철 말 갑옷", 150), V("diamond_horse_armor", "다이아몬드 말 갑옷", 600),
    ]),
    ("smith", "대장간", "toolsmith", [
        V("iron_ingot", "철 주괴", 25, 1, True), V("gold_ingot", "금 주괴", 30, 1, True),
        V("copper_ingot", "구리 주괴", 6, 1, True), V("coal", "석탄", 48, 16), V("diamond", "다이아몬드", 200),
        V("lapis_lazuli", "청금석", 24, 8), V("redstone", "레드스톤 가루", 32, 16),
        V("netherite_upgrade_smithing_template", "네더라이트 강화 형판", 2000), NL,
        V("iron_pickaxe", "철 곡괭이", 80), V("iron_shovel", "철 삽", 40), V("iron_hoe", "철 괭이", 40),
        V("diamond_pickaxe", "다이아몬드 곡괭이", 450), V("diamond_shovel", "다이아몬드 삽", 250),
        V("shears", "가위", 30), V("flint_and_steel", "부싯돌과 부시", 20), V("bucket", "양동이", 40), NL,
        V("anvil", "모루", 250), V("grindstone", "숫돌", 40), V("smithing_table", "대장장이 작업대", 30),
        V("blast_furnace", "용광로", 60), V("stonecutter", "석재 절단기", 30),
        K("anvil", "대장장이의 모루 (설치형)", 500, "대장간 @p",
          desc="바닥에 놓으면 갑옷·검·지팡이를 만드는 모루가 놓인다"),
    ]),
    ("magic", "마법 상점", "cleric", [
        C("견습 지팡이", 100, elf=True), C("화염 지팡이", 400, elf=True), C("서리 지팡이", 1500, elf=True), NL,
        potion("strong_healing", "치유 물약 II", 80), potion("regeneration", "재생 물약", 80),
        potion("swiftness", "신속 물약", 60), potion("strength", "힘 물약", 120),
        potion("fire_resistance", "화염 저항 물약", 80), potion("night_vision", "야간 투시 물약", 40),
        potion("water_breathing", "수중 호흡 물약", 60), potion("invisibility", "투명화 물약", 100),
        potion("strong_healing", "투척용 치유 물약 II", 120, splash=True), NL,
        V("experience_bottle", "경험치 병", 80, 8), V("enchanting_table", "마법 부여대", 300),
        V("bookshelf", "책장", 40, 1, True), V("lapis_lazuli", "청금석", 24, 8), V("brewing_stand", "양조기", 80),
        V("nether_wart", "네더 사마귀", 40, 8), V("blaze_powder", "블레이즈 가루", 40, 4),
        V("ender_pearl", "엔더 진주", 60, 1, True), V("glowstone_dust", "발광석 가루", 24, 8), NL,
        book("mending", 1, "수선", 1500), book("unbreaking", 3, "내구성 III", 600),
        book("sharpness", 3, "날카로움 III", 500), book("protection", 3, "보호 III", 500),
        book("efficiency", 3, "효율 III", 400), book("feather_falling", 3, "가벼운 착지 III", 300),
        book("power", 3, "힘 III", 400), book("looting", 2, "약탈 II", 600), book("fortune", 2, "행운 II", 600),
    ]),
    ("food", "식당", "butcher", [
        V("bread", "빵", 20, 4), V("cooked_beef", "스테이크", 40, 4), V("cooked_porkchop", "익힌 돼지고기", 40, 4),
        V("cooked_chicken", "익힌 닭고기", 30, 4), V("baked_potato", "구운 감자", 30, 8), V("cooked_cod", "익힌 대구", 24, 4),
        V("cooked_salmon", "익힌 연어", 30, 4), V("golden_carrot", "황금 당근", 60, 4), V("apple", "사과", 16, 4), NL,
        V("cake", "케이크", 40), V("pumpkin_pie", "호박 파이", 20, 2), V("cookie", "쿠키", 16, 8),
        V("golden_apple", "황금 사과", 300), V("honey_bottle", "꿀이 든 병", 20, 2), V("milk_bucket", "우유 양동이", 20),
        K("cauldron", "가마솥 (설치형)", 300, "조리기구 가마솥 @p", desc="끓이는 요리 14가지를 만드는 조리 기구"),
        K("smoker", "철판 화덕 (설치형)", 300, "조리기구 철판 @p", desc="굽는 요리 14가지를 만드는 조리 기구"),
        "FOODS",
    ]),
    ("general", "잡화점", "cartographer", [
        V("torch", "횃불", 16, 16), V("lantern", "랜턴", 15), V("oak_log", "참나무 원목", 32, 16),
        V("oak_planks", "참나무 판자", 32, 32), V("cobblestone", "조약돌", 32, 64), V("stone_bricks", "석재 벽돌", 48, 32),
        V("glass", "유리", 32, 16), V("white_wool", "흰색 양털", 24, 8), V("ladder", "사다리", 16, 8), NL,
        V("red_bed", "빨간색 침대", 40), V("chest", "상자", 15), V("barrel", "통", 15), V("crafting_table", "제작대", 8),
        V("furnace", "화로", 15), V("bucket", "양동이", 40), V("water_bucket", "물 양동이", 50),
        V("fishing_rod", "낚싯대", 30), V("shears", "가위", 30), NL,
        V("stone_pickaxe", "돌 곡괭이", 15), V("stone_axe", "돌 도끼", 15), V("stone_shovel", "돌 삽", 10),
        V("compass", "나침반", 50), V("clock", "시계", 60), V("map", "빈 지도", 30), V("book", "책", 20, 4),
        V("paper", "종이", 16, 16), V("bone_meal", "뼛가루", 16, 16), NL,
        V("name_tag", "이름표", 200), V("lead", "끈", 40), V("saddle", "안장", 300), V("oak_boat", "참나무 보트", 20),
        V("minecart", "광산 수레", 60), V("rail", "레일", 64, 16), V("scaffolding", "비계", 32, 16),
        V("string", "실", 24, 8), V("slime_ball", "슬라임 볼", 40, 4),
    ]),
    ("inn", "여관", "shepherd", [
        S("red_bed", "하룻밤 쉬기", 50, "rest", "체력·배고픔을 모두 채우고 독·위더·나약함 같은 나쁜 효과를 없앤다"),
        S("respawn_anchor", "여기를 다시 태어날 곳으로", 100, "spawn", "죽으면 이 여관(지금 서 있는 곳)에서 다시 태어난다"),
        NL,
        V("red_bed", "빨간색 침대", 40), V("white_bed", "흰색 침대", 40), V("light_blue_bed", "하늘색 침대", 40),
        V("campfire", "모닥불", 20), V("candle", "양초", 20, 4), V("lantern", "랜턴", 15), V("cake", "케이크", 40),
        V("bread", "빵", 20, 4), V("milk_bucket", "우유 양동이", 20),
    ]),
    ("flower", "꽃집", "farmer", [
        V("poppy", "양귀비", 8, 4), V("dandelion", "민들레", 8, 4), V("blue_orchid", "파란 난초", 8, 4),
        V("allium", "파꽃", 8, 4), V("azure_bluet", "선애기별꽃", 8, 4), V("red_tulip", "빨간색 튤립", 8, 4),
        V("orange_tulip", "주황색 튤립", 8, 4), V("white_tulip", "하얀색 튤립", 8, 4), V("pink_tulip", "분홍색 튤립", 8, 4), NL,
        V("oxeye_daisy", "데이지", 8, 4), V("cornflower", "수레국화", 8, 4), V("lily_of_the_valley", "은방울꽃", 8, 4),
        V("torchflower", "횃불꽃", 30), V("pitcher_plant", "낭상엽 식물", 30), V("sunflower", "해바라기", 10),
        V("lilac", "라일락", 10), V("rose_bush", "장미 덤불", 10), V("peony", "작약", 10), NL,
        V("oak_sapling", "참나무 묘목", 10), V("spruce_sapling", "가문비나무 묘목", 10), V("birch_sapling", "자작나무 묘목", 10),
        V("jungle_sapling", "정글 나무 묘목", 10), V("acacia_sapling", "아카시아나무 묘목", 10),
        V("dark_oak_sapling", "짙은 참나무 묘목", 10), V("cherry_sapling", "벚나무 묘목", 10),
        V("pale_oak_sapling", "창백한 참나무 묘목", 10), V("mangrove_propagule", "맹그로브 번식체", 10), NL,
        V("pink_petals", "분홍 꽃잎", 16, 8), V("spore_blossom", "포자 꽃", 40), V("azalea", "진달래", 15),
        V("flowering_azalea", "꽃 핀 진달래", 20), V("moss_block", "이끼 블록", 24, 8), V("flower_pot", "화분", 16, 4),
        V("lily_pad", "수련잎", 12, 4), V("vine", "덩굴", 16, 8), V("bone_meal", "뼛가루", 16, 16), NL,
        V("wheat_seeds", "밀 씨앗", 8, 16), V("beetroot_seeds", "비트 씨앗", 8, 16), V("melon_seeds", "수박씨", 12, 4),
        V("pumpkin_seeds", "호박씨", 12, 4), V("sweet_berries", "달콤한 열매", 16, 8), V("cocoa_beans", "코코아 콩", 16, 8),
        V("sugar_cane", "사탕수수", 16, 8), V("cactus", "선인장", 12, 4), V("bamboo", "대나무", 16, 8),
    ]),
]

# 바닐라 판매가 (한 개에)
SELL = [
    ("광물", [("coal", "석탄", 2), ("charcoal", "숯", 1), ("raw_iron", "철 원석", 5), ("iron_ingot", "철 주괴", 8),
             ("raw_gold", "금 원석", 6), ("gold_ingot", "금 주괴", 10), ("raw_copper", "구리 원석", 1),
             ("copper_ingot", "구리 주괴", 2), ("diamond", "다이아몬드", 60), ("emerald", "에메랄드", 30),
             ("lapis_lazuli", "청금석", 1), ("redstone", "레드스톤 가루", 1), ("quartz", "네더 석영", 2),
             ("amethyst_shard", "자수정 조각", 2), ("ancient_debris", "고대 잔해", 120),
             ("netherite_scrap", "네더라이트 파편", 150), ("netherite_ingot", "네더라이트 주괴", 700)]),
    ("몹 전리품 (바닐라)", [("rotten_flesh", "썩은 살점", 1), ("bone", "뼈", 2), ("string", "실", 2), ("spider_eye", "거미 눈", 3),
                       ("gunpowder", "화약", 4), ("ender_pearl", "엔더 진주", 15), ("blaze_rod", "블레이즈 막대기", 15),
                       ("breeze_rod", "브리즈 막대기", 15), ("slime_ball", "슬라임 볼", 5), ("leather", "가죽", 4),
                       ("feather", "깃털", 1), ("ink_sac", "먹물 주머니", 2), ("glow_ink_sac", "발광 먹물 주머니", 5),
                       ("phantom_membrane", "팬텀 막", 10), ("ghast_tear", "가스트 눈물", 20), ("magma_cream", "마그마 크림", 6),
                       ("prismarine_shard", "프리즈머린 조각", 3), ("prismarine_crystals", "프리즈머린 수정", 4),
                       ("shulker_shell", "셜커 껍데기", 40), ("rabbit_hide", "토끼 가죽", 2), ("rabbit_foot", "토끼 발", 15),
                       ("armadillo_scute", "아르마딜로 인갑", 10), ("turtle_scute", "거북 인갑", 20),
                       ("nautilus_shell", "앵무조개 껍데기", 30), ("echo_shard", "메아리 조각", 50),
                       ("heart_of_the_sea", "바다의 심장", 500), ("dragon_breath", "드래곤의 숨결", 30),
                       ("wither_skeleton_skull", "위더 스켈레톤 머리", 200), ("totem_of_undying", "불사의 토템", 300),
                       ("nether_star", "네더의 별", 1000)]),
    ("농작물", [("wheat", "밀", 1), ("carrot", "당근", 1), ("potato", "감자", 1), ("beetroot", "비트", 1),
             ("pumpkin", "호박", 2), ("melon", "수박", 4), ("sugar_cane", "사탕수수", 1), ("cactus", "선인장", 1),
             ("cocoa_beans", "코코아 콩", 1), ("sweet_berries", "달콤한 열매", 1), ("glow_berries", "발광 열매", 1),
             ("apple", "사과", 2), ("egg", "달걀", 1), ("honey_bottle", "꿀이 든 병", 5), ("honeycomb", "벌집 조각", 4),
             ("nether_wart", "네더 사마귀", 1), ("chorus_fruit", "후렴과", 1)]),
    ("물고기·고기", [("cod", "생대구", 2), ("salmon", "생연어", 3), ("tropical_fish", "열대어", 4), ("pufferfish", "복어", 4),
                ("beef", "생소고기", 2), ("porkchop", "생돼지고기", 2), ("chicken", "생닭고기", 1), ("mutton", "생양고기", 2),
                ("rabbit", "생토끼고기", 2)]),
    ("나무·양털", [("oak_log", "참나무 원목", 1), ("spruce_log", "가문비나무 원목", 1), ("birch_log", "자작나무 원목", 1),
               ("jungle_log", "정글 나무 원목", 1), ("acacia_log", "아카시아나무 원목", 1), ("dark_oak_log", "짙은 참나무 원목", 1),
               ("cherry_log", "벚나무 원목", 1), ("mangrove_log", "맹그로브 나무 원목", 1), ("pale_oak_log", "창백한 참나무 원목", 1),
               ("white_wool", "흰색 양털", 1)]),
]


def skitem(i):
    return i.replace("_", " ")


def expand(items):
    out = []
    for e in items:
        if e == "FOODS":
            for name, c in CUSTOM.items():
                if c["group"] == "음식":
                    out.append(C(name, FOOD_BUY))
        else:
            out.append(e)
    return out


def layout(items):
    """줄바꿈(NL) 반영해서 칸 번호 붙이기 (0~44)"""
    slots, slot = [], 0
    for e in expand(items):
        if e == NL:
            slot = (slot + 8) // 9 * 9
            continue
        slots.append((slot, e))
        slot += 1
    assert slot <= 45, f"칸이 모자랍니다: {slot}"
    return slots


def check_prices():
    """사서 바로 되팔아 이익이 나는 물건이 없게"""
    sell = {i: p for _, rows in SELL for i, _, p in rows}
    for _, _, _, items in SHOPS:
        for e in expand(items):
            if e != NL and e["kind"] == "v" and e["id"] in sell:
                assert e["price"] / e["n"] > sell[e["id"]], (e["id"], e["price"], e["n"], sell[e["id"]])


# ---------------------------------------------------------------- Skript
def entry_lines(shop, slot, e):
    """shopAdd(상점, 칸, 아이콘, 표시 이름(색), 가격, 명령, 묶음, 엘프만, 서비스, 설명, 이름 붙이기)"""
    if e["kind"] == "v":
        icon = f"{e['n']} of {skitem(e['id'])}" if e["n"] > 1 else skitem(e["id"])
        label = e["ko"] + (f" {e['n']}개" if e["n"] > 1 else "")
        return (f'\tshopAdd("{shop}", {slot}, {icon}, "&f{sk(label)}", {e["price"]}, '
                f'"give @p minecraft:{e["id"]} {e["n"]}", {str(e["bulk"]).lower()}, false, "", "", false)')
    if e["kind"] == "c":
        c = CUSTOM[e["name"]]
        icon = skitem(c["base"]) + (f' with item model "{c["model"]}"' if c["model"] else "")
        label = e["name"] + (f" {c['count']}개" if c["count"] > 1 else "")
        cmd = f"give @p {c['body']} {c['count']}"
        desc = {"검": "검", "지팡이": "지팡이", "장갑": "장갑 (한 쌍)", "음식": "커스텀 음식 (요리)"}.get(c["group"], c["group"])
        return (f'\tshopAdd("{shop}", {slot}, {icon}, "{c["color"]}{sk(label)}", {e["price"]}, "{sk(cmd)}", '
                f'{"true" if c["group"] == "음식" else "false"}, {str(e["elf"]).lower()}, "", "{sk(desc)}", true)')
    if e["kind"] == "k":
        return (f'\tshopAdd("{shop}", {slot}, {skitem(e["icon"])}, "&f{sk(e["ko"])}", {e["price"]}, "{sk(e["cmd"])}", '
                f'{str(e["bulk"]).lower()}, false, "", "{sk(e["desc"] or "")}", true)')
    return (f'\tshopAdd("{shop}", {slot}, {skitem(e["icon"])}, "&e{sk(e["ko"])}", {e["price"]}, "", false, false, '
            f'"{e["svc"]}", "{sk(e["desc"])}", true)')


def build_sk():
    L = []
    w = L.append
    w("# 상점 · 판매 · 돈 (Skript 2.17 이상, Paper 26.3)")
    w("# 넣을 곳: plugins/Skript/scripts/shop.sk  ->  /sk reload shop")
    w("# 이 파일은 shop/make_shop.py 가 만든다. 가격이나 물건을 바꾸려면 그쪽을 고치고 다시 실행하세요.")
    w("#")
    w("# 돈")
    w(f"#   단위는 {UNIT}. 처음 들어오면 {START_MONEY}{UNIT}. 변수 {{money::<uuid>}} 에 저장 (서버를 껐다 켜도 남음)")
    w("#   /돈 [플레이어]                내 돈 (다른 사람 돈)")
    w("#   /송금 <플레이어> <금액>       돈 보내기")
    w("#   /돈순위                       부자 순위 10명")
    w("#   /돈관리 <주기|빼기|설정> <플레이어> <금액>   (오피)")
    w("# 상점 (스폰 마을 건물과 같은 8곳)")
    w("#   상인 NPC 를 우클릭하면 그 상점이 열린다. 좌클릭 = 1번 사기, 쉬프트+좌클릭 = 5번 사기 (묶음 물건만)")
    w("#   /상점                         상점 목록 (오피는 /상점 <이름> 으로 바로 열기)")
    w("#   /상점 npc <이름>              (오피) 지금 서 있는 곳에 상인 NPC 세우기 (내가 보는 방향을 봄)")
    w("#   /상점 npc제거                 (오피) 가까운(4칸) 상인 NPC 지우기")
    w("# 판매")
    w("#   /판매                         판매함 열기: 물건을 넣고 [판매하기]. 못 파는 물건은 닫을 때 돌려받음")
    w("#   /판매 손                      손에 든 물건 한 묶음 바로 팔기")
    w("#   /판매 가격                    손에 든 물건 값 보기")
    w("#   /판매 목록                    파는 물건 가격표")
    w("#   팔 수 있는 것: 바닐라 광물·몹 전리품·농작물·물고기·원목 (이름 안 붙인 것), 커스텀 몹 전리품, 커스텀 음식")
    w("")
    w("options:")
    w(f"\tunit: {UNIT}")
    w(f"\tstart_money: {START_MONEY}")
    w("\t# true 면 누구나 /상점 <이름> 으로 어디서든 상점을 연다 (false 면 상인 NPC 에게 가야 함, 오피는 언제나 됨)")
    w("\tanywhere: false")
    w("\t# true 면 /판매 를 어디서든 쓴다 (false 면 상점 화면의 [판매함] 단추로만)")
    w("\tsell_anywhere: true")
    w("\t# true 면 핫바 오른쪽(스킬 쿨타임 칸 뒤)에 금화와 가진 돈을 띄운다. 리소스팩(검·지팡이·매화도·무술 글꼴)이 필요하다")
    w("\tgold_hud: true")
    w("")
    w("")
    w("# ---------------------------------------------------------------- 돈")
    w("function moneyOf(p: offline player) :: number:")
    w("\tset {_m} to {money::%uuid of {_p}%}")
    w("\tif {_m} is not set:")
    w("\t\treturn 0")
    w("\treturn {_m}")
    w("")
    w("function moneyAdd(p: offline player, n: number):")
    w("\tset {money::%uuid of {_p}%} to moneyOf({_p}) + {_n}")
    w("")
    w("# 모자라면 false (빼지 않음)")
    w("function moneyTake(p: offline player, n: number) :: boolean:")
    w("\tif moneyOf({_p}) < {_n}:")
    w("\t\treturn false")
    w("\tset {money::%uuid of {_p}%} to moneyOf({_p}) - {_n}")
    w("\treturn true")
    w("")
    w("function shopSound(p: player, s: text, pitch: number):")
    w('\texecute console command "execute as %uuid of {_p}% at @s run playsound minecraft:%{_s}% player @s ~ ~ ~ 0.7 %{_pitch}%"')
    w("")
    w("on join:")
    w("\tdelete {-shop::open::%uuid of player%}")
    w("\tset {moneyname::%uuid of player%} to name of player")
    w("\tif {money::%uuid of player%} is not set:")
    w("\t\tset {money::%uuid of player%} to {@start_money}")
    w("\t\twait 3 seconds")
    w('\t\tsend "&6[상점] &f용돈 &6{@start_money}{@unit}&f을 받았어요. &7/돈 · /판매 · 마을 상인을 우클릭해 보세요" to player')
    w("")
    w("command /돈 [<offline player>]:")
    w("\taliases: /money, /잔액")
    w("\ttrigger:")
    w("\t\tif arg-1 is set:")
    w('\t\t\tsend "&6[돈] &f%arg-1%: &6%moneyOf(arg-1)%{@unit}" to sender')
    w("\t\telse if sender is a player:")
    w('\t\t\tsend "&6[돈] &f내 돈: &6%moneyOf(player)%{@unit}" to sender')
    w("\t\telse:")
    w('\t\t\tsend "/돈 <플레이어>" to sender')
    w("")
    w("command /송금 <offline player> <integer>:")
    w("\taliases: /pay")
    w("\ttrigger:")
    w("\t\tif sender is not a player:")
    w('\t\t\tsend "&c플레이어만 쓸 수 있어요. 콘솔은 /돈관리" to sender')
    w("\t\t\tstop")
    w("\t\tif uuid of arg-1 is uuid of player:")
    w('\t\t\tsend "&c나에게는 보낼 수 없어요" to player')
    w("\t\t\tstop")
    w("\t\tif {money::%uuid of arg-1%} is not set:")
    w('\t\t\tsend "&c이 서버에 온 적 없는 사람이에요" to player')
    w("\t\t\tstop")
    w("\t\tif arg-2 <= 0:")
    w('\t\t\tsend "&c1{@unit} 이상 보낼 수 있어요" to player')
    w("\t\t\tstop")
    w("\t\tif moneyTake(player, arg-2) is false:")
    w('\t\t\tsend "&c돈이 모자라요 &7(가진 돈 %moneyOf(player)%{@unit})" to player')
    w("\t\t\tstop")
    w("\t\tmoneyAdd(arg-1, arg-2)")
    w('\t\tsend "&6[돈] &f%arg-1%에게 &6%arg-2%{@unit}&f을 보냈어요. &7남은 돈 %moneyOf(player)%{@unit}" to player')
    w("\t\tloop all players:")
    w("\t\t\tif uuid of loop-player is uuid of arg-1:")
    w('\t\t\t\tsend "&6[돈] &f%player%님이 &6%arg-2%{@unit}&f을 보냈어요. &7가진 돈 %moneyOf(arg-1)%{@unit}" to loop-player')
    w("")
    w("command /돈순위:")
    w("\taliases: /moneytop")
    w("\ttrigger:")
    w("\t\tset {_ids::*} to sorted indices of {money::*} in descending order")
    w('\t\tsend "&6&l[부자 순위]" to sender')
    w("\t\tset {_k} to 0")
    w("\t\tloop {_ids::*}:")
    w("\t\t\tadd 1 to {_k}")
    w("\t\t\tif {_k} > 10:")
    w("\t\t\t\tstop loop")
    w("\t\t\tset {_name} to {moneyname::%loop-value%}")
    w("\t\t\tif {_name} is not set:")
    w('\t\t\t\tset {_name} to "?"')
    w('\t\t\tsend "&e%{_k}%. &f%{_name}% &6%{money::%loop-value%}%{@unit}" to sender')
    w("")
    w("command /돈관리 <text> <offline player> <integer>:")
    w("\tpermission: shop.admin")
    w("\tusage: /돈관리 <주기|빼기|설정> <플레이어> <금액>")
    w("\ttrigger:")
    w('\t\tif arg-1 is "주기" or "give":')
    w("\t\t\tmoneyAdd(arg-2, arg-3)")
    w('\t\telse if arg-1 is "빼기" or "take":')
    w("\t\t\tset {money::%uuid of arg-2%} to max(0, moneyOf(arg-2) - arg-3)")
    w('\t\telse if arg-1 is "설정" or "set":')
    w("\t\t\tset {money::%uuid of arg-2%} to max(0, arg-3)")
    w("\t\telse:")
    w('\t\t\tsend "&c/돈관리 <주기|빼기|설정> <플레이어> <금액>" to sender')
    w("\t\t\tstop")
    w('\t\tsend "&6[돈] &f%arg-2%: &6%moneyOf(arg-2)%{@unit}" to sender')
    w("")
    w("")
    # ---------------- 상점 데이터
    w("# ---------------------------------------------------------------- 상점 물건")
    w("# shopAdd(상점, 칸, 아이콘, 이름, 가격, 지급 명령(@p = 산 사람), 묶음 구매, 엘프만, 서비스, 설명, 아이콘에 이름 붙이기)")
    w("function shopAdd(shop: text, slot: number, icon: item, label: text, price: number, cmd: text, bulk: boolean, "
      "elf: boolean, svc: text, desc: text, named: boolean):")
    w("\tset {_k} to \"%{_shop}%::%{_slot}%\"")
    w("\tset {-shop::item::%{_k}%::price} to {_price}")
    w("\tset {-shop::item::%{_k}%::cmd} to {_cmd}")
    w("\tset {-shop::item::%{_k}%::bulk} to {_bulk}")
    w("\tset {-shop::item::%{_k}%::elf} to {_elf}")
    w("\tset {-shop::item::%{_k}%::label} to {_label}")
    w('\tif {_svc} is not "":')
    w("\t\tset {-shop::item::%{_k}%::svc} to {_svc}")
    w("\tif {_named} is true:")
    w("\t\tset name of {_icon} to {_label}")
    w('\tif {_desc} is not "":')
    w('\t\tadd "&7%{_desc}%" to {_l::*}')
    w('\tadd "" to {_l::*}')
    w('\tadd "&7가격  &6%{_price}%{@unit}" to {_l::*}')
    w("\tif {_elf} is true:")
    w('\t\tadd "&d엘프만 살 수 있어요" to {_l::*}')
    w('\tadd "" to {_l::*}')
    w('\tif {_svc} is not "":')
    w('\t\tadd "&e좌클릭 &f이용하기" to {_l::*}')
    w("\telse:")
    w('\t\tadd "&e좌클릭 &f사기" to {_l::*}')
    w("\tif {_bulk} is true:")
    w('\t\tadd "&e쉬프트+좌클릭 &f5번 사기 &7(%{_price} * 5%{@unit})" to {_l::*}')
    w("\tset lore of {_icon} to {_l::*}")
    w("\tset {-shop::item::%{_k}%::icon} to {_icon}")
    w("")
    w("on load:")
    w("\tdelete {-shop::item::*}")
    w("\tdelete {-shop::name::*}")
    w("\tdelete {-shop::prof::*}")
    for sid, ko, prof, items in SHOPS:
        w(f'\tset {{-shop::name::{sid}}} to "{ko}"')
        w(f'\tset {{-shop::prof::{sid}}} to "{prof}"')
        for slot, e in layout(items):
            w(entry_lines(sid, slot, e))
    w("\tsellSetup()")
    w("")
    w("# 상점 이름(띄어쓰기 없어도 됨) -> 아이디. 모르면 \"\"")
    w("function shopId(t: text) :: text:")
    w("\tset {_t} to {_t}")
    w('\treplace all " " in {_t} with ""')
    for sid, ko, _, _ in SHOPS:
        alias = [ko.replace(" ", ""), sid] + ([ko.split()[0]] if " " in ko else [])
        w("\tif {_t} is " + " or ".join(f'"{x}"' for x in alias) + ":")
        w(f'\t\treturn "{sid}"')
    w('\treturn ""')
    w("")
    w("")
    # ---------------- 상점 화면
    w("# ---------------------------------------------------------------- 상점 화면")
    w("function shopMoneyIcon(p: player) :: item:")
    w('\tset {_i} to gold ingot named "&6내 돈: %moneyOf({_p})%{@unit}"')
    w('\tset lore of {_i} to "&7/송금 <플레이어> <금액> 으로 보낼 수 있어요"')
    w("\treturn {_i}")
    w("")
    w("function shopOpen(p: player, shop: text):")
    w("\tset {_inv} to chest inventory with 6 rows named \"&8%{-shop::name::%{_shop}%}%\"")
    w("\tloop 45 times:")
    w("\t\tset {_n} to loop-number - 1")
    w("\t\tif {-shop::item::%{_shop}%::%{_n}%::icon} is set:")
    w("\t\t\tset slot {_n} of {_inv} to {-shop::item::%{_shop}%::%{_n}%::icon}")
    w("\tloop 9 times:")
    w('\t\tset slot (loop-number + 44) of {_inv} to gray stained glass pane named " "')
    w('\tset slot 45 of {_inv} to chest named "&a판매함 열기" with lore "&7물건을 넣고 팔 수 있어요"')
    w("\tset slot 49 of {_inv} to shopMoneyIcon({_p})")
    w('\tset slot 53 of {_inv} to barrier named "&c닫기"')
    w("\topen {_inv} to {_p}")
    w("\tset {-shop::open::%uuid of {_p}%} to {_shop}")
    w("")
    w("function shopBuy(p: player, shop: text, slot: number, times: number):")
    w('\tset {_k} to "%{_shop}%::%{_slot}%"')
    w("\tset {_price} to {-shop::item::%{_k}%::price}")
    w("\tif {_price} is not set:")
    w("\t\tstop")
    w("\tif {-shop::item::%{_k}%::elf} is true:")
    w('\t\tif {race::%uuid of {_p}%} is not "elf":')
    w('\t\t\tsend action bar "&d엘프만 살 수 있어요" to {_p}')
    w('\t\t\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w('\t\t\tshopSound({_p}, "entity.villager.no", 1)')
    w("\t\t\tstop")
    w("\tset {_total} to {_price} * {_times}")
    w("\tif moneyTake({_p}, {_total}) is false:")
    w('\t\tsend action bar "&c돈이 모자라요 &7(필요 %{_total}%{@unit}, 가진 돈 %moneyOf({_p})%{@unit})" to {_p}')
    w('\t\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w('\t\tshopSound({_p}, "entity.villager.no", 1)')
    w("\t\tstop")
    w("\tset {_svc} to {-shop::item::%{_k}%::svc}")
    w("\tif {_svc} is set:")
    w("\t\tshopService({_p}, {_svc})")
    w("\telse:")
    w("\t\tloop {_times} times:")
    w("\t\t\tset {_c} to {-shop::item::%{_k}%::cmd}")
    w('\t\t\treplace all "@p" in {_c} with name of {_p}')
    w("\t\t\texecute console command {_c}")
    w("\tset {_x} to \"\"")
    w("\tif {_times} > 1:")
    w('\t\tset {_x} to " x%{_times}%"')
    w('\tsend action bar "%{-shop::item::%{_k}%::label}%%{_x}% &a구매! &6-%{_total}%{@unit} &7(남은 돈 %moneyOf({_p})%{@unit})" to {_p}')
    w('\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w('\tshopSound({_p}, "entity.experience_orb.pickup", 1.2)')
    w("\tset slot 49 of current inventory of {_p} to shopMoneyIcon({_p})")
    w("")
    w("function shopService(p: player, svc: text):")
    w('\tif {_svc} is "rest":')
    w("\t\theal {_p}")
    w("\t\tset food level of {_p} to 20")
    w("\t\tset saturation of {_p} to 20")
    w("\t\tloop \"poison\", \"wither\", \"hunger\", \"weakness\", \"slowness\", \"mining_fatigue\", \"nausea\", \"blindness\" and \"darkness\":")
    w('\t\t\texecute console command "effect clear %{_p}% minecraft:%loop-value%"')
    w('\t\tsend title "&e푹 쉬었다" with subtitle "&7체력과 배고픔이 다 찼어요" to {_p} for 2 seconds')
    w('\t\tshopSound({_p}, "block.amethyst_block.chime", 1)')
    w('\telse if {_svc} is "spawn":')
    w('\t\texecute console command "execute as %uuid of {_p}% at @s run spawnpoint @s ~ ~ ~"')
    w('\t\tsend "&6[여관] &f이제 죽으면 여기서 다시 태어나요." to {_p}')
    w("")
    w("on inventory click:")
    w("\tset {_s} to {-shop::open::%uuid of player%}")
    w("\t{_s} is set")
    w('\t{_s} is not "sell"')
    w("\tcancel event")
    w("\tevent-inventory is not player's inventory")
    w("\tset {_n} to index of event-slot")
    w("\tif {_n} is 53:")
    w("\t\twait 1 tick")
    w("\t\tclose player's inventory")
    w("\t\tstop")
    w("\tif {_n} is 45:")
    w("\t\twait 1 tick")
    w("\t\tsellOpen(player)")
    w("\t\tstop")
    w("\t{_n} < 45")
    w("\tset {_times} to 1")
    w("\tif click type is left mouse button with shift or right mouse button with shift:")
    w("\t\tif {-shop::item::%{_s}%::%{_n}%::bulk} is true:")
    w("\t\t\tset {_times} to 5")
    w("\tshopBuy(player, {_s}, {_n}, {_times})")
    w("")
    w("# 상점 화면에 물건을 끌어 넣지 못하게")
    w("on inventory drag:")
    w("\tset {_s} to {-shop::open::%uuid of player%}")
    w("\t{_s} is set")
    w('\t{_s} is not "sell"')
    w("\tcancel event")
    w("")
    w("on inventory close:")
    w("\tset {_s} to {-shop::open::%uuid of player%}")
    w("\t{_s} is set")
    w("\tdelete {-shop::open::%uuid of player%}")
    w('\t{_s} is "sell"')
    w("\tsellReturn(player, event-inventory)")
    w("")
    w("")
    # ---------------- 상인 NPC
    w("# ---------------------------------------------------------------- 상인 NPC")
    w("# 주민(움직이지 않음, 무적, 조용함, 사라지지 않음)에 태그 shopnpc + shop_<아이디>")
    w("function shopNpcId(e: entity) :: text:")
    w("\tloop scoreboard tags of {_e}:")
    w('\t\tif loop-value starts with "shop_":')
    w("\t\t\tset {_id} to loop-value")
    w('\t\t\treplace all "shop_" in {_id} with ""')
    w("\t\t\treturn {_id}")
    w('\treturn ""')
    w("")
    w("on right click on villager:")
    w("\tset {_id} to shopNpcId(event-entity)")
    w('\t{_id} is not ""')
    w("\tcancel event")
    w("\tshopOpen(player, {_id})")
    w('\tshopSound(player, "entity.villager.trade", 1)')
    w("")
    w("on damage of villager:")
    w('\tshopNpcId(victim) is not ""')
    w("\tcancel event")
    w("")
    w("command /상점 [<text>] [<text>]:")
    w("\taliases: /shop")
    w("\ttrigger:")
    w("\t\tif arg-1 is not set:")
    w('\t\t\tsend "&6&l[상점] &f스폰 마을 상인을 우클릭하세요." to sender')
    w('\t\t\tsend "&e' + ", ".join(ko for _, ko, _, _ in SHOPS) + '" to sender')
    w('\t\t\tsend "&7돈 /돈 · 팔기 /판매 · 보내기 /송금" to sender')
    w("\t\t\tif sender has permission \"shop.admin\":")
    w('\t\t\t\tsend "&7(오피) /상점 <이름> 열기 · /상점 npc <이름> 상인 세우기 · /상점 npc제거" to sender')
    w("\t\t\tstop")
    w('\t\tif arg-1 is "npc" or "엔피시":')
    w('\t\t\tif sender does not have permission "shop.admin":')
    w('\t\t\t\tsend "&c오피만 쓸 수 있어요" to sender')
    w("\t\t\t\tstop")
    w("\t\t\tif sender is not a player:")
    w("\t\t\t\tstop")
    w("\t\t\tset {_a} to arg-2")
    w("\t\t\tif {_a} is not set:")
    w('\t\t\t\tset {_a} to ""')
    w("\t\t\tset {_id} to shopId({_a})")
    w('\t\t\tif {_id} is "":')
    w('\t\t\t\tsend "&c상점 이름: ' + ", ".join(ko for _, ko, _, _ in SHOPS) + '" to sender')
    w("\t\t\t\tstop")
    w("\t\t\tset {_yaw} to yaw of player")
    w('\t\t\texecute console command "execute at %uuid of player% run summon minecraft:villager ~ ~ ~ '
      '{NoAI:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,CustomNameVisible:1b,'
      'CustomName:{text:""%{-shop::name::%{_id}%}%"",color:""gold"",bold:true},'
      'VillagerData:{profession:""minecraft:%{-shop::prof::%{_id}%}%"",level:5,type:""minecraft:plains""},'
      'Tags:[""shopnpc"",""shop_%{_id}%""],Rotation:[%{_yaw}%f,0f]}"')
    w('\t\t\tsend "&6[상점] &f%{-shop::name::%{_id}%}% 상인을 세웠어요. 지우기: /상점 npc제거" to sender')
    w("\t\t\tstop")
    w('\t\tif arg-1 is "npc제거" or "npc삭제":')
    w('\t\t\tif sender does not have permission "shop.admin":')
    w("\t\t\t\tstop")
    w("\t\t\tif sender is not a player:")
    w("\t\t\t\tstop")
    w("\t\t\tloop villagers in radius 4 of player:")
    w('\t\t\t\tif shopNpcId(loop-entity) is not "":')
    w('\t\t\t\t\tsend "&6[상점] &f%{-shop::name::%shopNpcId(loop-entity)%}% 상인을 지웠어요." to sender')
    w("\t\t\t\t\tkill loop-entity")
    w("\t\t\t\t\tstop")
    w('\t\t\tsend "&c4칸 안에 상인이 없어요" to sender')
    w("\t\t\tstop")
    w("\t\tif sender is not a player:")
    w("\t\t\tstop")
    w("\t\tset {_a} to arg-1")
    w("\t\tif arg-2 is set:")
    w('\t\t\tset {_a} to "%{_a}%%arg-2%"')
    w("\t\tset {_id} to shopId({_a})")
    w('\t\tif {_id} is "":')
    w('\t\t\tsend "&c그런 상점은 없어요: ' + ", ".join(ko for _, ko, _, _ in SHOPS) + '" to sender')
    w("\t\t\tstop")
    w('\t\tif "{@anywhere}" is "false":')
    w('\t\t\tif sender does not have permission "shop.admin":')
    w('\t\t\t\tsend "&c상점은 스폰 마을 상인에게 가야 열 수 있어요" to sender')
    w("\t\t\t\tstop")
    w("\t\tshopOpen(player, {_id})")
    w("")
    w("")
    # ---------------- 판매
    w("# ---------------------------------------------------------------- 판매")
    w("# 바닐라: 이름이 없을 때 종류로 / 커스텀(몹 전리품, 음식): 이름 + 설명이 있고 바탕 아이템이 맞을 때")
    w("function sellType(i: item, price: number):")
    w('\tset {-sell::type::%type of {_i}%} to {_price}')
    w("")
    w("function sellNamed(name: text, base: item, price: number):")
    w("\tset {-sell::named::%{_name}%} to {_price}")
    w('\tset {-sell::namedbase::%{_name}%} to "%type of {_base}%"')
    w("")
    w("function sellSetup():")
    w("\tdelete {-sell::*}")
    for cat, rows in SELL:
        for i, ko, p in rows:
            w(f"\tsellType({skitem(i)}, {p})")
    for name, c in CUSTOM.items():
        if c["group"] == "재료" and c["base"] == "debug_stick":
            w(f'\tsellNamed("{sk(name)}", debug stick, {LOOT_PRICE[c["tier"] or 1]})')
        elif c["group"] == "음식":
            w(f'\tsellNamed("{sk(name)}", {skitem(c["base"])}, {FOOD_SELL})')
    w("")
    w("# 한 개 값 (못 팔면 0)")
    w("function sellPrice(i: item) :: number:")
    w("\tif {_i} is air:")
    w("\t\treturn 0")
    w("\tif name of {_i} is set:")
    w("\t\tset {_n} to uncolored name of {_i}")
    w("\t\tif {-sell::named::%{_n}%} is not set:")
    w("\t\t\treturn 0")
    w("\t\tif lore of {_i} is not set:")
    w("\t\t\treturn 0")
    w('\t\tif "%type of {_i}%" is not {-sell::namedbase::%{_n}%}:')
    w("\t\t\treturn 0")
    w("\t\treturn {-sell::named::%{_n}%}")
    w('\tset {_v} to {-sell::type::%type of {_i}%}')
    w("\tif {_v} is set:")
    w("\t\treturn {_v}")
    w("\treturn 0")
    w("")
    w("function sellButton(total: number, count: number) :: item:")
    w('\tset {_i} to emerald named "&a&l판매하기 &7· &6%{_total}%{@unit}"')
    w('\tset lore of {_i} to "&7팔 수 있는 물건 %{_count}%개", "&7못 파는 물건은 그대로 남고, 닫으면 돌려받아요"')
    w("\treturn {_i}")
    w("")
    w("function sellOpen(p: player):")
    w('\tset {_inv} to chest inventory with 6 rows named "&8판매함 &7(물건을 넣으세요)"')
    w("\tloop 9 times:")
    w('\t\tset slot (loop-number + 44) of {_inv} to gray stained glass pane named " "')
    w('\tset slot 47 of {_inv} to book named "&e가격표" with lore "&7/판매 목록 &f: 파는 물건 값", "&7/판매 가격 &f: 손에 든 물건 값"')
    w("\tset slot 49 of {_inv} to sellButton(0, 0)")
    w('\tset slot 51 of {_inv} to barrier named "&c닫기 &7(물건 돌려받기)"')
    w("\topen {_inv} to {_p}")
    w('\tset {-shop::open::%uuid of {_p}%} to "sell"')
    w("")
    w("function sellRefresh(p: player):")
    w('\t{-shop::open::%uuid of {_p}%} is "sell"')
    w("\tset {_inv} to current inventory of {_p}")
    w("\tset {_t} to 0")
    w("\tset {_c} to 0")
    w("\tloop 45 times:")
    w("\t\tset {_i} to slot (loop-number - 1) of {_inv}")
    w("\t\tset {_v} to sellPrice({_i})")
    w("\t\tif {_v} > 0:")
    w("\t\t\tadd {_v} * (item amount of {_i}) to {_t}")
    w("\t\t\tadd item amount of {_i} to {_c}")
    w("\tset slot 49 of {_inv} to sellButton({_t}, {_c})")
    w("")
    w("function sellConfirm(p: player):")
    w("\tset {_inv} to current inventory of {_p}")
    w("\tset {_t} to 0")
    w("\tset {_c} to 0")
    w("\tloop 45 times:")
    w("\t\tset {_n} to loop-number - 1")
    w("\t\tset {_i} to slot {_n} of {_inv}")
    w("\t\tset {_v} to sellPrice({_i})")
    w("\t\tif {_v} > 0:")
    w("\t\t\tadd {_v} * (item amount of {_i}) to {_t}")
    w("\t\t\tadd item amount of {_i} to {_c}")
    w("\t\t\tset slot {_n} of {_inv} to air")
    w("\tif {_c} is 0:")
    w('\t\tsend action bar "&c팔 수 있는 물건이 없어요" to {_p}')
    w('\t\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w('\t\tshopSound({_p}, "entity.villager.no", 1)')
    w("\t\tstop")
    w("\tmoneyAdd({_p}, {_t})")
    w('\tsend "&6[판매] &f%{_c}%개를 팔아 &6+%{_t}%{@unit} &7(가진 돈 %moneyOf({_p})%{@unit})" to {_p}')
    w('\tshopSound({_p}, "entity.experience_orb.pickup", 0.8)')
    w("\tsellRefresh({_p})")
    w("")
    w("# 판매함에 남은 물건 돌려주기 (꽉 차면 발밑에 떨굼)")
    w("function sellReturn(p: player, inv: inventory):")
    w("\tloop 45 times:")
    w("\t\tset {_n} to loop-number - 1")
    w("\t\tset {_i} to slot {_n} of {_inv}")
    w("\t\tif {_i} is not air:")
    w("\t\t\tset slot {_n} of {_inv} to air")
    w("\t\t\tif {_p} can hold {_i}:")
    w("\t\t\t\tgive {_i} to {_p}")
    w("\t\t\telse:")
    w("\t\t\t\tdrop {_i} at {_p}")
    w("")
    w("on inventory click:")
    w('\t{-shop::open::%uuid of player%} is "sell"')
    w("\tif event-inventory is not player's inventory:")
    w("\t\tset {_n} to index of event-slot")
    w("\t\tif {_n} >= 45:")
    w("\t\t\tcancel event")
    w("\t\t\tif {_n} is 49:")
    w("\t\t\t\tsellConfirm(player)")
    w("\t\t\tif {_n} is 51:")
    w("\t\t\t\twait 1 tick")
    w("\t\t\t\tclose player's inventory")
    w("\t\t\tstop")
    w("\twait 1 tick")
    w("\tsellRefresh(player)")
    w("")
    w("# 끌어서 넣은 것도 합계에 보이게")
    w("every 1 second:")
    w("\tloop all players:")
    w('\t\tif {-shop::open::%uuid of loop-player%} is "sell":')
    w("\t\t\tsellRefresh(loop-player)")
    w("")
    w("command /판매 [<text>]:")
    w("\taliases: /sell")
    w("\ttrigger:")
    w("\t\tif sender is not a player:")
    w("\t\t\tstop")
    w('\t\tif arg-1 is "목록" or "list":')
    for cat, rows in SELL:
        w(f'\t\t\tsend "&e{cat}: &f' + sk(", ".join(f"{ko} {p}" for _, ko, p in rows)) + '" to player')
    w('\t\t\tsend "&e커스텀 몹 전리품: &f일반 ' + str(LOOT_PRICE[1]) + ", 고급 " + str(LOOT_PRICE[2]) + ", 희귀 " +
      str(LOOT_PRICE[3]) + ", 영웅 " + str(LOOT_PRICE[4]) + ", 전설 " + str(LOOT_PRICE[5]) +
      f' &7· &e커스텀 음식: &f{FOOD_SELL} &7(한 개 값, 단위 {UNIT})" to player')
    w("\t\t\tstop")
    w('\t\tif arg-1 is "가격" or "price":')
    w("\t\t\tset {_v} to sellPrice(player's tool)")
    w("\t\t\tif {_v} is 0:")
    w('\t\t\t\tsend "&c[판매] 손에 든 물건은 팔 수 없어요" to player')
    w("\t\t\telse:")
    w('\t\t\t\tsend "&6[판매] &f한 개 &6%{_v}%{@unit} &7(지금 %item amount of player\'s tool%개 = %{_v} * (item amount of player\'s tool)%{@unit})" to player')
    w("\t\t\tstop")
    w('\t\tif arg-1 is "손" or "hand":')
    w("\t\t\tset {_i} to player's tool")
    w("\t\t\tset {_v} to sellPrice({_i})")
    w("\t\t\tif {_v} is 0:")
    w('\t\t\t\tsend "&c[판매] 손에 든 물건은 팔 수 없어요" to player')
    w("\t\t\t\tstop")
    w("\t\t\tset {_c} to item amount of {_i}")
    w("\t\t\tset player's tool to air")
    w("\t\t\tmoneyAdd(player, {_v} * {_c})")
    w('\t\t\tsend "&6[판매] &f%{_c}%개를 팔아 &6+%{_v} * {_c}%{@unit} &7(가진 돈 %moneyOf(player)%{@unit})" to player')
    w('\t\t\tshopSound(player, "entity.experience_orb.pickup", 0.8)')
    w("\t\t\tstop")
    w('\t\tif "{@sell_anywhere}" is "false":')
    w('\t\t\tif player does not have permission "shop.admin":')
    w('\t\t\t\tsend "&c판매는 마을 상인 화면의 [판매함]에서 할 수 있어요" to player')
    w("\t\t\t\tstop")
    w("\t\tsellOpen(player)")
    w("")
    w("")
    L.append(GOLD_HUD.strip("\n").replace("@POS@", POS).replace("@NEG@", NEG).replace("@COIN@", COIN))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- README
def build_md():
    L = []
    w = L.append
    w("# 상점 · 판매 · 돈")
    w("")
    w(f"Skript 하나(`skript/shop.sk`)로 돌아갑니다. 단위는 **{UNIT}**, 처음 들어오면 **{START_MONEY}{UNIT}**를 받습니다.")
    w("스폰 마을(`../spawn-village/`)의 건물 8채와 같은 상점 8곳이 있고, 상점마다 **상인 NPC**(움직이지 않는 주민)를 세워 두면")
    w("우클릭으로 상점 화면이 열립니다. 물건을 팔 때는 **판매함**(`/판매`)에 넣고 [판매하기]를 누릅니다.")
    w("")
    w("## 처음 설치")
    w("")
    w("1. `shop.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload shop` (서버 묶음에 들어 있음)")
    w("2. 스폰 마을 각 가게 안 계산대 뒤에 서서, 손님 쪽을 보고 `/상점 npc <이름>`")
    w("   - 이름: " + ", ".join(f"`{ko}`" for _, ko, _, _ in SHOPS))
    w("   - 잘못 세웠으면 가까이 가서 `/상점 npc제거`")
    w("3. 플레이어는 상인을 우클릭하면 됩니다.")
    w("")
    w("## 명령어")
    w("")
    w("| 명령어 | 하는 일 |")
    w("|---|---|")
    w("| `/돈 [플레이어]` | 가진 돈 |")
    w("| `/송금 <플레이어> <금액>` | 돈 보내기 |")
    w("| `/돈순위` | 부자 10명 |")
    w("| `/판매` | 판매함 열기 (물건 넣고 [판매하기], 못 파는 건 닫을 때 돌려받음) |")
    w("| `/판매 손` | 손에 든 물건 한 묶음 바로 팔기 |")
    w("| `/판매 가격` | 손에 든 물건 값 |")
    w("| `/판매 목록` | 파는 값 목록 |")
    w("| `/상점` | 상점 목록 |")
    w("| (오피) `/상점 <이름>` | 상점 바로 열기 |")
    w("| (오피) `/상점 npc <이름>` · `/상점 npc제거` | 상인 세우기 · 지우기 |")
    w("| (오피) `/돈관리 <주기\\|빼기\\|설정> <플레이어> <금액>` | 돈 고치기 |")
    w("")
    w("설정 (`shop.sk`의 `options:`): `anywhere: true`면 누구나 `/상점 <이름>`으로 어디서든 열 수 있음, "
      "`sell_anywhere: false`면 `/판매`는 막히고 상점 화면의 [판매함] 단추로만 팜, `start_money`는 처음 주는 돈.")
    w("")
    w("## 사기")
    w("")
    w("- **좌클릭** = 한 번 사기, **쉬프트+좌클릭** = 다섯 번 (화살·음식·재료처럼 묶음으로 사는 물건만)")
    w("- 인벤토리가 꽉 차면 발밑에 떨어집니다.")
    w("- 지팡이는 **엘프만** 삽니다 (모루에서 엘프만 만드는 것과 같게).")
    w("- 무기·갑옷 중 보스 전리품(매화도, 매화 무사 갑옷)·영웅 이상 장비·몹 갑옷은 팔지 않습니다. 사냥과 제작으로 얻습니다.")
    w("")
    for sid, ko, prof, items in SHOPS:
        w(f"### {ko}")
        w("")
        rows = []
        for slot, e in layout(items):
            if e["kind"] == "v":
                n = f"{e['ko']}" + (f" {e['n']}개" if e["n"] > 1 else "")
            elif e["kind"] == "c":
                c = CUSTOM[e["name"]]
                n = e["name"] + (f" {c['count']}개" if c["count"] > 1 else "") + (" (엘프만)" if e["elf"] else "")
            else:
                n = e["ko"]
            rows.append(f"{n} {e['price']}")
        w(", ".join(rows))
        w("")
    w("## 팔기 (한 개 값)")
    w("")
    w("이름을 붙이지 않은 바닐라 물건과, 커스텀 몹 전리품·커스텀 음식만 팝니다. 산 값보다 비싸게 되팔 수 있는 물건은 없습니다.")
    w("")
    for cat, rows in SELL:
        w(f"- **{cat}**: " + ", ".join(f"{ko} {p}" for _, ko, p in rows))
    w(f"- **커스텀 몹 전리품** (등급별): 일반 {LOOT_PRICE[1]}, 고급 {LOOT_PRICE[2]}, 희귀 {LOOT_PRICE[3]}, "
      f"영웅 {LOOT_PRICE[4]}, 전설 {LOOT_PRICE[5]}")
    w(f"- **커스텀 음식** 28가지: {FOOD_SELL} (상점에서는 {FOOD_BUY}에 팜)")
    w("")
    w("## 골드 표시 (핫바 오른쪽)")
    w("")
    w("![골드 표시](gold_hud_preview.png)")
    w("")
    w("- 스킬 쿨타임 칸처럼 핫바 바로 오른쪽에 금화와 가진 돈이 뜹니다. 검·지팡이·매화도·주먹 스킬 칸이 떠 있으면 그 칸들 뒤에 붙습니다.")
    w("- 숫자는 마인크래프트 기본 글씨를 핫바 높이로 내려 쓴 것이라 금액에 제한이 없습니다 (세 자리마다 쉼표).")
    w("- 리소스팩(통합 리소스팩, 또는 검·지팡이·매화도·무술 중 하나)이 필요합니다. 없는 플레이어에게는 네모 글자가 보이니 그럴 땐 `options:`의 `gold_hud`를 `false`로.")
    w("- 다른 스크립트가 액션바에 안내 글(재료가 모자라요 등)을 띄우면 2.5초 동안은 골드를 다시 그리지 않아 글이 가려지지 않습니다 (`{-goldhold::<uuid>}`).")
    w("- 위 그림은 자리 확인용 그림이라 숫자 모양이 실제 글씨와 조금 다릅니다.")
    w("")
    w("## 고치기")
    w("")
    w("물건, 가격, 판매가는 모두 `make_shop.py` 위쪽 표에 있습니다. 고친 뒤:")
    w("")
    w("```bash")
    w("python3 shop/make_shop.py")
    w("python3 downloads/make_downloads.py")
    w("```")
    w("")
    w("다른 스크립트에서 돈을 쓰려면 `moneyOf(플레이어)`, `moneyAdd(플레이어, 금액)`, `moneyTake(플레이어, 금액)`(모자라면 false) 함수를 부르면 됩니다.")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- 골드 표시 (custom-items/tools/hud.py 의 글꼴)
POS = "".join(chr(0xE0D0 + k) for k in range(10))   # +1, +2, +4 ... +512 픽셀
NEG = "".join(chr(0xE0E0 + k) for k in range(10))   # -1, -2, -4 ... -512 픽셀
COIN = "\ue0f8"
GOLD_SHIFT = 98      # 화면 가운데 -> 첫 스킬 칸 (hud.py SHIFT)
GOLD_ADV = 21        # 스킬 칸 폭 (hud.py ADV)
GOLD_GAP = 2         # 스킬 칸 사이 (hud.py GAP)
GOLD_HUD = """
# ---------------------------------------------------------------- 골드 표시 (핫바 오른쪽)
# 쿨타임 칸과 같은 방식: 액션바에 리소스팩 글꼴(<네임스페이스>:hud, custom-items/tools/hud.py)의 글자를 보낸다.
#   금화 = U+E0F8, 숫자와 쉼표 = 마인크래프트 기본 글씨를 핫바 높이로 내린 것 (숫자 폭 6, 쉼표 2, 금화 10)
#   빈칸 = U+E0D0+k (+2^k 픽셀), U+E0E0+k (-2^k 픽셀)
# 스킬 칸이 n 개 떠 있을 때 붙일 글자열을 {-goldhud::<uuid>::<n>} (n = 0~6) 에 만들어 둔다:
#   스킬 칸 끝으로 밀기 -> 금화 -> 금액 -> 처음 자리로 되돌리기 (전체 폭 0 이라 가운데 정렬이 그대로)
# 검·지팡이·매화도·무술·극복의 힘 스크립트는 자기 칸 뒤에 이것을 <gold> 색으로 붙이고,
# 스킬 칸이 하나도 없을 때는 여기서 골드만 띄운다.
# 다른 스크립트가 액션바에 안내 글을 띄우면 {-goldhold::<uuid>} 에 시각을 적어 2.5초 동안 덮어쓰지 않는다.
function goldSpace(n: number) :: text:
	set {_s} to ""
	set {_pos} to "@POS@"
	set {_neg} to "@NEG@"
	set {_a} to abs(round({_n}))
	set {_k} to 9
	while {_k} >= 0:
		set {_b} to 2 ^ {_k}
		if {_a} >= {_b}:
			remove {_b} from {_a}
			set {_c} to {_k} + 1
			if {_n} > 0:
				set {_s} to "%{_s}%%subtext of {_pos} from character {_c} to character {_c}%"
			else:
				set {_s} to "%{_s}%%subtext of {_neg} from character {_c} to character {_c}%"
		remove 1 from {_k}
	return {_s}

# 1234567 -> "1,234,567"
function goldFmt(m: number) :: text:
	set {_t} to "%floor({_m})%"
	set {_o} to ""
	set {_c} to 0
	set {_i} to length of {_t}
	while {_i} > 0:
		if {_c} is 3:
			set {_o} to ",%{_o}%"
			set {_c} to 0
		set {_o} to "%subtext of {_t} from character {_i} to character {_i}%%{_o}%"
		add 1 to {_c}
		remove 1 from {_i}
	return {_o}

function goldBuild(p: player):
	set {_id} to "%uuid of {_p}%"
	set {_m} to floor(moneyOf({_p}))
	if {-goldhud::%{_id}%::m} is {_m}:
		stop
	set {-goldhud::%{_id}%::m} to {_m}
	set {_t} to goldFmt({_m})
	set {_d} to length of "%{_m}%"
	set {_w} to 12 + 6 * {_d} + 2 * floor(({_d} - 1) / 3)
	set {_n} to 0
	while {_n} <= 6:
		set {_x} to @SHIFT@
		if {_n} > 0:
			set {_x} to @SHIFT@ + @ADV@ * {_n} + @GAP@ * ({_n} - 1) + 5
		set {-goldhud::%{_id}%::%{_n}%} to "%goldSpace({_x})%@COIN@%goldSpace(2)%%{_t}%%goldSpace(0 - {_x} - {_w})%"
		add 1 to {_n}

every 5 ticks:
	"{@gold_hud}" is "true"
	loop all players:
		set {_p} to loop-player
		set {_id} to "%uuid of {_p}%"
		goldBuild({_p})
		# 스킬 칸이 떠 있으면 그 스크립트가 골드도 같이 보낸다
		if {-fisthud::%{_id}%} is set:
			continue
		if {-swordshud::%{_id}%} is set:
			continue
		if {-staffshud::%{_id}%} is set:
			continue
		if {-sakurahud::%{_id}%} is set:
			continue
		if {-realm::hud::%{_id}%} is set:
			continue
		# 상점 화면·판매함이 열려 있거나 방금 안내 글이 떴으면 기다린다
		if {-goldhold::%{_id}%} is set:
			if {-goldhold::%{_id}%} > unix timestamp of now:
				continue
			delete {-goldhold::%{_id}%}
		send action bar formatted "<font:fist:hud><gold>%{-goldhud::%{_id}%::0}%" to {_p}

on quit:
	delete {-goldhud::%uuid of player%::*}
	delete {-goldhold::%uuid of player%}
""".replace("@SHIFT@", str(GOLD_SHIFT)).replace("@ADV@", str(GOLD_ADV)).replace("@GAP@", str(GOLD_GAP))


def main():
    check_prices()
    os.makedirs(os.path.dirname(OUT_SK), exist_ok=True)
    with open(OUT_SK, "w", encoding="utf-8") as f:
        f.write(build_sk())
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(build_md())
    n = sum(len(layout(items)) for _, _, _, items in SHOPS)
    print(f"shop.sk: 상점 {len(SHOPS)}곳, 물건 {n}개, 판매 바닐라 {sum(len(r) for _, r in SELL)}종 + 커스텀")


if __name__ == "__main__":
    main()
