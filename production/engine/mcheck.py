import sys, json
from PIL import Image
P=json.load(open('engine/poses.json')); names=sys.argv[1].split(','); tiles=[]
for n in names:
    for suf in ['','_open']:
        im=Image.open(f'cut/{n}{suf}.png'); mx,my=P[n]['m']
        bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im)
        tiles.append(bg.crop((mx-130,my-150,mx+130,my+110)).convert('RGB').resize((200,200)))
c=Image.new('RGB',(200*len(tiles),200)); [c.paste(t,(i*200,0)) for i,t in enumerate(tiles)]; c.save(sys.argv[2])
