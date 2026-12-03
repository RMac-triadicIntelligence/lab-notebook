#!/usr/bin/env python3
# ============================================================================
# DWELLING-CROSSING TEST - does dwelling D lower the push needed to cross?
# Standalone: numpy + scipy only. No files, no network. Run as written and
# paste the full output back unedited. Do not modify to change a verdict.
#
# SETUP: frozen 8-var engine. LOW = facets off (closed). HIGH = facets on.
# "min push" = smallest bump (0.01 grid) to ONE facet that flips LOW -> HIGH.
#
# CLAIMS UNDER ATTACK (each can come back FALSE):
#   D1  With D held fixed, min push FALLS as D rises (more dwelling = easier).
#   D2  CONTROL: with D removed from the facet coupling and decay terms, min
#       push does NOT change with D. (If it still falls, D1 is an artifact.)
#   D3  Free-running (D not held), waiting makes crossing HARDER overall:
#       min push at t=40 is larger than at t=0, even though D has filled.
# ============================================================================
import numpy as np
from scipy.integrate import solve_ivp

def sig(z): z=np.clip(z,-60,60); return 1/(1+np.exp(-z))
def logit(x): x=np.clip(x,1e-9,1-1e-9); return np.log(x/(1-x))
def hill(x,g=10.,k=.5,n=6): return g*(x**n)/(k**n+x**n+1e-12)

def make_f(clamp=None, d_in_facets=True):
    def f(t,z):
        x1,x2,x3,x4,c,Mf,Ms,D=sig(z); Dstate=D
        if clamp is not None: D=clamp
        fa=np.array([x1,x2,x3,x4]); m=fa.mean(); div=fa.std()
        s1,s2,s3,s4=hill(x1),hill(x2),hill(x3),hill(x4)
        dD=0. if clamp is not None else .8*(1-m)*(1-D)-.25*m*D
        dc=np.clip(2.5*div*(1-c)-m*c-1.2*D*c-1.4*(1-x4)*c*(1-D),-2.,2.)
        Df=D if d_in_facets else 0.0          # <-- control switch
        coup=1+.7*(1-c)+1.5*Df; dec=.22*(1+.55*c)*(1-.6*Df)
        d=np.array([coup*((s2+s3+s4)/3)*(1-x1)-dec*x1, coup*((s1+s3+s4)/3)*(1-x2)-dec*x2,
                    coup*((s1+s2+s4)/3)*(1-x3)-dec*x3, .05*((s1+s2+s3)/3)*(1-x4)-.44*x4,
                    dc, m-Mf, (Mf-Ms)/8., dD])
        x=np.array([x1,x2,x3,x4,c,Mf,Ms,Dstate]); return d/(x*(1-x)+1e-9)
    return f

def run(f,z0,t0,t1):
    return solve_ivp(f,(t0,t1),z0,method="Radau",rtol=1e-8,atol=1e-10,max_step=.5).y[:,-1]

def min_push(f,z,t0=0.):
    x0=sig(z[0])
    def flips(k):
        zz=z.copy(); zz[0]=logit(min(x0+k/100.,.98))
        return sig(run(f,zz,t0,t0+80.))[:4].mean()>.5
    lo,hi=1,96
    if not flips(hi): return None
    while lo<hi:
        mid=(lo+hi)//2
        if flips(mid): hi=mid
        else: lo=mid+1
    return lo/100.

LOW=np.array([logit(v) for v in [.001,.001,.001,.001,.001,.01,.01,.5]])
Ds=(0.0,0.2,0.4,0.6,0.8,1.0)

print("="*70); print(" DWELLING-CROSSING TEST"); print("="*70)
print(" D1  D held fixed, D acts on facets (engine as written):")
a=[]
for Dc in Ds:
    p=min_push(make_f(clamp=Dc),LOW); a.append(p); print(f"     D={Dc:.1f}  min push = {p}")
print(" D2  CONTROL: D held fixed, D removed from facet coupling/decay:")
b=[]
for Dc in Ds:
    p=min_push(make_f(clamp=Dc,d_in_facets=False),LOW); b.append(p); print(f"     D={Dc:.1f}  min push = {p}")
print(" D3  free-running: facets start 0.10, D starts 0.02; push one facet at time t:")
f0=make_f(); z0=np.array([logit(v) for v in [.10,.10,.10,.10,.05,.1,.1,.02]]); w=[]
for t in (0.,1.,4.,20.,40.):
    z=run(f0,z0,0,t) if t>0 else z0.copy(); x=sig(z); p=min_push(f0,z,t); w.append(p)
    print(f"     t={t:<4} facets={x[:3].mean():.3f} D={x[7]:.3f}  min push = {p}")

D1=(None not in a) and all(a[i+1]<=a[i] for i in range(len(a)-1)) and (a[0]-a[-1]>=0.03)
D2=(None not in b) and (max(b)-min(b)<=0.01)
D3=(None not in w) and (w[-1]>w[0])
print("-"*70)
for name,ok in (("D1 more dwelling -> smaller push",D1),("D2 control is flat",D2),
                ("D3 waiting is harder overall",D3)):
    print(f"  {name:34} {'HOLDS' if ok else 'FAILS'}")
print("="*70)
