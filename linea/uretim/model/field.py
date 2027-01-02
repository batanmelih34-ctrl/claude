# Fiat Linea govde yuzeyi: x=one->arkaya, y=yan, z=yukari (metre)
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
class Curve:
    def __init__(s,pts,sig=.02,lo=None,hi=None):
        p=np.array(pts,float); a=p[0,0]-.6; b=p[-1,0]+.6
        sl0=(p[1,1]-p[0,1])/(p[1,0]-p[0,0]) if lo is None else lo
        sl1=(p[-1,1]-p[-2,1])/(p[-1,0]-p[-2,0]) if hi is None else hi
        t=np.arange(a,b,.004); f=PchipInterpolator(p[:,0],p[:,1])
        v=np.where(t<p[0,0],p[0,1]+sl0*(t-p[0,0]),np.where(t>p[-1,0],p[-1,1]+sl1*(t-p[-1,0]),f(np.clip(t,p[0,0],p[-1,0]))))
        v=gaussian_filter1d(v,sig/.004,mode='nearest'); c=CubicSpline(t,v); s.a=a+.01; s.h=5e-4; q=np.arange(s.a,b-.01,s.h); s.v=c(q); s.w=c(q,1); s.n=len(q)-2
    def _l(s,T,x):
        q=np.clip((np.asarray(x)-s.a)/s.h,0,s.n); i=q.astype(np.int32); f=q-i; return T[i]*(1-f)+T[i+1]*f
    def __call__(s,x): return s._l(s.v,x)
    def g(s,x): return s._l(s.w,x)
def smax(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h**3*k/6
def smin(a,b,k): return -smax(-a,-b,k)
def ss(t): t=np.clip(t,0,1); return t*t*t*(t*(6*t-15)+10)
WF=(.804,.328); WR=(3.607,.328); ARCH=.368
# plan / profil egrileri
A_front=Curve([(-.001,0),(.2,.008),(.4,.045),(.55,.105),(.68,.195),(.76,.285),(.82,.40),(.86,.56)],.025,lo=0)
S_front=Curve([(.20,.09),(.26,.035),(.31,.012),(.37,.001),(.45,0),(.58,.002),(.625,.012),(.66,.04),(.72,.055),(.78,.078),(.83,.118),(.87,.19)],.010)
A_rear=Curve([(-.001,0),(.25,.008),(.45,.035),(.6,.085),(.7,.145),(.78,.235),(.83,.35),(.86,.5)],.025,lo=0)
S_rear=Curve([(.22,-.13),(.30,-.085),(.36,-.045),(.42,-.018),(.50,-.006),(.60,0),(.64,-.003),(.675,-.030),(.74,-.052),(.84,-.066),(.94,-.082),(1.03,-.118),(1.08,-.16)],.010)
XEND=4.556
Ztop=Curve([(-.05,.74),(.08,.80),(.14,.842),(.29,.912),(.477,.969),(.745,1.026),(.97,1.06),(1.5,1.075),(2.5,1.10),(3.5,1.135),(3.93,1.130),(4.23,1.112),(4.40,1.088),(4.5,1.05)],.03)
Crown=Curve([(0,.09),(.35,.115),(1.0,.115),(1.3,.115),(2.4,.07),(3.6,.045),(4.4,.05)],.1)
Zbot=Curve([(0,.295),(.1,.262),(.4,.232),(1.2,.232),(3.2,.232),(4.0,.265),(4.3,.315),(4.5,.34)],.04)
Plan=Curve([(0,.80),(.4,.838),(.8,.848),(1.3,.862),(2.3,.868),(3.2,.864),(3.7,.850),(4.1,.828),(4.5,.79)],.1)
Sect=Curve([(.20,-.05),(.27,-.022),(.315,-.022),(.345,-.034),(.42,-.022),(.52,-.008),(.62,0),(.72,-.003),(.80,-.010),(.87,-.021),(.95,-.040),(1.05,-.072),(1.12,-.10)],.015)
Zr=Curve([(.7,.60),(.9,.90),(1.12,1.060),(1.35,1.182),(1.6,1.307),(1.857,1.420),(2.085,1.482),(2.353,1.512),(2.567,1.520),(2.835,1.512),(3.157,1.472),(3.33,1.415),(3.60,1.293),(3.934,1.125),(4.1,1.0),(4.3,.75),(4.5,.4)],.045)
Gbelt=Curve([(1.0,.765),(1.4,.795),(2.3,.806),(3.0,.802),(3.5,.775),(4.0,.715)],.08)
Shift=Curve([(.9,.11),(1.2,.10),(1.8,.06),(2.3,.01),(2.8,-.01),(3.3,-.05),(3.9,-.11),(4.1,-.12)],.08)
Belt=Curve([(1.0,.925),(1.16,.934),(1.55,.975),(2.4,1.030),(3.38,1.080),(3.67,1.095),(4.1,1.10)],.05)
def width(x,z):
    w=Plan(x)+Sect(z)
    for (cx,cz) in (WF,WR):
        r=np.hypot(x-cx,(z-cz)*1.0); g=ss((.492-r)/.05)*(.024-.012*np.clip((.49-r)/.13,0,1))
        w=w+g*ss((z-.20)/.12)
    # kapi alt citasi
    lz=.462+.033*(x-1.3); m=ss((x-1.33)/.04)*ss((3.13-x)/.04)
    w=w+.0055*m*(ss((z-lz+.012)/.008)*ss((lz+.016-z)/.010))
    return w
def F(x,y,z):
    y=np.abs(y)
    dw=(width(x,z+.004)-width(x,z-.004))/.008
    side=(y-width(x,z))/np.sqrt(1+dw**2)
    fr=(A_front(y)+S_front(z)-x)/np.sqrt(1+A_front.g(y)**2+S_front.g(z)**2)
    rec=.032*ss((z-.430)/.03)*ss((.605-z)/.03)*ss((.335+(.56-z)*.35-y)/.03)     # arka plaka yuvasi
    re=(x-(XEND-A_rear(y)+S_rear(z)-rec))/np.sqrt(1+A_rear.g(y)**2+np.minimum(np.abs(S_rear.g(z)),1.2)**2)
    cr=Crown(x); bul=.009*ss((.40+.20*np.clip(x,0,1)-y)/.07)*ss((1.25-x)/.2); top=(z-(Ztop(x)+bul-.005-cr*(y/.8)**2.4))/np.sqrt(1+Ztop.g(x)**2+(3*cr*(y/.8)**1.4)**2)
    bot=(Zbot(x)-z)
    b=smax(side,top,.10); b=smax(b,fr,.07); b=smax(b,re,.07); b=smax(b,bot,.03)
    # kabin
    zb=Belt(x); h=np.maximum(z-zb,-.1)/.42
    lean=.20*np.sign(h)*np.abs(h)**1.35; gs=(y-(Gbelt(x)-lean-.01*ss((x-3)/.9)))/np.sqrt(1+(.64*np.clip(h,0,1.3)**.35)**2)
    sx=Shift(x)*(y/.72)**2; xx=x-sx
    gt=(z-(Zr(xx)-.030*(y/.6)**2))/np.sqrt(1+Zr.g(xx)**2+.1*(y/.6)**2)
    g=smax(gs,gt,.11); g=smax(g,.8-z,.02)
    return smin(b,g,.022)
def normal(P):
    e=1e-3; x,y,z=P.T
    n=np.stack([F(x+e,y,z)-F(x-e,y,z),F(x,y+e,z)-F(x,y-e,z),F(x,y,z+e)-F(x,y,z-e)],1)
    return n/np.linalg.norm(n,axis=1,keepdims=True)
def cast(o,d,rmax):
    """disaridan iceri ilk kesisim"""
    N=len(o); out=np.zeros(N)
    for s in range(0,N,4000):
        oo,dd=o[s:s+4000],d[s:s+4000]; rs=np.linspace(rmax,0,64)
        P=oo[:,None]+dd[:,None]*rs[None,:,None]; v=F(P[...,0],P[...,1],P[...,2])<0
        i=np.clip(v.argmax(1),1,None); hi=rs[i-1].copy(); lo=rs[i].copy()
        for _ in range(17):
            m=(hi+lo)/2; q=oo+dd*m[:,None]; ins=F(q[:,0],q[:,1],q[:,2])<0
            lo=np.where(ins,m,lo); hi=np.where(ins,hi,m)
        out[s:s+4000]=(hi+lo)/2
    return o+d*out[:,None]
XF,XR,RW=.95,3.75,.95; S0=XF-RW*np.pi/2; S1=XR+RW*np.pi/2
def wrap(uv):
    s,z=np.asarray(uv,float).T; f=np.where(s<XF,(s-XF)/RW,np.where(s>XR,(s-XR)/RW,0))
    o=np.stack([np.clip(s,XF,XR),0*s,z],1); d=np.stack([np.sin(f),np.cos(f),0*f],1); return cast(o,d,1.7)
def to_wrap(P):
    x,y,z=np.asarray(P,float).T
    s=np.where(x<XF,XF-RW*np.arctan2(XF-x,y),np.where(x>XR,XR+RW*np.arctan2(x-XR,y),x)); return np.stack([s,z],1)
TF,TR,ZC,RP=.90,4.0,.55,.55
def pitch(uv):
    t,y=np.asarray(uv,float).T; f=np.where(t<TF,(t-TF)/RP,np.where(t>TR,(t-TR)/RP,0))
    o=np.stack([np.clip(t,TF,TR),y,0*t+ZC],1); d=np.stack([np.sin(f),0*f,np.cos(f)],1); return cast(o,d,1.3)
def to_pitch(P):
    x,y,z=np.asarray(P,float).T
    t=np.where(x<TF,TF-RP*np.arctan2(TF-x,z-ZC),np.where(x>TR,TR+RP*np.arctan2(x-TR,z-ZC),x)); return np.stack([t,y],1)
def _c(o,d,r): return cast(np.array([o],float),np.array([d],float),r)[0]
def side(x,z): return _c((x,0,z),(0,1,0),1.2)
def front(y,z): return _c((2.,y,z),(-1,0,0),2.6)
def rear(y,z): return _c((2.5,y,z),(1,0,0),2.6)
def top(x,y): return _c((x,y,.5),(0,0,1),1.3)
def pts(spec,n=0,smooth=True):
    """spec: [('s',x,z)|('f',y,z)|('r',y,z)|('t',x,y)] -> yuzey uzerinde 3B noktalar; n>0 ise egri olarak sikla"""
    P=np.array([dict(s=side,f=front,r=rear,t=top)[k](a,b) for k,a,b in spec])
    if n:
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        q=np.linspace(0,t[-1],n); P=(PchipInterpolator(t,P) if smooth and len(P)>2 else (lambda q:np.stack([np.interp(q,t,P[:,i]) for i in range(3)],1)))(q)
    return P
