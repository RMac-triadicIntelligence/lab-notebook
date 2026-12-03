#!/usr/bin/env python3
# ============================================================================
# ATTRACTOR-STRUCTURE TEST - dwelling engine (8-var) + genesis model (2-var)
# Standalone: numpy + scipy only. No files, no network. Run as written and
# paste the full output back unedited. Do not modify to change a verdict.
#
# CLAIMS UNDER ATTACK (each can come back FALSE):
#   C1  The 8-var engine has exactly TWO attractors, not one:
#       HIGH (facets on) and LOW (facets off).
#   C2  D is not an independent state. At every attractor it equals
#       D*(m) = 0.8(1-m) / (0.8(1-m) + 0.25m), m = mean facet level.
#   C3  No attractor has D below the arming threshold Da = 0.22, so a gate
#       on D is always armed (a D-gated readiness test cannot discriminate).
#   C4  LOW is not dead: a bounded nudge to the FACETS flips LOW -> HIGH.
#       The same-size nudge to closure c alone does NOT.
#   C5  The 2-var genesis model is bistable with no added latch term, and its
#       minimum flipping nudge does NOT fall with waiting time.
# ============================================================================
import numpy as np
from scipy.integrate import solve_ivp, odeint

def sig(z): z=np.clip(z,-60,60); return 1/(1+np.exp(-z))
def logit(x): x=np.clip(x,1e-9,1-1e-9); return np.log(x/(1-x))
def hill(x,g=10.,k=.5,n=6): return g*(x**n)/(k**n+x**n+1e-12)
Da=0.22

def f(t,z):  # frozen base engine: no latch, no arming
    x1,x2,x3,x4,c,Mf,Ms,D=sig(z)
    fa=np.array([x1,x2,x3,x4]); m=fa.mean(); div=fa.std()
    s1,s2,s3,s4=hill(x1),hill(x2),hill(x3),hill(x4)
    dMf=(m-Mf)/1.; dMs=(Mf-Ms)/8.
    dD=.8*(1-m)*(1-D)-.25*m*D
    dc=np.clip(2.5*div*(1-c)-m*c-1.2*D*c-1.4*(1-x4)*c*(1-D),-2.,2.)
    coup=1+.7*(1-c)+1.5*D; dec=.22*(1+.55*c)*(1-.6*D)
    d=np.array([coup*((s2+s3+s4)/3)*(1-x1)-dec*x1, coup*((s1+s3+s4)/3)*(1-x2)-dec*x2,
                coup*((s1+s2+s4)/3)*(1-x3)-dec*x3, .05*((s1+s2+s3)/3)*(1-x4)-.44*x4,
                dc,dMf,dMs,dD])
    x=np.array([x1,x2,x3,x4,c,Mf,Ms,D]); return d/(x*(1-x)+1e-9)

def settle(z0,t=90.):
    return sig(solve_ivp(f,(0,t),z0,method="Radau",rtol=1e-8,atol=1e-10,max_step=.5).y[:,-1])
def Dstar(m): return .8*(1-m)/(.8*(1-m)+.25*m)

print("="*70); print(" ATTRACTOR-STRUCTURE TEST"); print("="*70)

# --- C1/C2/C3: stratified census (wide inits + low-facet inits) ---
rng=np.random.default_rng(20261130); T=[]
for _ in range(60):
    T.append(settle(np.array([logit(v) for v in rng.uniform(.01,.99,8)])))
for _ in range(60):
    v=np.concatenate([rng.uniform(.01,.45,4),rng.uniform(.01,.99,4)])
    T.append(settle(np.array([logit(u) for u in v])))
T=np.array(T); m=T[:,:4].mean(1); c=T[:,4]; D=T[:,7]
clusters=sorted({(round(a,2),round(b,2),round(d,2)) for a,b,d in zip(m,c,D)})
slave_err=float(np.max(np.abs(D-Dstar(m))))
print(f" census 120 inits -> distinct (m,c,D)@2dp: {len(clusters)}")
for k in clusters: print(f"    m={k[0]:.2f} c={k[1]:.2f} D={k[2]:.2f}  count={int(sum((np.round(m,2)==k[0])&(np.round(D,2)==k[2])))}")
print(f" max |D - D*(m)| over all terminals = {slave_err:.5f}")
print(f" min terminal D = {D.min():.3f}   (arming threshold Da = {Da})")
C1=(len(clusters)==2); C2=(slave_err<0.01); C3=(D.min()>Da)

# --- C4: is LOW dead? nudge facets vs nudge closure ---
lo=settle(np.array([logit(v) for v in [.1,.1,.1,.1,.3,.3,.3,.3]])); zlo=logit(lo)
is_low=lo[:4].mean()<.05; flip=None
for dx in np.round(np.arange(.05,.96,.05),2):
    z=zlo.copy(); z[0]=logit(min(lo[0]+dx,.98))
    if settle(z)[:4].mean()>.5: flip=float(dx); break
zc=zlo.copy(); zc[4]=logit(.6); after_c=settle(zc)
c_flips=after_c[:4].mean()>.5
print(f" LOW reached from facets=0.10: {is_low}  (m={lo[:4].mean():.3f} c={lo[4]:.3f} D={lo[7]:.3f})")
print(f" min nudge on ONE facet to flip LOW->HIGH = {flip}")
print(f" closure c pushed to 0.6 from LOW -> m={after_c[:4].mean():.3f} c={after_c[4]:.3f}  flips={c_flips}")
C4=(is_low and flip is not None and not c_flips)

# --- C5: genesis 2-var model ---
def sg(x,g=10.,k=.5,n=6): return g*x**n/(k**n+x**n)
def gen(y,t): r,i=y; return [sg(i)*(1-r)-.2*r, sg(r)*(1-i)-.2*i]
ends=set()
for r0 in np.linspace(.01,.99,15):
    for i0 in np.linspace(.01,.99,15):
        e=odeint(gen,[r0,i0],np.linspace(0,80,400))[-1]; ends.add((round(float(e[0]),2),round(float(e[1]),2)))
print(f" genesis attractors (15x15 grid): {sorted(ends)}")
mins=[]
for ti in (2,5,10,25,45):
    got=None
    for dr in np.round(np.arange(.05,1.,.01),2):
        y=odeint(gen,[.2,.1],np.linspace(0,ti,200))[-1].copy(); y[0]=min(y[0]+dr,1.)
        if odeint(gen,y,np.linspace(0,60,400))[-1][0]>.5: got=float(dr); break
    mins.append(got); print(f"    intervene t={ti:<3} min nudge to flip = {got}")
C5=(len(ends)==2 and None not in mins and mins[-1]>=mins[0])

print("-"*70)
for name,ok in (("C1 two attractors",C1),("C2 D slaved to m",C2),("C3 D never below Da",C3),
                ("C4 LOW flips via facets, not c",C4),("C5 genesis bistable, no readiness",C5)):
    print(f"  {name:34} {'HOLDS' if ok else 'FAILS'}")
print("="*70)
