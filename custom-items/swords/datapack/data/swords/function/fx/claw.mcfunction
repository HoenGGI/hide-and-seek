execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[2.4f,2.4f,1f]}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_2"}}}
execute if score @s swords_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_3"}}}
execute if score @s swords_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_4"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_5"}}}
execute if score @s swords_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_claw_6"}}}
execute if score @s swords_age matches 7 run kill @s
