tag @s remove bfx
summon minecraft:item_display ~ ~2.6 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:portal_void_0","minecraft:custom_data":{k:"v_gate"}}},transformation:{translation:[0f,0f,0f],left_rotation:[-0.7071f,0f,0f,0.7071f],scale:[0.2f,1f,6f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ~ ~0.35 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:shock_void_0","minecraft:custom_data":{k:"v_shock_s"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[6f,1f,6f],right_rotation:[0f,0f,0f,1f]}}
execute at @a[tag=bfx_t] run function bossfx:void/_blinkto
tag @a remove bfx_t
