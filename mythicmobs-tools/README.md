# 몹 모델 생성 스크립트

Blockbench 모델(`.bbmodel`)을 코드로 만드는 스크립트입니다. Python 3과 Pillow가 필요합니다.

```bash
python3 mythicmobs-tools/elephant.py   # -> mythicmobs-elephant/elephant.bbmodel, elephant.png
python3 mythicmobs-tools/trex.py       # -> mythicmobs-trex/trex.bbmodel, trex.png
python3 mythicmobs-tools/shark.py      # -> mythicmobs-shark/shark.bbmodel, shark.png
python3 mythicmobs-tools/bluewhale.py  # -> mythicmobs-bluewhale/bluewhale.bbmodel, bluewhale.png
python3 mythicmobs-tools/mammoth.py    # -> mythicmobs-mammoth/mammoth.bbmodel, mammoth.png
python3 mythicmobs-tools/crocodile.py  # -> mythicmobs-crocodile/crocodile.bbmodel, crocodile.png
python3 mythicmobs-tools/troodon.py    # -> mythicmobs-troodon/troodon.bbmodel, troodon.png
python3 mythicmobs-tools/bison.py      # -> mythicmobs-bison/bison.bbmodel, bison.png
python3 mythicmobs-tools/grizzly.py    # -> mythicmobs-grizzly/grizzly.bbmodel, grizzly.png
python3 mythicmobs-tools/moose.py      # -> mythicmobs-moose/moose.bbmodel, moose.png
python3 mythicmobs-tools/rattlesnake.py  # -> mythicmobs-rattlesnake/rattlesnake.bbmodel, rattlesnake.png
python3 mythicmobs-tools/eagle.py        # -> mythicmobs-eagle/eagle.bbmodel, eagle.png
python3 mythicmobs-tools/snowleopard.py  # -> mythicmobs-snowleopard/snowleopard.bbmodel, snowleopard.png
python3 mythicmobs-tools/deer.py         # -> mythicmobs-deer/deer.bbmodel, deer.png
python3 mythicmobs-tools/sealion.py      # -> mythicmobs-sealion/sealion.bbmodel, sealion.png
python3 mythicmobs-tools/orca.py         # -> mythicmobs-orca/orca.bbmodel, orca.png
python3 mythicmobs-tools/salamander.py   # -> mythicmobs-salamander/salamander.bbmodel, salamander.png
python3 mythicmobs-tools/enderleviathan.py  # -> mythicmobs-enderleviathan/enderleviathan.bbmodel, enderleviathan.png
python3 mythicmobs-tools/voidstalker.py   # -> mythicmobs-voidstalker/voidstalker.bbmodel, voidstalker.png
python3 mythicmobs-tools/chorusgolem.py   # -> mythicmobs-chorusgolem/chorusgolem.bbmodel, chorusgolem.png
python3 mythicmobs-tools/voidjelly.py     # -> mythicmobs-voidjelly/voidjelly.bbmodel, voidjelly.png
python3 mythicmobs-tools/skymanta.py     # -> mythicmobs-skymanta/skymanta.bbmodel, skymanta.png
python3 mythicmobs-tools/seraph.py       # -> mythicmobs-seraph/seraph.bbmodel, seraph.png
python3 mythicmobs-tools/skylion.py      # -> mythicmobs-skylion/skylion.bbmodel, skylion.png
python3 mythicmobs-tools/volcanotortoise.py  # -> mythicmobs-volcanotortoise/volcanotortoise.bbmodel, volcanotortoise.png
python3 mythicmobs-tools/plumwraith.py   # -> mythicmobs-plumwraith/plumwraith.bbmodel, plumwraith.png (벚꽃 신사 보스)
python3 mythicmobs-tools/voidsovereign.py  # -> mythicmobs-voidsovereign/voidsovereign.bbmodel, voidsovereign.png (엔드 최종 보스)
python3 mythicmobs-tools/natural_spawns.py  # -> natural-spawns/ (RandomSpawns 를 읽어 Skript 자연 스포너 + 바이옴 태그 데이터팩, 몹 파일에 cmob 표시 줄)
python3 mythicmobs-tools/statues.py        # -> 신전 석상 (천국 heaven:angel_statue, 지옥 hell:demon_statue) 아이템 모델 + 리소스팩 zip. 그 뒤 make_heaven.py, make_hell_temple.py
python3 mythicmobs-tools/cookpot.py      # -> mythicmobs-cookpot/cookpot.bbmodel, cookpot.png (조리 기구)
python3 mythicmobs-tools/cookgriddle.py  # -> mythicmobs-cookgriddle/cookgriddle.bbmodel, cookgriddle.png (조리 기구)
```

- `bbmodel_lib.py`: 공통 라이브러리. 큐브, 뼈, 박스 UV 텍스처 배치, 애니메이션 저장을 담당합니다.
- 텍스처 방향: 윗면(`up`)은 y가 작은 쪽이 앞(북쪽, -Z), 아랫면(`down`)은 y가 작은 쪽이 뒤(남쪽)입니다. 모델은 -Z 쪽을 봅니다.
- 크기, 색, 애니메이션 각도를 바꾸려면 각 스크립트의 숫자를 고치고 다시 실행하면 됩니다.
- 스크립트를 다시 실행하면 `.bbmodel`이 덮어써집니다. Blockbench에서 직접 고친 내용은 사라지니, 둘 중 한 가지 방법으로만 고치세요.

## 참고
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
