# 철판 화덕 커스텀 몹 (MythicMobs + BetterModel) - 요리 기구

![애니메이션](animations.gif)

요리 시스템에 쓰는 **설치형 조리 기구**입니다. 싸우는 몹이 아니라 바닥에 놓아 두는 가구이고, 볶고 굽는 애니메이션을 보여 줍니다.
설치, 회수, 우클릭 처리는 `../cooking/` 폴더의 스크립트가 합니다. 같이 넣어야 합니다.

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `cookgriddle.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 4개 포함 |
| `MythicMobs/Mobs/CookingGriddle.yml` | `plugins/MythicMobs/Mobs/` | 조리 기구 설정 (움직이지 않음, 맞지 않음, 사라지지 않음) |
| `MythicMobs/Skills/CookingGriddleSkills.yml` | `plugins/MythicMobs/Skills/` | 설치, 대기, 볶기, 완성, 멈춤, 회수 |
| `cookgriddle.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/cookgriddle.py`로 만듭니다.

## 모델

- 벽돌로 쌓은 낮은 화덕. 앞에 아치 모양 아궁이가 있고 안에서 불이 일렁입니다. 뒤쪽에 무쇠 굴뚝
- 화덕 위를 두꺼운 무쇠 철판이 덮고 있습니다 (기름 자국은 비스듬한 줄)
- 철판 위: 손잡이 달린 프라이팬 (안에 고기, 채소, 당근, 양파 조각), 석쇠 자국이 난 고기 패티, 나무 손잡이 뒤집개
- 크기: 폭 약 1.2블록 (팬 손잡이 포함), 깊이 약 1블록, 높이 약 0.7블록 (굴뚝 끝까지 1.2블록)
- 히트박스: `b_body`
- 뼈: `root`, `stove`, `flame_c/l/r`, `griddle`, `patty`, `spatula`, `pan`, `food_meat`, `food_veg`, `food_car`, `food_onion`, `food_meat2`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 아궁이 불이 일렁임 | 가만히 있을 때 (자동) |
| `cook` | 한 번 (2초) | 팬을 두 번 튕겨 재료가 뛰어오르며 돌고, 그 사이 뒤집개가 패티를 뒤집음 | 요리 중 (2초마다 다시 재생) |
| `done` | 한 번 | 팬을 크게 한 번 튕겨 재료를 모으고, 뒤집개로 철판을 탁탁 | 완성 |
| `place` | 한 번 | 위에서 내려놓으며 통 튀고 팬과 뒤집개가 달그락 | 설치할 때 |

## 신호 (요리 시스템과 연결)

조리 기구는 MythicMobs 신호로 움직입니다. 스크립트에서는 `cooking_stations.sk`의 함수를 쓰면 되고, 직접 보낼 때는 `/mm signal <조리 기구 UUID> <신호>`입니다.

| 신호 | 하는 일 |
|---|---|
| `COOK_START` | `cook` 애니메이션 + 지글지글·팬 소리 + 연기를 2초마다 되풀이 (`COOK_DONE`/`COOK_STOP`이 올 때까지, 최대 5분) |
| `COOK_DONE` | 되풀이를 멈추고 `done` 애니메이션 + 완성 소리 |
| `COOK_STOP` | 되풀이만 멈춤 (취소, 실패) + 불 꺼지는 소리 |
| `PICKUP` | 회수 (엔티티와 모델 삭제) |

## 참고

- 바탕 엔티티는 보이지 않는 갑옷 거치대입니다. 맞아도 부서지지 않고, 중력이 없고, 서버를 껐다 켜도 그 자리에 남습니다.
- 갑옷 거치대에 `cookstation`, `cookstation_griddle` 태그가 붙습니다. 스크립트는 이 태그로 조리 기구를 알아봅니다.
- 직접 소환: `/mm mobs spawn CookingGriddle` (보통은 `/조리기구 철판`으로 설치 아이템을 받아 바닥에 놓습니다)
