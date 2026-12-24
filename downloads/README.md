# 다운로드 모음

지금까지 만든 검·아이템·몹·천국 차원을 한곳에 모았습니다. 아래 세 파일만 받으면 됩니다.

| 파일 | 누가 | 넣는 곳 |
|---|---|---|
| `서버용_전체.zip` | 서버 | 서버 폴더(`plugins` 폴더가 있는 곳)에 그대로 압축 풀기 |
| `플레이어용_통합_리소스팩.zip` | 플레이어 | `.minecraft/resourcepacks/` 에 넣고 켜기 |
| `아이템_지급_명령어.txt` | 관리자 | 게임 안에서 복사해 붙여 넣기 |

## 1. 서버 (`서버용_전체.zip`)

필요한 플러그인: **MythicMobs, BetterModel, Skript (2.17 이상)**. 서버는 Paper 26.3 기준입니다.

1. 서버를 끕니다.
2. `서버용_전체.zip`을 서버 폴더에 풉니다. 이런 구조로 들어갑니다:
   ```
   plugins/BetterModel/models/      몹 모델 (.bbmodel)
   plugins/MythicMobs/Mobs/         몹 설정
   plugins/MythicMobs/Skills/       몹 스킬
   plugins/MythicMobs/RandomSpawns/ 자연 스폰
   plugins/Skript/scripts/          아이템 스킬, 무술, 장갑, 천국문, 천국 블록, 조리 기구, 대장간, 경지, 종족, 신사 의식, 상점·판매·돈, 공허의 군주 의식, 제우스 소환, 커스텀 몹 자연 스폰, 한국어 명령어 따옴표 (.sk)
   plugins/WorldEdit/schematics/    스폰 설계도: 큰 성 spawn_castle_1~4.schem (네 조각을 같은 자리에서 차례로) 또는 한 번에 spawn_castle.schem, 작은 마을 spawn_village.schem (둘 중 하나를 골라 직접 붙여 넣어야 생김)
   world/datapacks/                 이펙트·천국 차원·벚꽃 신사·지옥 신전·차원 유적·자연 스폰 바이옴 태그 데이터팩 (.zip 그대로 둠)
   ```
   기본 월드 폴더 이름이 `world`가 아니면 `world/datapacks/` 안의 파일을 그 월드 폴더의 `datapacks`로 옮기세요.
3. 서버를 켭니다. (천국 차원은 서버를 켤 때 만들어지므로 꼭 껐다 켜야 합니다)
4. `/bettermodel reload` 후 `plugins/BetterModel/build.zip`을 플레이어에게 적용합니다 (몹 모양).
5. `/mm reload` 로 몹을 불러옵니다.

## 2. 플레이어 (`플레이어용_통합_리소스팩.zip`)

검 세트, 매화도, 지팡이 세트, 무술 이펙트, 장갑, 천사의 날개, 몹 전리품, 몹 갑옷, 커스텀 음식, 천국 블록, 엔더 장비, 차원의 조각, 보스 스킬 이펙트, 보스 체력바, 천국문, 신전 석상, 매화 부적, 종족 고르는 화면 리소스팩 19개를 하나로 합친 팩입니다 (파일 2486개).

- 몹 모양은 BetterModel 팩(`build.zip`)에 들어 있으니 **두 팩을 함께** 켜야 합니다. 겹치는 파일이 없어서 순서는 상관없습니다.
- 각 아이템 폴더의 리소스팩을 따로 켜던 사람은 그것들을 끄고 이 팩 하나만 켜면 됩니다.

## 3. 들어 있는 것

### 커스텀 아이템

| 아이템 | 리소스팩 | 데이터팩 (이펙트) | 스크립트 | 자세한 설명 |
|---|---|---|---|---|
| 매화도 (예전 이름 벚꽃 검) | O | O | `cherry_sword.sk` | `custom-items/cherry-blossom-sword/README.md` |
| 검 세트 (목도 · 철 롱소드 · 다이아 레이피어 · 폭군 쌍검 · 티렉스 이빨) | O | O | `swords.sk` | `custom-items/swords/README.md` |
| 지팡이 세트 (견습 · 화염 · 서리 · 뇌전 · 전설 성좌) + 마법 수련 (엘프) | O | O | `staffs.sk` | `custom-items/staffs/README.md` |
| 무술 (주먹 기술) | O | O | `fist.sk` | `custom-items/fist/README.md` |
| 검은 가죽 장갑, 백열 권갑 (한 쌍, 양손) | O | - | `gloves.sk` | `custom-items/gloves/README.md` |
| 천사의 날개 (겉날개) | O | - | - | `custom-items/angel-wings/README.md` |
| 몹 전리품 (갑옷 재료 38종, 몹 19종이 떨굼) | O | - | - | `custom-items/mob-loot/README.md` |
| 몹 갑옷 세트 (7벌, 여러 몹 재료를 섞어 제작, 세트 효과) | O | - | `mob_armor.sk` | `custom-items/mob-armor/README.md` |
| 매화 무사 갑옷 (매화 검령 전리품, 3D 투구와 금 햇살 후광, 고해상도 갑옷, 세트 효과) | O | - | `musha_armor.sk` | `custom-items/musha-armor/README.md` |
| 커스텀 음식 (작물·생선 요리 28가지, 조리 기구 요리 메뉴) | O | - | `cooking_food.sk` | `custom-items/custom-food/README.md` |
| 천국 블록 (천국 섬 건축 블록 12종, 소리 블록 상태 사용) | O | - | `heaven_blocks.sk` | `custom-items/heaven-blocks/README.md` |
| 엔더 장비 (엔더 양날도끼 · 엔더 마법책, 3D 모델과 능력치) | O | - | - | `custom-items/ender-gear/README.md` |
| 차원의 조각 4종 (천상 · 대지 · 업화 · 공허, 유적 상자에서 하나씩) 과 넷을 합친 은하의 조각 | O | - | - | `custom-items/fragments/README.md` |
| 보스 스킬 이펙트 (제우스 · 공허의 군주 · 매화 검령 · 화산 거북 · 티라노사우루스 · 엔더 레비아탄) | O | O | - | `custom-items/boss-fx/README.md` |
| 보스 체력바 (보스 여섯마다 다른 틀) | O | - | - | `custom-items/boss-bars/README.md` |

### 천국 차원

| 내용 | 파일 | 자세한 설명 |
|---|---|---|
| 천국 차원 + 천국문 (발광석 틀 + 물) | `천국_데이터팩.zip`, `heaven.sk`, 천국문 그림은 통합 리소스팩에 | `dimension-heaven/README.md` |

### 구조물

| 내용 | 파일 | 자세한 설명 |
|---|---|---|
| 천상 신전 (+ 수호천사 석상), 하늘 마을 (천국 섬) | `천국_데이터팩.zip`에 들어 있음, 석상 모델은 통합 리소스팩에 | `dimension-heaven/README.md` |
| 벚꽃 신사 (오버월드 벚나무 숲에서만) + 매화 검령 의식 | `벚꽃신사_데이터팩.zip`, `shrine_ritual.sk`, 매화 부적 그림은 통합 리소스팩에 | `structure-cherry-shrine/README.md` |
| 지옥 신전 (네더, 용암 바다 높이) + 문지기 석상 | `지옥신전_데이터팩.zip`, 석상 모델은 통합 리소스팩에 · 찾기 `/minecraft:locate structure hell:temple` | `structure-nether-temple/README.md` |
| **태양 대신전 + 신전 마을**, 조각 넷을 합치고 은하의 조각을 꽂는 은하 제단 (오버월드 평원·해바라기 평원·사바나·사막·목초지·눈 평원) | `차원유적_데이터팩.zip` 에 들어 있음 · 찾기 `/minecraft:locate structure relic:sun_temple` | `structure-sun-temple/README.md` |
| **차원의 조각이 나오는 유적 넷**: 거목 성소 (오버월드) · 업화의 용광로 (네더) · 별의 천문대 (천국) · 공허의 고리 (엔드) | `차원유적_데이터팩.zip` (거목 성소, 공허의 고리), `지옥신전_데이터팩.zip` (용광로), `천국_데이터팩.zip` (천문대) · 찾기 `/minecraft:locate structure relic:elder_tree` / `hell:furnace` / `heaven:observatory` / `relic:void_ring` | `structure-ruins/README.md` |

### 커스텀 몹 (25종)

| 몹 | 소환 명령어 | 비고 |
|---|---|---|
| 코러스 골렘 | `/mm mobs spawn ChorusGolem` |  |
| 철판 화덕 | `/mm mobs spawn CookingGriddle` | 요리 기구 (`cooking_stations.sk`와 함께) |
| 가마솥 | `/mm mobs spawn CookingPot` | 요리 기구 (`cooking_stations.sk`와 함께) |
| 악어 | `/mm mobs spawn Crocodile` |  |
| 독수리 | `/mm mobs spawn Eagle` |  |
| 엔더 레비아탄 | `/mm mobs spawn EnderLeviathan` |  |
| 회색곰 | `/mm mobs spawn Grizzly` |  |
| 매머드 | `/mm mobs spawn Mammoth` |  |
| 범고래 | `/mm mobs spawn Orca` |  |
| 매화 검령 | `/mm mobs spawn PlumWraith` | 벚꽃 신사 보스 (`shrine_ritual.sk`와 함께, 자연 스폰 없음) |
| 방울뱀 | `/mm mobs spawn Rattlesnake` |  |
| 불도롱뇽 | `/mm mobs spawn Salamander` |  |
| 천상의 수호자 | `/mm mobs spawn SeraphGuardian` | 천국 전용 |
| 상어 | `/mm mobs spawn Shark` |  |
| 하늘사자 | `/mm mobs spawn SkyLion` | 천국 전용 |
| 하늘가오리 | `/mm mobs spawn SkyManta` | 천국 전용 |
| 대장장이의 모루 | `/mm mobs spawn SmithAnvil` | 대장간 기구 (`smith_anvil.sk`와 함께) |
| 눈표범 | `/mm mobs spawn SnowLeopard` |  |
| 티라노사우루스 | `/mm mobs spawn TRex` |  |
| 트로오돈 | `/mm mobs spawn Troodon` |  |
| 공허 해파리 | `/mm mobs spawn VoidJelly` |  |
| 공허의 군주 | `/mm mobs spawn VoidSovereign` | 엔드 최종 보스 (`void_sovereign.sk`와 함께, 드래곤 알 의식, 자연 스폰 없음) |
| 공허 추적자 | `/mm mobs spawn VoidStalker` |  |
| 화산 거북 | `/mm mobs spawn VolcanoTortoise` | 네더 보스 |
| 신들의 왕: 제우스 | `/mm mobs spawn Zeus` | 하늘의 최종 보스 (`zeus.sk`와 함께, 태양 대신전 은하 제단 의식, 자연 스폰 없음) |

몹마다 자세한 설명은 `mythicmobs-<이름>/README.md`에 있습니다.

## 4. 아이템 받기

서버에 `give_items.sk`가 들어 있으면 오피가 `/무기`로 목록을 보고 `/무기 <이름> [플레이어]`로 받을 수 있습니다 (이름은 띄어쓰기 없이, 예: `/무기 폭군쌍검`).

Skript 없이 주려면 `아이템_지급_명령어.txt`의 `/give` 명령어를 쓰면 됩니다.

## 5. 쿨타임 표시

스킬이 있는 무기를 들면 핫바 바로 오른쪽에 스킬 칸이 떠서 쿨타임이 보입니다. 플러그인 없이 리소스팩 글꼴로 그리므로 플레이어는 **새 통합 리소스팩**을 받아야 합니다.

## 6. 몹 전리품 (갑옷 재료)

커스텀 몹이 죽으면 그 몹의 재료(주재료 + 낮은 확률로 핵심 재료)를 떨굽니다.
몹 스킬 파일(`Skills/<몹>Loot.yml`)은 서버용 묶음에 들어 있고, 모양은 통합 리소스팩에 있습니다. 목록은 `custom-items/mob-loot/README.md`.

## 7. 몹 갑옷 세트

여러 몹의 재료를 섞어 만드는 갑옷 7벌(사냥꾼, 설원 모피, 심해, 천상, 용암, 폭군, 공허 걸음)입니다. 대장장이 작업대 근처에서 `/갑옷` (목록), `/갑옷 사냥꾼 흉갑` (만들기).
네 부위를 다 입으면 세트 효과가 켜집니다. 오피는 `/갑옷 <세트> 전부 [플레이어]`로 재료 없이 줄 수 있습니다. 자세한 내용은 `custom-items/mob-armor/README.md`.

## 7-1. 장갑

평범한 검은 가죽 장갑입니다 (공격력·특수 능력 없음). 한 쌍(2개)으로 나와 주 손과 보조 손에 하나씩 끼면 양손에 보이고, 주 손에 끼어도 맨손과 같아서 무술 기술이 그대로 나갑니다 (`gloves.sk`).
작업대 근처에서 `/장갑 검은가죽장갑 만들기` (가죽 3, 실 1, 검은색 염료 1). 오피는 `/장갑 검은가죽장갑 줘 [플레이어]`. 자세한 내용은 `custom-items/gloves/README.md`.

**백열 권갑**은 무술용 주먹 무기입니다 (영웅 등급, 한 쌍). 끼어도 맨손과 같아서 무술 기술이 그대로 나가고, 공격력 +4, 무술 기술 피해 +25%, 기술 쿨타임 -15%, 강타 피해 +3이 붙습니다.
작업대 근처에서 `/장갑 백열권갑 만들기` (철 블록 2, 금 주괴 4, 매머드 엄니 2, 회색곰 발톱 2, 폭군의 심장 1). 오피는 `/무기 백열 권갑`.

## 8. 조리 기구 (요리 시스템용)

가마솥(끓이기)과 철판 화덕(볶기·굽기)을 바닥에 설치하는 MythicMobs 가구입니다. 오피가 `/조리기구 가마솥`, `/조리기구 철판`으로 설치 아이템을 받아 바닥에 놓고, 웅크리고 빈손 우클릭으로 회수합니다.
조리 기구를 우클릭하면 요리 메뉴가 열려 작물과 물고기로 커스텀 음식 28가지(가마솥 14, 철판 14)를 만듭니다 (`cooking_food.sk`). 생선 요리(대구탕, 연어 크림수프, 생선 매운탕, 복어 맑은탕, 대구 구이, 연어 스테이크, 생선 꼬치, 생선까스)는 날생선을 씁니다. 목록은 `custom-items/custom-food/README.md`, 조리 기구는 `cooking/README.md`.
오피는 `/무기 음식전부`로 음식을 전부 받을 수 있습니다.

## 8-1. 대장장이의 모루 (갑옷·검·지팡이 제작)

통나무 그루터기 위에 무쇠 모루와 망치가 놓인 MythicMobs 가구입니다. 오피가 `/대장간`으로 설치 아이템을 받아 바닥에 놓고, 웅크리고 빈손 우클릭으로 회수합니다.
모루를 우클릭하면 제작 메뉴가 열려 몹 갑옷 7세트(28부위), 검 4자루(목도, 철 롱소드, 다이아 레이피어, 폭군 쌍검), 지팡이 5개(견습, 화염, 서리, 뇌전, 성좌, **엘프만**)를 만듭니다. 누르면 재료가 빠지고 망치질 애니메이션 뒤에 아이템이 들어옵니다 (`smith_anvil.sk`, `mob_armor.sk`, 지팡이는 `race.sk`도 함께 있어야 함). 재료는 `smithing/README.md`.

## 8-2. 천국 블록 (천국 섬 건축 블록)

구름 블록, 천상 대리석(벽돌·깎은 것·기둥·타일·금테), 하늘 돌(벽돌·타일), 별빛 블록 등 12종입니다. 소리 블록의 상태에 그림을 입힌 진짜 블록이라 많이 깔아도 가볍습니다 (`heaven_blocks.sk`).
**꼭** `config/paper-global.yml`의 `block-updates.disable-noteblock-updates`를 `true`로 켜고 서버를 다시 켜야 합니다 (안 켜면 블록이 다른 블록으로 바뀜). 작업대 근처에서 `/천국블록`으로 만들고, 오피는 `/천국블록 줘 <이름> [개수]`. 자세한 내용은 `custom-items/heaven-blocks/README.md`.

천국 섬에는 이 블록으로 지은 **천상 신전**과 **하늘 마을**이 저절로 생깁니다 (천국 데이터팩에 들어 있음, 새로 만들어지는 청크에만). 찾기: `/locate structure heaven:temple`, `/locate structure heaven:village`. 자세한 내용은 `dimension-heaven/README.md`.

## 9. 경지 (맷집 · 힘 · 기술)

많이 맞으면 **맷집의 경지**(체력 +5칸), 많이 때리면 **힘의 경지**(공격력 +2.5), 스킬을 많이 쓰면 **기술의 경지**(쿨타임 -20%)가 쌓입니다. 중간 단계 없이 끝까지 채워야(5,000 / 10,000 / 1,500회) 도달하고 능력이 생깁니다. `/경지`로 확인합니다 (`realm.sk`). **인간**인 채로 세 경지에 모두 도달하면 **극복의 힘**을 얻어, 체력이 30% 이하일 때 주는 피해가 3배가 됩니다. 자세한 내용은 `realm/README.md`.

## 10. 종족 (인간 · 엘프 · 언데드)

처음 들어오면 종족을 고르는 화면이 뜹니다 (`race.sk`). 한 번 고르면 오피만 `/종족 설정`으로 바꿀 수 있습니다.

| 종족 | 잘 쓰는 것 | 강한 점 | 약한 점 |
|---|---|---|---|
| 인간 | 주먹 (무술) | 무술은 인간만, 맨손·장갑 피해 +2, 경지 1.25배 빨리 | 없음 |
| 엘프 | 지팡이, 활 | 마법 수련(공격 마법 또는 지원 마법 중 골라 익힘, `/마법`)은 엘프만, 지팡이 쿨타임 -25%, 활 피해 +25%, 빠르고 높이 뜀 | 체력 -1칸 |
| 언데드 | 검 | 검 피해 +20%, 검 스킬 쿨타임 -25%, 독·위더·익사 면역, 좀비·스켈레톤이 먼저 안 덤빔 | 낮에 하늘 아래서 투구 없으면 불탐 |

고유 능력: 인간 **투혼** (체력 30% 이하로 떨어지는 공격을 받으면 3초 무적, 치명타도 반 칸으로 버팀, 쿨타임 3분), 엘프 **바람의 가호** (근접 공격·화살 15% 회피), 언데드 **불사** (죽을 만큼 맞으면 체력 절반으로 부활, 쿨타임 10분).

자세한 내용은 `race/README.md`.

## 11. 상점 · 판매 · 돈

돈 단위는 G, 처음 들어오면 100G (`shop.sk`). `/돈`, `/송금 <플레이어> <금액>`, `/돈순위`. 스폰 성(또는 스폰 마을) 가게마다 오피가 `/상점 npc <가게 이름>`으로 상인을 세우면, 상인을 우클릭해 삽니다 (좌클릭 1번, 쉬프트+좌클릭 5번). `/판매`로 판매함을 열어 광물·몹 전리품·농작물·커스텀 몹 전리품·커스텀 음식을 팝니다. 가격표는 `shop/README.md`.

## 다시 만들기

아이템이나 몹을 고친 뒤 `python3 downloads/make_downloads.py`를 실행하면 이 모음이 새로 만들어집니다.

> 모든 파일은 게임 안에서 직접 테스트하지 않았습니다. 문제가 생기면 각 폴더의 README와 함께 알려 주세요.
