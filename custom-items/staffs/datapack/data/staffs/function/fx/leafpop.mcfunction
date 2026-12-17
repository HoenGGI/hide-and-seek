execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{translation:[0f,0.5f,0f],scale:[1.1f,1.1f,1f],left_rotation:{angle:1.2217f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_leaf_1"}}}
execute if score @s staffs_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_leaf_2"}}}
execute if score @s staffs_age matches 9 run kill @s
