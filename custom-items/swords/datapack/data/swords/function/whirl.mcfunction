# 포효 뒤 회전베기: 허리 높이와 가슴 높이에 톱날 호 두 장이 엇갈려 돈다
summon minecraft:item_display ~ ~0.8 ~ {Tags:["swords_fx","wfx_whirl","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_whirl_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[8.5f,1f,8.5f]}}
summon minecraft:item_display ~ ~1.3 ~ {Tags:["swords_fx","wfx_whirl","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_whirl_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,1f,0f]},translation:[0f,0f,0f],scale:[8.5f,1f,8.5f]}}
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1.2 0.6
playsound minecraft:entity.ravager.attack player @a ~ ~ ~ 0.8 1.0
playsound minecraft:item.trident.riptide_1 player @a ~ ~ ~ 0.6 0.7
particle minecraft:sweep_attack ~ ~1 ~ 2 0.3 2 0 8
particle minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f} ~ ~1 ~ 2.5 0.4 2.5 0 40
