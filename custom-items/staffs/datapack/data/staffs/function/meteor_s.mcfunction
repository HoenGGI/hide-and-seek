# 유성우의 작은 유성 한 개 (8틱 뒤 닿는다)
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_meteor_s","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_meteor"}},transformation:{left_rotation:{angle:0.4538f,axis:[1f,0f,0f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,12f,5f],scale:[1.6f,3.6f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.phantom.swoop player @a ~ ~ ~ 0.5 1.0
