import os
LOD=int(os.environ.get('LOD','0')); HS=(2.7,3.3)[LOD]; RIM=(1,0)[LOD]
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,MultiPolygon,LineString,Point
from shapely import affinity,prepared,contains_xy
from shapely.ops import unary_union
from field import *
def num_map(fn):
    def m(uv):
        uv=np.asarray(uv,float); e=1e-3; P=fn(uv); a=fn(uv+[e,0])-fn(uv-[e,0]); b=fn(uv+[0,e])-fn(uv-[0,e]); n=np.cross(a,b); return P,n/np.linalg.norm(n,axis=1,keepdims=True)
    return m
def W(uv): P=wrap(uv); return P,normal(P)
def T(uv): P=pitch(uv); return P,normal(P)
def ring(co,h):
    """kenari h araligiyla yeniden ornekle, koseleri koru"""
    c=np.array(co)[:-1]; d=np.linalg.norm(np.roll(c,-1,0)-c,axis=1); c=c[d>1e-5]; n=len(c)
    a=c-np.roll(c,1,0); b=np.roll(c,-1,0)-c
    ang=np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1))); k=list(np.where(ang>.42)[0]) or [0]
    out=[]
    for i,s in enumerate(k):
        e=k[(i+1)%len(k)]; e=e+n if e<=s else e
        seg=c[np.arange(s,e+1)%n]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seg,axis=0),axis=1))]
        m=max(1,int(round(t[-1]/h))); m=max(m,3) if len(k)==1 else m
        q=np.linspace(0,t[-1],m+1)[:-1]; out.append(np.stack([np.interp(q,t,seg[:,0]),np.interp(q,t,seg[:,1])],1))
    return np.vstack(out)
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>1e-6]
def tess(poly,map_,h=.035,hb=None,gap=.0035,off=0.,rim=.014,bev=.0022,grid=True,feat=None):
    """2B bolge -> yuzeye oturan, kenarlari pahli ve kivrimli panel. (V,F,N)"""
    hb=(hb or h*.7)*HS; h=h*HS; rim=rim*RIM if rim>=.03 else 0; gap=gap+bev*.5; bev=0; VV,FF,NN=[],[],[]; base=0
    for p in polys(poly.buffer(-gap-bev,join_style=2) if gap+bev>0 else poly):
        rings=[ring(p.exterior.coords,hb)]+[ring(i.coords,hb) for i in p.interiors]
        pp=Polygon(rings[0],rings[1:]).buffer(0); inn=pp.buffer(-hb*.8-.45*h)
        x0,y0,x1,y1=pp.bounds; B=np.vstack(rings); pts=B
        if grid:
            nx,ny=max(1,round((x1-x0)/h)),max(1,round((y1-y0)/h)); gx,gy=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1)); g=np.stack([gx.ravel(),gy.ravel()],1)
            if not inn.is_empty:
                g=g[contains_xy(inn,g[:,0],g[:,1])]
                lay=pp.buffer(-hb*.8,join_style=2); L2=[ring(q.coords,hb) for z_ in polys(lay) for q in [z_.exterior,*z_.interiors]]
                ly=np.vstack(L2) if L2 else np.zeros((0,2))
                if feat:
                    ft=[q[contains_xy(pp.buffer(-.008),q[:,0],q[:,1])] for q in feat]; ft=[q for q in ft if len(q)]
                    if ft:
                        from scipy.spatial import cKDTree
                        ft=np.vstack(ft); db=cKDTree(B).query(ft)[0]; ft=ft[db>.007*HS]
                        if len(g): g=g[cKDTree(ft).query(g)[0]>.021*HS] if len(ft) else g
                        if len(ly): ly=ly[cKDTree(ft).query(ly)[0]>.012*HS]
                        g=np.vstack([g,ft])
                pts=np.vstack([B,g,ly])
        E=[];o=0
        for r in rings: E+=[(o+i,o+(i+1)%len(r)) for i in range(len(r))]; o+=len(r)
        v,_,f,ov,_,_=delaunay_2d_cdt([Vector(q) for q in pts],E,[],0,1e-7); v=np.array([tuple(q) for q in v])
        remap=[l[0] if l else -1 for l in ov]
        cen=np.array([v[list(t)].mean(0) for t in f]); ok=contains_xy(pp,cen[:,0],cen[:,1])
        f=[tuple(remap[i] for i in t) for t,k in zip(f,ok) if k and all(remap[i]>=0 for i in t)]
        P,N=map_(pts); P=P+N*off
        a,b,c=(P[[t[i] for t in f]] for i in range(3)); flip=(np.cross(b-a,c-a)*N[[t[0] for t in f]]).sum(1)<0
        f=[t[::-1] if k else t for t,k in zip(f,flip)]
        V=[P];Nn=[N];n=len(P);o=0
        if rim>0:
            for r in rings:
                m=len(r); i=np.arange(o,o+m); q=P[i]; tn=np.roll(q,-1,0)-np.roll(q,1,0); out=np.cross(tn,N[i]); out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-12
                # disa yon: 2B halka yonune gore
                ar=((r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]).sum())/2; eps=1e-3
                mid=(r[0]+r[1])/2; t2=r[1]-r[0]; no=np.array([t2[1],-t2[0]])/np.linalg.norm(t2)*eps
                outside=not contains_xy(pp,*(mid+no)); q2=map_(np.array([mid,mid+no]))[0]; d3=(q2[1]-q2[0])*(1 if outside else -1)
                if out[0]@d3<0: out=-out
                r1=q; n1=out; r2=r1-N[i]*rim
                V+=[r1,r2];Nn+=[n1,out]; A=n; n+=2*m
                for X,Y,x,y in ((A,A+m,r1,r2),):
                    sg=(np.cross(np.roll(x,-1,0)-x,y-x)*(out if X!=o else n1)).sum()<0
                    for j in range(m):
                        k=(j+1)%m; fa=(X+j,X+k,Y+k,Y+j); f.append(fa[::-1] if sg else fa)
                o+=m
        V=np.vstack(V);Nn=np.vstack(Nn); VV.append(V);NN.append(Nn);FF+=[tuple(i+base for i in t) for t in f]; base+=len(V)
    return np.vstack(VV),FF,np.vstack(NN)
def voff(p,map_=W,g=.0045):
    """3B'de esit genislikte panel boslugu: kenari yerel gerilmeye gore iceri al"""
    c=ring(p.exterior.coords,.02); 
    if not p.exterior.is_ccw: c=c[::-1]
    a=c-np.roll(c,1,0); b=np.roll(c,-1,0)-c; a/=np.linalg.norm(a,axis=1,keepdims=True); b/=np.linalg.norm(b,axis=1,keepdims=True)
    na=np.stack([-a[:,1],a[:,0]],1); nb=np.stack([-b[:,1],b[:,0]],1); n=na+nb; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; k=1/np.clip((n*na).sum(1),.6,1)
    P=map_(c)[0]; J=np.linalg.norm(map_(c+n*2e-3)[0]-P,axis=1)/2e-3; sh=g*k/np.clip(J,1,5); q=Polygon(c+n*sh[:,None]).buffer(0)
    return max(polys(q),key=lambda t:t.area)
def mirror(m): V,F_,N=m; s=np.array([1,-1,1]); return V*s,[t[::-1] for t in F_],None if N is None else N*s
def join(*ms):
    V,F_,N=[],[],[];o=0
    for v,f,n in ms: V.append(v);N.append(n);F_+=[tuple(i+o for i in t) for t in f];o+=len(v)
    return np.vstack(V),F_,np.vstack(N)
COL={}
def coll(n):
    if n not in COL: COL[n]=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(COL[n])
    return COL[n]
def obj(name,m,mat,col='Govde',origin=None):
    V,F_,N=m; V=np.array(V); org=np.zeros(3) if origin is None else np.array(origin,float)
    me=bpy.data.meshes.new(name); me.from_pydata((V-org).tolist(),[],[list(t) for t in F_])
    bm=bmesh.new(); bm.from_mesh(me); tri=[f for f in bm.faces if len(f.verts)==3]
    if tri: bmesh.ops.join_triangles(bm,faces=tri,angle_face_threshold=.35,angle_shape_threshold=.6)
    if N is None: bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if N is not None:
        N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12); me.normals_split_custom_set_from_vertices(N.tolist())
    else: me.set_sharp_from_angle(angle=.6)
    me.materials.append(mat); o=bpy.data.objects.new(name,me); o.location=org; coll(col).objects.link(o); return o
def both(name,m,mat,col='Govde',origin=None):
    a=obj(name+'_R',m,mat,col,origin); mo=None if origin is None else np.array(origin)*[1,-1,1]
    return a,obj(name+'_L',mirror(m),mat,col,mo)
