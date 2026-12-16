# X자 베기: 앞 2.2칸에 크게 찢는 베기 두 장을 X 로 엇갈려 + 할퀸 자국
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.2 {Tags:["swords_fx","wfx_rend","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_rend"}},transformation:{left_rotation:{angle:0.6981f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.2 {Tags:["swords_fx","wfx_rend","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_rend"}},transformation:{left_rotation:{angle:-0.6981f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.4 {Tags:["swords_fx","wfx_claw","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_claw"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1.2 0.7
playsound minecraft:entity.ravager.attack player @a ~ ~ ~ 0.8 1.2
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 1 0.9
execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.2 ^2.2 1 0.4 1 0 3
execute rotated ~ 0 run particle minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f} ^ ^1.2 ^2.2 1.2 0.6 1.2 0 25
