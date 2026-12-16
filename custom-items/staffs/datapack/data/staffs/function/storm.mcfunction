# 천둥벼락 표시: 노린 자리 바닥에 번개 마법진
summon minecraft:item_display ~ ~0.08 ~ {Tags:["staffs_fx","tfx_storm","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_l"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.respawn_anchor.charge player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.evoker.prepare_attack player @a ~ ~ ~ 0.6 1.6
particle minecraft:electric_spark ~ ~0.3 ~ 2 0.1 2 0.1 30
