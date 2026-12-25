# knocked back next to the screen edge: can Ryu leave the screen, and can he then walk away?
import sys; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
S16=lambda v:(v&0xffff)-(0x10000 if v&0x8000 else 0)
out=[]
def go(rom,st,m,s,side,push):
    g=start(rom,st,s,m); 
    def pos():
        h=g.peek(0xffc8,4); c=g.peek(0xffe8,4); return S16((h[0]<<8|h[1])+(c[0]<<8|c[1]))/32,S16((h[2]<<8|h[3])+(c[2]<<8|c[3]))/32
    c=g.peek(0xffe8,2); 
    if side=='R':
        w=(0x1300-(c[0]<<8|c[1]))&0xffff; g.poke(0xffc8,w>>8); g.poke(0xffc9,w&255)
    g.down(side); g.wait(30); a=pos(); tr=[]
    g.poke(0xc094,15)
    for i in range(30):
        g.poke(0xffcd,(0x40 if side=='R' else 0xc0) if push else 0); g.wait(1)
        g.poke(0xc09b,6)
    b=pos(); g.wait(120); d=pos(); g.shot('/tmp/e.png'); out.append(Image.open('/tmp/e.png').convert('RGB'))
    print(rom,s,side,'before',a,'after knock',b,'2s later',d,g.peek(0xc001,2)); g.close()
for s in(2,7,11,15):
    for side in 'LR':
        go('in/jp.gb','j','dmg',s,side,1); 
S=Image.new('RGB',(len(out)*162,146)); [S.paste(x,(i*162,0)) for i,x in enumerate(out)]; S.save('work/q.png')
