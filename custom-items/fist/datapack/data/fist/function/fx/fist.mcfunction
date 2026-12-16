execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{translation:[0f,0f,0.9f],scale:[1.1f,1.1f,1f]}}
execute if score @s fist_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_fist_1"}}}
execute if score @s fist_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_fist_2"}}}
execute if score @s fist_age matches 5 run kill @s
