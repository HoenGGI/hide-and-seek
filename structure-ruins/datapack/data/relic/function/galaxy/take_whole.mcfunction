tag @s remove relic.full
give @a[tag=relic.user,limit=1] minecraft:debug_stick[minecraft:item_model="fragment:galaxy",minecraft:custom_name={text:"은하의 조각",color:"aqua",italic:false},minecraft:lore=[{text:"차원의 조각 · 네 세계",color:"aqua",italic:false},{text:"",color:"gray",italic:false},{text:"네 조각이 다시 하나가 된 둥근 인장",color:"gray",italic:false},{text:"태양 대신전의 은하 제단에 꽂을 수 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"흩어진 네 세계가 다시 한 하늘 아래 돈다",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"galaxy"}}]
item replace entity @n[type=minecraft:item_display,tag=relic.whole,distance=..4] contents with minecraft:air
data merge entity @n[type=minecraft:item_display,tag=relic.whole,distance=..4] {start_interpolation:0,interpolation_duration:0,transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0.0f,1.0f],scale:[0.01f,0.01f,0.01f],right_rotation:[0f,0f,0f,1f]}}
playsound minecraft:block.beacon.deactivate block @a[distance=..48] ~ ~2.2 ~ 1 1.2
particle minecraft:reverse_portal ~ ~2.2 ~ 0.8 0.8 0.8 0.05 40
tellraw @a[tag=relic.user,limit=1] [{"text": "은하의 조각", "color": "aqua"}, {"text": "을 뺐다.", "color": "gray"}]
