# 어퍼컷: 오라 + 아래에서 위로 솟구치는 초승달 두 겹 + 앞에 빛기둥 + 섬광
function fist:aura
execute rotated ~ 0 run summon minecraft:item_display ^ ^0.4 ^1.2 {Tags:["fist_fx","ffx_rise","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_rise"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.8f,0.8f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^0.5 ^1.3 {Tags:["fist_fx","ffx_rise2","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_rise"}},transformation:{left_rotation:{angle:0.4363f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^ ^1.7 {Tags:["fist_fx","ffx_pillar","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_pillar"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.1f,0f],scale:[0.6f,0.2f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^1.3 {Tags:["fist_fx","ffx_flash","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_flash"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.3f,0.3f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 1.4
playsound minecraft:entity.player.attack.knockback player @a ~ ~ ~ 1 0.9
playsound minecraft:entity.breeze.wind_burst player @a ~ ~ ~ 0.6 1.8
execute rotated ~ 0 run particle minecraft:dust{color:[0.94f,0.96f,1.0f],scale:1.4f} ^ ^1 ^1.4 0.4 0.8 0.4 0 18
execute rotated ~ 0 run particle minecraft:firework ^ ^1.5 ^1.4 0.3 0.8 0.3 0.3 10
execute rotated ~ 0 run particle minecraft:end_rod ^ ^0.5 ^1.6 0.2 0.1 0.2 0.25 8
