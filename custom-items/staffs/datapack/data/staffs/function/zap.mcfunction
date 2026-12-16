# 번개 줄기: function staffs:zap {x:..,y:..,z:..,l:..,h:..} (지금 자리 -> x y z)
$summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_zap","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_zap"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,$(h)f],scale:[0.7f,1f,$(l)f]}}
$summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_zap","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_zap"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,$(h)f],scale:[1f,0.7f,$(l)f]}}
$execute as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing $(x) $(y) $(z)
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
particle minecraft:electric_spark ~ ~ ~ 0.15 0.15 0.15 0.3 6
