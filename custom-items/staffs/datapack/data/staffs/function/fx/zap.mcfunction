execute if score @s staffs_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_zap_1"}}}
execute if score @s staffs_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_zap"}}}
execute if score @s staffs_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_zap_2"}}}
execute if score @s staffs_age matches 5 run kill @s
