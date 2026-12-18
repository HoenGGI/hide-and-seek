# 눈표범 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `snowleopard.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 11개 포함 |
| `MythicMobs/Mobs/SnowLeopard.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/SnowLeopardSkills.yml` | `plugins/MythicMobs/Skills/` | 살금살금, 덮치기, 하악, 쉬기 |
| `MythicMobs/RandomSpawns/SnowLeopardSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/SnowLeopardLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (눈표범 모피, 눈표범 송곳니). 모양은 `custom-items/mob-loot` 리소스팩 |
| `snowleopard.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/snowleopard.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn SnowLeopard`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 연회색·흰 털에 짙은 고리 무늬(로제트), 굵고 긴 털꼬리, 작은 둥근 귀.
- 꼬리는 세 마디라서 걸을 때와 쉴 때 부드럽게 휘어집니다.
- 크기: 길이 약 3블록(꼬리 포함), 높이 약 1.2블록
- 히트박스: 몸통, 머리 두 개
- 뼈: `root`, `body`, `hi_head`, `jaw`, `leg_fl/fr/bl/br`, `tail1~3`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 꼬리를 살랑, 고개 갸웃 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 부드럽게 걷기 | 움직일 때 (자동) |
| `run` | 반복 | 몸을 쭉 펴며 달리기 | - |
| `stalk` | 반복 | 몸을 낮추고 살금살금 | 살금살금 |
| `attack` | 한 번 | 앞발로 할퀴고 물기 | 근접 공격 |
| `pounce` | 한 번 | 웅크렸다 높이 뛰어 덮치기 (0.6초 착지) | 덮치기 |
| `snarl` | 한 번 | 귀를 젖히고 이빨을 드러냄 | 하악 |
| `rest` | 한 번 | 엎드려 꼬리를 감고 쉬기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 기지개 켜기 | 소환될 때 |
| `death` | 자세 유지 | 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 플레이어를 보면 쫓아오는 적대 몹입니다. 체력 45, 공격력 7. 16칸보다 멀면 쫓아오지 않습니다.
- **살금살금**: 6~16칸 떨어진 상대에게 몸을 낮추고 2초 동안 천천히 다가간 뒤 바로 덮칩니다.
- **덮치기**: 3~9칸 떨어진 상대에게 높이 뛰어 덮쳐 피해 9, 구속 II
- **하악**: 맞을 때 30% 확률로 이빨을 드러내며 하악
- **쉬기**: 주변에 상대가 없으면 가끔 엎드려 쉽니다.
- 생선을 줘도 길들여지거나 새끼를 낳지 않습니다.
- 떨어뜨리는 것: 토끼 가죽 1~3, 가죽(60%)

## 자연 스폰

- 눈 덮인 비탈, 들쭉날쭉한 산꼭대기, 얼어붙은 산꼭대기, 숲 언덕(grove)의 하늘이 보이는 땅 위 (확률 10%). 주변 96칸에 2마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
