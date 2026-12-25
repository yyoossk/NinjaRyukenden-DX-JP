# the elevator of the last area with the fixed ROM and the original: same random keys; does the ride work, does Ryu ever stick in a wall or leave the screen?
import sys,random; sys.path[:0]=['tools','test']
from jump import *
from multiprocessing import Pool
S16=lambda v:(v&0xffff)-(0x10000 if v&0x8000 else 0)
def run(a):
    rom,st,m,seed=a; g=start(rom,st,18,m); g.cmd('render 0'); r=random.Random(seed); d=0; stuck=ms=0; out=0; p=None; act=0; top=None; x=80
    for t in range(2600):
        if t%2==0: g.up('RLUDAB'); k=('L' if x>90 else 'R' if x<70 else r.choice(['','','A','B','UA','D','LB','RB','R','L','DB','UB']) if t%8<2 else ''); g.down(k) if k else 0
        g.wait(4); g.poke(0xc09b,6); g.poke(0xc095,0x18)
        md=g.peek(0xc001,2)
        if md!=[4,10]: d+=md!=p; p=md; continue
        p=md; h=g.peek(0xffc8,4); c=g.peek(0xffe8,4); x=S16((h[0]<<8|h[1])+(c[0]<<8|c[1]))/32; y=S16((h[2]<<8|h[3])+(c[2]<<8|c[3]))/32
        if x<4 or x>156 or y<-30: out+=1
        q=(h[:2],k); stuck=stuck+1 if k in('R','L') and act and act==h[:2] and 14<x<146 else 0; ms=max(ms,stuck); act=h[:2]
        if g.peek(0xffec,4)[2]==63 and top is None: top=t
    x=g.pc(); g.close(); return rom,seed,'mode changes',d,'boss room at step',top,'longest blocked',ms,'outside',out,x
with Pool(2) as p:
    for r in p.imap(run,[(a,b,c,s) for s in range(4) for a,b,c in(('work/nrd.gbc','n','cgb'),('in/jp.gb','j','dmg'))]): print(*r,flush=True)
