from lab import *
# hang under a platform, then climb with A / LEFT+A / RIGHT+A
rom,st,m=sys.argv[1:4]
L=Lab(rom,st,m); g=L.g; L.nomon(); L.clear(); cx=g.peek(0xffec,1)[0]; mid=cx+8; A=g.peek(0xde00,256)
print({v:[t for t in range(256) if A[t]==v][:3] for v in set(A)})
grip=[t for t in range(256) if A[t] in(4,5)][0]; print('grip tile',grip,A[grip])
L.box(mid-6,mid+6,L.fy-5,L.fy-5,grip); L.put((mid<<8)+0x40); g.wait(2); g.down('A'); g.wait(16); g.up('A'); g.wait(16); print('hang',L.st()); g.save_state('/tmp/h.st')
for f in ('R','L'):
    for k in ('A','RA','LA'):
        g.load_state('/tmp/h.st'); g.down(f); g.wait(4); g.up(f); g.wait(8); g.down(k); T=[L.tick() for i in range(40)]; g.up('RLA')
        print('facing',f,k,'top',hex(min(t[1] for t in T)),'ticks to land',next((i for i,t in enumerate(T) if i>8 and t[2]==0),None),''.join(str(t[2]) for t in T))
