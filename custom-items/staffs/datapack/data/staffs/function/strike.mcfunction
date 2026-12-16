# 벼락 한 번: 하늘에서 내리꽂는 벼락 + 그을린 바닥 + 전기 불꽃
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_thunder","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_thunder"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,8f,0f],scale:[2.2f,16f,1f]}}
summon minecraft:item_display ~ ~0.07 ~ {Tags:["staffs_fx","tfx_scorch","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_scorch"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1f,1f,1f]}}
summon minecraft:item_display ~ ~0.6 ~ {Tags:["staffs_fx","tfx_spark","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_spark"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.lightning_bolt.thunder player @a ~ ~ ~ 0.7 1.3
playsound minecraft:entity.lightning_bolt.impact player @a ~ ~ ~ 1 1
particle minecraft:electric_spark ~ ~0.5 ~ 1.5 0.6 1.5 0.4 50
particle minecraft:dust{color:[1.0f,0.9f,0.3f],scale:1.2f} ~ ~0.5 ~ 1.5 0.4 1.5 0 20
particle minecraft:large_smoke ~ ~0.3 ~ 1 0.2 1 0.02 10
