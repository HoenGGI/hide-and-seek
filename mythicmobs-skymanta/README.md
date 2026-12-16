# 하늘가오리 커스텀 몹 (MythicMobs + BetterModel) - 천국 전용

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `skymanta.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 9개 포함 |
| `MythicMobs/Mobs/SkyManta.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/SkyMantaSkills.yml` | `plugins/MythicMobs/Skills/` | 등장, 꼬리 찌르기, 돌풍, 공중제비 |
| `MythicMobs/RandomSpawns/SkyMantaSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 (천국 월드만) |
| `skymanta.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/skymanta.py`로 만듭니다. 천국 차원은 `../dimension-heaven/`에 있습니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다. 자연 스폰을 쓰려면 천국 데이터팩(`../dimension-heaven/`)도 넣습니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn SkyManta`로 소환합니다.

## 모델

- 천국 하늘을 유유히 미끄러지는 하늘색 가오리입니다. 바닐라 몹 스타일로 만들었고, 무늬는 점 대신 줄과 판 모양만 씁니다.
- 등은 하늘색, 배는 흰색. 날개 앞 가장자리에 금빛 테, 뒤 가장자리는 짙은 파랑, 날개 결을 따라 가는 줄무늬
- 몸통 위 낮은 등 혹과 작은 등지느러미, 몸 뒤 배지느러미 한 쌍
- 머리: 넓적한 머리와 납작하게 앞으로 뻗은 머리 지느러미 두 개, 아래쪽 입, 배 쪽 아가미 틈. 눈은 빛나지 않는 짙은 남색
- 날개: 한쪽에 세 마디로 나뉘어 날갯짓할 때 끝으로 갈수록 늦게 따라와 물결처럼 휩니다.
- 꼬리: 두 마디의 가늘고 긴 꼬리와 금빛 가시 끝
- 크기: 날개 폭 약 4.6블록, 길이 약 3.4블록 (꼬리 포함)
- 히트박스: 몸통 하나 (`b_body`)
- 뼈: `root`, `body`, `hi_head`, `lobe_l/r`, `wing_l1~3`, `wing_r1~3`, `tail`, `tail2`, 히트박스 `b_body`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 날개 끝을 천천히 물결치며 활공 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 크게 날갯짓하며 날기 | 움직일 때 (자동) |
| `run` | 반복 | 빠르게 날갯짓 | - |
| `attack` | 한 번 | 꼬리를 머리 위로 휘어 올렸다가 찌르기 (0.45초) | 꼬리 찌르기 |
| `gust` | 한 번 | 날개를 높이 들었다가 아래로 내리치기 (0.6초) | 돌풍 |
| `somersault` | 한 번 | 공중에서 한 바퀴 돌기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 위에서 날개를 펴며 내려오기 | 소환될 때 |
| `death` | 자세 유지 | 뒤집히며 떨어져 배를 보이고 늘어짐 | 자동 |

## 몹 동작

- 팬텀 AI를 써서 하늘을 빙빙 돕니다. 낮에도 타지 않습니다.
- 먼저 건드리지 않으면 공격하지 않습니다 (때린 상대만 노림). 체력 60, 공격력 6, 방어 2
- **꼬리 찌르기**: 근접 공격 때 꼬리로 찔러 구속 II 2초
- **돌풍**: 8칸 안에 상대가 있으면 날개를 내리쳐 6칸 안을 피해 3과 함께 밀어내고 띄움
- **공중제비**: 주변 16칸에 상대가 없으면 가끔 합니다.
- 떨어뜨리는 것: 팬텀 막 1~3, 깃털 2~4, 하늘색 염료 1~2(50%)

## 자연 스폰

- 천국 월드의 섬 위 (확률 2%). 주변 96칸에 3마리 미만일 때만. 쿨타임 60초
- `Worlds:`는 `world_heaven_heaven`으로 넣어 두었습니다. 관리자 명령어 `/천국문`이 보여 주는 "천국 월드 이름"과 다르면 그 이름으로 바꾸세요.
- 확률(`Chance`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
