execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[7f,1f,7f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 4 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:2.0944f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_2"}}}
execute if score @s swords_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_3"}}}
execute if score @s swords_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_4"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_5"}}}
execute if score @s swords_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_6"}}}
execute if score @s swords_age matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_7"}}}
execute if score @s swords_age matches 14 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_sigil_8"}}}
execute if score @s swords_age matches 16 run kill @s
