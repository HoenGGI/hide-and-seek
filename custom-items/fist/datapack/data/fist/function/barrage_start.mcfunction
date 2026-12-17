# 오의 백열권 시작: 오래 타오르는 큰 오라 (세 겹)
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_haze_long","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_haze"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.25f,0f],scale:[1.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_aura_long","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_aura0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.2f,0f],scale:[1.8f,0.4f,1f]}}
summon minecraft:item_display ~ ~0.05 ~ {Tags:["fist_fx","ffx_kiring_long","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_kiring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.5f,1f,0.5f]}}
particle minecraft:dust{color:[0.94f,0.96f,1.0f],scale:1.4f} ~ ~1 ~ 0.5 0.8 0.5 0 30
particle minecraft:firework ~ ~1 ~ 0.5 0.8 0.5 0.2 20
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 0.8 1.6
playsound minecraft:entity.warden.sonic_charge player @a ~ ~ ~ 0.6 1.6
