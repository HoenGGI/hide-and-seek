# 생명의 나무 마지막: 빛기둥 위로 꽃이 핀다
summon minecraft:item_display ~ ~1.4 ~ {Tags:["staffs_fx","tfx_bloom","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_bloom"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.8
playsound minecraft:entity.player.levelup player @a ~ ~ ~ 0.8 1.4
particle minecraft:totem_of_undying ~ ~1 ~ 3 1 3 0.3 50
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~1 ~ 4 1 4 0.1 80
