execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[2.4f,2.4f,1f]}}
execute if score @s swords_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_1"}}}
execute if score @s swords_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_2"}}}
execute if score @s swords_age matches 8 run kill @s
