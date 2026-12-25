# every boss room, long random play: does the boss leave the room for good? does its state machine hang?
import sys,random; sys.path[:0]=['tools','test']
from jump import *
from multiprocessing import Pool
def run(a):
    s,seed=a; g=start('work/nrd.gbc','n',s,'cgb'); g.cmd('render 0'); r=random.Random(seed); off=0;mo=0;hold=0;mh=0;last=None;sts=set();ty=None
    for t in range(700):
        g.up('RLUDAB'); g.down(r.choice(['R','L','RA','LA','A','UA','D','B','AB','L','R'])); g.wait(8); g.poke(0xc09b,6)
        if g.peek(0xc001,2)!=[4,10]: break
        obj=g.peek(0xc400,256); cam=g.peek(0xffec,3); b=[obj[i:i+32] for i in range(0,256,32) if obj[i] and obj[i+17]>8 or (obj[i] and obj[i+1] in(0x2c,0x2f,0x33,0x3d,0x17))]
        for i in range(0,256,32): g.poke(0xc411+i,max(obj[i+17],40)) if obj[i] and obj[i+17]>8 else 0
        if not b: off+=1; mo=max(mo,off); continue
        b=max(b,key=lambda v:v[17]); ty=b[1]; sts.add(b[2]); x=(b[8]-cam[0])&255; y=(b[10]-cam[2])&255
        if x>24 and x<250 or y>20 and y<248: off+=1
        else: off=0
        mo=max(mo,off); hold=hold+1 if b[2]==last else 0; last=b[2]; mh=max(mh,hold)
    g.close(); return s,seed,'type',ty and hex(ty),'states',sorted(sts),'longest off-screen(frames)',mo*8,'longest one state',mh*8,'steps',t
if __name__=='__main__':
    with Pool(2) as p:
        for r in p.imap_unordered(run,[(s,k) for s in(11,15) for k in(0,1)]): print(*r,flush=True)
