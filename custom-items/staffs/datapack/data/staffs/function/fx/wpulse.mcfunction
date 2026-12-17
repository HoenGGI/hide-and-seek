execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:12,transformation:{translation:[0f,1.6f,0f],scale:[8f,1f,8f]}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_1"}}}
execute if score @s staffs_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_2"}}}
execute if score @s staffs_age matches 14 run kill @s
