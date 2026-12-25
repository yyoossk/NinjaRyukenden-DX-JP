# random play in every area on the original ROM / the patched ROM: engine invariants
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from geo2 import attr,M
from multiprocessing import Pool
def one(a):
    rom,st,m,s,seed,N=a; g=start(rom,st,s,m); g.cmd('render 0'); r=random.Random(seed+100); W=M[s][0]
    ev={}; run={}
    def hit(k,t,info):
        run[k]=run.get(k,0)+1
        if run[k]==3: ev.setdefault(k,[]).append((t,info))
    mx=[0,0,0]
    for t in range(N):
        if t%6==0:
            g.up('RLUDAB'); g.down(r.choice(['R','RA','RA','RA','L','LA','RB','UA','D','DA','RUB','UB','A','B','LB','DB','R']))
        if r.random()<.004: g.press('S',4,r.randrange(4,40)); g.press('S',4,4)
        g.wait(2); s2=g.peek(0xc001,2); 
        if s2!=[4,10]: run={}; continue
        o=g.peek(0xffc0,16); c=g.peek(0xc081,1)[0]; h=g.peek(0xc094,8); n=g.peek(0xfffc,3)
        ob=[g.peek(0xc280,128),g.peek(0xc400,256),g.peek(0xc300,256)]
        cnt=[sum(1 for i in range(0,128,16) if ob[0][i]),sum(1 for i in range(0,256,32) if ob[1][i]),sum(1 for i in range(0,256,16) if ob[2][i])]
        for i,k in enumerate(('shots','enemies','effects')):
            if n[i]!=cnt[i]: hit('count '+k,t,(n[i],cnt[i]))
            else: run['count '+k]=0
        X,Y=o[8]<<8|o[9],o[10]<<8|o[11]
        inside=all(attr(W,((X+dx)>>8)&255,((Y+dy)>>8)&255)&2 for dx in(0,) for dy in(0x20,0x100))
        side=any(attr(W,((X+dx)>>8)&255,((Y+dy)>>8)&255)&2 for dx in(-0x90,0x70) for dy in((0x20,0x180)))
        for k,v in(('inside wall',inside),('side in wall',side and c!=2)):
            if v and not h[0]: hit(k,t,(hex(X),hex(Y),c))
            else: run[k]=0
        if h[7]<3: g.poke(0xc09b,6)
    f=(g.peek(0xc070,1),g.peek(0xc001,2)); g.close(); return s,seed,ev,f
if __name__=='__main__':
    rom,st,m=sys.argv[1:4]; N=int(sys.argv[4]); T={}
    with Pool(2) as p:
        for s,k,ev,f in p.imap_unordered(one,[(rom,st,m,s,k,N) for s in M for k in range(int(sys.argv[5]),int(sys.argv[6]))]):
            for e in ev: T[e]=T.get(e,0)+len(ev[e])
            if ev: print(s,k,{e:(len(v),v[:2]) for e,v in ev.items()},f,flush=True)
    print(rom,'total',T)
