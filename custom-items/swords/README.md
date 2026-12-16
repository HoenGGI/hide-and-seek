# 검 세트 (커스텀 아이템)

![미리보기](preview.png)

등급마다 종류가 다른 검 네 자루입니다. 벚꽃 검과 같은 각진 복셀 스타일로 만들었습니다.
전설 등급은 벚꽃 검 하나이고, 그 아래 네 등급이 이 세트입니다.

| 등급 | 이름 (이름 색) | 모델 ID | 바탕 검 | 모양 |
|---|---|---|---|---|
| 일반 | 목도 (흰색) | `swords:wooden_katana` | 나무 검 | 두툼한 한 덩어리 나무 칼. 살짝 휜 날, 둥근 끝, 작은 쓰바, 손잡이에 삼끈 두 줄 |
| 고급 | 철 롱소드 (초록) | `swords:iron_longsword` | 철 검 | 곧은 양날에 가운데 홈, 길게 뻗은 십자 가드, 붉은 보석을 박은 팔각 폼멜 |
| 희귀 | 다이아 레이피어 (하늘색) | `swords:diamond_rapier` | 다이아몬드 검 | 가늘고 긴 찌르기 날, S자 금 가드, 손등을 감싸는 고리, 날 밑동의 고리 가드 |
| 영웅 | 폭군 쌍검 (보라) | `swords:tyrant_twinblade` | 네더라이트 검 | 양손에 하나씩 드는 짧은 뼈 칼. 송곳니처럼 앞으로 휜 날이 두꺼운 등에서 얇은 날까지 세 단으로 깎여 있고, 등에는 톱니, 양면에는 뼈 마디. 앞뒤로 돋은 등뼈 가드와 갈고리, 도톰하게 감은 끈, 발톱 모양 자루 끝 |
| 전설 | 벚꽃 검 (금색) | `sakura:cherry_blossom_sword` | 다이아몬드 검 | `../cherry-blossom-sword/` |

- 공격력과 내구도는 바탕 검을 그대로 따릅니다. 능력은 벚꽃 검에만 있습니다.
- 마인크래프트 조합법은 없습니다. 아래 명령어로 지급하거나 다른 방법(상점, 보상 등)으로 나눠 주세요.
- 손잡이는 네 자루 모두 같은 자리에 있어서, 손에 쥐는 위치는 같고 길이와 모양만 다릅니다.

## 폭군 쌍검

- 지급 명령어가 **두 자루**를 줍니다. 하나는 오른손(주 손), 하나는 왼손(F키로 보조 손 칸에 옮기기)에 들면 양손에 하나씩 든 모습이 됩니다.
- 왼손에 든 칼은 바닐라 검을 왼손에 든 것처럼 좌우가 뒤집혀 보입니다.
- 마인크래프트는 왼손 무기로 공격하지 않습니다. 왼손 칼은 모양만 보이고, 공격은 오른손 칼로 합니다.
- 재료 아이템 **티렉스 이빨**은 티라노사우루스(`mythicmobs-trex`)가 죽을 때 1개, 30% 확률로 1개를 더 떨굽니다. 쌍검을 이빨과 바꿔 주는 식으로 쓰면 됩니다.

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `검세트_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 검 네 자루와 티렉스 이빨의 모양 |
| `resourcepack/` | | 위 압축 파일의 내용 |
| `<id>.json`, `<id>.png` | (서버에 넣지 않음) | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `trex_fang.png` | (서버에 넣지 않음) | 티렉스 이빨 그림 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 모음 |

모두 `../tools/sword_set.py`로 만듭니다. 모양, 색, 등급을 바꾸려면 스크립트를 고치고 다시 실행하세요.

## 적용 방법

1. `검세트_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다. 벚꽃 검·건틀릿 팩, 서버 팩(BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
2. 예전에 `동양도_데이터팩.zip`이나 `검세트_데이터팩.zip`을 서버 `world/datapacks/`에 넣었다면 지우고 `/reload` 합니다.
3. 티렉스 이빨이 떨어지게 하려면 `mythicmobs-trex/MythicMobs/Mobs/TRex.yml`을 서버에 다시 넣고 `/mm reload` 합니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:wooden_sword[minecraft:item_model="swords:wooden_katana",minecraft:custom_name={text:"목도",color:"white",italic:false},minecraft:lore=[{text:"일반 등급",color:"white",italic:false}]]
/give @s minecraft:iron_sword[minecraft:item_model="swords:iron_longsword",minecraft:custom_name={text:"철 롱소드",color:"green",italic:false},minecraft:lore=[{text:"고급 등급",color:"green",italic:false}]]
/give @s minecraft:diamond_sword[minecraft:item_model="swords:diamond_rapier",minecraft:custom_name={text:"다이아 레이피어",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급",color:"aqua",italic:false}]]
/give @s minecraft:netherite_sword[minecraft:item_model="swords:tyrant_twinblade",minecraft:custom_name={text:"폭군 쌍검",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false}]] 2
/give @s minecraft:debug_stick[minecraft:item_model="swords:trex_fang",minecraft:custom_name={text:"티렉스 이빨",color:"light_purple",italic:false},minecraft:lore=[{text:"티라노사우루스에게서 얻은 거대한 이빨",color:"gray",italic:false},{text:"폭군 쌍검의 재료",color:"gray",italic:false}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64]
```

폭군 쌍검 줄 끝의 `2`가 두 자루를 줍니다. 마지막 줄은 티렉스 이빨입니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다.
- 티렉스 이빨의 바탕 아이템은 `debug_stick`입니다. 서바이벌에서는 구할 수 없는 아이템이라 다른 아이템과 헷갈리지 않습니다. 서바이벌에서 들고 우클릭해도 아무 일이 일어나지 않습니다.
- 레이피어는 날이 가늘고 길어서 인벤토리 칸 안에서 다른 검보다 가늘게 보입니다.
