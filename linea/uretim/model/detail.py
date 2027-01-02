print('detay',flush=True)
D='Detay'
def lathe(pr,n=48,c=(0,0,0),ax=(0,1,0),closed=False):
    """pr: (yaricap, eksen boyunca konum)"""
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); u=np.cross(ax,[0,0,1.]) if abs(ax[2])<.9 else np.cross(ax,[1.,0,0]); u/=np.linalg.norm(u); v=np.cross(ax,u)
    V=[];F_=[];m=len(pr); a=np.linspace(0,2*np.pi,n,endpoint=False)
    for R_,h in pr: V.append(np.array(c)+h*ax+R_*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v))
    V=np.vstack(V)
    for i in range(m if closed else m-1):
        k=(i+1)%m
        for j in range(n): F_.append((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
    for i in (0,m-1):       # kutuplari kapat
        if not closed and pr[i][0]<1e-5:
            keep=i*n; F_=[tuple(keep if i*n<=q<(i+1)*n else q for q in t) for t in F_]; F_=[tuple(dict.fromkeys(t)) for t in F_]
    used=sorted({q for t in F_ for q in t}); rm={q:i for i,q in enumerate(used)}
    return V[used],[tuple(rm[q] for q in t) for t in F_],None
def jn(*ms):
    V,F_=[],[];o=0
    for v,f_,_ in ms: V.append(v);F_+=[tuple(i+o for i in t) for t in f_];o+=len(v)
    return np.vstack(V),F_,None
def tube(P,R_,n=8,closed=False,flat=1.,up=(0,0,1)):
    P=np.array(P,float); tn=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); tn/=np.linalg.norm(tn,axis=1,keepdims=True)
    u=np.cross(tn,up); u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9; v=np.cross(u,tn); a=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.broadcast_to(R_,(len(P),))
    V=np.vstack([P[i]+rr[i]*(np.cos(a)[:,None]*u[i]*flat+np.sin(a)[:,None]*v[i]) for i in range(len(P))]); m=len(P); F_=[]
    for i in range(m if closed else m-1):
        k=(i+1)%m
        for j in range(n): F_.append((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
    if not closed: F_+=[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return V,F_,None
def rbox(c,s_,b=.01,seg=2,rot=None,taper=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector([v.co[i]*s_[i] for i in range(3)])
        if taper and v.co.z>0: v.co.x*=taper[0]; v.co.y*=taper[1]
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES')
    V=np.array([v.co for v in bm.verts]); 
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); F_=[tuple(v.index for v in q.verts) for q in bm.faces]; bm.free()
    if rot is not None: V=V@np.array(rot).T
    return V+np.array(c),F_,None
def ry(a): c,s_=math.cos(a),math.sin(a); return [[c,0,s_],[0,1,0],[-s_,0,c]]
def frm(ax,up=(0,0,1)):   # ax'e bakan cerceve: sutunlar sag, yukari, normal
    n=np.array(ax,float); n/=np.linalg.norm(n); rt=np.cross(up,n); rt/=np.linalg.norm(rt); return np.stack([rt,np.cross(n,rt),n],1)
def text(name,t_,size,c,ax,mt,depth=.002,wx=1.,col=D,bold=.0):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=t_; cu.size=size; cu.extrude=depth; cu.offset=bold; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=3
    if FONT: cu.font=FONT
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V=np.array([v.co for v in me.vertices]); F_=[tuple(p.vertices) for p in me.polygons]; V[:,0]-=(V[:,0].max()+V[:,0].min())/2; V[:,1]-=(V[:,1].max()+V[:,1].min())/2; V[:,0]*=wx
    V=V@frm(ax).T+np.array(c); q=obj(name,(V,F_,None),mt,col)
    for p in q.data.polygons: p.use_smooth=False
    return q
FONT=None
for fp in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf','/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
    if os.path.exists(fp): FONT=bpy.data.fonts.load(fp); break
SFm=num_map(lambda uv: cast(np.stack([0*uv[:,0]+2,uv[:,0],uv[:,1]],1),np.tile([-1.,0,0],(len(uv),1)),2.6))
def SF(uv): uv=np.asarray(uv,float); P=cast(np.stack([0*uv[:,0]+2,uv[:,0],uv[:,1]],1),np.tile([-1.,0,0],(len(uv),1)),2.6); return P,normal(P)
def GN(uv): P,n=GM(uv); return P,np.where(n[:,:1]>0,-n,n)
rect=lambda a,b,c,d: Polygon([(a,b),(c,b),(c,d),(a,d)])
# ---- on izgara
obj('Izgara_Cerceve',tess(grille.buffer(.004).difference(grille.buffer(-.013)),GN,h=.03,hb=.018,gap=0,off=.011,rim=.04,bev=.003,grid=False),M['krom'],D)
obj('Izgara_Arka',tess(grille,GN,h=.08,gap=0,off=-.05,rim=0),M['mat_siyah'],D)
gi=grille.buffer(-.012)
obj('Izgara_Yatay',tess(unary_union([gi.intersection(rect(-1,z-.0042,1,z+.0042)) for z in np.linspace(.622,.744,5)]),GN,h=.05,gap=0,off=-.004,rim=.018,bev=.0015,grid=False),M['jant'],D)
obj('Izgara_Dikey',tess(unary_union([gi.intersection(rect(y-.0025,0,y+.0025,1)) for y in np.linspace(-.30,.30,13)]),GN,h=.05,gap=0,off=-.012,rim=.016,bev=.001,grid=False),M['siyah'],D)
# ---- amblem
def badge(nm,c,ax,R_):
    c=np.array(c); ax=np.array(ax,float); ax/=np.linalg.norm(ax)
    obj(nm+'_Halka',lathe([(R_*.80,.002),(R_*.82,.008),(R_*.90,.0105),(R_*.97,.008),(R_,.002),(R_,-.012)],40,c,ax),M['krom'],D)
    obj(nm+'_Zemin',lathe([(0,.0062),(R_*.3,.006),(R_*.6,.005),(R_*.82,.003)],40,c,ax),M['amblem'],D)
    text(nm+'_Yazi','FIAT',R_*.98,c+ax*.0072,ax,M['yazi_acik'],.0012,.70)
P0,N0=GN([[0,.683]]); badge('Amblem_On',P0[0]+N0[0]*.012,N0[0],.052)
# ---- plakalar
def plate(nm,c,ax):
    Rm=frm(ax); c=np.array(c); q=lambda x,y,z: c+Rm@np.array([x,y,z])
    obj(nm+'_Cerceve',rbox(c,(.532,.122,.012),.003,1,Rm),M['siyah'],D); obj(nm+'_Zemin',rbox(q(0,0,.0055),(.518,.108,.004),.001,1,Rm),M['plaka'],D)
    obj(nm+'_Serit',rbox(q(-.239,0,.0062),(.040,.106,.0036),.0005,1,Rm),M['mavi'],D); text(nm+'_Yazi','34 LINEA 01',.098,q(.018,0,.0082),ax,M['yazi'],.0004,.80)
    text(nm+'_TR','TR',.026,q(-.239,-.030,.0084),ax,M['plaka'],.0003)
plate('Plaka_On',(-.016,0,.515),(-1,0,.03))
# ---- alt izgara + sis
obj('Alt_Izgara_Cerceve',tess(lower.buffer(.003).difference(lower.buffer(-.006)),SF,h=.03,hb=.02,gap=0,off=.003,rim=.03,bev=.002,grid=False),M['krom'],D)
obj('Alt_Izgara_Arka',tess(lower,SF,h=.08,gap=0,off=-.05,rim=0),M['mat_siyah'],D)
li=lower.buffer(-.004)
obj('Alt_Izgara_Cita',tess(unary_union([li.intersection(rect(-1,z-.004,1,z+.004)) for z in (.365,.387,.409,.431)]+[li.intersection(rect(y-.002,0,y+.002,1)) for y in np.linspace(-.28,.28,15)]),SF,h=.04,hb=.03,gap=0,off=-.010,rim=.018,bev=.001,grid=False),M['siyah'],D)
both('Sis_Arka',tess(fogs.union(pod),SF,h=.06,gap=0,off=-.05,rim=0),M['mat_siyah'],D)
fi=fogs.difference(pod.buffer(.002)).buffer(-.002)
both('Sis_Izgara',tess(unary_union([fi.intersection(rect(0,z-.007,1,z+.007)) for z in (.381,.411,.441)]),SF,h=.05,gap=0,off=-.008,rim=.02,bev=.002,grid=False),M['siyah'],D)
fc=Point(.588,.416).buffer(.036,quad_segs=8)
both('Sis_Yuva',tess(pod.difference(fc),SF,h=.02,gap=.0015,off=-.008,rim=.03),M['far_ic'],D)
pf,nf=SF([[.588,.416]]); pf=pf[0]-nf[0]*.010; af=nf[0]*.5+np.array([-.5,0,0])
both('Sis_Reflektor',lathe([(0,-.035),(.014,-.032),(.026,-.02),(.034,0),(.036,.004),(.038,.003),(.039,-.02)],28,pf,af),M['reflektor'],D); both('Sis_Cam',lathe([(0,.007),(.018,.006),(.034,.001)],28,pf,af),M['far_cam'],D)
both('Sis_Ampul',lathe([(0,-.008),(.006,-.010),(.008,-.016),(.008,-.032)],12,pf,af),M['ampul'],D)
# ---- farlar
both('Far_Cam',tess(HL,W,h=.03,hb=.018,gap=.003,off=-.001,rim=.006),M['far_cam'],'Farlar')
both('Far_Cerceve',tess(HL.buffer(-.0045).difference(HL.buffer(-.014)),W,hb=.02,gap=0,off=-.006,rim=.055,bev=.002,grid=False),M['far_ic'],'Farlar')
both('Far_Zemin',tess(HL.buffer(-.004),W,h=.03,gap=0,off=-.062,rim=0),M['far_ic'],'Farlar')
def lamp(nm,y,z,R_,dep,mix,col='Farlar'):
    p,n=SF([[y,z]]); ax=n[0]*mix+np.array([-1,0,0])*(1-mix); ax/=np.linalg.norm(ax); c=p[0]-n[0]*dep
    both(nm+'_Kase',lathe([(0,-R_*.72),(R_*.3,-R_*.66),(R_*.6,-R_*.47),(R_*.82,-R_*.2),(R_*.93,0),(R_*.97,.004),(R_*1.02,.003),(R_*1.05,-.006),(R_*1.05,-R_*.6)],36,c,ax),M['reflektor'],col)
    both(nm+'_Ampul',lathe([(0,-R_*.08),(R_*.16,-R_*.11),(R_*.2,-R_*.22),(R_*.17,-R_*.68)],16,c,ax),M['ampul'],col)
lamp('Far_Ic_Lamba',.487,.727,.046,.026,.55); lamp('Far_Dis_Lamba',.600,.757,.064,.040,.62)
ps,ns=W(to_wrap(pts([s(.365,.795)]))); both('Far_Sinyal',lathe([(0,.010),(.012,.008),(.019,0),(.020,-.02)],18,ps[0]-ns[0]*.030,ns[0]),M['turuncu'],'Farlar')
# ---- stoplar
lo=Polygon([(0,.3),(9,.3),(9,.832),(0,.832)])
for nm,reg in (('Dis',LAMP.difference(TW)),('Ic',LAMP.intersection(TW))):
    reg=max(polys(reg),key=lambda p:p.area)
    both('Stop_Cam_'+nm,tess(reg.difference(lo),W,h=.03,hb=.02,gap=.0028 if nm=='Dis' else .0028,off=.001,rim=.02),M['stop'],'Farlar'); both('Stop_Alt_'+nm,tess(reg.intersection(lo),W,h=.03,hb=.02,gap=.0028,off=.0005,rim=.02),M['stop_beyaz'],'Farlar')
SRm=lambda uv:(lambda P:(P,normal(P)))(cast(np.stack([0*uv[:,0]+2.5,uv[:,0],uv[:,1]],1),np.tile([1.,0,0],(len(uv),1)),2.6))
for nm,y,z,R_ in (('Stop_Halka_1',.60,.905,.056),('Stop_Halka_2',.405,.895,.042)):
    c_=Point(y,z); both(nm,tess(c_.buffer(R_,quad_segs=8).difference(c_.buffer(R_*.86,quad_segs=8)),lambda uv:SRm(np.asarray(uv,float)),gap=0,hb=.02,off=.003,rim=.004,bev=.0015,grid=False),M['stop_ic'],'Farlar'); both(nm+'_G',tess(c_.buffer(R_*.45,quad_segs=8),lambda uv:SRm(np.asarray(uv,float)),gap=0,hb=.015,h=.02,off=.003,rim=.004,bev=.0015),M['stop_ic'],'Farlar')
# ---- arka
P1,N1=SRm(np.array([[0,.925]])); badge('Amblem_Arka',P1[0]+N1[0]*.004,N1[0],.050)
P2,N2=SRm(np.array([[.235,.845]])); text('Yazi_LINEA','LINEA',.036,P2[0]+N2[0]*.003,N2[0],M['yazi_acik'],.002,1.25)
P3,_=SRm(np.array([[0,.512]])); plate('Plaka_Arka',(P3[0][0]+.010,0,.512),(1,0,.05))
both('Reflektor_Arka',tess(rect(.50,.455,.63,.478),lambda uv:SRm(np.asarray(uv,float)),h=.04,gap=0,off=.002,rim=.006),M['stop'],D)
obj('Egzoz',jn(tube([(3.9,.50,.305),(4.2,.50,.31),(4.36,.50,.312)],.024,16),lathe([(.024,0),(.026,.004),(.026,.05),(.022,.05),(.020,-.02)],20,(4.36,.50,.312),(1,0,-.05))),M['krom'],D)
# ---- kapi kollari
for nm,x,z in (('Kol_On',2.228,.882),('Kol_Arka',3.280,.936)):
    el=affinity.scale(Point(x,z-.004).buffer(1,quad_segs=8),.088,.027); both(nm+'_Yuva',tess(el,W,h=.03,hb=.02,gap=0,off=.0015,rim=.003,bev=.001),M['siyah'],'Kapilar')
    u=np.linspace(-1,1,13); P_=pts([s(x+.100*q,z) for q in u]); P_[:,1]+=.030*(1-np.abs(u)**5)+.002; P_[:,2]+=.004*(1-u*u)
    both(nm,tube(P_,.0125*(1-.45*np.abs(u)**4),10,flat=.62),M['krom'],'Kapilar')
ind=affinity.scale(Point(1.165,.785).buffer(1,quad_segs=8),.036,.016); both('Yan_Sinyal_Cerceve',tess(ind,W,hb=.012,h=.03,gap=0,off=.003,rim=.005,bev=.001),M['krom'],D); both('Yan_Sinyal',tess(ind.buffer(-.005),W,hb=.012,h=.03,gap=0,off=.0055,rim=.003,bev=.001),M['turuncu'],D)
# ---- aynalar
def mirrorcap():
    nu,nv=28,16; V=[];
    for i in range(nv+1):
        th=math.pi*i/nv
        for j in range(nu):
            ph=2*math.pi*j/nu; a,b,c=math.sin(th)*math.cos(ph),math.cos(th),math.sin(th)*math.sin(ph); sg=lambda q,e: math.copysign(abs(q)**e,q)
            x=sg(a,.9)*(.085 if a<0 else .05); x=min(x,.040); V.append((1.485+x+.030*b*1.0,.865+.112*b,1.062+.060*sg(c,.9)*(1-.18*b)+.012*b))
    F_=[(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j) for i in range(nv) for j in range(nu)]; return np.array(V),F_,None
both('Ayna_Kapak',mirrorcap(),M['boya'],D)
a=np.linspace(0,2*np.pi,28,endpoint=False); mg=np.stack([1.527+.030*.92*np.cos(a),.865+.100*np.cos(a),1.062+.049*np.sin(a)+.010*np.cos(a)],1); both('Ayna_Cam',(mg,[tuple(range(28))],None),M['reflektor'],D)
b0=side(1.43,.905); stalk=[np.array([1.42,b0[1]-.015,.895]),np.array([1.435,b0[1]+.012,.935]),np.array([1.462,.825,.985]),np.array([1.482,.845,1.025])]; both('Ayna_Ayak',tube(dens(stalk,7),np.linspace(.042,.030,7),12,flat=.55,up=(1,0,0)),M['siyah'],D)
# ---- silecek, anten
xb_=lambda y:1.108+.107*(y/.69)**2
def onT(L_,off): P,n=T(np.array(L_)); return P+n*off
for nm,y0,y1,pv in (('Silecek_Sag',.62,.10,.52),('Silecek_Sol',.02,-.58,-.02)):
    ys=np.linspace(y0,y1,14); bl=[(xb_(y)+.075-.030*(i/13),y) for i,y in enumerate(ys)]; obj(nm+'_Lastik',tube(onT(bl,.008),.006,6),M['siyah'],D)
    obj(nm+'_Kol',tube(np.vstack([onT([(xb_(pv)-.045,pv)],.0),onT([(xb_(pv)-.02,pv-.02)],.020),onT(dens([(xb_(pv)+.005,pv-.06),bl[8]],6),.020)]),np.r_[.011,.010,np.linspace(.008,.005,6)],6),M['siyah'],D)
ab=top(3.17,0); obj('Anten',jn(lathe([(.022,-.004),(.020,.008),(.010,.022),(.005,.034)],16,ab,(0,0,1)),tube([ab+[0.01,0,.02],ab+[.10,0,.105],ab+[.20,0,.20]],[.0042,.003,.0018],8,up=(0,1,0))),M['siyah'],D)
# ---- tekerlekler (+y disa)
TR_,RR=.328,.232; tw=.1025
tp=[(RR-.004,.082),(RR+.008,.094),(RR+.03,.1015),(.280,.1035),(.305,.098),(.3185,.086),(.3245,.073)]
tread=[]
for y in (.050,.016,-.016,-.050): tread+=[(.3275,y+.0045),(.320,y+.0038),(.320,y-.0038),(.3275,y-.0045)]
tire=lathe(tp+tread+[(a_,-b_) for a_,b_ in tp[::-1]]+[(RR-.012,-.07),(RR-.012,.07)],56,closed=True)
# sirt desenleri
blk=[]
for k in range(46):
    a_=2*np.pi*k/46
    for sg in (1,-1):
        cs,sn=math.cos(a_),math.sin(a_); R3=np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]]); blk.append(rbox(R3@np.array([0,sg*.071,.3235]),(.026,.030,.010),0,1,R3@np.array([[1,0,0],[0,1,0],[0,-sg*.30,1]])))
tire=jn(tire,*blk)
barrel=lathe([(RR-.014,-.085),(RR-.022,-.06),(RR-.030,.03),(RR-.026,.062),(RR-.016,.074),(RR-.010,.086),(RR-.002,.0905),(RR+.003,.088),(RR+.002,.080)],56)
sp=[]
st=[(.040,.046,.019,.016),(.075,.052,.0165,.014),(.12,.059,.0165,.013),(.165,.066,.018,.013),(.212,.072,.0235,.014)]   # r, on yuz y, yari genislik, kalinlik
for k in range(10):
    a_=2*np.pi*k/10+np.pi/10; cs,sn=math.cos(a_),math.sin(a_); V=[]
    for r_,y_,w_,th in st:
        for dx,dy in ((-w_,-th*2),(-w_,-.005),(-w_*.72,0),(0,.0015),(w_*.72,0),(w_,-.005),(w_,-th*2)): V.append((r_*cs-dx*sn,y_+dy,r_*sn+dx*cs))
    n_=7; F_=[(i*n_+j,(i+1)*n_+j,(i+1)*n_+(j+1)%n_,i*n_+(j+1)%n_) for i in range(len(st)-1) for j in range(n_)]; sp.append((np.array(V),F_,None))
hub=lathe([(0,.040),(.030,.040),(.031,.046),(.040,.047),(.060,.046),(.068,.040),(.070,.010)],40)
rim=jn(barrel,hub,*sp)
bolts=jn(*[lathe([(0,.0445),(.0055,.0445),(.007,.043),(.0085,.049),(.010,.049),(.0105,.040)],10,(.050*math.cos(q),0,.050*math.sin(q))) for q in np.arange(5)*2*np.pi/5+.3])
cap=lathe([(0,.0525),(.015,.0520),(.024,.050),(.0262,.0475)],28); capr=lathe([(.0245,.050),(.0265,.0525),(.0295,.051),(.030,.045)],28)
disk=jn(lathe([(.065,.012),(.07,.004),(.143,.004),(.143,-.012),(.07,-.012)],48),lathe([(0,.014),(.065,.012)],30)); cal=rbox((.118,-.004,.03),(.055,.055,.125),.010,2); backp=lathe([(0,-.03),(.19,-.03)],32)
for nm,c in (('On',WF),('Arka',WR)):
    for sd,sg in (('R',1),('L',-1)):
        org=(c[0],sg*.752,c[1])
        for pn,m_,mt_ in (('Lastik',tire,'lastik'),('Jant',rim,'jant'),('Bijon',bolts,'gri'),('Gobek',cap,'amblem'),('Gobek_Halka',capr,'krom'),('Disk',disk,'disk'),('Kaliper',cal,'gri'),('Toz_Sac',backp,'mat_siyah')):
            V,F_,_=m_; V=np.array(V); 
            if sg<0: V=V*[1,-1,1]; F_=[q[::-1] for q in F_]
            obj(f'{pn}_{nm}_{sd}',(V+np.array(org),F_,None),M[mt_],'Tekerlekler',org)
# davlumbaz + taban
for nm,c in (('On',WF),('Arka',WR)):
    lv,lf,_=lathe([(0,.52),(.385,.52),(.385,.80),(.372,.835)],48,(c[0],0,c[1])); lf=[q for q in lf if min(lv[i][2] for i in q)>.262]
    both('Davlumbaz_'+nm,(lv,lf,None),M['mat_siyah'],'Ic')
I='Ic'
obj('Taban',jn(rbox((2.10,0,.285),(3.5,1.02,.03),.0),rbox((4.08,0,.37),(.60,1.30,.03),.0),rbox((2.205,0,.285),(1.95,1.60,.03),.0),rbox((.32,0,.33),(.10,1.0,.16),0)),M['mat_siyah'],I)
# ---- ic mekan
def seat(x,y,w=.50):
    a_=-.30; Rm=np.array(ry(-a_)); return jn(rbox((x,y,.50),(.50,w,.17),.05,3),rbox((x+.30,y,.80),(.14,w*.94,.60),.05,3,Rm,(1,.86)),rbox((x+.415,y,1.175),(.10,w*.50,.17),.04,3,Rm),rbox((x+.385,y,1.07),(.02,.10,.10),.0,1,Rm))
obj('Koltuk_Sol',seat(1.95,-.36),M['kumas'],I); obj('Koltuk_Sag',seat(1.95,.36),M['kumas'],I)
Rm=np.array(ry(.42)); obj('Koltuk_Arka',jn(rbox((2.90,0,.50),(.50,1.25,.17),.05,3),rbox((3.20,0,.77),(.14,1.25,.52),.05,3,Rm),*[rbox((3.325,y,1.075),(.09,.26,.13),.035,3,Rm) for y in (-.40,.40)]),M['kumas'],I)
obj('Gosterge_Paneli',jn(rbox((1.42,0,.84),(.42,1.36,.24),.06,3),rbox((1.53,-.36,.965),(.20,.36,.06),.028,3),rbox((1.72,0,.52),(.60,.20,.42),.04,2)),M['siyah'],I)
obj('Panel_Arkasi',rbox((1.20,0,.72),(.06,1.42,.50),0),M['mat_siyah'],I); obj('Pandizot',rbox((3.60,0,1.00),(.42,1.25,.03),.01,1),M['mat_siyah'],I)
ax=np.array([.90,0,.42]); sc_=np.array([1.70,-.36,.965]); a=np.linspace(0,2*np.pi,36,endpoint=False); Fm=frm(ax); ringp=sc_+(.185*np.cos(a))[:,None]*Fm[:,0]+(.185*np.sin(a))[:,None]*Fm[:,1]
obj('Direksiyon',jn(tube(ringp,.014,8,True,up=ax),lathe([(0,.012),(.055,.008),(.065,-.01),(.03,-.20)],20,sc_,ax),*[tube([sc_,sc_+.18*(math.cos(q)*Fm[:,0]+math.sin(q)*Fm[:,1])],.013,6) for q in (0,math.pi,-math.pi/2)]),M['siyah'],I)
obj('Dikiz_Aynasi',rbox((1.86,0,1.335),(.035,.24,.065),.015,2),M['siyah'],I)
