# 얼음 창에 꿰뚫림 / 벽에 부딪힘: 얼음 조각이 튄다
summon minecraft:item_display ~ ~1 ~ {Tags:["staffs_fx","tfx_shard","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_shard"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.glass.break player @a ~ ~ ~ 0.8 1.3
particle minecraft:snowflake ~ ~1 ~ 0.3 0.4 0.3 0.08 14
particle minecraft:block{block_state:{Name:"minecraft:ice"}} ~ ~1 ~ 0.3 0.4 0.3 0 16
