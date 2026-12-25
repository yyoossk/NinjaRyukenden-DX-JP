cd "$(dirname "$0")/.."
python3 - <<'P'
import sys; sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from concurrent.futures import ThreadPoolExecutor
def f(a):
    r,t,m=a; g=GR(r,model=m); g.cmd('render 0'); g.wait(5000); g.cmd('render 1'); g.wait(3); g.save_state('work/%s.st'%t); g.close()
import sys
J=[('work/nrd.gbc','n','cgb'),('in/dx.gbc','d','cgb'),('in/jp.gb','j','dmg')]
import os
J=[a for a in J if a[1]=='n' or not os.path.exists('work/%s.st'%a[1])]
with ThreadPoolExecutor(2) as e: list(e.map(f,J))
P
