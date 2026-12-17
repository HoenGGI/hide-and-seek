# 치유받음: 머리 위 치유 십자 + 발밑 꽃 고리 + 하트
summon minecraft:item_display ~ ~2 ~ {Tags:["staffs_fx","tfx_hpop","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_hcross"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.3f,0.3f,1f]}}
summon minecraft:item_display ~ ~0.06 ~ {Tags:["staffs_fx","tfx_hring","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_sring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1 1.8
playsound minecraft:entity.player.levelup player @a ~ ~ ~ 0.4 1.9
particle minecraft:heart ~ ~1.8 ~ 0.4 0.3 0.4 0 3
particle minecraft:happy_villager ~ ~1 ~ 0.4 0.6 0.4 0 10
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~1 ~ 0.4 0.6 0.4 0 10
