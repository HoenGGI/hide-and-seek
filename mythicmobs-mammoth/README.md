# 매머드 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `mammoth.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/Mammoth.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/MammothSkills.yml` | `plugins/MythicMobs/Skills/` | 얼음 내려찍기, 상아 휘두르기, 돌진, 울부짖기, 눈 파헤치기 |
| `MythicMobs/RandomSpawns/MammothSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/MammothLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (매머드 털가죽, 매머드 엄니). 모양은 `custom-items/mob-loot` 리소스팩 |
| `mammoth.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/mammoth.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Mammoth`로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 잡티 없이 세로 털결 무늬를 넣었고, 배 아래로 늘어진 털은 끝이 들쭉날쭉합니다(투명 픽셀).
- 어깨 혹, 둥근 정수리, 작은 귀, 털 덮인 코, 앞아래로 뻗다가 위로 휘고 끝이 안쪽으로 모이는 긴 상아.
- 크기: 높이 약 3.1블록, 상아 끝부터 꼬리까지 길이 약 5블록 (모델은 기본 크기로 만들고 몹 설정에서 1.3배로 키움)
- 히트박스: 몸통(다리 포함), 머리(코, 상아 포함) 두 개
- 뼈: `root`, `body`, `hi_head`, `tusk_l/r`(세 마디), `trunk1~3`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 코와 꼬리 흔들기 | 자동 |
| `walk` | 반복 | 육중한 대각선 걸음 | 자동 |
| `run` | 반복 | 고개를 숙여 상아를 앞세우고 돌진 | 돌진 |
| `attack` | 한 번 | 앞발 들고 0.8초에 내려찍기 | 근접 공격, 얼음 내려찍기 |
| `tusk` | 한 번 | 머리를 휘둘러 0.55초에 상아로 후려치기 | 상아 휘두르기 |
| `roar` | 한 번 | 뒷발로 일어서서 울부짖기 | 맞을 때 가끔 |
| `dig` | 한 번 | 상아와 코로 눈을 쓸어 풀 먹기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 털어 눈 털기 | 소환될 때 |
| `death` | 자세 유지 | 휘청이다 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 평소에는 돌아다니며 가끔 눈을 파헤치는 중립 몹입니다. 맞으면 반격합니다. 체력 220, 근접 공격력 12, 넉백을 받지 않습니다.
- **얼음 내려찍기**: 상대가 6칸 안에 있을 때 반경 6칸에 피해 9, 띄우기, 구속 II(4초)
- **상아 휘두르기**: 상대가 5칸 안에 있을 때 옆으로 크게 날려 버리며 피해 8
- **돌진**: 상대가 6~18칸 거리에 있을 때 달려들어 피해 10
- **울부짖기**: 맞을 때 12% 확률. 눈보라를 일으켜 반경 8칸 플레이어에게 구속 II(5초), 자신은 저항 I(6초)
- 드롭: 가죽 4~8, 갈색 양털 2~5, 뼈 2~4

## 자연 스폰

- 눈 덮인 평원, 눈 덮인 타이가, 역고드름, 숲 지대, 눈 덮인 비탈 땅 위 (확률 15%, 주변 96칸에 3마리 미만일 때, 20초 쿨타임)
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다.
  - 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로 바꾸세요.
  - 파티클 `splash`, `block`이 안 되면 콘솔 오류를 보고 이름을 맞춰 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
