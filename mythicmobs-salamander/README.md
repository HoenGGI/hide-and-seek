# 불도롱뇽 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `salamander.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 7개 포함 |
| `MythicMobs/Mobs/Salamander.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/SalamanderSkills.yml` | `plugins/MythicMobs/Skills/` | 독 내뿜기, 경고 |
| `MythicMobs/RandomSpawns/SalamanderSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/SalamanderLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (불도롱뇽 점액, 불꽃 분비샘). 모양은 `custom-items/mob-loot` 리소스팩 |
| `salamander.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/salamander.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Salamander`으로 소환합니다.

## 모델

- 바닐라 몹 스타일의 불도롱뇽입니다. 반들거리는 검은 몸에 노란 반점, 머리 뒤 노란 독샘, 옆으로 벌린 짧은 다리.
- 꼬리는 세 마디라서 기어갈 때 몸 전체가 S자로 물결칩니다.
- 크기: 길이 약 1.8블록, 높이 약 0.3블록
- 히트박스: 몸통, 머리, 꼬리 세 개
- 뼈: `root`, `body`, `hi_head`, `leg_fl/fr/bl/br`, `tail1~3`, 히트박스 `b_body`, `b_head`, `b_tail`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 고개 갸웃 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 몸을 S자로 흔들며 기어가기 | 움직일 때 (자동) |
| `run` | 반복 | 빠르게 기어가기 | - |
| `defend` | 한 번 | 몸을 세우고 꼬리를 쳐들어 독샘을 보임 | 독 내뿜기, 경고 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 낮춘 채 기어 나오기 | 소환될 때 |
| `death` | 자세 유지 | 배를 위로 뒤집힘 | 자동 |

## 몹 동작

- 아무도 공격하지 않는 순한 몹입니다. 체력 12. 좀벌레를 바탕으로 했지만 돌 속에 숨거나 동료를 깨우지 않습니다.
- **독 내뿜기**: 맞을 때마다 독을 내뿜어 3칸 안 플레이어에게 독 4초, 멀미 6초
- **경고**: 플레이어가 2칸 안에 오면 몸을 세워 독샘을 보여 줍니다.
- **재생**: 2초마다 체력이 1씩 찹니다.
- 멀어지면 바닐라 동굴 몹처럼 사라집니다.
- 떨어뜨리는 것: 슬라임 볼(60%), 거미 눈(30%)

## 자연 스폰

- 무성한 동굴(lush_caves)에서 바닐라 몹이 생길 때 25% 확률로 불도롱뇽으로 바꿉니다. 주변 32칸에 4마리 미만일 때만.
- 트로오돈처럼 몹을 바꾸는(REPLACE) 방식이라 바닐라 몹이 조금 덜 나옵니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
