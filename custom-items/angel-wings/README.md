# 천사의 날개 (천국 느낌 겉날개)

![미리보기](preview.png)

흰 깃털에 금테를 두른 천사 날개 모양의 겉날개입니다. 바닐라 겉날개와 똑같이 날 수 있고, 모양만 바뀝니다.

- 어깨선과 바깥 가장자리에 금테, 위쪽은 작은 덮깃, 그 아래 큰 덮깃, 아래로 긴 칼깃이 겹쳐 내려갑니다.
- 칼깃 끝은 뾰족하게 갈라지고(빈칸이라 실제로 뚫려 보임) 은은한 금빛으로 물들며 끝에 가는 금선이 있습니다.
- 텍스처는 바닐라의 4배 해상도(256x128)라 깃털 선이 매끈합니다.
- 날개는 깃털 한 장처럼 얇게 보이도록 상자의 옆면을 비웠습니다.
- 인벤토리 아이콘도 금테 두른 흰 날개이고, 내구도가 다하면 금이 간 회색 날개로 바뀝니다.

| 항목 | 값 |
|---|---|
| 바탕 아이템 | 겉날개 (`minecraft:elytra`) |
| 아이템 모델 ID | `heaven:angel_wings` |
| 장비 모양 ID | `heaven:angel_wings` |
| 이름 | 천사의 날개 (금색, 영웅 등급) |

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `천사날개_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 날개 모양과 아이콘 |
| `resourcepack/` | | 위 압축 파일의 내용 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 |
| `angel_wings.png`, `icon.png`, `preview.png` | (서버에 넣지 않음) | 텍스처, 아이콘 확대본, 미리보기 |

`python3 custom-items/tools/angel_wings.py`로 전부 다시 만들 수 있습니다 (Python 3, Pillow).

## 적용 방법

1. `천사날개_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다.
   다른 팩(벚꽃 검, 검 세트, 지팡이, 무술, 건틀릿, BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
2. 서버가 BetterModel 팩 하나만 배포한다면, 압축 파일 안의 `assets/heaven` 폴더를 배포하는 팩의 `assets` 안에 같이 넣으면 됩니다.
3. 데이터팩이나 스크립트는 필요 없습니다. 아이템을 받으면 바로 날개 모양으로 보입니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:elytra[minecraft:item_model="heaven:angel_wings",minecraft:equippable={slot:"chest",asset_id:"heaven:angel_wings",equip_sound:"minecraft:item.armor.equip_elytra",damage_on_hurt:false},minecraft:item_name={text:"천사의 날개",color:"gold",italic:false},minecraft:lore=[{text:"천국의 빛을 머금은 흰 깃털 날개",color:"gray",italic:false}],minecraft:rarity="epic"]
```

- `item_model`은 인벤토리 아이콘, `equippable`의 `asset_id`는 등에 달린 날개 모양을 정합니다. 둘 다 있어야 합니다.
- 바탕이 겉날개라서 활공, 내구도, 팬텀 막 수리, 내구성·수선 마법부여가 그대로 됩니다.
- 그냥 겉날개에 이름만 바꿔서는 이 모양이 되지 않습니다. 위 명령어(또는 같은 구성 요소를 넣는 상점·보상)로 나눠 주세요.

## 참고

- 바닐라 겉날개 모델을 그대로 쓰고 텍스처만 바꾼 것이라 날개를 펴고 접는 움직임은 바닐라와 같습니다.
- 망토가 있는 플레이어도 망토 그림으로 바뀌지 않고 항상 천사 날개로 보입니다.
- 미리보기는 바닐라 겉날개 상자 모양과 텍스처 배치를 그대로 따라 렌더링한 그림입니다. 게임에서 직접 확인한 화면은 아닙니다.
