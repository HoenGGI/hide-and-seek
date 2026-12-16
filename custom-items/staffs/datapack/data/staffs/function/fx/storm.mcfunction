execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[6.5f,1f,6.5f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 13 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:4.1888f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 24 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_l_1"}}}
execute if score @s staffs_age matches 27 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_l_2"}}}
execute if score @s staffs_age matches 30 run kill @s
