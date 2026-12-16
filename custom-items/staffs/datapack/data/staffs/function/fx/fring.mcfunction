execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[6.5f,1f,6.5f],left_rotation:{angle:0.5236f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_fring_1"}}}
execute if score @s staffs_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_fring_2"}}}
execute if score @s staffs_age matches 14 run kill @s
