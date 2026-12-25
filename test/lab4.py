from lab import *
# walls and corners : how deep does Ryu get into a block?
rom,st,m=sys.argv[1:4]
L=Lab(rom,st,m); g=L.g; L.nomon(); L.clear(); cx=g.peek(0xffec,1)[0]; mid=cx+8; g.save_state('/tmp/w%s.st'%rom.split('/')[-1]); F=(L.fy-2)<<8
S='/tmp/w%s.st'%rom.split('/')[-1]; worst={}
def pen(X,Y,k,x0,x1,y0,y1):   # overlap in 1/32px of body (16px wide; rows Y-4px..Y+14px) with block
    top=Y-(0 if k==2 else 0x80); 
    if top>=y1 or Y+0x1c0<y0: return 0
    return max(0,min(X+0x100,x1)-max(X-0x100,x0))
import random
R=random.Random(1)
for name,(bx0,bx1,by0,by1) in {'wall right':(3,6,-6,-1),'wall left':(-6,-3,-6,-1),'corner right':(3,6,-9,-4),'corner left':(-6,-3,-9,-4),'step right':(3,6,-2,-1),'step left':(-6,-3,-2,-1)}.items():
    w=0; n=0
    for tr in range(14):
        g.load_state(S); L.box(mid+bx0,mid+bx1,L.fy+by0,L.fy+by1,L.solid); L.put((mid<<8)+R.randrange(-0x100,0x100),F); g.wait(2)
        d='R' if bx0>0 else 'L'
        for i in range(12):
            k=R.choice([d,d+'A',d+'A','A','D'+d,'']); g.down(k) if k else None
            for q in range(R.choice([2,4,7])):
                t=L.tick(); p=pen(t[0],t[1],t[2],(mid+bx0)<<8,(mid+bx1+1)<<8,(L.fy+by0)<<8,(L.fy+by1+1)<<8); n+=p>0; w=max(w,p)
            g.up('RLDA')
    print(name,'max overlap px',w/32,'ticks',n)
g.close()
