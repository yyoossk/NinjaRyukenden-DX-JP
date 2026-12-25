# enemies / effects that stay alive far outside the screen (they fill the 8 / 16 slots, so nothing new appears)
import sys,random; sys.path[:0]=['tools','test']
from jump import *
from multiprocessing import Pool
S16=lambda v:(v&0xffff)-(0x10000 if v&0x8000 else 0)
def run(a):
    rom,st,m,s,seed,N=a; g=start(rom,st,s,m); g.cmd('render 0'); r=random.Random(seed*31+s); far={}; ev={}; full=[0,0,0]; mf=[0,0,0]
    for t in range(N):
        g.up('RLUDAB'); g.down(r.choice(['R','R','RA','RA','RA','RB','LA','UA','A','B','RAB'])); g.wait(8); g.poke(0xc09b,6)
        if g.peek(0xc001,2)!=[4,10]: far={}; continue
        c=g.peek(0xffe8,4); n=g.peek(0xfffc,3)
        for i,k in enumerate((8,8,16)): full[i]=full[i]+1 if n[i]>=k else 0; mf[i]=max(mf[i],full[i])
        for base,num,w,nm in((0xc400,8,32,'E'),(0xc300,16,16,'F')):
            o=g.peek(base,num*w)
            for i in range(num):
                v=o[i*w:i*w+w]
                if not v[0]: far.pop((nm,i),None); continue
                x=S16((v[8]<<8|v[9])+(c[0]<<8|c[1]))/32; y=S16((v[10]<<8|v[11])+(c[2]<<8|c[3]))/32
                q=far.get((nm,i))
                if x<-40 or x>210 or y<-60 or y>200:
                    q=(q[0]+1,q[1]) if q and q[1]==v[1] else (1,v[1]); far[nm,i]=q
                    if q[0]==40: ev.setdefault((nm,hex(v[1]),v[2]),[]).append((t,round(x),round(y),g.peek(0xc070)[0]))
                else: far.pop((nm,i),None)
    x=g.peek(0xc070)[0]; g.close(); return s,seed,x,'full',mf,{k:(len(v),v[:2]) for k,v in ev.items()}
if __name__=='__main__':
    c={'j':('in/jp.gb','j','dmg'),'n':('work/nrd.gbc','n','cgb')}[sys.argv[1]]
    with Pool(2) as p:
        for r in p.imap_unordered(run,[(*c,s,k,int(sys.argv[2])) for k in range(int(sys.argv[3]),int(sys.argv[4])) for s in range(19) if s not in(3,)]): print(*r,flush=True)
