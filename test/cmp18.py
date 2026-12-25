# area 18 (elevator, last boss, ending) : DX and ours (without gameplay fixes) with the same input, frame by frame
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from multiprocessing import Pool
def run(a):
    rom,st,seed=a; g=start(rom,st,18,'cgb'); r=random.Random(seed); H=[]
    for t in range(1100):
        g.up('RLUDAB')
        if t<520: 
            g.poke(0xc09b,6); g.poke(0xc094,60)
        else:
            if t==520: g.poke(0xc094,0)
            g.down(r.choice(['R','L','RA','LA','A','B','AB','LB','RB','UA','D']))
            o=g.peek(0xc400,256); 
            if t>700: [g.poke(0xc411+i,2) for i in range(0,256,32) if o[i] and o[i+17]>2]
        g.wait(8); f='/tmp/c%s%d.ppm'%(st,seed); g.shot(f); H.append(open(f,'rb').read())
    s=g.peek(0xc001,2); g.close(); return H,s
with Pool(2) as p: (A,s),(B,u)=p.map(run,[('work/old.gbc','n',int(sys.argv[1])),('in/dx.gbc','d',int(sys.argv[1]))])
bad=[i for i,(a,b) in enumerate(zip(A,B)) if a!=b]; print('same',len(A)-len(bad),'/',len(A),bad[:20],s,u)
S=Image.new('RGB',(8*162,292)); import io
for k,i in enumerate(bad[::max(1,len(bad)//8)][:8]): S.paste(Image.open(io.BytesIO(A[i])),(k*162,0)); S.paste(Image.open(io.BytesIO(B[i])),(k*162,146))
S.save('work/q.png')
