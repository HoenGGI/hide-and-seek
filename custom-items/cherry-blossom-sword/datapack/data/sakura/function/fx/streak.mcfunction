execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[1.6f,1f,8f]}}
execute if score @s sakura_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_streak_1"}}}
execute if score @s sakura_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_streak_2"}}}
execute if score @s sakura_age matches 8 run kill @s
