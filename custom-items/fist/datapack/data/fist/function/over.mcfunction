# 극복의 힘 (realm.sk): 3배 피해가 들어갈 때 맞은 대상 앞, 가슴 높이에 보라색 임팩트
# execute as <때린 플레이어> at <맞은 대상> run function fist:over
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1 ^-0.75 {Tags:["fist_fx","ffx_over_crack","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_crack"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1 ^-0.7 {Tags:["fist_fx","ffx_over_flash","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_flash"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1 ^-0.65 {Tags:["fist_fx","ffx_over_impact","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_impact"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.45f,0.45f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1 ^-0.6 {Tags:["fist_fx","ffx_over_shock","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_shock"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.warden.attack_impact player @a ~ ~ ~ 0.7 1.5
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 1 0.6
playsound minecraft:entity.player.attack.crit player @a ~ ~ ~ 1 0.8
particle minecraft:dust{color:[0.72f,0.35f,1.0f],scale:1.5f} ~ ~1 ~ 0.35 0.45 0.35 0 14
particle minecraft:reverse_portal ~ ~1 ~ 0.2 0.3 0.2 0.4 18
