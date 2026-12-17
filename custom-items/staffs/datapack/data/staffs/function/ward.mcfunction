# 보호의 결계: 노린 자리 바닥에 금빛 마법진 (5초)
summon minecraft:item_display ~ ~0.07 ~ {Tags:["staffs_fx","tfx_ward","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_s"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.6
playsound minecraft:block.amethyst_block.resonate player @a ~ ~ ~ 1 1.2
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~0.3 ~ 3 0.2 3 0 50
