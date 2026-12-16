execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[1.4f,1f,5f]}}
execute if score @s fist_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_streak_1"}}}
execute if score @s fist_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_streak_2"}}}
execute if score @s fist_age matches 8 run kill @s
