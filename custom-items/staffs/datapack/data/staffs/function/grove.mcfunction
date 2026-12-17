# 숲의 심판: 발밑에 큰 숲 마법진
summon minecraft:item_display ~ ~0.08 ~ {Tags:["staffs_fx","tfx_grove","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_n"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 1 1.4
playsound minecraft:block.azalea_leaves.break player @a ~ ~ ~ 1 0.6
playsound minecraft:entity.evoker.prepare_summon player @a ~ ~ ~ 0.6 1.6
particle minecraft:dust{color:[0.45f,0.9f,0.5f],scale:1.2f} ~ ~0.3 ~ 4 0.2 4 0 80
