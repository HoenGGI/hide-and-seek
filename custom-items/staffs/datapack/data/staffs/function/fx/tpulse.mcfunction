execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{translation:[0f,0.8f,0f],scale:[13f,1f,13f]}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_1"}}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_2"}}}
execute if score @s staffs_age matches 11 run kill @s
