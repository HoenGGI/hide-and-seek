"""몹 갑옷 세트 정의 (mob_armor.py 와 mob_loot.py 가 같이 쓴다).

세트 하나에 여러 몹의 전리품을 섞어 쓴다. 몹 25종의 재료 50개가 모두 어느 한 세트에 들어간다.
recipe: 부위 -> [(재료 아이디, 개수)]. 재료 아이디는 mob_loot.MOBS 의 main/core 아이디.

모양: pattern(무늬), base(바탕), trim(테두리 장식), accent(문장, 무늬색), deco(투구 장식)
능력: attrs 부위마다 붙는 능력치 [(속성, 값, 연산)], helm 투구에만 더 붙는 능력치, bonus 세트 효과 (네 부위)
"""

ARMOR_SETS = [
    dict(key="hunter", name="사냥꾼", tier=2,
         recipe={"helmet": [("eagle_feather", 3), ("deer_hide", 2)],
                 "chestplate": [("deer_hide", 5), ("snake_shed", 3), ("deer_antler", 1)],
                 "leggings": [("snake_shed", 4), ("troodon_feather", 3), ("snake_fang", 1)],
                 "boots": [("troodon_feather", 3), ("eagle_talon", 1), ("troodon_claw", 1)]},
         pattern="hide", base=(150, 104, 64), trim=(226, 206, 170), accent=(96, 66, 44), deco="antlers",
         attrs=[("movement_speed", 0.02, "add_multiplied_base"), ("safe_fall_distance", 0.5, "add_value")],
         bonus=["speed1", "jump1", "venom"],
         flavor="숲과 들판의 사냥감을 엮어 만든 가벼운 갑옷"),
    dict(key="tundra", name="설원 모피", tier=3,
         recipe={"helmet": [("snowleopard_fur", 4), ("snowleopard_fang", 1)],
                 "chestplate": [("grizzly_fur", 4), ("mammoth_fur", 4), ("mammoth_tusk", 1)],
                 "leggings": [("bison_hide", 4), ("moose_hide", 3), ("bison_horn", 1)],
                 "boots": [("moose_hide", 3), ("grizzly_claw", 1), ("moose_antler", 1)]},
         pattern="fur_silver", base=(176, 170, 160), trim=(92, 70, 52), accent=(236, 236, 240), deco="horns",
         attrs=[("knockback_resistance", 0.05, "add_value"), ("attack_damage", 0.25, "add_value")],
         bonus=["cold", "sprint_strength", "rage"],
         flavor="눈보라 속 맹수들의 털가죽을 겹겹이 댔다"),
    dict(key="abyss", name="심해", tier=4,
         recipe={"helmet": [("sealion_hide", 3), ("shark_skin", 2), ("sealion_whisker", 1)],
                 "chestplate": [("orca_hide", 4), ("baleen_plate", 3), ("abyss_pearl", 1)],
                 "leggings": [("croc_scale", 4), ("shark_skin", 3), ("croc_osteoderm", 1)],
                 "boots": [("sealion_hide", 3), ("orca_fin", 1), ("shark_tooth", 1)]},
         pattern="shark", base=(56, 78, 108), trim=(220, 228, 236), accent=(120, 176, 214), deco="fin",
         attrs=[("water_movement_efficiency", 0.2, "add_value")], helm=[("oxygen_bonus", 2.0, "add_value")],
         bonus=["water_breath", "water_strength2", "water_resist2"],
         flavor="바다의 사냥꾼들이 깊은 물의 압력을 막아 준다"),
    dict(key="celestial", name="천상", tier=4,
         recipe={"helmet": [("skylion_mane", 3), ("halo_shard", 1)],
                 "chestplate": [("seraph_feather", 5), ("skylion_heart", 1), ("cloud_crystal", 1)],
                 "leggings": [("skymanta_membrane", 4), ("seraph_feather", 2)],
                 "boots": [("skymanta_membrane", 3), ("cloud_crystal", 1)]},
         pattern="feather", base=(238, 238, 232), trim=(240, 198, 80), accent=(150, 200, 236), deco="halo",
         attrs=[("fall_damage_multiplier", -0.2, "add_value"), ("max_health", 1.0, "add_value")],
         bonus=["glide", "regen", "jump1"],
         flavor="천국의 바람이 깃든 갑옷"),
    dict(key="magma", name="용암", tier=5, fireproof=True,
         recipe={"helmet": [("volcano_shell", 3), ("salamander_slime", 3)],
                 "chestplate": [("volcano_shell", 5), ("magma_core", 1), ("salamander_gland", 1)],
                 "leggings": [("volcano_shell", 4), ("salamander_slime", 4)],
                 "boots": [("salamander_slime", 4), ("salamander_gland", 1)]},
         pattern="void", base=(64, 62, 68), trim=(30, 26, 34), accent=(255, 130, 30), deco="spikes",
         attrs=[("burning_time", -0.25, "add_value"), ("knockback_resistance", 0.05, "add_value")],
         bonus=["fireres", "resist1"],
         flavor="용암 속에서도 식지 않는 껍질"),
    dict(key="tyrant", name="폭군", tier=5,
         recipe={"helmet": [("trex_scale", 3), ("elephant_tusk", 1)],
                 "chestplate": [("leviathan_scale", 4), ("trex_scale", 3), ("trex_heart", 1)],
                 "leggings": [("elephant_hide", 4), ("leviathan_scale", 3)],
                 "boots": [("elephant_hide", 3), ("void_core", 1)]},
         pattern="ridge", base=(74, 50, 92), trim=(232, 224, 198), accent=(220, 150, 255), deco="tusks",
         attrs=[("attack_damage", 0.75, "add_value"), ("max_health", 1.0, "add_value")],
         bonus=["strength1", "resist1", "rage"],
         flavor="땅과 공허의 거수들을 꺾은 자의 갑옷"),
    dict(key="voidwalker", name="공허 걸음", tier=4,
         recipe={"helmet": [("stalker_hide", 3), ("phase_fang", 1)],
                 "chestplate": [("purpur_plate", 4), ("stalker_hide", 3), ("chorus_heart", 1)],
                 "leggings": [("purpur_plate", 3), ("jelly_membrane", 3)],
                 "boots": [("jelly_membrane", 3), ("jelly_crystal", 1)]},
         pattern="void", base=(150, 106, 164), trim=(58, 40, 80), accent=(232, 228, 170), deco="crest",
         attrs=[("safe_fall_distance", 1.0, "add_value"), ("movement_speed", 0.02, "add_multiplied_base")],
         bonus=["nolevi", "glide", "speed1"],
         flavor="엔드 섬 사이를 건너는 자의 가벼운 갑옷"),
]

PIECE_NAMES = {"helmet": "투구", "chestplate": "흉갑", "leggings": "각반", "boots": "부츠"}


def uses(material_id):
    """재료 아이디 -> [(세트 이름, [(부위 이름, 개수)])]"""
    out = []
    for s in ARMOR_SETS:
        parts = [(PIECE_NAMES[p], n) for p, need in s["recipe"].items() for mid, n in need if mid == material_id]
        if parts:
            out.append((s["name"], parts))
    return out
