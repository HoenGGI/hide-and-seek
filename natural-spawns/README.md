# 커스텀 몹 자연 스폰 (Skript 스포너)

MythicMobs 의 자연 스폰(RandomSpawns)은 **바닐라 몹이 자연스럽게 생길 때만** 그 확률로 끼어듭니다.
동물은 청크가 처음 생길 때 말고는 거의 새로 생기지 않아서, 확률을 올려도 커스텀 몹이 잘 안 보였습니다.
그래서 Skript 가 직접 **4초마다 플레이어 둘레 24~48칸**에 자리를 골라 몹을 부릅니다.

- 규칙(바이옴, 확률, 쿨타임, 마릿수 제한)은 각 몹 폴더의 `MythicMobs/RandomSpawns/*.yml` 을 그대로 씁니다.
  확률은 이제 "4초마다, 플레이어마다" 굴립니다.
- 바이옴 검사는 데이터팩의 바이옴 태그(`#cmspawn:<규칙>`)로 바닐라 명령어가 합니다. 월드 이름이 `world` 가 아니어도 됩니다.
- 플레이어 둘레 64칸에 커스텀 몹이 10마리 이상이면 더 부르지 않고, 다른 플레이어 16칸 안에는 부르지 않습니다.
- 몹이 생기면 몹 파일의 `addtag` 줄이 `cmob`, `cmobk_<이름>` 표시를 붙여서 마릿수를 셉니다.
- MythicMobs RandomSpawns 도 그대로 둡니다 (같은 표시로 세므로 마릿수 제한은 함께 지켜집니다).

## 설치

1. `자연스폰_데이터팩.zip` -> `world/datapacks/` (서버를 다시 켜거나 `/reload`)
2. `skript/natural_spawns.sk` -> `plugins/Skript/scripts/` -> `/sk reload natural_spawns`
3. 몹 파일(`plugins/MythicMobs/Mobs/*.yml`)도 새 것으로 바꾸고 `/mm reload` (표시 붙이는 줄이 들어 있음)

`서버용_전체.zip` 에 모두 들어 있습니다.

## 명령어 (오피)

- `/자연스폰`: 지금 월드 종류, 규칙 수, 주변 커스텀 몹 수
- `/자연스폰 끄기`, `/자연스폰 켜기`

많이 / 적게 나오게 하려면 `natural_spawns.sk` 맨 위 `options` 의 `mult` (2 = 두 배), `interval`, `area_cap` 을 바꿉니다.

## 규칙

| 몹 | 월드 | 자리 | 바이옴 | 4초마다 확률 | 쿨타임 | 마릿수 제한 |
|---|---|---|---|---|---|---|
| Bison | overworld | surface | plains, sunflower_plains, meadow | 15% | 20초 | 96칸에 6마리 미만 |
| BlueWhale | overworld | water | deep_ocean, deep_cold_ocean, deep_lukewarm_ocean | 1.2% | 300초 | 256칸에 1마리 미만 |
| ChorusGolem | end | surface | end_highlands, end_midlands | 1.5% | 120초 | 128칸에 1마리 미만 |
| Crocodile | overworld | surface | swamp, mangrove_swamp | 15% | 15초 | 64칸에 3마리 미만 |
| Crocodile | overworld | water | river, swamp, mangrove_swamp | 8% | 20초 | 64칸에 3마리 미만 |
| Deer | overworld | surface | cherry_grove, birch_forest, old_growth_birch_forest, flower_forest, forest, meadow | 18% | 15초 | 64칸에 4마리 미만 |
| Eagle | overworld | surface | windswept_hills, windswept_gravelly_hills, windswept_forest, stony_peaks, jagged_peaks, meadow | 8% | 30초 | 128칸에 2마리 미만 |
| Elephant | overworld | surface | savanna, savanna_plateau, windswept_savanna | 15% | 20초 | 96칸에 3마리 미만 |
| EnderLeviathan | end | surface | end_highlands, end_midlands, small_end_islands, end_barrens | 0.8% | 300초 | 200칸에 1마리 미만 |
| Grizzly | overworld | surface | forest, flower_forest, birch_forest, old_growth_birch_forest, dark_forest | 8% | 30초 | 128칸에 2마리 미만 |
| Mammoth | overworld | surface | snowy_plains, snowy_taiga, ice_spikes, grove, snowy_slopes | 15% | 20초 | 96칸에 3마리 미만 |
| Moose | overworld | surface | taiga, old_growth_pine_taiga, old_growth_spruce_taiga, snowy_taiga | 12% | 25초 | 96칸에 2마리 미만 |
| Orca | overworld | water | cold_ocean, deep_cold_ocean, frozen_ocean, deep_frozen_ocean | 6% | 40초 | 96칸에 3마리 미만 |
| Rattlesnake | overworld | surface | desert, badlands, eroded_badlands, wooded_badlands | 18% | 15초 | 48칸에 3마리 미만 |
| Salamander | overworld | cave | lush_caves | 25% | 10초 | 32칸에 4마리 미만 |
| SeaLion | overworld | surface | beach, stony_shore, snowy_beach | 15% | 20초 | 64칸에 4마리 미만 |
| SeraphGuardian | heaven | surface | heaven:meadow | 2% | 120초 | 128칸에 1마리 미만 |
| Shark | overworld | water | ocean, deep_ocean, warm_ocean, lukewarm_ocean, deep_lukewarm_ocean | 10% | 25초 | 64칸에 2마리 미만 |
| SkyLion | heaven | surface | heaven:meadow | 8% | 30초 | 96칸에 2마리 미만 |
| SkyManta | heaven | surface | heaven:meadow | 15% | 15초 | 96칸에 3마리 미만 |
| SnowLeopard | overworld | surface | snowy_slopes, jagged_peaks, frozen_peaks, grove | 10% | 25초 | 96칸에 2마리 미만 |
| TRex | overworld | surface | jungle, sparse_jungle, bamboo_jungle | 1.5% | 240초 | 192칸에 1마리 미만 |
| Troodon | overworld | deepcave | #is_overworld | 15% | 15초 | 48칸에 4마리 미만 |
| VoidJelly | end | surface | end_highlands, end_midlands, small_end_islands, end_barrens | 10% | 15초 | 64칸에 4마리 미만 |
| VoidStalker | end | surface | end_highlands, end_midlands, small_end_islands, end_barrens | 8% | 20초 | 64칸에 2마리 미만 |
| VolcanoTortoise | nether | ground | basalt_deltas | 0.8% | 300초 | 200칸에 1마리 미만 |

자리: surface 하늘이 보이는 땅 위, water 물속, ground 네더 땅, cave 굴(하늘이 안 보이는 곳), deepcave 굴 + 높이·어두움 조건

## 다시 만들기

`python3 mythicmobs-tools/natural_spawns.py` (RandomSpawns 를 고친 뒤) -> `python3 downloads/make_downloads.py`
