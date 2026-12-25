import sys; sys.path[:0]=['tools','test']
from jump import *
from multiprocessing import Pool
def run(a):
    rom,st,m,ry,dx=a
    g=start(rom,st,15,m); g.cmd('render 0'); got=0; mx=0; out=None
    for t in range(3000):
        g.wait(1); g.poke(0xc09b,6); b=g.peek(0xc400,32)
        if b[1]!=0x3d: continue
        if b[2]==4 and not got:      # just before it aims: Ryu is at this height
            g.poke(0xffc8,(b[8]+dx)&255); g.poke(0xffca,ry); g.poke(0xffcb,0); 
        if b[2]==5 and not got: got=t; out=(b[13],b[14])
        if got and b[2]!=5: r=(ry-0x95,dx,'aim(vx,vy)',out,'dive took',t-got,'frames'); break
        if got and t-got>900: r=(ry-0x95,dx,'aim(vx,vy)',out,'BOSS NEVER CAME BACK, pos',hex(b[8]),hex(b[10])); break
    else: r=(ry-0x95,dx,'none',b[2])
    g.close(); return (rom.split('/')[-1],)+r
if __name__=='__main__':
    J=[(rom,st,m,ry,dx) for rom,st,m in((sys.argv[1],'n','cgb'),) for ry in (0x93,0x94,0x95,0x96,0x97,0x98) for dx in(3,8)]
    with Pool(2) as p:
        for r in p.imap(run,J): print(*r,flush=True)
