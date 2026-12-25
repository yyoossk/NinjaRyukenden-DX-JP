import sys,difflib,re; sys.path.insert(0,'tools')
from gbdis import dis
from lz import j,x
def L(d,b,a,e):
    r=[]
    while a<e:
        o=a if a<0x4000 else b*0x4000+a-0x4000
        n,t=dis(d,o,a); k=re.sub(r'\b[5-7][0-9a-f]{3}\b','*',t); r.append((a,t,k,n)); a+=n
    return r
bj,a1,e1,bx,a2,e2=[int(v,16) for v in sys.argv[1:7]]
A=L(j,bj,a1,e1);B=L(x,bx,a2,e2)
s=difflib.SequenceMatcher(None,[i[2] for i in A],[i[2] for i in B],autojunk=False)
from collections import Counter
sh=Counter()
for op,i1,i2,k1,k2 in s.get_opcodes():
    if op=='equal':
        for p,q in zip(A[i1:i2],B[k1:k2]):
            if '*' in p[2]:
                pa=re.findall(r'\b[5-7][0-9a-f]{3}\b',p[1]);qa=re.findall(r'\b[5-7][0-9a-f]{3}\b',q[1])
                for u,v in zip(pa,qa): sh[int(v,16)-int(u,16)]+=1; 
                if '-s' in sys.argv: 
                    d=[int(v,16)-int(u,16) for u,v in zip(pa,qa)]
                    if d not in([-6],[0]): print('   sh %04x %s | %04x %s'%(p[0],p[1],q[0],q[1]))
    else:
        print('@',op); 
        for p in A[i1:i2]: print('   JP %04x %s'%(p[0],p[1]))
        for p in B[k1:k2]: print('   DX %04x %s'%(p[0],p[1]))
print(sh)
