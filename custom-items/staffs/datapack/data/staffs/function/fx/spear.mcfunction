execute if score @s staffs_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_spear_1"}}}
execute if score @s staffs_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_spear_2"}}}
execute if score @s staffs_age matches 3 run kill @s
