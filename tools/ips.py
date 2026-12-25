import sys,zlib
a=open('in/jp.gb','rb').read(); b=open('work/nrd.gbc','rb').read(); o=bytearray(b'PATCH'); A=a+b'\0'*(len(b)-len(a)); i=0
def rec(p,d):
    global o
    while d:
        c=d[:65535]
        if len(c)>8 and len(set(c))==1: o+=p.to_bytes(3,'big')+b'\0\0'+len(c).to_bytes(2,'big')+c[:1]
        else: o+=p.to_bytes(3,'big')+len(c).to_bytes(2,'big')+c
        p+=len(c); d=d[65535:]
n=len(b)
while i<n:
    if A[i]!=b[i]:
        e=i+1;k=i+1
        while k<n and k-e<6:
            if A[k]!=b[k]: e=k+1
            k+=1
        rec(i,b[i:e]); i=e
    else: i+=1
if A[n-1]==b[n-1]: rec(n-1,b[n-1:])
o+=b'EOF'; open(sys.argv[1],'wb').write(o)
# verify
r=bytearray(a);p=5
while o[p:p+3]!=b'EOF':
    q=int.from_bytes(o[p:p+3],'big');l=int.from_bytes(o[p+3:p+5],'big');p+=5
    if l: d=o[p:p+l];p+=l
    else: l=int.from_bytes(o[p:p+2],'big');d=o[p+2:p+3]*l;p+=3
    if len(r)<q+l: r+=b'\0'*(q+l-len(r))
    r[q:q+l]=d
print('apply ok',bytes(r)==b,len(o),'src %08X out %08X'%(zlib.crc32(a),zlib.crc32(b)))
s=sum(b)-b[0x14e]-b[0x14f]&0xffff; print('hdr ok',s==b[0x14e]<<8|b[0x14f], (-sum(b[0x134:0x14d])-0x19)&255==b[0x14d])
