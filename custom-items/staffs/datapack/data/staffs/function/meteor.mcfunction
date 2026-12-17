# 유성: 노린 자리 앞쪽 하늘에서 비스듬히 떨어진다 (10틱 뒤 닿는다). 바닥에 떨어질 자리 표시
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_meteor","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_meteor"}},transformation:{left_rotation:{angle:0.5061f,axis:[1f,0f,0f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,15f,7f],scale:[2.4f,5.5f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
summon minecraft:item_display ~ ~0.07 ~ {Tags:["staffs_fx","tfx_mmark","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_c"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:item.trident.riptide_3 player @a ~ ~ ~ 0.6 0.7
playsound minecraft:entity.phantom.swoop player @a ~ ~ ~ 0.8 0.6
particle minecraft:end_rod ~ ~0.3 ~ 1.2 0.1 1.2 0.02 12
