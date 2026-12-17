# 생명의 나무: 발밑 큰 금빛 마법진 + 하늘로 솟는 빛기둥 (4초)
summon minecraft:item_display ~ ~0.08 ~ {Tags:["staffs_fx","tfx_tree","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_s"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_sbeam","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_sbeam"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[4f,0.01f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 1 1.2
playsound minecraft:block.flowering_azalea.place player @a ~ ~ ~ 1 0.6
playsound minecraft:entity.evoker.prepare_summon player @a ~ ~ ~ 0.6 1.8
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~0.3 ~ 4 0.2 4 0 80
