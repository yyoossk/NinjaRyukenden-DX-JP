from lab import *
import random
rom,st,m=sys.argv[1:4]
L=Lab(rom,st,m,5); g=L.g; L.nomon(); A=g.peek(0xde00,256)
S='/tmp/c%s.st'%rom.split('/')[-1]; L.clear(); cx=g.peek(0xffec,1)[0]; mid=cx+9; g.save_state(S)
for name,att,dirn in(('conveyor right',0x43,1),('conveyor left',0x83,-1)):
    t=[i for i in range(256) if A[i]==att]
    if not t: print(name,'no tile',sorted(set(map(hex,A)))); continue
    bad=0;thru=0;R=random.Random(3);stuck=0; ex=''
    for tr in range(16):
        g.load_state(S); L.box(cx,cx+20,L.fy,L.fy,t[0]); L.box(mid-1,mid,L.fy-9,L.fy-3,L.solid)
        L.put(((mid-3)<<8) if dirn>0 else ((mid+4)<<8)); g.wait(2); seq=''
        fwd='R' if dirn>0 else 'L'
        g.down(fwd); g.wait(20); g.up(fwd)
        for i in range(26):
            k='D' if i%2==0 else R.choice(['','',fwd,'A','B','D'+fwd]); 
            if k: g.down(k)
            for q in range(R.choice([3,6,9]) if i%2==0 else R.choice([1,2,4])):
                v=L.tick(); inn=v[0]+0x100>((mid-1)<<8)+0x20 and v[0]-0x100<((mid+1)<<8)-0x20 and v[1]>=((L.fy-2)<<8)
                if inn and v[2]==0: bad+=1
                seq+=str(v[2])
            g.up('RLUDAB')
        ok=(v[0]>((mid+1)<<8)) if dirn>0 else (v[0]<((mid-1)<<8)); thru+=ok; ex=seq if not ok else ex
    print(name,'ticks standing inside the gap',bad,'passed',thru,'/16',ex[-60:])
g.close()
