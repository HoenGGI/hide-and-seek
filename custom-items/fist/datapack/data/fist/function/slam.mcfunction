# 진각 착지: 갈라지는 바닥 + 충격파 두 겹 + 빛기둥 + 오라 + 튀는 돌 조각
summon minecraft:item_display ~ ~0.06 ~ {Tags:["fist_fx","ffx_quake","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_quake"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.5f,1f,1.5f]}}
summon minecraft:item_display ~ ~0.1 ~ {Tags:["fist_fx","ffx_shock_g","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_shock"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
summon minecraft:item_display ~ ~0.12 ~ {Tags:["fist_fx","ffx_shock_g2","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_shock"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["fist_fx","ffx_pillar","ffx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_pillar"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0.1f,0f],scale:[0.8f,0.2f,1f]}}
function fist:aura
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.7
playsound minecraft:entity.warden.attack_impact player @a ~ ~ ~ 1 0.8
playsound minecraft:block.deepslate.break player @a ~ ~ ~ 1 0.6
particle minecraft:explosion ~ ~0.3 ~ 1.5 0.1 1.5 0 4
particle minecraft:dust{color:[0.62f,0.22f,1.0f],scale:1.4f} ~ ~0.3 ~ 2.5 0.2 2.5 0 50
particle minecraft:large_smoke ~ ~0.2 ~ 2 0.1 2 0.05 25
particle minecraft:block{block_state:{Name:"minecraft:deepslate"}} ~ ~0.2 ~ 2 0.2 2 0.5 80
