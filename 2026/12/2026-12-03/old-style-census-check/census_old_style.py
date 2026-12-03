# read-only side check: imports no archive file; copies f/settle from the 30 Nov script (lines 20-42)
import numpy as np
src=open('attractor_structure_test.py').read().split('\n')
exec('\n'.join(src[:42]).split('from scipy.integrate')[0] if False else '')
import re
code='\n'.join(l for l in src[:43])
ns={}
exec("import numpy as np\n"+code.split("import numpy as np",1)[1] if "import numpy as np" in code else code, ns)
np_=ns['np']; settle=ns['settle']; logit=ns['logit']
rng=np.random.default_rng(7); lo=0; ms=[]
for _ in range(300):
    z=np.array([logit(v) for v in rng.uniform(.08,.92,8)])
    T=settle(z); ms.append(T[:4].mean())
ms=np.array(ms); print("old-style 300 uniform(0.08,0.92) inits: LOW (m<0.1):",int((ms<0.1).sum()),"HIGH (m>0.8):",int((ms>0.8).sum()),"other:",int(((ms>=0.1)&(ms<=0.8)).sum()))
