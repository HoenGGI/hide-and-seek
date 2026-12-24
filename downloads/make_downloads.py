"""다운로드 모음 만들기: 흩어져 있는 팩·스크립트·몹 파일을 한곳에 묶는다.

python3 downloads/make_downloads.py

  downloads/플레이어용_통합_리소스팩.zip   커스텀 아이템 리소스팩 전부를 하나로 합친 팩
  downloads/서버용_전체.zip               서버 폴더에 그대로 풀면 되는 구조 (plugins/..., world/datapacks/...)
  downloads/아이템_지급_명령어.txt          모든 아이템 /give 명령어와 지급용 Skript 명령어
  downloads/README.md                    무엇이 들어 있고 어디에 넣는지

각 폴더의 팩을 다시 만든 뒤(예: tools/*.py 실행) 이 스크립트를 한 번 더 돌리면 모음도 새로 만들어진다.
"""
import glob
import io
import json
import os
import re
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "downloads")
FIXED_TIME = (2026, 1, 1, 0, 0, 0)       # 내용이 같으면 zip 도 같게 (시간 도장 고정)

# 커스텀 아이템: (폴더, 이름, 리소스팩, 데이터팩, 스크립트)
ITEMS = [
    ("cherry-blossom-sword", "매화도 (예전 이름 벚꽃 검)", "벚꽃검_리소스팩.zip", "벚꽃검_데이터팩.zip", "skript/cherry_sword.sk"),
    ("swords", "검 세트 (목도 · 철 롱소드 · 다이아 레이피어 · 폭군 쌍검 · 티렉스 이빨)",
     "검세트_리소스팩.zip", "검세트_이펙트_데이터팩.zip", "skript/swords.sk"),
    ("staffs", "지팡이 세트 (견습 · 화염 · 서리 · 뇌전 · 전설 성좌) + 마법 수련 (엘프)",
     "지팡이세트_리소스팩.zip", "지팡이세트_이펙트_데이터팩.zip", "skript/staffs.sk"),
    ("fist", "무술 (주먹 기술)", "주먹_리소스팩.zip", "주먹_이펙트_데이터팩.zip", "skript/fist.sk"),
    ("gloves", "검은 가죽 장갑, 백열 권갑 (한 쌍, 양손)", "장갑_리소스팩.zip", None, "skript/gloves.sk"),
    ("angel-wings", "천사의 날개 (겉날개)", "천사날개_리소스팩.zip", None, None),
    ("mob-loot", "몹 전리품 (갑옷 재료 38종, 몹 19종이 떨굼)", "몹전리품_리소스팩.zip", None, None),
    ("mob-armor", "몹 갑옷 세트 (7벌, 여러 몹 재료를 섞어 제작, 세트 효과)", "몹갑옷_리소스팩.zip", None, "skript/mob_armor.sk"),
    ("musha-armor", "매화 무사 갑옷 (매화 검령 전리품, 3D 투구와 금 햇살 후광, 고해상도 갑옷, 세트 효과)",
     "매화무사갑옷_리소스팩.zip", None, "skript/musha_armor.sk"),
    ("custom-food", "커스텀 음식 (작물·생선 요리 28가지, 조리 기구 요리 메뉴)", "커스텀음식_리소스팩.zip", None, "skript/cooking_food.sk"),
    ("heaven-blocks", "천국 블록 (천국 섬 건축 블록 12종, 소리 블록 상태 사용)", "천국블록_리소스팩.zip", None, "skript/heaven_blocks.sk"),
    ("ender-gear", "엔더 장비 (엔더 양날도끼 · 엔더 마법책, 3D 모델과 능력치)", "엔더장비_리소스팩.zip", None, None),
    ("fragments", "차원의 조각 4종 (천상 · 대지 · 업화 · 공허, 유적 상자에서 하나씩) 과 넷을 합친 은하의 조각", "차원의조각_리소스팩.zip", None, None),
    ("boss-fx", "보스 스킬 이펙트 (제우스 · 공허의 군주 · 매화 검령 · 화산 거북 · 티라노사우루스 · 엔더 레비아탄)", "보스이펙트_리소스팩.zip", "보스이펙트_데이터팩.zip", None),
    ("boss-bars", "보스 체력바 (보스 여섯마다 다른 틀)", "보스체력바_리소스팩.zip", None, None),
]


def zinfo(name):
    zi = zipfile.ZipInfo(name, FIXED_TIME)
    zi.compress_type = zipfile.ZIP_DEFLATED
    return zi


def mobs():
    out = []
    for d in sorted(glob.glob(os.path.join(ROOT, "mythicmobs-*"))):
        if not os.path.isdir(os.path.join(d, "MythicMobs")):
            continue
        with open(os.path.join(d, "README.md"), encoding="utf-8") as f:
            title = f.readline().lstrip("# ").strip()
        name = title.split(" 커스텀 몹")[0]
        heaven = "천국 전용" in title
        ymls = sorted(glob.glob(os.path.join(d, "MythicMobs", "*", "*.yml")))
        mob_yml = glob.glob(os.path.join(d, "MythicMobs", "Mobs", "*.yml"))[0]
        with open(mob_yml, encoding="utf-8") as f:
            internal = next(l.split(":")[0] for l in f if re.match(r"^[A-Za-z]", l))
        bb = glob.glob(os.path.join(d, "*.bbmodel"))[0]
        spawns = "".join(open(y, encoding="utf-8").read() for y in ymls if "RandomSpawns" in y)
        note = "천국 전용" if heaven else ("요리 기구 (`cooking_stations.sk`와 함께)" if "요리 기구" in title
                                          else ("대장간 기구 (`smith_anvil.sk`와 함께)" if "대장간 기구" in title
                                                else ("벚꽃 신사 보스 (`shrine_ritual.sk`와 함께, 자연 스폰 없음)" if "신사 보스" in title
                                                      else ("하늘의 최종 보스 (`zeus.sk`와 함께, 태양 대신전 은하 제단 의식, 자연 스폰 없음)" if "하늘의 최종 보스" in title else "엔드 최종 보스 (`void_sovereign.sk`와 함께, 드래곤 알 의식, 자연 스폰 없음)" if "최종 보스" in title
                                                            else ("네더 보스" if "world_nether" in spawns else "")))))
        out.append({"dir": os.path.basename(d), "name": name, "heaven": heaven, "note": note,
                    "id": internal, "bbmodel": bb, "ymls": ymls})
    return out


def merged_pack():
    """아이템 리소스팩을 하나로. 네임스페이스가 모두 달라서 겹치는 파일은 pack.mcmeta 와 기본 글꼴 목록뿐이다 (글꼴은 이어 붙인다)."""
    font, fonts = "assets/minecraft/font/default.json", []
    buf = io.BytesIO()
    seen = {}
    with zipfile.ZipFile(buf, "w") as out:
        out.writestr(zinfo("pack.mcmeta"), json.dumps({"pack": {
            "description": "커스텀 아이템 통합 팩 (검, 지팡이, 무술, 장갑, 천사의 날개, 몹 전리품, 몹 갑옷, 매화 무사 갑옷, 커스텀 음식, 천국 블록, 엔더 장비, 차원의 조각, 보스 스킬 이펙트, 보스 체력바, 천국문, 신전 석상, 매화 부적, 종족 고르는 화면)",
            "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
            "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2) + "\n")
        packs = [(f, os.path.join(ROOT, "custom-items", f, rp)) for f, _, rp, _, _ in ITEMS]
        packs.append(("dimension-heaven", os.path.join(ROOT, "dimension-heaven", "천국_리소스팩.zip")))
        packs.append(("structure-cherry-shrine", os.path.join(ROOT, "structure-cherry-shrine", "벚꽃신사_리소스팩.zip")))
        packs.append(("structure-nether-temple", os.path.join(ROOT, "structure-nether-temple", "지옥신전_리소스팩.zip")))
        packs.append(("race", os.path.join(ROOT, "race", "종족선택창_리소스팩.zip")))
        for folder, path in packs:
            with zipfile.ZipFile(path) as z:
                for n in sorted(z.namelist()):
                    if n.endswith("/") or n == "pack.mcmeta":
                        continue
                    if n == font:
                        fonts += json.loads(z.read(n))["providers"]
                        continue
                    if n in seen:
                        raise SystemExit(f"겹치는 파일: {n} ({seen[n]}, {folder})")
                    seen[n] = folder
                    out.writestr(zinfo(n), z.read(n))
        chars = [c for p in fonts for c in ("".join(p["chars"]) if "chars" in p else p["advances"])]
        if len(chars) != len(set(chars)):
            raise SystemExit("기본 글꼴의 그림 글자가 겹친다")
        out.writestr(zinfo(font), json.dumps({"providers": fonts}, indent=2) + "\n")
        seen[font] = "글꼴"
    return buf.getvalue(), len(seen)


def server_bundle(mob_list):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as out:
        def add(path, arc):
            with open(path, "rb") as f:
                out.writestr(zinfo(arc), f.read())
        for m in mob_list:
            add(m["bbmodel"], "plugins/BetterModel/models/" + os.path.basename(m["bbmodel"]))
            for y in m["ymls"]:
                kind = os.path.basename(os.path.dirname(y))        # Mobs / Skills / RandomSpawns
                add(y, f"plugins/MythicMobs/{kind}/{os.path.basename(y)}")
        for folder, _, _, dp, sk in ITEMS:
            base = os.path.join(ROOT, "custom-items", folder)
            if dp:
                add(os.path.join(base, dp), "world/datapacks/" + dp)
            if sk:
                add(os.path.join(base, sk), "plugins/Skript/scripts/" + os.path.basename(sk))
        add(os.path.join(ROOT, "custom-items", "give", "give_items.sk"), "plugins/Skript/scripts/give_items.sk")
        add(os.path.join(ROOT, "dimension-heaven", "천국_데이터팩.zip"), "world/datapacks/천국_데이터팩.zip")
        add(os.path.join(ROOT, "dimension-heaven", "skript", "heaven.sk"), "plugins/Skript/scripts/heaven.sk")
        add(os.path.join(ROOT, "structure-cherry-shrine", "벚꽃신사_데이터팩.zip"), "world/datapacks/벚꽃신사_데이터팩.zip")
        add(os.path.join(ROOT, "structure-cherry-shrine", "skript", "shrine_ritual.sk"), "plugins/Skript/scripts/shrine_ritual.sk")
        add(os.path.join(ROOT, "structure-nether-temple", "지옥신전_데이터팩.zip"), "world/datapacks/지옥신전_데이터팩.zip")
        add(os.path.join(ROOT, "structure-ruins", "차원유적_데이터팩.zip"), "world/datapacks/차원유적_데이터팩.zip")
        add(os.path.join(ROOT, "cooking", "skript", "cooking_stations.sk"), "plugins/Skript/scripts/cooking_stations.sk")
        add(os.path.join(ROOT, "smithing", "skript", "smith_anvil.sk"), "plugins/Skript/scripts/smith_anvil.sk")
        add(os.path.join(ROOT, "realm", "skript", "realm.sk"), "plugins/Skript/scripts/realm.sk")
        add(os.path.join(ROOT, "race", "skript", "race.sk"), "plugins/Skript/scripts/race.sk")
        add(os.path.join(ROOT, "shop", "skript", "shop.sk"), "plugins/Skript/scripts/shop.sk")
        add(os.path.join(ROOT, "mythicmobs-voidsovereign", "skript", "void_sovereign.sk"), "plugins/Skript/scripts/void_sovereign.sk")
        add(os.path.join(ROOT, "mythicmobs-zeus", "skript", "zeus.sk"), "plugins/Skript/scripts/zeus.sk")
        add(os.path.join(ROOT, "natural-spawns", "skript", "natural_spawns.sk"), "plugins/Skript/scripts/natural_spawns.sk")
        add(os.path.join(ROOT, "korean-commands", "skript", "korean_args.sk"), "plugins/Skript/scripts/korean_args.sk")
        add(os.path.join(ROOT, "natural-spawns", "자연스폰_데이터팩.zip"), "world/datapacks/자연스폰_데이터팩.zip")
        add(os.path.join(ROOT, "spawn-village", "spawn_village.schem"), "plugins/WorldEdit/schematics/spawn_village.schem")
        for n in ("", "_1", "_2", "_3", "_4"):
            add(os.path.join(ROOT, "spawn-castle", f"spawn_castle{n}.schem"), f"plugins/WorldEdit/schematics/spawn_castle{n}.schem")
    return buf.getvalue()


def give_commands():
    lines = ["# 아이템 지급 명령어 모음 (오피 전용, 채팅창이나 콘솔에 붙여 넣기)",
             "# 콘솔에서 쓸 때는 @s 를 플레이어 이름으로 바꾸세요.", "",
             "## 가장 쉬운 방법: /무기 (give_items.sk, Skript)",
             "/무기                      받을 수 있는 아이템 목록",
             "/무기 <이름> [플레이어]    아이템 주기 (이름은 띄어쓰기 없이, 예: /무기 폭군쌍검)",
             "/무기 전부 [플레이어]      무기·장비 전부 한 개씩 (재료 빼고)",
             "/무기 재료전부 [플레이어]  몹 전리품 재료 전부 한 개씩",
             "/무기 조각전부 [플레이어]  차원의 조각 넷 다 한 개씩",
             "# 아래 /give 줄들은 Skript 없이 바닐라로 줄 때 씁니다. 256자보다 긴 줄은 채팅 말고 명령 블록에 넣으세요.", ""]
    for folder, name, _, _, _ in ITEMS:
        with open(os.path.join(ROOT, "custom-items", folder, "README.md"), encoding="utf-8") as f:
            text = f.read()
        gives = [l for l in text.splitlines() if l.startswith("/give ")]
        extra = []
        if folder == "cherry-blossom-sword":
            extra = ["/매화도 <플레이어>    (Skript 명령어, 가장 쉬움. 예전 /벚꽃검 도 됨)",
                     "# 아래 /give 는 256자보다 길어서 채팅 말고 명령 블록에 넣어야 합니다."]
        if folder == "staffs":
            extra = ["# 마법 수련(엘프 전용)은 아이템이 아니라 지팡이 스킬을 써서 수련치를 쌓아 익힙니다.",
                     "# 처음에 공격 마법(딜)과 지원 마법(힐·버프) 중 하나를 고릅니다.",
                     "/마법                  내 길, 수련치, 깨달은 마법 보기",
                     "/마법 선택             길 고르기 (한 번만)",
                     "/마법 전수 <플레이어>   (오피) 모든 마법 깨닫게 하기",
                     "/마법 초기화 <플레이어> (오피) 수련치 0으로, 고른 길도 지움"]
        if folder == "fist":
            extra = ["# 무술은 아이템이 아니라 맨손으로 때려 수련치를 쌓아 익힙니다.",
                     "/무술                  내 수련치와 익힌 기술 보기",
                     "/무술 전수 <플레이어>   (오피) 모든 기술 익히게 하기",
                     "/무술 초기화 <플레이어> (오피) 수련치 0으로"]
        if folder == "boss-fx":
            extra = ["# 아이템이 아니라 보스 기술에 저절로 나오는 이펙트입니다. 이펙트만 보려면 (피해 없음):",
                     "/minecraft:function bossfx:zeus/verdict", "/minecraft:function bossfx:clear    (남은 이펙트 지우기)"]
        if folder == "heaven-blocks":
            extra = ["# 천국 블록은 Skript 로만 줍니다 (/give 로 준 것과는 겹쳐 쌓이지 않음).",
                     "/천국블록                              제작 메뉴 (작업대 근처)",
                     "/천국블록 목록                         블록 목록",
                     "/천국블록 줘 <이름> [개수] [플레이어]    (오피) 바로 주기, 예: /천국블록 줘 천상대리석 64"]
        if not gives and not extra:
            continue
        lines.append(f"## {name}")
        lines += extra + gives + [""]
    return "\n".join(lines)


def readme(mob_list, n_files):
    L = []
    w = L.append
    w("# 다운로드 모음")
    w("")
    w("지금까지 만든 검·아이템·몹·천국 차원을 한곳에 모았습니다. 아래 세 파일만 받으면 됩니다.")
    w("")
    w("| 파일 | 누가 | 넣는 곳 |")
    w("|---|---|---|")
    w("| `서버용_전체.zip` | 서버 | 서버 폴더(`plugins` 폴더가 있는 곳)에 그대로 압축 풀기 |")
    w("| `플레이어용_통합_리소스팩.zip` | 플레이어 | `.minecraft/resourcepacks/` 에 넣고 켜기 |")
    w("| `아이템_지급_명령어.txt` | 관리자 | 게임 안에서 복사해 붙여 넣기 |")
    w("")
    w("## 1. 서버 (`서버용_전체.zip`)")
    w("")
    w("필요한 플러그인: **MythicMobs, BetterModel, Skript (2.17 이상)**. 서버는 Paper 26.3 기준입니다.")
    w("")
    w("1. 서버를 끕니다.")
    w("2. `서버용_전체.zip`을 서버 폴더에 풉니다. 이런 구조로 들어갑니다:")
    w("   ```")
    w("   plugins/BetterModel/models/      몹 모델 (.bbmodel)")
    w("   plugins/MythicMobs/Mobs/         몹 설정")
    w("   plugins/MythicMobs/Skills/       몹 스킬")
    w("   plugins/MythicMobs/RandomSpawns/ 자연 스폰")
    w("   plugins/Skript/scripts/          아이템 스킬, 무술, 장갑, 천국문, 천국 블록, 조리 기구, 대장간, 경지, 종족, 신사 의식, 상점·판매·돈, 공허의 군주 의식, 제우스 소환, 커스텀 몹 자연 스폰, 한국어 명령어 따옴표 (.sk)")
    w("   plugins/WorldEdit/schematics/    스폰 설계도: 큰 성 spawn_castle_1~4.schem (네 조각을 같은 자리에서 차례로) 또는 한 번에 spawn_castle.schem, 작은 마을 spawn_village.schem (둘 중 하나를 골라 직접 붙여 넣어야 생김)")
    w("   world/datapacks/                 이펙트·천국 차원·벚꽃 신사·지옥 신전·차원 유적·자연 스폰 바이옴 태그 데이터팩 (.zip 그대로 둠)")
    w("   ```")
    w("   기본 월드 폴더 이름이 `world`가 아니면 `world/datapacks/` 안의 파일을 그 월드 폴더의 `datapacks`로 옮기세요.")
    w("3. 서버를 켭니다. (천국 차원은 서버를 켤 때 만들어지므로 꼭 껐다 켜야 합니다)")
    w("4. `/bettermodel reload` 후 `plugins/BetterModel/build.zip`을 플레이어에게 적용합니다 (몹 모양).")
    w("5. `/mm reload` 로 몹을 불러옵니다.")
    w("")
    w("## 2. 플레이어 (`플레이어용_통합_리소스팩.zip`)")
    w("")
    w(f"검 세트, 매화도, 지팡이 세트, 무술 이펙트, 장갑, 천사의 날개, 몹 전리품, 몹 갑옷, 커스텀 음식, 천국 블록, 엔더 장비, 차원의 조각, 보스 스킬 이펙트, 보스 체력바, 천국문, 신전 석상, 매화 부적, 종족 고르는 화면 리소스팩 {len(ITEMS) + 4}개를 하나로 합친 팩입니다 (파일 {n_files}개).")
    w("")
    w("- 몹 모양은 BetterModel 팩(`build.zip`)에 들어 있으니 **두 팩을 함께** 켜야 합니다. 겹치는 파일이 없어서 순서는 상관없습니다.")
    w("- 각 아이템 폴더의 리소스팩을 따로 켜던 사람은 그것들을 끄고 이 팩 하나만 켜면 됩니다.")
    w("")
    w("## 3. 들어 있는 것")
    w("")
    w("### 커스텀 아이템")
    w("")
    w("| 아이템 | 리소스팩 | 데이터팩 (이펙트) | 스크립트 | 자세한 설명 |")
    w("|---|---|---|---|---|")
    for folder, name, rp, dp, sk in ITEMS:
        w(f"| {name} | O | {'O' if dp else '-'} | {('`' + os.path.basename(sk) + '`') if sk else '-'} | `custom-items/{folder}/README.md` |")
    w("")
    w("### 천국 차원")
    w("")
    w("| 내용 | 파일 | 자세한 설명 |")
    w("|---|---|---|")
    w("| 천국 차원 + 천국문 (발광석 틀 + 물) | `천국_데이터팩.zip`, `heaven.sk`, 천국문 그림은 통합 리소스팩에 | `dimension-heaven/README.md` |")
    w("")
    w("### 구조물")
    w("")
    w("| 내용 | 파일 | 자세한 설명 |")
    w("|---|---|---|")
    w("| 천상 신전 (+ 수호천사 석상), 하늘 마을 (천국 섬) | `천국_데이터팩.zip`에 들어 있음, 석상 모델은 통합 리소스팩에 | `dimension-heaven/README.md` |")
    w("| 벚꽃 신사 (오버월드 벚나무 숲에서만) + 매화 검령 의식 | `벚꽃신사_데이터팩.zip`, `shrine_ritual.sk`, 매화 부적 그림은 통합 리소스팩에 | `structure-cherry-shrine/README.md` |")
    w("| 지옥 신전 (네더, 용암 바다 높이) + 문지기 석상 | `지옥신전_데이터팩.zip`, 석상 모델은 통합 리소스팩에 · 찾기 `/minecraft:locate structure hell:temple` | `structure-nether-temple/README.md` |")
    w("| **태양 대신전 + 신전 마을**, 조각 넷을 합치고 은하의 조각을 꽂는 은하 제단 (오버월드 평원·해바라기 평원·사바나·사막·목초지·눈 평원) | `차원유적_데이터팩.zip` 에 들어 있음 · 찾기 `/minecraft:locate structure relic:sun_temple` | `structure-sun-temple/README.md` |")
    w("| **차원의 조각이 나오는 유적 넷**: 거목 성소 (오버월드) · 업화의 용광로 (네더) · 별의 천문대 (천국) · 공허의 고리 (엔드) | `차원유적_데이터팩.zip` (거목 성소, 공허의 고리), `지옥신전_데이터팩.zip` (용광로), `천국_데이터팩.zip` (천문대) · 찾기 `/minecraft:locate structure relic:elder_tree` / `hell:furnace` / `heaven:observatory` / `relic:void_ring` | `structure-ruins/README.md` |")
    w("")
    w(f"### 커스텀 몹 ({len(mob_list)}종)")
    w("")
    w("| 몹 | 소환 명령어 | 비고 |")
    w("|---|---|---|")
    for m in mob_list:
        w(f"| {m['name']} | `/mm mobs spawn {m['id']}` | {m['note']} |")
    w("")
    w("몹마다 자세한 설명은 `mythicmobs-<이름>/README.md`에 있습니다.")
    w("")
    w("## 4. 아이템 받기")
    w("")
    w("서버에 `give_items.sk`가 들어 있으면 오피가 `/무기`로 목록을 보고 `/무기 <이름> [플레이어]`로 받을 수 있습니다 (이름은 띄어쓰기 없이, 예: `/무기 폭군쌍검`).")
    w("")
    w("Skript 없이 주려면 `아이템_지급_명령어.txt`의 `/give` 명령어를 쓰면 됩니다.")
    w("")
    w("## 5. 쿨타임 표시")
    w("")
    w("스킬이 있는 무기를 들면 핫바 바로 오른쪽에 스킬 칸이 떠서 쿨타임이 보입니다. 플러그인 없이 리소스팩 글꼴로 그리므로 플레이어는 **새 통합 리소스팩**을 받아야 합니다.")
    w("")
    w("## 6. 몹 전리품 (갑옷 재료)")
    w("")
    w("커스텀 몹이 죽으면 그 몹의 재료(주재료 + 낮은 확률로 핵심 재료)를 떨굽니다.")
    w("몹 스킬 파일(`Skills/<몹>Loot.yml`)은 서버용 묶음에 들어 있고, 모양은 통합 리소스팩에 있습니다. 목록은 `custom-items/mob-loot/README.md`.")
    w("")
    w("## 7. 몹 갑옷 세트")
    w("")
    w("여러 몹의 재료를 섞어 만드는 갑옷 7벌(사냥꾼, 설원 모피, 심해, 천상, 용암, 폭군, 공허 걸음)입니다. "
      "대장장이 작업대 근처에서 `/갑옷` (목록), `/갑옷 사냥꾼 흉갑` (만들기).")
    w("네 부위를 다 입으면 세트 효과가 켜집니다. 오피는 `/갑옷 <세트> 전부 [플레이어]`로 재료 없이 줄 수 있습니다. 자세한 내용은 `custom-items/mob-armor/README.md`.")
    w("")
    w("## 7-1. 장갑")
    w("")
    w("평범한 검은 가죽 장갑입니다 (공격력·특수 능력 없음). 한 쌍(2개)으로 나와 주 손과 보조 손에 하나씩 끼면 양손에 보이고, 주 손에 끼어도 맨손과 같아서 무술 기술이 그대로 나갑니다 (`gloves.sk`).")
    w("작업대 근처에서 `/장갑 검은가죽장갑 만들기` (가죽 3, 실 1, 검은색 염료 1). 오피는 `/장갑 검은가죽장갑 줘 [플레이어]`. 자세한 내용은 `custom-items/gloves/README.md`.")
    w("")
    w("**백열 권갑**은 무술용 주먹 무기입니다 (영웅 등급, 한 쌍). 끼어도 맨손과 같아서 무술 기술이 그대로 나가고, 공격력 +4, 무술 기술 피해 +25%, 기술 쿨타임 -15%, 강타 피해 +3이 붙습니다.")
    w("작업대 근처에서 `/장갑 백열권갑 만들기` (철 블록 2, 금 주괴 4, 매머드 엄니 2, 회색곰 발톱 2, 폭군의 심장 1). 오피는 `/무기 백열 권갑`.")
    w("")
    w("## 8. 조리 기구 (요리 시스템용)")
    w("")
    w("가마솥(끓이기)과 철판 화덕(볶기·굽기)을 바닥에 설치하는 MythicMobs 가구입니다. "
      "오피가 `/조리기구 가마솥`, `/조리기구 철판`으로 설치 아이템을 받아 바닥에 놓고, 웅크리고 빈손 우클릭으로 회수합니다.")
    w("조리 기구를 우클릭하면 요리 메뉴가 열려 작물과 물고기로 커스텀 음식 28가지(가마솥 14, 철판 14)를 만듭니다 (`cooking_food.sk`). "
      "생선 요리(대구탕, 연어 크림수프, 생선 매운탕, 복어 맑은탕, 대구 구이, 연어 스테이크, 생선 꼬치, 생선까스)는 날생선을 씁니다. "
      "목록은 `custom-items/custom-food/README.md`, 조리 기구는 `cooking/README.md`.")
    w("오피는 `/무기 음식전부`로 음식을 전부 받을 수 있습니다.")
    w("")
    w("## 8-1. 대장장이의 모루 (갑옷·검·지팡이 제작)")
    w("")
    w("통나무 그루터기 위에 무쇠 모루와 망치가 놓인 MythicMobs 가구입니다. 오피가 `/대장간`으로 설치 아이템을 받아 바닥에 놓고, 웅크리고 빈손 우클릭으로 회수합니다.")
    w("모루를 우클릭하면 제작 메뉴가 열려 몹 갑옷 7세트(28부위), 검 4자루(목도, 철 롱소드, 다이아 레이피어, 폭군 쌍검), "
      "지팡이 5개(견습, 화염, 서리, 뇌전, 성좌, **엘프만**)를 만듭니다. "
      "누르면 재료가 빠지고 망치질 애니메이션 뒤에 아이템이 들어옵니다 (`smith_anvil.sk`, `mob_armor.sk`, 지팡이는 `race.sk`도 함께 있어야 함). 재료는 `smithing/README.md`.")
    w("")
    w("## 8-2. 천국 블록 (천국 섬 건축 블록)")
    w("")
    w("구름 블록, 천상 대리석(벽돌·깎은 것·기둥·타일·금테), 하늘 돌(벽돌·타일), 별빛 블록 등 12종입니다. "
      "소리 블록의 상태에 그림을 입힌 진짜 블록이라 많이 깔아도 가볍습니다 (`heaven_blocks.sk`).")
    w("**꼭** `config/paper-global.yml`의 `block-updates.disable-noteblock-updates`를 `true`로 켜고 서버를 다시 켜야 합니다 "
      "(안 켜면 블록이 다른 블록으로 바뀜). 작업대 근처에서 `/천국블록`으로 만들고, 오피는 `/천국블록 줘 <이름> [개수]`. "
      "자세한 내용은 `custom-items/heaven-blocks/README.md`.")
    w("")
    w("천국 섬에는 이 블록으로 지은 **천상 신전**과 **하늘 마을**이 저절로 생깁니다 (천국 데이터팩에 들어 있음, 새로 만들어지는 청크에만). "
      "찾기: `/locate structure heaven:temple`, `/locate structure heaven:village`. 자세한 내용은 `dimension-heaven/README.md`.")
    w("")
    w("## 9. 경지 (맷집 · 힘 · 기술)")
    w("")
    w("많이 맞으면 **맷집의 경지**(체력 +5칸), 많이 때리면 **힘의 경지**(공격력 +2.5), 스킬을 많이 쓰면 **기술의 경지**(쿨타임 -20%)가 쌓입니다. "
      "중간 단계 없이 끝까지 채워야(5,000 / 10,000 / 1,500회) 도달하고 능력이 생깁니다. `/경지`로 확인합니다 (`realm.sk`). "
      "**인간**인 채로 세 경지에 모두 도달하면 **극복의 힘**을 얻어, 체력이 30% 이하일 때 주는 피해가 3배가 됩니다. 자세한 내용은 `realm/README.md`.")
    w("")
    w("## 10. 종족 (인간 · 엘프 · 언데드)")
    w("")
    w("처음 들어오면 종족을 고르는 화면이 뜹니다 (`race.sk`). 한 번 고르면 오피만 `/종족 설정`으로 바꿀 수 있습니다.")
    w("")
    w("| 종족 | 잘 쓰는 것 | 강한 점 | 약한 점 |")
    w("|---|---|---|---|")
    w("| 인간 | 주먹 (무술) | 무술은 인간만, 맨손·장갑 피해 +2, 경지 1.25배 빨리 | 없음 |")
    w("| 엘프 | 지팡이, 활 | 마법 수련(공격 마법 또는 지원 마법 중 골라 익힘, `/마법`)은 엘프만, 지팡이 쿨타임 -25%, 활 피해 +25%, 빠르고 높이 뜀 | 체력 -1칸 |")
    w("| 언데드 | 검 | 검 피해 +20%, 검 스킬 쿨타임 -25%, 독·위더·익사 면역, 좀비·스켈레톤이 먼저 안 덤빔 | 낮에 하늘 아래서 투구 없으면 불탐 |")
    w("")
    w("고유 능력: 인간 **투혼** (체력 30% 이하로 떨어지는 공격을 받으면 3초 무적, 치명타도 반 칸으로 버팀, 쿨타임 3분), "
      "엘프 **바람의 가호** (근접 공격·화살 15% 회피), 언데드 **불사** (죽을 만큼 맞으면 체력 절반으로 부활, 쿨타임 10분).")
    w("")
    w("자세한 내용은 `race/README.md`.")
    w("")
    w("## 11. 상점 · 판매 · 돈")
    w("")
    w("돈 단위는 G, 처음 들어오면 100G (`shop.sk`). `/돈`, `/송금 <플레이어> <금액>`, `/돈순위`. "
      "스폰 성(또는 스폰 마을) 가게마다 오피가 `/상점 npc <가게 이름>`으로 상인을 세우면, 상인을 우클릭해 삽니다 (좌클릭 1번, 쉬프트+좌클릭 5번). "
      "`/판매`로 판매함을 열어 광물·몹 전리품·농작물·커스텀 몹 전리품·커스텀 음식을 팝니다. 가격표는 `shop/README.md`.")
    w("")
    w("## 다시 만들기")
    w("")
    w("아이템이나 몹을 고친 뒤 `python3 downloads/make_downloads.py`를 실행하면 이 모음이 새로 만들어집니다.")
    w("")
    w("> 모든 파일은 게임 안에서 직접 테스트하지 않았습니다. 문제가 생기면 각 폴더의 README와 함께 알려 주세요.")
    return "\n".join(L) + "\n"


def write_bytes(name, data):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        with open(p, "rb") as f:
            if f.read() == data:
                return
    with open(p, "wb") as f:
        f.write(data)


def main():
    m = mobs()
    pack, n = merged_pack()
    write_bytes("플레이어용_통합_리소스팩.zip", pack)
    write_bytes("서버용_전체.zip", server_bundle(m))
    write_bytes("아이템_지급_명령어.txt", give_commands().encode("utf-8"))
    write_bytes("README.md", readme(m, n).encode("utf-8"))
    print(f"mobs {len(m)}, pack files {n} -> downloads/")


if __name__ == "__main__":
    main()
