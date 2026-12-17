# 코러스 골렘 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `chorusgolem.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 9개 포함 |
| `MythicMobs/Mobs/ChorusGolem.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/ChorusGolemSkills.yml` | `plugins/MythicMobs/Skills/` | 등장, 내려찍기, 꽃봉오리 던지기, 꽃 피우기(회복) |
| `MythicMobs/RandomSpawns/ChorusGolemSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 (엔드) |
| `MythicMobs/Skills/ChorusGolemLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (퍼퍼 갑판, 코러스 심장). 모양은 `custom-items/mob-loot` 리소스팩 |
| `chorusgolem.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/chorusgolem.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn ChorusGolem`으로 소환합니다.

## 모델

- 엔드 고지대의 코러스 숲을 지키는 퍼퍼 거인입니다. 바닐라 몹 스타일로 만들었고, 무늬는 점 대신 줄과 판 모양만 씁니다.
- 몸: 퍼퍼 블록을 쌓은 듯한 판 (테두리와 홈 선). 팔다리는 세로 홈이 난 퍼퍼 기둥. 몸통 앞뒤를 비스듬히 가로지르는 코러스 덩굴
- 발과 주먹, 허리띠: 엔드 돌
- 머리: 납작한 투구 모양, 가로로 길게 판 눈구멍 (빛나지 않는 짙은 보라색), 세로 홈이 난 턱판
- 머리 위 코러스 꽃: 꽃잎 네 장이 따로 움직여 피었다 오므렸다 함
- 어깨마다 꺾여 자란 코러스 줄기와 꽃봉오리 둘, 등에는 가지 셋짜리 코러스 나무
- 팔: 어깨 갑판 + 윗팔 + 팔꿈치 아래(따로 접힘) + 주먹
- 크기: 키 약 2.8블록 (꽃 포함), 어깨 폭 약 2블록
- 히트박스: 몸통(다리 포함), 머리
- 뼈: `root`, `leg_l/r`, `body`, `arm_l/r`, `fore_l/r`, `sprout_l/r`, `hi_head`, `crown`, `petal_n/s/w/e`, `tree`, `branch_l/r`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 묵직하게 숨쉬기, 꽃과 줄기가 흔들림 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 쿵쿵 걷기, 팔을 반대로 흔들고 기우뚱 | 움직일 때 (자동) |
| `attack` | 한 번 | 오른 주먹을 당겼다가 크게 휘둘러 치기 | 근접 공격 |
| `slam` | 한 번 | 두 팔을 머리 위로 들어 땅을 내리찍기 (0.8초에 닿음) | 내려찍기 |
| `throw` | 한 번 | 등의 꽃봉오리를 뜯어 던지기 (0.7초에 던짐) | 꽃봉오리 던지기 |
| `bloom` | 한 번 | 팔을 벌리고 꽃을 활짝 피움 | 꽃 피우기 (회복) |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 땅속에서 천천히 솟아올라 꽃을 피움 | 소환될 때 |
| `death` | 자세 유지 | 무릎을 꿇었다가 앞으로 쓰러짐, 꽃이 오므라듦 | 자동 |

## 몹 동작

- 플레이어를 보면 쫓아오는 느리고 단단한 적대 몹입니다. 체력 220, 공격력 15, 방어 10, 밀려나지 않음
- **내려찍기**: 6칸 안의 상대가 있으면 땅을 내리찍어 주변 5칸에 피해 10, 1.5초 동안 공중 부양 II (높이 뜬 뒤 떨어지니 조심)
- **꽃봉오리 던지기**: 6~22칸 떨어진 상대에게 던져 피해 7, 멀미 4초, 구속 II 2초
- **꽃 피우기**: 가끔 제자리에 서서 3초 동안 꽃을 피우며 체력 30 회복 (이때는 움직이지 않음)
- 떨어뜨리는 것: 코러스 열매 4~8, 튀긴 코러스 열매 2~4(60%), 퍼퍼 블록 2~6(50%), 코러스 꽃(30%)

## 자연 스폰

- 엔드(`world_the_end`)의 코러스 숲이 자라는 엔드 고지대, 엔드 중지대 땅 위 (확률 0.3%). 드래곤 싸움에 끼어들지 않게 가운데 섬에는 나오지 않습니다.
- 주변 128칸에 한 마리도 없을 때만 나옵니다. 쿨타임 300초.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 엔드 월드 이름이 `world_the_end`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리 위 꽃도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
