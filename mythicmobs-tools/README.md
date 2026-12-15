# 몹 모델 생성 스크립트

Blockbench 모델(`.bbmodel`)을 코드로 만드는 스크립트입니다. Python 3과 Pillow가 필요합니다.

```bash
python3 mythicmobs-tools/elephant.py   # -> mythicmobs-elephant/elephant.bbmodel, elephant.png
python3 mythicmobs-tools/trex.py       # -> mythicmobs-trex/trex.bbmodel, trex.png
python3 mythicmobs-tools/shark.py      # -> mythicmobs-shark/shark.bbmodel, shark.png
python3 mythicmobs-tools/bluewhale.py  # -> mythicmobs-bluewhale/bluewhale.bbmodel, bluewhale.png
```

- `bbmodel_lib.py`: 공통 라이브러리. 큐브, 뼈, 박스 UV 텍스처 배치, 애니메이션 저장을 담당합니다.
- 크기, 색, 애니메이션 각도를 바꾸려면 각 스크립트의 숫자를 고치고 다시 실행하면 됩니다.
- 스크립트를 다시 실행하면 `.bbmodel`이 덮어써집니다. Blockbench에서 직접 고친 내용은 사라지니, 둘 중 한 가지 방법으로만 고치세요.
