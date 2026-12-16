execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.45f,0f],scale:[2.4f,3f,1f]}}
execute if score @s fist_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_haze_1"}}}
execute if score @s fist_age matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_haze_2"}}}
execute if score @s fist_age matches 15 run kill @s
