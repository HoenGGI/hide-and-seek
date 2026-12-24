# 커스텀 아이템

| 아이템 | 폴더 | 아이템 모델 ID |
|---|---|---|
| 매화도 (전설, 예전 이름 벚꽃 검) | `cherry-blossom-sword/` | `sakura:cherry_blossom_sword` |
| 검 세트 (일반 목도 · 고급 철 롱소드 · 희귀 다이아 레이피어 · 영웅 폭군 쌍검) | `swords/` | `swords:wooden_katana` 등 |
| 무술 (맨손 주먹 기술, 하얀 오라) | `fist/` | (아이템 없음, 몸에 익히는 기술) |
| 검은 가죽 장갑 (평범한 장갑 한 쌍, 양손에 낌, 끼어도 무술 기술이 그대로 나감, `/장갑`으로 제작) | `gloves/` | `gloves:leather_glove` |
| 백열 권갑 (영웅 주먹 무기 한 쌍: 공격력 +4, 무술 기술 피해 +25%, 쿨타임 -15%, `/장갑`으로 제작) | `gloves/` | `gloves:white_gauntlet` |
| 지팡이 세트 (일반 견습 · 고급 화염 · 희귀 서리 · 영웅 뇌전 · 전설 성좌) | `staffs/` | `staffs:apprentice_staff` 등 |
| 천사의 날개 (천국 느낌 겉날개) | `angel-wings/` | `heaven:angel_wings` |
| 몹 전리품 (갑옷 재료 38종, 커스텀 몹 19종이 떨굼) | `mob-loot/` | `loot:grizzly_fur` 등 |
| 몹 갑옷 세트 (7벌, 여러 몹 재료를 섞어 `/갑옷`으로 제작, 세트 효과) | `mob-armor/` | `mobarmor:hunter_helmet` 등, 입은 모습 `mobarmor:hunter` |
| 매화 무사 갑옷 (매화 검령 전리품, 3D 투구 + 금 햇살 후광, 256x128 갑옷 그림, 세트 효과) | `musha-armor/` | `musha:helmet` 등, 입은 모습 `musha:musha` |
| 커스텀 음식 (작물·생선 요리 28가지, 조리 기구 우클릭 → 요리 메뉴) | `custom-food/` | `food:potato_soup` 등 |
| 천국 블록 (천국 섬 건축 블록 12종, 소리 블록 상태) | `heaven-blocks/` | `heavenblocks:marble` 등 |
| 엔더 장비 (엔더 양날도끼 · 엔더 마법책, 3D 모델 + 능력치만) | `ender-gear/` | `ender:ender_double_axe`, `ender:ender_spellbook` |
| 차원의 조각 4종 (유적 상자에서 하나씩), 넷을 합친 은하의 조각 | `fragments/` | `fragment:heaven`, `fragment:earth`, `fragment:nether`, `fragment:end`, `fragment:galaxy` |
| 보스 스킬 이펙트 (아이템 아님, 보스 여섯의 기술에 나오는 그림 이펙트) | `boss-fx/` | `bossfx:*` |
| 보스 체력바 (아이템 아님, 보스 여섯마다 다른 틀) | `boss-bars/` | 기본 글꼴 U+E910~E91C |


## 아이템 받기: `/무기` (Skript)

`give/give_items.sk`를 서버 `plugins/Skript/scripts/`에 넣고 `/sk reload give_items` 하면 (오피만):

```
/무기                      받을 수 있는 아이템 목록
/무기 <이름> [플레이어]    아이템 주기 (플레이어를 안 쓰면 나에게)
/무기 전부 [플레이어]      무기·장비 전부 한 개씩 (재료 빼고)
/무기 재료전부 [플레이어]  몹 전리품 재료 전부 한 개씩
```

이름은 **띄어쓰기 없이** 씁니다: 매화도, 목도, 철롱소드, 다이아레이피어, 폭군쌍검, 티렉스이빨,
견습지팡이, 화염지팡이, 서리지팡이, 뇌전지팡이, 성좌지팡이, 검은가죽장갑, 백열권갑, 천사의날개, 그리고 몹 전리품 재료(예: 회색곰털가죽). (`/weapon`, `/커스텀아이템`도 같은 명령어)
무술은 아이템이 아니라서 `/무술 전수 <플레이어>`로 줍니다.

## 쿨타임 표시 (핫바 오른쪽 스킬 칸)

스킬이 있는 무기(매화도, 다이아 레이피어, 폭군 쌍검, 지팡이 다섯 개, 무술)를 들면 핫바 바로 오른쪽에 스킬 칸이 뜨고 쿨타임이 줄어드는 게 보입니다.
스킬 이름이나 쿨타임 글자를 핫바 위에 띄우던 것은 없앴습니다. 플러그인 없이 리소스팩 글꼴로 그리므로 **새 리소스팩**이 필요합니다.

![스킬 칸 그림](hud_preview_all.png)

모델 생성 스크립트는 `tools/`에 있습니다. Python 3과 Pillow가 필요합니다.

```bash
python3 custom-items/tools/cherry_sword.py   # 검 모델 -> custom-items/cherry-blossom-sword/
python3 custom-items/tools/sakura_fx.py      # 스킬 이펙트 + 데이터팩 (꼭 cherry_sword.py 다음에 실행)
python3 custom-items/tools/gloves.py         # 검은 가죽 장갑, 백열 권갑 (오른손·왼손 모델 + /장갑 스크립트) -> custom-items/gloves/
python3 custom-items/tools/sword_set.py      # 검 세트 -> custom-items/swords/
python3 custom-items/tools/swords_fx.py      # 검 세트 스킬 이펙트 + 데이터팩 (꼭 sword_set.py 다음에 실행)
python3 custom-items/tools/fist_fx.py        # 무술(주먹) 기술 이펙트 + 리소스팩 + 데이터팩 -> custom-items/fist/
python3 custom-items/tools/staffs_fx.py      # 지팡이 세트 모델 + 마법 이펙트 + 데이터팩 -> custom-items/staffs/ (staff_set.py 도 같이 실행됨)
python3 custom-items/tools/angel_wings.py    # 천사의 날개 (겉날개 텍스처 + 아이콘 + 리소스팩) -> custom-items/angel-wings/
python3 custom-items/tools/hud.py           # 핫바 오른쪽 스킬 칸(쿨타임) 글꼴 -> 네 리소스팩에 넣고 다시 압축 (각 *_fx.py 도 자동으로 부름)
python3 custom-items/tools/mob_loot.py      # 몹 전리품(갑옷 재료) 텍스처 + 리소스팩 + 몹 드롭 스킬 -> custom-items/mob-loot/, mythicmobs-*/
python3 custom-items/tools/musha_armor.py  # 매화 무사 갑옷 (3D 투구 모델, 후광, 입은 모습, musha_armor.sk, 보스 전리품 스킬 PlumWraithLoot.yml) -> custom-items/musha-armor/
python3 custom-items/tools/mob_armor.py     # 몹 갑옷 세트 아이콘 + 입은 모습 + 리소스팩 + mob_armor.sk -> custom-items/mob-armor/ (세트와 레시피는 armor_recipes.py)
python3 custom-items/tools/foods.py         # 커스텀 음식 텍스처 + 리소스팩 + 요리 메뉴 cooking_food.sk -> custom-items/custom-food/
python3 custom-items/tools/heaven_blocks.py # 천국 블록 텍스처 + 리소스팩 + heaven_blocks.sk -> custom-items/heaven-blocks/
python3 custom-items/tools/ender_gear.py    # 엔더 양날도끼 · 엔더 마법책 3D 모델 + 리소스팩 + give 줄 -> custom-items/ender-gear/
python3 custom-items/tools/fragments.py     # 차원의 조각 4종 모델 + 리소스팩 + README -> custom-items/fragments/
python3 custom-items/tools/make_give.py     # 아이템 지급 명령어 스크립트 -> custom-items/give/give_items.sk (README 의 /give 줄로 만듦)
```
