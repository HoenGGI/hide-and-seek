# 검 세트 (커스텀 아이템)

![미리보기](preview.png)

등급마다 종류가 다른 검 네 자루입니다. 벚꽃 검과 같은 각진 복셀 스타일로 만들었습니다.
전설 등급은 벚꽃 검 하나이고, 그 아래 네 등급이 이 세트입니다.

| 등급 | 이름 (이름 색) | 모델 ID | 바탕 검 | 재료 | 모양 |
|---|---|---|---|---|---|
| 일반 | 나무 몽둥이검 (흰색) | `swords:wooden_club` | 나무 검 | 판자 2 + 막대기 | 위로 갈수록 굵어지는 투박한 나무 날, 양옆과 앞뒤에 박힌 쇠못, 가죽 끈 손잡이 |
| 고급 | 철 롱소드 (초록) | `swords:iron_longsword` | 철 검 | 철괴 2 + 막대기 | 곧은 양날에 가운데 홈, 길게 뻗은 십자 가드, 붉은 보석을 박은 팔각 폼멜 |
| 희귀 | 다이아 레이피어 (하늘색) | `swords:diamond_rapier` | 다이아몬드 검 | 다이아몬드 2 + 막대기 | 가늘고 긴 찌르기 날, S자 금 가드, 손등을 감싸는 고리, 날 밑동의 고리 가드 |
| 영웅 | 폭군 대검 (보라) | `swords:tyrant_greatsword` | 네더라이트 검 | **티렉스 이빨** 2 + 뼈 | 티렉스 턱뼈로 만든 거대한 검. 날 쪽에 송곳니가 줄지어 박혀 있고, 등뼈 마디 가드에 가시 |
| 전설 | 벚꽃 검 (금색) | `sakura:cherry_blossom_sword` | 다이아몬드 검 | (조합 없음) | `../cherry-blossom-sword/` |

- 공격력과 내구도는 바탕 검을 그대로 따릅니다. 능력은 벚꽃 검에만 있습니다.
- 희귀 등급까지는 바닐라 재료만 씁니다. 영웅 등급만 커스텀 몹 사냥이 필요합니다.
- **티렉스 이빨**은 티라노사우루스(`mythicmobs-trex`)가 죽을 때 1개, 30% 확률로 1개를 더 떨굽니다.
- 손잡이는 네 자루 모두 같은 자리에 있어서, 손에 쥐는 위치는 같고 길이와 모양만 다릅니다.

## 조합법

작업대에 대각선으로 놓습니다. 바닐라 검은 세로 모양이라 겹치지 않습니다. 좌우를 뒤집어 놓아도 됩니다.

```
[  ] [  ] [재료]
[  ] [재료] [  ]
[손잡이] [  ] [  ]
```

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `검세트_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 검 네 자루와 티렉스 이빨의 모양 |
| `검세트_데이터팩.zip` | 서버 `world/datapacks/` | 조합법 네 개 |
| `resourcepack/`, `datapack/` | | 위 압축 파일의 내용 |
| `<id>.json`, `<id>.png` | (서버에 넣지 않음) | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `trex_fang.png` | (서버에 넣지 않음) | 티렉스 이빨 그림 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 모음 |

모두 `../tools/sword_set.py`로 만듭니다. 모양, 색, 등급, 재료를 바꾸려면 스크립트를 고치고 다시 실행하세요.

## 적용 방법

1. `검세트_데이터팩.zip`을 서버의 `world/datapacks/`에 넣고 `/reload` 합니다. 예전 `동양도_데이터팩.zip`을 넣었다면 지웁니다.
2. `검세트_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다. 예전 `동양도_리소스팩.zip`은 빼도 됩니다. 벚꽃 검·건틀릿 팩, 서버 팩(BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
3. 티렉스 이빨이 떨어지게 하려면 `mythicmobs-trex/MythicMobs/Mobs/TRex.yml`을 서버에 다시 넣고 `/mm reload` 합니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:wooden_sword[minecraft:item_model="swords:wooden_club",minecraft:custom_name={text:"나무 몽둥이검",color:"white",italic:false},minecraft:lore=[{text:"일반 등급",color:"white",italic:false}]]
/give @s minecraft:iron_sword[minecraft:item_model="swords:iron_longsword",minecraft:custom_name={text:"철 롱소드",color:"green",italic:false},minecraft:lore=[{text:"고급 등급",color:"green",italic:false}]]
/give @s minecraft:diamond_sword[minecraft:item_model="swords:diamond_rapier",minecraft:custom_name={text:"다이아 레이피어",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급",color:"aqua",italic:false}]]
/give @s minecraft:netherite_sword[minecraft:item_model="swords:tyrant_greatsword",minecraft:custom_name={text:"폭군 대검",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false}]]
/give @s minecraft:debug_stick[minecraft:item_model="swords:trex_fang",minecraft:custom_name={text:"티렉스 이빨",color:"light_purple",italic:false},minecraft:lore=[{text:"티라노사우루스에게서 얻은 거대한 이빨",color:"gray",italic:false},{text:"폭군 대검의 재료",color:"gray",italic:false}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64]
```

마지막 줄은 티렉스 이빨입니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다.
- 티렉스 이빨의 바탕 아이템은 `debug_stick`입니다. 서바이벌에서는 구할 수 없는 아이템이라, 조합법이 평범한 아이템을 이빨로 착각하지 않습니다. 서바이벌에서 들고 우클릭해도 아무 일이 일어나지 않습니다.
- 조합법은 레시피 북에 자동으로 뜨지 않을 수 있지만, 모양대로 놓으면 만들어집니다.
- 레이피어는 날이 가늘고 길어서 인벤토리 칸 안에서 다른 검보다 가늘게 보입니다.
