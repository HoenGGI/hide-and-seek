execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[5f,5f,1f],left_rotation:{angle:0.6981f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_boom_1"}}}
execute if score @s staffs_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_boom_2"}}}
execute if score @s staffs_age matches 10 run kill @s
