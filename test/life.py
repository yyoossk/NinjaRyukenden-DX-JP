# no help (Ryu can die, continue, pause): soft locks, Ryu lost off screen, wrong counters, odd values, every area incl. the elevator
import sys,random; sys.path[:0]=['tools','test']
from jump import *
import os; DF=int(os.environ.get('DF','0'))
from multiprocessing import Pool
def run(a):
    rom,st,m,s,seed,N=a; g=start(rom,st,s,m); g.cmd('render 0'); g.poke(0xc0a4,DF); r=random.Random(seed*77+s); ev={}; off=0; last=None; hold=0; xs=[99,0,99,0]; frz=0
    def E(k,*i): ev.setdefault(k,[0,(t,)+i]); ev[k][0]+=1
    for t in range(N):
        g.up('RLUDABSs')
        if r.random()<.02: g.press('S',4,r.randrange(3,30)); g.press('S',4,2)
        g.down(r.choice(['R','R','RA','RA','L','LA','A','UA','B','RB','RAB','UB','D','DB','U'])); g.wait(6)
        md=g.peek(0xc001,3); life,lives=g.peek(0xc09b,2); nin=g.peek(0xc093)[0]
        h=g.peek(0xffc0,16); c=g.peek(0xffe8,4); a0=g.peek(0xc081)[0]
        if md[:2]==[4,15] or md[0]==0 or lives==0 and md[1]!=10: g.poke(0xc09c,2)
        if life>6 or lives>9 or nin>5: E('value',life,lives,nin)
        if a0>9: E('state',a0)
        S=lambda v:(v&0xffff)-(0x10000 if v&0x8000 else 0); x=S((h[8]<<8|h[9])+(c[0]<<8|c[1]))/32; y=S((h[10]<<8|h[11])+(c[2]<<8|c[3]))/32
        if md[:2]==[4,10]:
            xs[0]=min(xs[0],x); xs[1]=max(xs[1],x); xs[2]=min(xs[2],y); xs[3]=max(xs[3],y)
            if (x<4 or x>158 or y<0) and life: 
                off+=1
                if off==4: E('off',round(x),round(y),a0,g.peek(0xc070)[0])
            else: off=0
            ob=[g.peek(0xc280,128),g.peek(0xc400,256),g.peek(0xc300,256)]; n=g.peek(0xfffc,3); w=[16,32,16]
            cn=[sum(1 for i in range(0,len(ob[k]),w[k]) if ob[k][i]) for k in range(3)]
            if cn!=n:
                frz+=1
                if frz==6: E('count',n,cn)
            else: frz=0
        q=(md,life,lives,h[8:12],c); hold=hold+1 if q==last else 0; last=q
        if hold==200: E('still',md,life,lives,a0,h[8:12])
    f=g.peek(0xc070)[0]; x=g.pc(); g.close(); ev and ev.setdefault('range',[0,[round(v) for v in xs]]); return s,seed,f,ev
if __name__=='__main__':
    c={'j':('in/jp.gb','j','dmg'),'n':('work/nrd.gbc','n','cgb')}[sys.argv[1]]; T={}
    with Pool(2) as p:
        for r in p.imap_unordered(run,[(*c,s,k,int(sys.argv[2])) for k in range(int(sys.argv[3]),int(sys.argv[4])) for s in [18]*2+list(range(19)) if s!=3]):
            for e in r[3]: T[e]=T.get(e,0)+r[3][e][0]
            if r[3]: print(*r,flush=True)
    print('total',T)
