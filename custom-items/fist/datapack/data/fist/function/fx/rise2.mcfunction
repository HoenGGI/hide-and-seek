execute if score @s fist_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.3f,0f],scale:[2.6f,2.6f,1f]}}
execute if score @s fist_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_rise_1"}}}
execute if score @s fist_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_rise_2"}}}
execute if score @s fist_age matches 10 run kill @s
