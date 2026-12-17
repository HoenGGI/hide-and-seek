# 말코손바닥사슴(무스) 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `moose.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 11개 포함 |
| `MythicMobs/Mobs/Moose.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/MooseSkills.yml` | `plugins/MythicMobs/Skills/` | 뿔 들이받기, 앞발 차기, 돌진, 위협, 풀 뜯기, 울기 |
| `MythicMobs/RandomSpawns/MooseSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/MooseLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (말코손바닥사슴 가죽, 손바닥 뿔). 모양은 `custom-items/mob-loot` 리소스팩 |
| `moose.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/moose.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Moose`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 짙은 갈색 몸, 밝은 회갈색 긴 다리, 어깨 혹, 늘어진 큰 코, 목 아래 턱살(벨), 손바닥처럼 넓적한 뿔과 가장자리 가지.
- 앞다리가 몸통에 붙어 있어서 뒷다리로 일어서며 앞발로 찰 수 있습니다.
- 크기: 길이 약 2.8블록, 높이 약 2.5블록(뿔 포함), 뿔 너비 약 2블록
- 히트박스: 몸통, 머리(뿔 포함) 두 개
- 뼈: `root`, `body`(엉덩이 축), `neck`, `hi_head`, `antler_l/r`, `palm_l/r`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 우물우물, 고개 갸웃, 꼬리 까딱 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 긴 다리로 성큼성큼 | 움직일 때 (자동) |
| `run` | 반복 | 고개를 내밀고 달리기 | 돌진 |
| `attack` | 한 번 | 고개를 숙여 0.5초에 뿔로 들이받기 | 근접 공격, 뿔 들이받기 |
| `kick` | 한 번 | 뒷다리로 일어서서 0.9초에 앞발로 내려차기 | 앞발 차기 |
| `threat` | 한 번 | 고개를 낮추고 뿔을 좌우로 흔들기 | 위협 |
| `bellow` | 한 번 | 고개를 쳐들고 길게 울기 | 평화로울 때 |
| `browse` | 한 번 | 고개를 숙여 풀 뜯기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 털고 뿔을 흔들기 | 소환될 때 |
| `death` | 자세 유지 | 앞무릎을 꿇고 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 때린 상대만 노리는 중립 몹입니다. 체력 110, 공격력 9
- **뿔 들이받기**: 4.5칸 안의 상대를 들이받아 피해 8, 멀리 날려 보냄
- **앞발 차기**: 3.5칸 안의 상대에게 일어서서 앞발로 내려차 피해 11, 구속 II
- **돌진**: 6~16칸 떨어진 상대에게 달려들어 피해 9
- **위협**: 맞을 때 25% 확률로 뿔을 흔들며 위협하고 3초 동안 저항 I
- **풀 뜯기, 울기**: 주변에 상대가 없으면 가끔 풀을 뜯거나 고개를 쳐들고 길게 웁니다.
- 떨어뜨리는 것: 가죽 3~5, 소고기 2~5, 뼈(50%)

## 자연 스폰

- 타이가, 오래된 소나무/가문비나무 타이가, 눈 덮인 타이가 땅 위 (확률 1.5%). 주변 96칸에 2마리 미만일 때만.
- 눈 덮인 타이가에는 매머드도 나옵니다. 겹치는 게 싫으면 한쪽 `Biomes`에서 `snowy_taiga`를 빼세요.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로, `STRENGTH`를 `INCREASE_DAMAGE`로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
