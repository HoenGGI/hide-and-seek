execute if score @s swords_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[5.5f,3.2f,1f]}}
execute if score @s swords_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_1"}}}
execute if score @s swords_age matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_2"}}}
execute if score @s swords_age matches 14 run kill @s
