execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[0.15f,0.15f,1f],left_rotation:{angle:2.9671f,axis:[0f,0f,1f]}}}
execute if score @s swords_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_gem_1"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_gem_2"}}}
execute if score @s swords_age matches 7 run kill @s
