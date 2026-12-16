# 어퍼컷: 오라 + 앞에서 아래에서 위로 솟구치는 초승달
function fist:aura
execute rotated ~ 0 run summon minecraft:item_display ^ ^0.4 ^1.2 {Tags:["fist_fx","ffx_rise","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_rise"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.8f,0.8f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 1.4
playsound minecraft:entity.player.attack.knockback player @a ~ ~ ~ 1 0.9
execute rotated ~ 0 run particle minecraft:dust{color:[0.62f,0.22f,1.0f],scale:1.4f} ^ ^1 ^1.4 0.4 0.8 0.4 0 18
execute rotated ~ 0 run particle minecraft:witch ^ ^1.5 ^1.4 0.3 0.8 0.3 0.3 10
