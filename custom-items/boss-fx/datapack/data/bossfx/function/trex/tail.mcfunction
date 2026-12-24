tag @s remove bfx
summon minecraft:item_display ~ ~1 ~ {Tags:["bossfx","bossfx_new"],brightness:{sky:15,block:15},view_range:3f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:arc_dust_0","minecraft:custom_data":{k:"t_tail"}}},transformation:{translation:[0f,0f,5.04f],left_rotation:[0f,0f,0f,1f],scale:[14f,1f,14f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ~ ~0.35 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:shock_dust_0","minecraft:custom_data":{k:"t_shock_s"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[3f,1f,3f],right_rotation:[0f,0f,0f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=bossfx_new,distance=..40] run rotate @s ~ ~
tag @e[type=minecraft:item_display,tag=bossfx_new] remove bossfx_new
