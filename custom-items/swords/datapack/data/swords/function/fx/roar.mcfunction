execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[14f,1f,14f],left_rotation:{angle:0.6981f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_roar_1"}}}
execute if score @s swords_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_roar_2"}}}
execute if score @s swords_age matches 13 run kill @s
