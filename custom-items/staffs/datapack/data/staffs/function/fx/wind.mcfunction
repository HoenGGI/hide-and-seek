execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[3.4f,1f,3.4f],left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{translation:[0f,1.4f,0f],left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_wind_1"}}}
execute if score @s staffs_age matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_wind_2"}}}
execute if score @s staffs_age matches 15 run kill @s
