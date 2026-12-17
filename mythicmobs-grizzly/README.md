# 회색곰 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `grizzly.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/Grizzly.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/GrizzlySkills.yml` | `plugins/MythicMobs/Skills/` | 일어서서 내려찍기, 돌진, 포효, 냄새 맡기 |
| `MythicMobs/RandomSpawns/GrizzlySpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/GrizzlyLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (회색곰 털가죽, 회색곰 발톱). 모양은 `custom-items/mob-loot` 리소스팩 |
| `grizzly.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/grizzly.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Grizzly`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 갈색 털, 등과 어깨 혹에 은빛으로 센 털끝(회색곰이라는 이름의 이유), 밝은 주둥이, 까만 코, 둥근 귀, 하얀 앞발톱.
- 앞다리가 몸통에 붙어 있어서 뒷다리로 우뚝 일어설 수 있습니다.
- 크기 (몹 설정의 `s=1.1` 적용 후): 길이 약 2.4블록, 높이 약 1.8블록, 일어서면 약 3블록
- 히트박스: 몸통, 머리 두 개
- 뼈: `root`, `body`(엉덩이 축), `hi_head`, `jaw`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 고개를 천천히 흔들기 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 어깨를 흔들며 어슬렁어슬렁 | 움직일 때 (자동) |
| `run` | 반복 | 몸을 접었다 폈다 하며 뛰기 | 돌진 |
| `attack` | 한 번 | 앞발을 들어 0.45초에 후려치기 | 근접 공격 |
| `maul` | 한 번 | 일어섰다가 1.1초에 두 앞발로 내려찍기 | 내려찍기 |
| `roar` | 한 번 | 뒷다리로 우뚝 서서 포효 | 포효 |
| `sniff` | 한 번 | 고개를 땅에 대고 킁킁 | 평화로울 때 |
| `hurt` | 한 번 | 움찔하며 입을 벌림 | 맞을 때 |
| `appear` | 한 번 | 기지개를 켜고 몸 털기 | 소환될 때 |
| `death` | 자세 유지 | 옆으로 털썩 쓰러짐 | 자동 |

## 몹 동작

- 10칸 안에 들어온 플레이어를 공격하는 영역형 몹입니다. 멀리서 보면 피할 수 있습니다. 체력 100, 앞발 공격력 9
- **내려찍기**: 4칸 안의 상대에게 뒷다리로 일어섰다가 두 앞발로 쿵. 피해 12, 날려 보냄
- **돌진**: 6~14칸 떨어진 상대에게 달려들어 피해 8
- **포효**: 맞을 때 15% 확률로 우뚝 서서 포효합니다. 주변 8칸 플레이어는 나약함과 구속(5초/3초), 곰은 힘 I(8초)
- **냄새 맡기**: 주변에 상대가 없으면 가끔 땅 냄새를 맡습니다.
- 바탕 몹은 북극곰입니다. 헤엄을 치고, 북극곰 원래의 공격 대상(여우 등)은 지웠습니다.
- 떨어뜨리는 것: 가죽 2~4, 연어(50%), 벌집 조각(20%)

## 자연 스폰

- 숲, 꽃 숲, 자작나무 숲, 오래된 자작나무 숲, 어두운 숲 땅 위 (확률 0.8%, 드물게). 주변 128칸에 2마리 미만일 때만, 한 번 나오면 5분 쿨타임.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로, `STRENGTH`를 `INCREASE_DAMAGE`로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
