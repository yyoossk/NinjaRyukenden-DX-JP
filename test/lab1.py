from lab import *
rom,st,m=sys.argv[1:4]
L=Lab(rom,st,m); g=L.g; L.nomon(); print('solid',L.solid,'empty',L.empty,'floor',hex(L.fy),'cam',g.peek(0xffec,4),'X',hex(L.o[8]))
L.clear(); g.save_state('/tmp/lab%s.st'%st); cx=g.peek(0xffec,1)[0]
def run(side,h,dist,sub):
    g.load_state('/tmp/lab%s.st'%st); mid=cx+8
    # platform: left one ends at column mid-3 (right edge x=(mid-2)<<8) ; right one starts at column mid+3
    if side<0: L.box(mid-6,mid-3,L.fy-h,L.fy-1,L.solid); X=((mid-2)<<8)+0x100+dist*32+sub
    else: L.box(mid+3,mid+6,L.fy-h,L.fy-1,L.solid); X=((mid+3)<<8)-0x100-dist*32-sub
    L.put(X); g.wait(2); g.down('LA' if side<0 else 'RA'); T=[]
    for i in range(34): T.append(L.tick())
    g.up('RLA'); return X,T
for h in (2,3):
  for dist in (0,1,4,8,12,16):
    for sub in (0,16):
      R=[]
      for side in (-1,1):
        X,T=run(side,h,dist,sub); land=next((i for i,t in enumerate(T) if i>3 and t[2]!=1),None)
        R.append((hex(min(t[1] for t in T)),land,hex(T[-1][1]),[ (t[0]-X)*side for t in T][:26:5],''.join(str(t[2]) for t in T)))
      print(h,dist,sub,'SAME' if R[0][:3]==R[1][:3] else 'DIFF', R[0][:4],R[1][:4])
