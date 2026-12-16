execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.55f,0f],scale:[2.6f,3.2f,1f]}}
execute if score @s fist_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura1"}}}
execute if score @s fist_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura2"}}}
execute if score @s fist_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura0"}}}
execute if score @s fist_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura1_1"}}}
execute if score @s fist_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura2_1"}}}
execute if score @s fist_age matches 13 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura0_2"}}}
execute if score @s fist_age matches 15 run kill @s
