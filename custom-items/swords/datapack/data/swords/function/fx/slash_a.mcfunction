execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[5.5f,3.2f,1f]}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_2"}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_3"}}}
execute if score @s swords_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_4"}}}
execute if score @s swords_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_5"}}}
execute if score @s swords_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_slash_6"}}}
execute if score @s swords_age matches 11 run kill @s
