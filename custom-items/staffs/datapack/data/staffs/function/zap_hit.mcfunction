# 번개에 맞음: 전기 불꽃
summon minecraft:item_display ~ ~1 ~ {Tags:["staffs_fx","tfx_spark","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_spark"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.lightning_bolt.impact player @a ~ ~ ~ 0.5 1.6
playsound minecraft:block.beacon.deactivate player @a ~ ~ ~ 0.4 2
particle minecraft:electric_spark ~ ~1 ~ 0.3 0.5 0.3 0.3 14
particle minecraft:dust{color:[1.0f,0.9f,0.3f],scale:1.2f} ~ ~1 ~ 0.3 0.5 0.3 0 8
