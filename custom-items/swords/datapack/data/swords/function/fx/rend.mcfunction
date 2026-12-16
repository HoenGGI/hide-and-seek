execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[5.5f,5.5f,1f]}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_rend_1"}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_rend_2"}}}
execute if score @s swords_age matches 9 run kill @s
