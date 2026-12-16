# X자 베기 2: 이빨이 다문 자리에 쾅 + 가는 베기 두 획이 차례로 그어져 X
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.1 {Tags:["swords_fx","wfx_slash_a","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_slash_0"}},transformation:{left_rotation:{angle:-0.7854f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[5f,3.2f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.15 {Tags:["swords_fx","wfx_slash_b","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_slash_0"}},transformation:{left_rotation:{angle:0.7854f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0f,3.2f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.ravager.attack player @a ~ ~ ~ 1 0.9
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1.2 0.7
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 1 0.9
execute rotated ~ 0 run particle minecraft:crit ^ ^1.2 ^2.2 0.4 0.4 0.4 0.6 25
execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.2 ^2.2 1 0.4 1 0 3
execute rotated ~ 0 run particle minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f} ^ ^1.2 ^2.2 1.2 0.6 1.2 0 25
