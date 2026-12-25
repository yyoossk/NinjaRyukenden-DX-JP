from lab import *
import random
# low gap (16px) : random keys while inside, log the states
rom,st,m=sys.argv[1:4]
L=Lab(rom,st,m); g=L.g; L.nomon(); L.clear(); cx=g.peek(0xffec,1)[0]; mid=cx+8
L.box(mid-3,mid+3,L.fy-9,L.fy-3,L.solid)     # ceiling 16px above the floor
L.put((mid<<8)+0x40); g.poke(0xc081,2); g.down('D'); g.wait(6); g.save_state('/tmp/g.st')
for ks in (['D'],[''],['D','DA','D'],['D','DB','D'],['','A','',''],['','B',''],['','R','DR','DR'],['','UA',''],['','L','DL']):
    g.load_state('/tmp/g.st'); g.up('RLUDAB'); s=[]
    for k in ks*3:
        if k: g.down(k)
        for i in range(8): t=L.tick(); s.append((t[2],t[0]-(mid<<8),t[1]-((L.fy-2)<<8)))
        g.up('RLUDAB')
    print(ks,'states',''.join(str(a[0]) for a in s),'X',[a[1] for a in s][::8],'Y',sorted(set(a[2] for a in s)))
