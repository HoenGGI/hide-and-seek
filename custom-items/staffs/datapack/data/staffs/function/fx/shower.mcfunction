execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[10.5f,1f,10.5f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 6 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 16 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:4.1888f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 26 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 36 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:7.3304f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 44 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_c_1"}}}
execute if score @s staffs_age matches 47 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_c_2"}}}
execute if score @s staffs_age matches 50 run kill @s
