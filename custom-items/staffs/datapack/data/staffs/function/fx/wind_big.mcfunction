execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[16f,1f,16f],left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 6 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_wind_1"}}}
execute if score @s staffs_age matches 13 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_wind_2"}}}
execute if score @s staffs_age matches 16 run kill @s
