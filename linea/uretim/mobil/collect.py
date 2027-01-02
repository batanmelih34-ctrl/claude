# oyun icin: parcalari malzeme gruplarina topla -> npz
import numpy as np
SW=['siyah','mat_siyah','krom','gri','jant','lastik','far_ic','reflektor','ampul','turuncu','stop_beyaz','disk','kumas','amblem','plaka','mavi','yazi','yazi_acik','tekstil','cam_opak','cam','far_cam','boya','stop','stop_ic','far_ref','far_lens']
inv={m.name:k for k,m in M.items()}
def sw(k): i=SW.index(k); return ((i%8)*64+32)/512,1-((i//8)*64+32)/512
DROP0=('_Yazi','_TR','Bijon','Toz_Sac','Sis_Ampul','Stop_Halka','Dikiz','_Serit','Kaliper','Far_Ic_Lamba_Ampul','Far_Dis_Lamba_Ampul','Tavan_Ic','Gobek','Koltuk','Gosterge','Panel_Arkasi','Pandizot','Direksiyon','Far_Cam','Sis_Cam','Silecek_Sag_Kol','Ic_Lamba_Ampul','Dis_Lamba_Ampul','Kol_On_Yuva','Kol_Arka_Yuva','Yan_Sinyal_Cerceve','Yazi_LINEA','Fitil')
DROP1=tuple(k for k in DROP0 if k not in('Far_Cam','Fitil'))+('Koltuk','Gosterge','Panel_Arkasi','Pandizot','Direksiyon','Dikey','Alt_Izgara_Cita','Sis_Izgara','Sis_Reflektor','Sis_Cam','Silecek_Sag','Silecek_Sol','Anten','Far_Ic','Far_Dis','Far_Sinyal','Far_Zemin','Egzoz','Kol_On_Yuva','Kol_Arka_Yuva','Yan_Sinyal_','Reflektor_Arka','Disk','_Cerceve','Krom_Cita','Kaliper','Ayna_Cam','Halka')
KEEP=('Cam_Cercevesi','Izgara_Cerceve')
G={}; stat={}
def add(g,P,N,UV):
    G.setdefault(g,[]).append((P,N,UV))
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    n=o.name
    if any(k in n for k in (DROP0,DROP1)[LOD]) and not (n.startswith(KEEP) and not (LOD and (n.startswith('Yazi') or n.startswith('Alt')))) : continue
    wheel=o.users_collection[0].name=='Tekerlekler'
    if wheel and not n.endswith('_On_R'): continue
    me=o.data; me.calc_loop_triangles(); k=len(me.loop_triangles)
    if not k: continue
    li=np.empty(k*3,int); me.loop_triangles.foreach_get('loops',li); vi=np.empty(k*3,int); me.loop_triangles.foreach_get('vertices',vi)
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); cn=np.array([tuple(c.vector) for c in me.corner_normals])
    P=co[vi]; N=cn[li]
    if not wheel: P=P+np.array(o.location)
    m=inv[me.materials[0].name]
    if m=='cam': m='cam_opak'
    if m=='far_cam': m='far_lens'
    if m=='reflektor' and ('Far' in n or 'Sis' in n): m='far_ref'
    if LOD==0 and n.startswith('Far_Zemin'): m='disk'
    g='Teker' if wheel else 'Govde'
    if 'Reflektor_Arka' in n: m='amblem'
    UV=np.tile(sw(m),(len(P),1)).astype(float)
    if n.startswith('Plaka') and '_Zemin' in n:
        sd=1 if 'On' in n else -1; c=P.mean(0); ok=(N[:,0]*-sd).reshape(-1,3).min(1)>.9; ok=np.repeat(ok,3); P,N=P[ok],N[ok]
        UV=np.stack([(.5-sd*(P[:,1]-c[1])/.518),0+(P[:,2]-c[2]+.054)/.108*(106/512)],1); UV[:,0]=np.clip(UV[:,0],.002,.998)
    if n.startswith('Amblem') and '_Zemin' in n:
        sd=1 if 'On' in n else -1; c=(P.max(0)+P.min(0))/2; R_=(P[:,1].max()-P[:,1].min())/2; UV=np.stack([(64-sd*(P[:,1]-c[1])/R_*60)/512,1-(256+64-(P[:,2]-c[2])/R_*60)/512],1)
    add(g,P,N,UV); stat[n]=k
# jant gobegi amblemi
a=np.linspace(0,2*np.pi,(11,7)[LOD])[:-1]; R_=.030; c=np.array([0,.0505,0]); T_=[]
for i in range(len(a)): T_+=[(0,0),(math.cos(a[i]),math.sin(a[i])),(math.cos(a[(i+1)%len(a)]),math.sin(a[(i+1)%len(a)]))]
T_=np.array(T_); T_=T_.reshape(-1,3,2)[:,::-1].reshape(-1,2); add('Teker',np.stack([T_[:,0]*R_,0*T_[:,0]+c[1],T_[:,1]*R_],1),np.tile([0,1.,0],(len(T_),1)),np.stack([(64-T_[:,0]*62)/512,1-(320-T_[:,1]*62)/512],1))
out={}
for g,L in G.items():
    P,N,UV=(np.vstack([q[i] for q in L]) for i in range(3))
    A=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]); ok=np.repeat(np.linalg.norm(A,axis=1)>1e-9,3); P,N,UV=P[ok],N[ok],UV[ok]
    key=np.round(np.hstack([P*1e4,N*60,UV*4096])).astype(int); _,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); F_=iv.reshape(-1,3); F_=F_[(F_[:,0]!=F_[:,1])&(F_[:,1]!=F_[:,2])&(F_[:,0]!=F_[:,2])]
    out.update({g+'_P':P[ix],g+'_N':N[ix],g+'_U':UV[ix],g+'_F':F_}); print('GRUP',g,'ucgen',len(F_),'vert',len(ix))
print('TOPLAM',sum(len(v) for k,v in out.items() if k.endswith('_F')),'(4 teker ile',sum(len(v)*(4 if 'Teker' in k else 1) for k,v in out.items() if k.endswith('_F')),')')
for n,k in sorted(stat.items(),key=lambda q:-q[1])[:22]: print('  ',n,k,end=';')
np.savez(f'lod{LOD}.npz',**out)
