# 유성우: 노린 자리 바닥에 큰 성좌 마법진
summon minecraft:item_display ~ ~0.08 ~ {Tags:["staffs_fx","tfx_shower","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_c"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.4
playsound minecraft:block.amethyst_block.resonate player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.evoker.prepare_summon player @a ~ ~ ~ 0.6 1.4
particle minecraft:end_rod ~ ~6 ~ 4 1 4 0.02 40
particle minecraft:dust{color:[0.72f,0.6f,1.0f],scale:1.2f} ~ ~0.3 ~ 4 0.2 4 0 60
