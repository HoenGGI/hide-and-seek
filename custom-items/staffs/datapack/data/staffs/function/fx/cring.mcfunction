execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[8f,1f,8f],left_rotation:{angle:0.6981f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_cring_1"}}}
execute if score @s staffs_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_cring_2"}}}
execute if score @s staffs_age matches 13 run kill @s
