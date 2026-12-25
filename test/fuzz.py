# random play: counts landings that stop Ryu, embeddings in walls, stuck, damage cancelled
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from geo2 import attr,M
from multiprocessing import Pool
def one(a):
    rom,st,m,s,seed,N=a
    g=start(rom,st,s,m); g.cmd('render 0'); r=random.Random(seed); W=M[s][0]
    stop=land=emb=0; ev=[]; p=None; canc=0; still=0; pc94=0; ph=6; hurt=0
    keys=''
    for t in range(N):
        if t%7==0:
            g.up('RLUDAB'); keys=r.choice(['R','R','RA','RA','RA','L','LA','RB','UA','D','DA','RUB','U','A','B']); g.down(keys)
        g.wait(2); o=g.peek(0xffc0,16); e=g.peek(0xffec,4); c=g.peek(0xc081,1)[0]; h=g.peek(0xc094,8); st2=g.peek(0xc001,2)
        if st2!=[4,10]: p=None; continue
        X=(o[8]<<8|o[9]); Y=(o[10]<<8|o[11])
        q=(X,Y,c,h[0],keys)
        if p and p[2]==1 and c==0 and not h[0] and not p[3]:
            pass
        if len(ev)<0: pass
        if p:
            if p[2]==1 and c==0: land+=1
        if attr(W,(X>>8)&255,(Y>>8)&255)&2 and attr(W,(X>>8)&255,((Y>>8)+1)&255)&2 and not h[0]: emb+=1; ev.append((t,hex(X),hex(Y),c)) if len(ev)<4 else 0
        if pc94>1 and h[0]==0 and h[7]>=ph and h[7]>0: canc+=1
        hist=(X,c); 
        if p and p[2]==1 and c==1 and X==p[0] and lastdx and keys==p[4] and 'R' in keys: lastair=1
        elif p and p[2]==1 and c==0 and lastair: stop+=1; lastair=0
        else: lastair=0
        lastdx=(p is not None and X!=p[0]) ; pc94=h[0]; ph=h[7] ; p=q
        if h[7]<3 and h[0]==0: g.poke(0xc09b,6); ph=6
    x=(g.pc(),); g.cmd('minsp'); sp=g.line(); g.close()
    return s,seed,dict(land=land,stop=stop,emb=emb,cancel=canc,ev=ev,sp=sp)
if __name__=='__main__':
    lastdx=lastair=0
    rom,st,m=sys.argv[1:4]; N=int(sys.argv[4]); seeds=range(int(sys.argv[5]))
    J=[(rom,st,m,s,k,N) for s in M for k in (seeds if len(sys.argv)<7 else range(int(sys.argv[6]),int(sys.argv[6])+int(sys.argv[5])))]
    T={}
    with Pool(2) as p:
        for s,k,d in p.imap(one,J):
            for q in('land','stop','emb','cancel'): T[q]=T.get(q,0)+d[q]
            if d['emb'] : print(s,k,d,flush=True)
    print(rom,T)
lastdx=lastair=0
