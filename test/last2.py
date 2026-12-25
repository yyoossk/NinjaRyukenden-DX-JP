# last boss killed at different moments (energy poked to 2, then random attacks): transitions, leftovers, ending
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from multiprocessing import Pool
def run(a):
    rom,st,m,seed,N=a; g=GR(rom,state=st,model=m); r=random.Random(seed); im=[]; log=[]; kt={}; ph=None; w=0; seen={}
    for t in range(N):
        g.up('RLUDAB'); g.down(r.choice(['R','L','RA','LA','A','UA','B','AB','LB','RB','RAB','LAB','B'])); g.wait(8)
        md=g.peek(0xc001,3)
        if md[:2]!=[4,10]: log.append((t,'mode',md,g.peek(0xc09b,2))); break
        g.poke(0xc09b,6); o=g.peek(0xc400,256)
        L=[(i,o[i:i+32]) for i in range(0,256,32) if o[i]]
        k=tuple((v[1],v[2]) for i,v in L if v[1] not in(0x48,))
        if k!=ph and (not log or log[-1][1]!=k): log.append((t,k)) if len(log)<70 else 0
        ph=k
        for i,v in L:
            if v[17]>2 and v[1] in(0x45,0x46,0x47,0x49,0x4a):
                kt.setdefault(v[1],t+30+r.randrange(120))
                if t>=kt[v[1]]: g.poke(0xc411+i,2); 
        if t>=min(kt.values(),default=9999) and t%6==0 and len(im)<30: g.shot('/tmp/m%d.png'%seed); im.append(Image.open('/tmp/m%d.png'%seed).convert('RGB'))
    g.up('RLUDAB'); f=[]
    for i in range(10): g.wait(250); f.append(g.peek(0xc001,3)); g.shot('/tmp/m%d.png'%seed); im.append(Image.open('/tmp/m%d.png'%seed).convert('RGB'))
    x=g.pc(); g.close(); return seed,t,x,log,f,im
if __name__=='__main__':
    a=('in/jp.gb','work/fb_j.st','dmg') if sys.argv[1]=='j' else ('work/nrd.gbc','work/fb_n.st','cgb')
    with Pool(2) as p: R=p.map(run,[(*a,s,1500) for s in range(int(sys.argv[2]),int(sys.argv[3]))])
    S=Image.new('RGB',(20*162,146*2*len(R)))
    for y,r in enumerate(R): print(*r[:-1],flush=True); [S.paste(x,(i%20*162,(y*2+i//20)*146)) for i,x in enumerate(r[-1])]
    S.save('work/%s2.png'%sys.argv[1])
