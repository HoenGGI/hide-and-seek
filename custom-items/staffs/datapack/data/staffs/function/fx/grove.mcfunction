execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[12f,1f,12f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 7 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:4.1888f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 27 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[13.5f,1f,13.5f],left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 34 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_1"}}}
execute if score @s staffs_age matches 38 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_2"}}}
execute if score @s staffs_age matches 42 run kill @s
