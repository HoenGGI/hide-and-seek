execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[7f,7f,1f],left_rotation:{angle:0.6981f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_bloom_1"}}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_bloom_2"}}}
execute if score @s staffs_age matches 11 run kill @s
