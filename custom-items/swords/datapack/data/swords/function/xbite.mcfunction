# X자 베기 1: 앞 2.2칸에 위턱과 아래턱이 나타나 콱 다문다 (3틱 뒤 Skript 가 xslash 를 부른다)
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.2 {Tags:["swords_fx","wfx_jaw_t","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_jaw_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,1.3f,0f],scale:[3.6f,3.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^2.2 {Tags:["swords_fx","wfx_jaw_b","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_jaw_0"}},transformation:{left_rotation:{angle:3.1416f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0.3f,-1.3f,0f],scale:[3.6f,3.6f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 0.5 1.6
playsound minecraft:entity.evoker_fangs.attack player @a ~ ~ ~ 1.2 0.7
