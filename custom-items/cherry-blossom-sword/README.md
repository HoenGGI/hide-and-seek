# 벚꽃 검 (커스텀 아이템 모델)

![미리보기](preview.png)

분홍 칼날에 꽃잎 무늬, 다섯 장 벚꽃 모양 코등이, 분홍 끈을 감은 벚나무 손잡이, 손잡이 끝 꽃 장식.
바닐라 검 그림과 같은 자리에 놓인 입체 모델이라 손에 쥐는 모습은 바닐라 검과 똑같습니다.

## 들어 있는 것

| 파일 | 설명 |
|---|---|
| `벚꽃검_리소스팩.zip` | 리소스팩. 플레이어가 적용해야 모양이 보입니다 |
| `resourcepack/` | 위 압축 파일의 내용 (`assets/sakura/...`) |
| `cherry_blossom_sword.json`, `.png` | Blockbench로 열어 보거나 고칠 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 |

모델은 `../tools/cherry_sword.py`로 만듭니다. 색이나 모양을 바꾸려면 스크립트를 고치고 다시 실행하세요.

## 적용 방법

BetterModel이 만드는 서버 리소스팩(`build.zip`)에는 다른 팩을 합치는 설정이 없습니다.
그래서 가장 쉬운 방법은 **각 플레이어가 이 팩을 직접 켜는 것**입니다. 서버 팩과 겹치는 파일이 없어서 둘 다 함께 작동합니다.

1. `벚꽃검_리소스팩.zip`을 마인크래프트 `resourcepacks` 폴더에 넣습니다. (게임 옵션 → 리소스 팩 → "팩 폴더 열기")
2. 리소스 팩 화면에서 켭니다. "다른 버전용"이라는 경고가 나와도 켜면 됩니다.
3. 서버에 접속하면 서버 팩(BetterModel)과 함께 적용됩니다.

> 이 팩이 없는 플레이어에게는 검이 보라·검정 체크무늬(모델 없음)로 보입니다.

## 아이템 받기

서버 버전(1.21.5 이상, 26.x 포함) 명령어입니다. 오피 권한이 필요합니다.

```
/give @s minecraft:diamond_sword[minecraft:item_model="sakura:cherry_blossom_sword",minecraft:custom_name={text:"벚꽃 검",color:"#FF9EC4",italic:false},minecraft:lore=[{text:"봄바람에 흩날리는 꽃잎처럼 가볍다",color:"gray",italic:false}]]
```

- 바탕 아이템은 다이아몬드 검이라 공격력, 내구도, 인챈트는 다이아몬드 검과 같습니다. `diamond_sword`를 `netherite_sword` 등으로 바꿀 수 있습니다.
- 핵심은 `item_model="sakura:cherry_blossom_sword"`입니다. 어떤 아이템이든 이 값을 붙이면 벚꽃 검 모양이 됩니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 리소스팩은 1.21.4 이상용 형식(`assets/sakura/items/...` 아이템 정의)입니다.
