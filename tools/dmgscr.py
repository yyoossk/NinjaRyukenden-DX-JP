import sys; sys.path.insert(0,'tools')
from lz import *
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
f=TTFont('third_party/dotgothic16/dotgothic16-japanese-400-normal.woff'); f.flavor=None; f.save('work/dg.ttf')
B=9*0x4000
def rd():
    P=[[0]*160 for _ in range(144)]
    for r in range(18):
        for c in range(20):
            t=x[B+0x2f00+r*32+c]; o=B+(0x3140+t*16)     # 9000.. then 8800..
            for y in range(8):
                for q in range(8): P[r*8+y][c*8+q]=(x[o+2*y]>>(7-q)&1)|((x[o+2*y+1]>>(7-q)&1)<<1)
    return P       # 0 = black ... 3 = white  (BGP 1b)
P=rd()
white=P[0][0]; print('bg idx',white)
b,a=tab(j,1); G,_=dec(j,b,a)
for y in range(0,70):
    for X in range(160): P[y][X]=white
sh={0:white,1:1,2:2,3:3} if white==0 else {0:3,1:2,2:1,3:0}
for y in range(48):
    for X in range(128):
        t=((y>>3)*16+(X>>3))*16+2*(y&7); k=7-(X&7); P[y+12][X+16]=sh[(G[t]>>k&1)|((G[t+1]>>k&1)<<1)]
ink=sh[3]
from_=[[*r] for r in P]
def text(s,X,Y):
    im=Image.new('L',(16*len(s),16),0); ImageDraw.Draw(im).text((0,0),s,font=ImageFont.truetype('work/dg.ttf',16),fill=255,anchor='lt') if 0 else None
    ft=ImageFont.truetype('work/dg.ttf',16); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,-ft.getmetrics()[0]+14),s,font=ft,fill=255)
    for y in range(16):
        for q in range(16*len(s)):
            if im.getpixel((q,y))>127: P[Y+y][X+q]=P[Y+y][X+q+1]=ink
for y in range(70,92):
    for X in range(0,96): P[y][X]=white
text('このゲームは',14,75); text('専用です',14,121)
# encode
tiles={};order=[];m=[]
for r in range(18):
    for c in range(20):
        bt=bytearray()
        for y in range(8):
            v=P[r*8+y][c*8:c*8+8]; bt+=bytes([sum((v[q]&1)<<(7-q) for q in range(8)),sum((v[q]>>1)<<(7-q) for q in range(8))])
        bt=bytes(bt)
        if bt not in tiles: tiles[bt]=len(order); order.append(bt)
        m.append(tiles[bt])
print('tiles',len(order)); assert len(order)<=256
mp=bytearray(0x240)
for r in range(18): mp[r*32:r*32+20]=bytes(m[r*20:r*20+20])
open('work/dmg_tiles.bin','wb').write(b''.join(order).ljust(0x1000,b'\0')); open('work/dmg_map.bin','wb').write(mp)
