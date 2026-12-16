execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[7.5f,1f,7.5f],left_rotation:{angle:0.6981f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:1.3963f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:2.0944f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 45 run data merge entity @s {start_interpolation:0,interpolation_duration:15,transformation:{left_rotation:{angle:2.618f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 52 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_frost_1"}}}
execute if score @s staffs_age matches 57 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_frost_2"}}}
execute if score @s staffs_age matches 62 run kill @s
