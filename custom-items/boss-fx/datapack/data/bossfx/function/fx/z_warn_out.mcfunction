execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[28.866f,1f,28.866f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_1"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_2"}}}
execute if score @s bossfx matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_3"}}}
execute if score @s bossfx matches 13 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_4"}}}
execute if score @s bossfx matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_5"}}}
execute if score @s bossfx matches 20 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_6"}}}
execute if score @s bossfx matches 23 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:donut_volt_7"}}}
execute if score @s bossfx matches 26.. run kill @s
