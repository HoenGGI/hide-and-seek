execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,2.75f,0f],scale:[1.5f,5.5f,1f]}}
execute if score @s fist_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_pillar_1"}}}
execute if score @s fist_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_pillar_2"}}}
execute if score @s fist_age matches 9 run kill @s
