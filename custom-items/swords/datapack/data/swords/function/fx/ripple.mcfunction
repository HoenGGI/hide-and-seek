execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[4.5f,4.5f,1f]}}
execute if score @s swords_age matches 1..8 run execute at @s run tp @s ^ ^ ^0.5
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_ripple_1"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_ripple_2"}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_ripple_3"}}}
execute if score @s swords_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_ripple_4"}}}
execute if score @s swords_age matches 10 run kill @s
