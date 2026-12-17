execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3.8f,1f,3.8f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s fist_age matches 4 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s fist_age matches 12 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:4.1888f,axis:[0f,1f,0f]}}}
execute if score @s fist_age matches 20 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:5.7596f,axis:[0f,1f,0f]}}}
execute if score @s fist_age matches 22 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_kiring_1"}}}
execute if score @s fist_age matches 25 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_kiring_2"}}}
execute if score @s fist_age matches 28 run kill @s
