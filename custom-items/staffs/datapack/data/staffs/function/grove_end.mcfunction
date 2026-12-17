# 숲의 심판 마지막: 하늘로 솟는 빛기둥 + 사방으로 흩날리는 잎
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_beam","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_beam"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[5f,0.01f,1f]}}
summon minecraft:item_display ~ ~1 ~ {Tags:["staffs_fx","tfx_pop_s","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_star"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[1f,1f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.6 1.6
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.6
playsound minecraft:block.amethyst_cluster.break player @a ~ ~ ~ 1 0.8
particle minecraft:dust{color:[0.45f,0.9f,0.5f],scale:1.2f} ~ ~1 ~ 4 1 4 0.1 120
particle minecraft:end_rod ~ ~3 ~ 0.6 3 0.6 0.05 50
particle minecraft:totem_of_undying ~ ~1 ~ 3 1 3 0.3 40
