# 화산 거북 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `volcanotortoise.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/VolcanoTortoise.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 (보스바 포함) |
| `MythicMobs/Skills/VolcanoTortoiseSkills.yml` | `plugins/MythicMobs/Skills/` | 등장, 분화, 불 뿜기, 내리찍기, 등껍질 숨기, 열기 |
| `MythicMobs/RandomSpawns/VolcanoTortoiseSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 (네더 현무암 삼각주) |
| `MythicMobs/Skills/VolcanoTortoiseLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (화산 등껍질 조각, 분화구 핵). 모양은 `custom-items/mob-loot` 리소스팩 |
| `volcanotortoise.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/volcanotortoise.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn VolcanoTortoise`로 소환합니다.

## 모델

- 등에 살아 있는 화산을 짊어진 거대한 거북입니다. 기존 게임 몹을 따라 하지 않은 새 디자인이고, 바닐라 몹 스타일로 만들었습니다.
- 등껍질: 위로 갈수록 좁아지는 현무암 다섯 겹. 판 사이 틈은 식은 어두운 줄이고 군데군데 용암이 비칩니다. 가장자리에 흑요석 가시 여덟 개
- 분화구: 등 가운데 세 단짜리 큰 분화구(꼭대기에 용암)와 뒤 양옆 작은 분화구 두 개
- 머리: 검붉은 가죽에 흑요석 부리(아래로 굽은 갈고리), 따로 움직이는 아래턱, 뒤로 눕듯이 휜 흑요석 뿔 한 쌍. 눈은 빛나지 않는 검붉은색
- 다리: 굵은 기둥 다리 네 개, 발마다 흑요석 발톱 세 개. 짧은 꼬리 끝에 가시
- 배딱지: 모래색 판 여섯 장
- 크기: 길이 약 3.5블록, 폭 약 3블록, 높이 약 2.8블록 (분화구 꼭대기까지)
- 히트박스: 몸통 `b_body`, 머리 `b_head`
- 뼈: `root`, `body`, `vent_m`, `vent_l`, `vent_r`, `hi_head`, `jaw`, `horn_l/r`, `horn_l2/r2`, `leg_fl`, `leg_fr`, `leg_bl`, `leg_br`, `tail`, `tail2`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 천천히 숨쉬며 고개를 끄덕임, 분화구가 살짝 들썩임 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 대각선 다리끼리 묵직하게 걷기 | 움직일 때 (자동) |
| `attack` | 한 번 | 목을 쭉 빼서 물기 (0.45초) | 근접 공격 |
| `slam` | 한 번 | 앞몸을 들어 올렸다가 땅을 쾅 찍기 (0.9초) | 내리찍기 |
| `erupt` | 한 번 | 몸을 웅크리고 분화구가 들썩이며 분출 (0.8~1.8초) | 분화 |
| `breath` | 한 번 | 고개를 쳐들었다가 좌우로 훑으며 불 뿜기 (0.8~2.0초) | 불 뿜기 |
| `shell` | 한 번 | 머리, 다리, 꼬리를 등껍질 속에 넣고 엎드림 (0.6~3.2초) | 등껍질 숨기 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 땅속에서 천천히 솟아오르기 | 소환될 때 |
| `death` | 자세 유지 | 다리가 벌어지며 털썩 주저앉음 | 자동 |

## 몹 동작

- 약탈수 AI를 써서 느릿느릿 걷다가 들이받습니다. 플레이어를 보면 먼저 덤비는 보스입니다.
- 체력 600, 공격력 14, 방어 12, 밀려나지 않음. 화면 위에 보스바(빨간색, 10칸)가 뜹니다.
- 불, 용암, 마그마 블록에 피해를 받지 않습니다. 물면 상대에게 3초 불이 붙습니다.
- **분화**: 20칸 안 플레이어들 발밑에 불덩이가 두 차례 떨어짐. 떨어질 곳에 1초 전 불꽃 원이 보이니 피할 수 있습니다. 2.5칸 안 피해 8 + 3초 불
- **불 뿜기**: 16칸 안의 상대에게 불길 다섯 줄기. 맞으면 피해 6 + 4초 불
- **내리찍기**: 7칸 안 피해 10, 띄워 보내고 구속 II 3초
- 체력이 절반(300) 아래로 떨어지면
  - **등껍질 숨기**: 4초 동안 등껍질 속에 숨어 저항 III, 체력 30 회복, 마그마 큐브 두 마리를 부름 (주변에 6마리 미만일 때만)
  - **열기**: 1초마다 3칸 안 플레이어에게 방어 무시 피해 2 + 2초 불. 너무 붙어 있지 말고 치고 빠지세요.
- 떨어뜨리는 것: 마그마 크림 4~8, 블레이즈 가루 3~6, 흑요석 2~5, 네더라이트 파편 1(15%)

## 자연 스폰

- 네더(`world_nether`)의 현무암 삼각주(`basalt_deltas`) 땅 위 (확률 0.8%)
- 주변 200칸에 한 마리도 없을 때만 나옵니다. 쿨타임 600초.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 네더 월드 이름이 `world_nether`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- 바탕 몹이 약탈수라 몹 자체 히트박스는 모델보다 작고, 맞는 판정은 BetterModel 히트박스(`b_`로 시작하는 뼈)가 맡습니다. 히트박스는 숨김 처리돼 있어서 화면에 안 보입니다.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn volcanotortoise`를 쓰세요.

## 스킬 이펙트

기술마다 그림 이펙트가 나옵니다. `보스이펙트_데이터팩.zip`과 통합 리소스팩이 함께 있어야 보입니다 (없어도 기술은 그대로 돌아감). 자세한 내용은 `custom-items/boss-fx/README.md`.

체력바 틀은 `custom-items/boss-bars/README.md` (통합 리소스팩에 들어 있음).
