# last boss (area 18, elevator -> room): random play; is the boss ever lost / hung? is it beaten and does the ending start?
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from multiprocessing import Pool
def room(rom,st,m,out):
    g=start(rom,st,18,m); g.cmd('render 0')
    for i in range(210): g.wait(20); g.poke(0xc09b,6); g.poke(0xc094,60)
    g.poke(0xc094,0); g.cmd('render 1'); g.wait(2); g.save_state(out); g.close()
def run(a):
    rom,st,m,seed,N,shots=a; g=GR(rom,state=st,model=m); r=random.Random(seed); im=[]; log=[]; last=None; same=off=0; ms=mo=0
    for t in range(N):
        g.up('RLUDAB'); g.down(r.choice(['R','L','RA','LA','A','UA','B','AB','LB','RB','RAB','LAB','B'])); g.wait(8)
        if g.peek(0xc001,2)!=[4,10]: log.append((t,'mode',g.peek(0xc001,3),g.peek(0xc09b,2))); break
        g.poke(0xc09b,6); o=g.peek(0xc400,256); c=g.peek(0xffec,4); L=[o[i:i+32] for i in range(0,256,32) if o[i]]
        s=[(hex(v[1]),v[2],v[17]) for v in L]
        if s!=last and (last is None or [x[:2] for x in s]!=[x[:2] for x in last]) and len(log)<60: log.append((t,s))
        same=same+1 if s==last else 0; ms=max(ms,same); last=s
        if shots and t%shots==0: g.shot('/tmp/l%d.png'%seed); im.append(Image.open('/tmp/l%d.png'%seed).convert('RGB'))
    if g.peek(0xc001,2)!=[4,10]:
        g.up('RLUDAB')
        for i in range(10): g.wait(200); log.append(g.peek(0xc001,3)); 
    x=g.pc(); g.close(); return seed,t,'same',ms*8,x,log,im
if __name__=='__main__':
    J=[('in/jp.gb','j','dmg','work/fb_j.st'),('work/nrd.gbc','n','cgb','work/fb_n.st')]
    with Pool(2) as p: p.starmap(room,J)
    k=int(sys.argv[1]); a=J[0 if sys.argv[2]=='j' else 1]
    with Pool(2) as p: R=p.map(run,[(a[0],a[3],a[2],s,int(sys.argv[3]),int(sys.argv[4])) for s in range(k)])
    for r in R: print(*r[:-1],flush=True)
    im=[i for r in R for i in r[-1]]
    if im:
        S=Image.new('RGB',(1620,146*((len(im)+9)//10))); [S.paste(x,(i%10*162,i//10*146)) for i,x in enumerate(im)]; S.save('work/q.png')
