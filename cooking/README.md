# 조리 기구 (요리 시스템용)

요리 시스템을 만들 때 쓰는 **설치형 조리 기구 두 개**와, 설치·회수·우클릭을 처리하는 스크립트입니다.

| 조리 기구 | 용도 | 모델·몹 설정 |
|---|---|---|
| 가마솥 | 끓이기 (국, 스튜, 죽) | `../mythicmobs-cookpot/` |
| 철판 화덕 | 볶기, 굽기, 튀기기 | `../mythicmobs-cookgriddle/` |

![가마솥](../mythicmobs-cookpot/preview.png)
![철판 화덕](../mythicmobs-cookgriddle/preview.png)

## 설치

1. 서버에 MythicMobs, BetterModel, Skript(2.17 이상)가 있어야 합니다.
2. 두 몹 폴더의 `.bbmodel`은 `plugins/BetterModel/models/`, `MythicMobs/` 안의 yml은 `plugins/MythicMobs/Mobs/`, `Skills/`에 넣습니다.
3. `skript/cooking_stations.sk`와 `../custom-items/custom-food/skript/cooking_food.sk`(요리 메뉴)를 `plugins/Skript/scripts/`에 넣습니다.
4. `/bettermodel reload` → `/mm reload` → `/sk reload all`
5. 플레이어는 BetterModel 리소스팩(`build.zip`)을 새로 받아야 조리 기구 모양이 보이고, 통합 리소스팩(커스텀 음식 포함)도 켜야 음식 모양이 보입니다.

`downloads/서버용_전체.zip`에는 위 파일이 모두 들어 있습니다.

## 쓰는 법

| 하는 것 | 방법 |
|---|---|
| 설치 아이템 받기 (오피) | `/조리기구 가마솥 [플레이어]`, `/조리기구 철판 [플레이어]` |
| 설치 | 받은 아이템(이름이 붙은 가마솥/훈연기)을 바닥에 놓기. 블록 대신 조리 기구가 놓이고 놓은 사람을 바라봄 |
| 요리 | 조리 기구 우클릭 → 요리 메뉴에서 음식 누르기 (재료가 있으면 초록 ✔) |
| 회수 | 웅크리고 빈손으로 우클릭, 또는 2초 안에 세 번 때려서 부수기 (요리 중에는 안 됨). 설치 아이템이 돌아옴 (크리에이티브로 부수면 안 돌아옴) |

## 요리 (커스텀 음식 28가지)

조리 기구를 우클릭하면 그 기구로 만들 수 있는 요리 메뉴가 열립니다. 음식을 누르면 재료가 빠지고, 조리 기구가 끓이기/볶기 애니메이션을 하다가 시간이 다 되면 완성 애니메이션과 함께 음식이 인벤토리에 들어옵니다.

- 가마솥 (끓이기): 감자 수프, 당근 수프, 단호박죽, 채소 스튜, 미역국, 비트 수프, 버섯 전골, 열매 잼, 핫초코, 발광 열매 차, 대구탕, 연어 크림수프, 생선 매운탕, 복어 맑은탕
- 철판 화덕 (볶기, 굽기): 감자전, 감자튀김, 호박전, 채소 꼬치, 버섯 꼬치, 열매 팬케이크, 초코 크레페, 사과 파이, 켈프 부각, 호떡, 대구 구이, 연어 스테이크, 생선 꼬치, 생선까스

재료, 조리 시간, 효과는 `../custom-items/custom-food/README.md`에 있습니다. 음식을 더하거나 바꾸려면 `custom-items/tools/foods.py`의 `FOODS`를 고치고 다시 실행하면 메뉴 스크립트까지 새로 만들어집니다.

## 다른 요리 시스템 붙이기

`cooking_stations.sk` 위쪽의 `cookStationUse` 함수가 조리 기구를 우클릭할 때마다 불립니다. 지금은 요리 메뉴를 열지만, 이 함수 안을 바꾸면 다른 요리 시스템을 붙일 수 있습니다.

```
function cookStationUse(p: player, kind: text, station: entity):
	# kind: "pot" (가마솥) 또는 "griddle" (철판 화덕)
	cookStart({_station})        # 끓이기/볶기 애니메이션 시작 (계속 되풀이)
	wait 5 seconds
	cookDone({_station})         # 완성 애니메이션
```

| 함수 | 하는 일 |
|---|---|
| `cookStart(station)` | 요리 애니메이션 시작. `cookDone`/`cookStop`까지 2초마다 되풀이, 요리 중 표시 |
| `cookDone(station)` | 완성 애니메이션 + 소리, 요리 중 표시 해제 |
| `cookStop(station)` | 그냥 멈춤 (취소, 실패), 요리 중 표시 해제 |
| `cookStationBusy(station)` | 요리 중이면 `true` (요리 중에는 회수 안 됨) |
| `cookStationKind(entity)` | `"pot"` / `"griddle"` / `""` |
| `cookStationGive(player, kind)` | 설치 아이템 주기 |

## 참고

- 모델(BetterModel 히트박스)을 눌러도 BetterModel이 바탕 갑옷 거치대를 누른 것으로 넘겨 주므로, 스크립트의 `on right click on armor stand`가 받습니다.
- 갑옷 거치대에 손에 든 물건이 걸리는 바닐라 동작은 스크립트가 막습니다.
- 요리 중 표시는 메모리에만 있어서 서버를 다시 켜면 풀립니다 (애니메이션도 멈춥니다).
- WorldGuard 보호 구역에서는 WorldGuard 설정에 따라 설치나 우클릭이 막힐 수 있습니다.
