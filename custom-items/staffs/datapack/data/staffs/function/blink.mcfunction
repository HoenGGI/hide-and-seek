# 점멸: 떠난 자리 / 도착한 자리 (같은 그림)
summon minecraft:item_display ~ ~0.06 ~ {Tags:["staffs_fx","tfx_blinkring","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_n"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_leafpop","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_leaf"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.enderman.teleport player @a ~ ~ ~ 0.6 1.6
playsound minecraft:block.azalea_leaves.break player @a ~ ~ ~ 1 1.4
particle minecraft:dust{color:[0.45f,0.9f,0.5f],scale:1.2f} ~ ~1 ~ 0.3 0.6 0.3 0 20
particle minecraft:end_rod ~ ~1 ~ 0.2 0.5 0.2 0.04 6
