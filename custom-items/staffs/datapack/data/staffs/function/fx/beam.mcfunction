execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,9f,0f],scale:[5f,18f,1f]}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_beam_1"}}}
execute if score @s staffs_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_beam_2"}}}
execute if score @s staffs_age matches 12 run kill @s
