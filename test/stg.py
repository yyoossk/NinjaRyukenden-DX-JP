import sys,os,random; sys.path.insert(0,'sameboy-harness/python')
from gr import GR; import numpy as np; from PIL import Image
FS=160*144*3
def run(rom,n,tag,N=3000):
    g=GR(rom,state='work/%s.st'%tag); g.cmd('render 1')
    g.poke(0xc070,n); g.poke(0xc071,n); g.poke(0xc09c,2); g.poke(0xc093,1); g.poke(0xc09b,6); g.poke(0xc001,4); g.poke(0xc003,0); g.poke(0xc002,3)
    p='/dev/shm/%s_%d'%(tag,n); g.rec(p); rnd=random.Random(n)
    held=''
    t=0
    while t<N:
        k=rnd.choice(['R','R','R','RA','RA','RB','RB','LB','UA','L','RU','D'])
        w=rnd.choice([8,14,22,30]) if t>420 else 20
        if t>420:
            g.down(k); 
        g.wait(w); g.up('RLUDAB'); g.wait(2); t+=w+2
        g.poke(0xc09b,6)
    g.stop(); st=(g.peek(0xc001,3),g.peek(0xc070,2),g.pc()); g.close(); os.remove(p+'.pcm')
    return np.memmap(p+'.rgb',np.uint8,'r').reshape(-1,FS),st
def go(n):
    A,sa=run('work/nrd.gbc',n,'n'); B,sb=run('in/dx.gbc',n,'d')
    best=None
    for o in range(-4,5):
        a=A[max(0,o):]; b=B[max(0,-o):]; m=min(len(a),len(b)); 
        e=sum(np.array_equal(a[i],b[i]) for i in range(0,m,3))/len(range(0,m,3))
        if best is None or e>best[0]: best=(e,o)
    S=Image.new('RGB',(8*162,3*146*2),'red')
    for row,X in ((0,A),(1,B)):
        for i in range(24):
            f=X[min(len(X)-1,100+i*98)].reshape(144,160,3); S.paste(Image.fromarray(np.array(f)),((i%8)*162,(row*3+i//8)*146))
    S.save('work/st_%02d.png'%n)
    for t in 'nd': os.remove('/dev/shm/%s_%d.rgb'%(t,n))
    return n,best,sa,sb
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as p:
        for r in p.imap_unordered(go,[int(v) for v in sys.argv[1:]] or range(18)): print(*r,flush=True)
