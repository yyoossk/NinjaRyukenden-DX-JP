import sys; sys.path[:0]=['tools','test']
from jump import *
def t(rom,st,m,kind,health):
    g=start(rom,st,0,m); g.wait(1); 
    o=g.peek(0xffc0,16)
    # hurt first, then drop an item on Ryu
    g.poke(0xc09b,health); g.poke(0xffc0,o[0]|0x40); 
    while g.peek(0xc094,1)[0]==0: g.wait(1)
    f=[1,6,2,0xff,0xff,0,0,0,o[8],o[9],o[10]-1,0,0x14,0,0x10,0,0xff,0,0,0,0,0,kind,0]
    for i,v in enumerate(f): g.poke(0xc400+i,v)
    g.poke(0xfffd,g.peek(0xfffd)[0]+1); L=[]
    for i in range(60): g.wait(2); L.append((g.peek(0xc094,2),g.peek(0xc09b,1)[0],g.peek(0xc093,1)[0]))
    g.close(); r=[]
    for l in L:
        if not r or (l[1],l[2])!=r[-1]: r.append((l[1],l[2]))
    print(rom,'kind',kind,'start health',health,'-> (life,wheel)',r, 'stun',[l[0][0] for l in L][:18])
for rom,st,m in(('in/jp.gb','j','dmg'),('work/nrd.gbc','n','cgb')):
    for k,h in((0,3),(1,3),(2,3),(4,3),(2,1)): t(rom,st,m,k,h)
