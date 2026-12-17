execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:1,transformation:{scale:[2.4f,2.4f,1f]}}
execute if score @s fist_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_flash_1"}}}
execute if score @s fist_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_flash_2"}}}
execute if score @s fist_age matches 5 run kill @s
