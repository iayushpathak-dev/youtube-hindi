import sys
from PIL import Image, ImageDraw, ImageFont
names=sys.argv[1].split(','); out=sys.argv[2]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
tiles=[]
for n in names:
    im=Image.open(f'cut/{n}.png'); w,h=im.size
    bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im)
    c=bg.crop((0,0,w,min(h,int(h*0.36)))).convert('RGB'); d=ImageDraw.Draw(c)
    for x in range(0,c.width,25): d.line([(x,0),(x,c.height)],fill=(0,180,255) if x%100 else (255,0,0),width=1)
    for y in range(0,c.height,25): d.line([(0,y),(c.width,y)],fill=(0,180,255) if y%100 else (255,0,0),width=1)
    for x in range(0,c.width,100): d.text((x+2,2),str(x),fill=(255,0,0),font=F)
    for y in range(100,c.height,100): d.text((2,y+2),str(y),fill=(255,0,0),font=F)
    d.text((5,c.height-18),n,fill=(0,0,0),font=F); tiles.append(c)
W=sum(t.width for t in tiles)+10*len(tiles); H=max(t.height for t in tiles)
g=Image.new('RGB',(W,H),'grey'); x=0
for t in tiles: g.paste(t,(x,0)); x+=t.width+10
g.save(out)
