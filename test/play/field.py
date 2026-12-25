# distance (8px tiles) from the exit of every area through open tiles -> run/field.bin (19 areas x 256 x 256 x uint16)
import sys; sys.path[:0]=['test','tools']
from geo2 import attr,tile,M
from collections import deque
from array import array
T={0:0x93,1:0xb3,4:0x93,5:0xb3,6:0xd3,8:0xb3,9:0xbf,10:0x9f,12:0x93,13:0xd3,14:0x53,16:0xdf,17:0xb3}
out=array('H',[65535])*(19*65536)
for s,t in T.items():
    W=M[s][0]; A=[[(255 if (W[0xf00+(((x>>4)|(y&0xf0))>>1)]-1)&255==255 else attr(W,x,y)) for x in range(256)] for y in range(256)]
    raw=[[0]*256 for _ in range(256)]
    ok=lambda x,y: 0<=x<256 and 2<=y<253 and not(A[y][x]&2) and not(A[y+1][x]&2) and not(A[y+1][x]&16) and not(A[y+2][x]&16)
    q=deque(); 
    for y in range(256):
        if ok(t,y): out[s*65536+y*256+t]=0; q.append((t,y))
    while q:
        x,y=q.popleft(); d=out[s*65536+y*256+x]
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if ok(x+a,y+b) and x+a<=t:
                i=s*65536+(y+b)*256+x+a
                if out[i]==65535: out[i]=d+1; q.append((x+a,y+b))
    c=M[s][2]; X=(c[0]+4)&255
    print(s,'exit',hex(t),'cam',[hex(v) for v in c],'start dist',min(out[s*65536+((c[2]+k)&255)*256+x] for k in range(2,16) for x in range(X,X+4)),'start x',hex(X))
open('run/field.bin','wb').write(out.tobytes())
