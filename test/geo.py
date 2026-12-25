import sys; sys.path[:0]=['tools','test']
from jump import *
from collections import Counter
import pickle
M={}
for s in range(18):
    if s==3: continue
    g=start(stage=s); W=[]
    for a in range(0xd000,0xe000,256): W+=g.peek(a,256)
    c40=g.peek(0xc040,10); lim=g.peek(0xffec,4); dt=g.peek(0xd700,0x100); g.close(); M[s]=(W,c40,lim)
pickle.dump(M,open('work/geo.pkl','wb'))
