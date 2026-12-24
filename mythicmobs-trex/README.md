# 티라노사우루스 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `trex.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 11개 포함 |
| `MythicMobs/Mobs/TRex.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/TRexSkills.yml` | `plugins/MythicMobs/Skills/` | 등장, 포효, 꼬리치기, 발 구르기, 돌진, 냄새 맡기 |
| `MythicMobs/RandomSpawns/TRexSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/TRexLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (티렉스 비늘가죽, 폭군의 심장). 모양은 `custom-items/mob-loot` 리소스팩 |
| `trex.png` | (서버에 넣지 않음) | 텍스처만 따로 뽑은 파일 |
| `animations.gif`, `preview.png` | (서버에 넣지 않음) | 미리보기 |

모델은 `../mythicmobs-tools/trex.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build`(설정에 따라 `build.zip`)에 만들어진 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn TRex`로 소환합니다.

## 떨구는 것

- 뼈 4~8개, 가죽 2~5개
- **티렉스 이빨** 1개 (30% 확률로 1개 더). 영웅 등급 검 **폭군 쌍검**의 재료입니다. 모양은 검 세트 리소스팩(`custom-items/swords/`)이 입힙니다.

## 모델

- 바닐라 몹 스타일입니다. 큐브 크기가 모두 정수이고, 모델 1픽셀이 텍스처 1픽셀이며, 박스 UV를 씁니다. 다리는 바닐라처럼 곧게 섰다가 걸을 때만 무릎을 굽힙니다.
- 색: 올리브색 비늘, 등 줄무늬, 띠 무늬가 있는 황토색 배, 노란 눈
- 크기: 높이 약 3.4블록, 머리부터 꼬리까지 약 6.3블록 (모델은 기본 크기로 만들고 몹 설정에서 1.25배로 키움)
- 히트박스: 몸통(다리 포함), 머리, 꼬리 앞쪽 세 개. 각각 그 부위의 움직임을 따라갑니다.
- 뼈: `root`, `body`, `neck`, `hi_head`(바라보는 방향을 따라 돎), `jaw`, `arm_l/r`와 `arm_l/r_lower`, `tail1~3`, `thigh_l/r`, `shin_l/r`, `foot_l/r`, 히트박스 `b_body`, `b_head`, `b_tail`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 턱 들썩, 꼬리 흔들기 | 자동 |
| `walk` | 반복 | 두 발 걸음. 발을 들 때 무릎을 굽힘 | 자동 |
| `run` | 반복 | 몸을 숙이고 꼬리를 편 채 질주 | 돌진 |
| `attack` | 한 번 | 입을 벌렸다가 0.5초에 물기 | 근접 공격 |
| `roar` | 한 번 | 몸을 세우고 고개를 흔들며 포효 | 포효 |
| `tailswipe` | 한 번 | 몸을 틀어 0.6초에 꼬리를 휘두름 | 꼬리치기 |
| `stomp` | 한 번 | 발을 높이 들었다 0.85초에 쾅 | 발 구르기 |
| `sniff` | 한 번 | 고개를 땅까지 숙여 킁킁 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 웅크렸다 일어나며 포효 | 소환될 때 |
| `death` | 자세 유지 | 비틀거리다 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 플레이어를 보면 먼저 덤비는 적대 몹입니다. 체력 300, 물기 공격력 16
- **포효**: 상대가 14칸 안에 있을 때 반경 12칸 플레이어에게 구속과 나약함을 3초 동안 겁니다.
- **꼬리치기**: 상대가 7칸 안에 있을 때 반경 6칸에 피해 10을 주고 날립니다.
- **발 구르기**: 상대가 7칸 안에 있을 때 충격파로 반경 7칸에 피해 8을 주고 위로 띄웁니다.
- **돌진**: 상대가 8~20칸 거리에 있을 때 2.5초 동안 빠르게 달려듭니다.

## 자연 스폰

- 정글 바이옴 땅 위, 아주 드물게 (확률 1.5%, 주변 192칸에 티라노가 없을 때, 4분 쿨타임)
- 자연 스폰을 원하지 않으면 `RandomSpawns` 파일을 넣지 않으면 됩니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요.
- 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 1.20.4 이하 서버라면 `SLOWNESS`를 `SLOW`로, `SPEED`는 그대로 두세요.
- 인게임에서 뒤로 걷는다면 Blockbench에서 `root`를 Y축으로 180도 돌리세요. 히트박스도 따라 돕니다.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.

## 스킬 이펙트

기술마다 그림 이펙트가 나옵니다. `보스이펙트_데이터팩.zip`과 통합 리소스팩이 함께 있어야 보입니다 (없어도 기술은 그대로 돌아감). 자세한 내용은 `custom-items/boss-fx/README.md`.

체력바 틀은 `custom-items/boss-bars/README.md` (통합 리소스팩에 들어 있음).
