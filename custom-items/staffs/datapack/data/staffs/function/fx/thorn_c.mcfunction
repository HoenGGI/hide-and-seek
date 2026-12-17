execute if score @s staffs_age matches 2 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.75f,0f],scale:[2.2f,3.6f,1f]}}
execute if score @s staffs_age matches 54 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{translation:[0f,0f,0f],scale:[2.2f,0.01f,1f]}}
execute if score @s staffs_age matches 56 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_thorn_1"}}}
execute if score @s staffs_age matches 58 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_thorn_2"}}}
execute if score @s staffs_age matches 60 run kill @s
