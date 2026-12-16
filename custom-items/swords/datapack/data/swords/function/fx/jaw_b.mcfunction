execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{translation:[0.3f,-0.15f,0f]}}
execute if score @s swords_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:1,transformation:{scale:[4f,4f,1f]},item:{components:{"minecraft:item_model":"swords:fx_jaw_1"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_jaw_2"}}}
execute if score @s swords_age matches 7 run kill @s
