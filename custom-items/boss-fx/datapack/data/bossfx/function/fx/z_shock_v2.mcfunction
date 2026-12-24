execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:15,transformation:{left_rotation:[0f,0.5736f,0f,0.8192f],scale:[60f,1f,60f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_volt_1"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_volt_2"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_volt_3"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_volt_4"}}}
execute if score @s bossfx matches 16.. run kill @s
