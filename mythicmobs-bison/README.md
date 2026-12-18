# 들소 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `bison.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 11개 포함 |
| `MythicMobs/Mobs/Bison.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/BisonSkills.yml` | `plugins/MythicMobs/Skills/` | 무리, 들이받아 띄우기, 땅 긁고 돌진, 풀 뜯기, 흙 목욕 |
| `MythicMobs/RandomSpawns/BisonSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/BisonLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (들소 털가죽, 들소 뿔). 모양은 `custom-items/mob-loot` 리소스팩 |
| `bison.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/bison.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Bison`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 앞쪽(머리, 어깨 혹, 앞다리 위)은 덥수룩한 짙은 털, 뒤쪽은 짧은 밝은 털.
- 낮게 늘어진 큰 머리, 위로 휜 짧은 검은 뿔, 이마 털, 턱수염, 가슴 아래 늘어진 털, 꼬리 끝 술.
- 크기: 길이 약 2.5블록, 높이 약 2블록
- 히트박스: 몸통, 머리 두 개
- 뼈: `root`, `body`, `hi_head`, `horn_l/r`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 꼬리로 파리 쫓기, 가끔 고개 흔들기 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 묵직하게 걷기 | 움직일 때 (자동) |
| `run` | 반복 | 껑충껑충 달리기 | (스킬용 예비) |
| `charge` | 반복 | 고개를 푹 숙이고 돌진 | 돌진 |
| `attack` | 한 번 | 고개를 숙였다 0.45초에 위로 들이받기 | 근접 공격, 들이받아 띄우기 |
| `paw` | 한 번 | 앞발로 땅을 긁으며 경고 | 돌진 전 |
| `graze` | 한 번 | 고개를 숙여 풀 뜯기 | 평화로울 때 |
| `wallow` | 한 번 | 옆으로 누워 뒹굴며 흙 목욕 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 부르르 털기 | 소환될 때 |
| `death` | 자세 유지 | 무릎을 꿇고 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 때린 상대만 노리는 중립 몹입니다. 체력 80, 공격력 8
- **무리**: 소환되면 따라다니는 들소 3마리(`BisonFollower`)를 한 번만 데려와 4마리 무리로 다닙니다. 따라온 몹은 아무도 데려오지 않아서 무리가 끝없이 불어나지 않습니다.
- **들이받아 띄우기**: 4칸 안의 상대를 들이받아 피해 7과 함께 위로 높이 띄웁니다.
- **돌진**: 5~16칸 떨어진 상대가 있으면 앞발로 땅을 긁고 콧김을 뿜은 뒤(1.6초 경고) 달려들어 피해 10, 크게 날려 보냅니다. 땅 긁는 걸 보면 옆으로 피하세요.
- **풀 뜯기, 흙 목욕**: 주변에 상대가 없으면 가끔 풀을 뜯거나 옆으로 누워 흙먼지를 일으킵니다.
- 떨어뜨리는 것: 가죽 2~4, 소고기 2~4, 갈색 양털(50%)

## 자연 스폰

- 평원, 해바라기 평원, 초원 땅 위 (확률 15%). 무리를 데려오므로 4마리씩 나옵니다. 주변 96칸에 6마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`, 따라온 몹 포함), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 무리 크기는 스킬 파일 `Bison_Herd`의 `a=3`(따라오는 마릿수)입니다. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로, `STRENGTH`를 `INCREASE_DAMAGE`로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
