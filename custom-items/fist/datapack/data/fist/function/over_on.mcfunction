# 극복의 힘이 켜질 때 (realm.sk, 체력이 30% 이하로 떨어진 순간): 몸에서 보라 오라가 확 타오른다
# execute as <플레이어> at @s run function fist:over_on
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_over_haze","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_haze"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.25f,0f],scale:[1.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_over_aura","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_aura0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.2f,0f],scale:[1.8f,0.4f,1f]}}
summon minecraft:item_display ~ ~0.05 ~ {Tags:["fist_fx","ffx_over_kiring","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_over_kiring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.5f,1f,0.5f]}}
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
particle minecraft:dust{color:[0.72f,0.35f,1.0f],scale:1.6f} ~ ~1 ~ 0.5 0.9 0.5 0 40
particle minecraft:reverse_portal ~ ~1 ~ 0.4 0.8 0.4 0.3 40
particle minecraft:dragon_breath{power:1.0f} ~ ~0.3 ~ 0.6 0.1 0.6 0.02 20
playsound minecraft:entity.warden.heartbeat player @a ~ ~ ~ 1.2 0.9
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 0.7 0.7
playsound minecraft:entity.wither.ambient player @a ~ ~ ~ 0.35 1.6
