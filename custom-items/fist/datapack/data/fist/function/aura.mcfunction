# 기술을 쓸 때 몸을 감싸는 보라 오라 (일렁이는 불꽃 + 빛무리 + 발밑 기 고리)
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_haze","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_haze"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.25f,0f],scale:[1.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_aura","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_aura0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.2f,0f],scale:[1.6f,0.4f,1f]}}
summon minecraft:item_display ~ ~0.05 ~ {Tags:["fist_fx","ffx_kiring","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_kiring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.5f,1f,0.5f]}}
particle minecraft:dust{color:[0.62f,0.22f,1.0f],scale:1.4f} ~ ~1 ~ 0.4 0.6 0.4 0 20
particle minecraft:witch ~ ~1 ~ 0.4 0.6 0.4 0.1 12
particle minecraft:reverse_portal ~ ~0.2 ~ 0.4 0.1 0.4 0.05 20
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 0.5 1.8
