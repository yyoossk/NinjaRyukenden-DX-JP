# boss and Ryu both on their last point: what happens when both go down together? (all boss rooms)
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from multiprocessing import Pool
def run(a):
    rom,st,m,s,seed=a
    if s==18: g=GR(rom,state='work/fb_%s.st'%st,model=m)
    else: g=start(rom,st,s,m)
    r=random.Random(seed); lg=[]; seen=False; dead=0; f='/tmp/k%d_%d'%(s,seed); im=[]; k=0; last=None; hold=0; mh=0; bl=None
    for t in range(1500):
        g.up('RLUDAB'); g.down(r.choice(['R','L','RA','LA','A','UA','B','AB','LB','RB','RAB','LAB','B'])); g.wait(8)
        md=g.peek(0xc001,3); life,lives=g.peek(0xc09b,2); o=g.peek(0xc400,256)
        B=[i for i in range(0,256,32) if o[i] and o[i+17]>1]
        if B and md[:2]==[4,10]:
            seen=True
            for i in B: g.poke(0xc411+i,2) if o[i+17]>2 else 0
            if life>1: g.poke(0xc09b,1)
        q=(md,life,lives,g.peek(0xc070,2))
        if q!=last: lg.append((t,q))
        hold=hold+1 if q==last else 0; mh=max(mh,hold); last=q
        if md[0]!=4: 
            k+=1
            if k>60: break
        if lives==0 and life==0: break
    x=g.pc(); g.shot(f+'.png'); g.close(); return s,seed,t,'hold',mh*8,x,lg[-14:],Image.open(f+'.png').convert('RGB')
if __name__=='__main__':
    c={'j':('in/jp.gb','j','dmg'),'n':('work/nrd.gbc','n','cgb')}[sys.argv[1]]
    J=[(*c,s,k) for s in(2,7,11,15,18) for k in range(int(sys.argv[2]))]
    with Pool(2) as p: R=p.map(run,J,chunksize=1)
    S=Image.new('RGB',(int(sys.argv[2])*162,5*146))
    for i,r in enumerate(R): print(*r[:-1]); S.paste(r[-1],(i%int(sys.argv[2])*162,i//int(sys.argv[2])*146))
    S.save('work/dk.png')
