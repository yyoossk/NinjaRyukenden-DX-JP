import sys,os; sys.path.insert(0,'sameboy-harness/python')
from gr import GR; import numpy as np; from PIL import Image
from concurrent.futures import ThreadPoolExecutor
FS=160*144*3
C={'v0':(3,[(0xc070,4),(0xc001,2)],1500),'v1':(7,[(0xc070,8),(0xc001,2)],1500),'v2':(11,[(0xc070,12),(0xc001,2)],1500),'v3':(15,[(0xc070,16),(0xc001,2)],1500),
 'end':(17,[(0xc001,6)],7000),'over':(0,[(0xc09c,0),(0xc09b,0)],1500),'c9':(0,[(0xc001,12)],1000),'cd':(0,[(0xc001,9)],1000)}
def run(rom,tag,name,mode='cgb'):
    n,pk,N=C[name]; g=GR(rom,state='work/%s.st'%tag,model=mode)
    for a,v in ((0xc070,n),(0xc071,n),(0xc09c,2),(0xc093,1),(0xc09b,6),(0xc001,4),(0xc003,0),(0xc002,3)): g.poke(a,v)
    g.wait(500)
    if name!='over': g.poke(0xc003,0); g.poke(0xc002,0)
    for a,v in pk: g.poke(a,v)
    p='/dev/shm/%s_%s'%(tag,name); g.rec(p); g.wait(N); g.stop(); os.remove(p+'.pcm'); print(name,tag,g.peek(0xc001,3),g.pc()); g.close()
    return np.memmap(p+'.rgb',np.uint8,'r').reshape(-1,FS)
def go(name):
    R=[('work/nrd.gbc','n','cgb'),('in/dx.gbc','d','cgb'),('in/jp.gb','j','dmg')]
    X=[run(r,t,name,m) for r,t,m in R]; A,B=X[:2]; m=min(len(A),len(B))
    bad=[i for i in range(0,m,4) if not np.array_equal(A[i],B[i])]; print(name,len(A),len(B),'mismatch',len(bad),'/',m//4,bad[:5],bad[-3:])
    K=24; S=Image.new('RGB',(8*162,9*146),'red')
    for r,Q in enumerate(X):
        for i in range(K): S.paste(Image.fromarray(np.array(Q[min(len(Q)-1,30+i*len(Q)//K)]).reshape(144,160,3)),((i%8)*162,(r*3+i//8)*146))
    S.save('work/sc_%s.png'%name); [os.remove('/dev/shm/%s_%s.rgb'%(t,name)) for _,t,_ in R]
with ThreadPoolExecutor(2) as e: list(e.map(go,sys.argv[1:] or list(C)))
