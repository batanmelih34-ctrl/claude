import sys,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from panel import *
bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------------- malzemeler
def mat(n,c,r=.4,m=0,coat=0,em=0,alpha=1,spec=None):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=next(k for k in x.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); i=b.inputs
    i['Base Color'].default_value=(*c,1); i['Roughness'].default_value=r; i['Metallic'].default_value=m; i['Coat Weight'].default_value=coat; i['Coat Roughness'].default_value=.03; i['Alpha'].default_value=alpha
    if spec is not None: i['Specular IOR Level'].default_value=spec
    if em: i['Emission Color'].default_value=(*c,1); i['Emission Strength'].default_value=em
    x.diffuse_color=(*c,alpha); return x
M=dict(boya=mat('Boya_Kirmizi',(.235,.004,.010),.34,.2,1),siyah=mat('Siyah_Plastik',(.008,.008,.009),.42,spec=.25),mat_siyah=mat('Ic_Siyah',(.004,.004,.004),.9),
 krom=mat('Krom',(.80,.81,.83),.10,1),gri=mat('Gri_Plastik',(.10,.10,.105),.5),jant=mat('Jant_Gumus',(.56,.57,.59),.27,.9,.3),lastik=mat('Lastik',(.014,.014,.015),.75),
 cam=mat('Cam',(.02,.024,.028),.02,0,0,0,.72),far_cam=mat('Far_Cami',(.9,.93,.96),.02,0,0,0,.09),far_ic=mat('Far_Ic',(.42,.435,.46),.24,.85),reflektor=mat('Reflektor',(.88,.89,.9),.06,1),
 ampul=mat('Ampul',(.95,.97,1),.1,0,1,.25),yazi_acik=mat('Amblem_Yazi',(.80,.80,.82),.25,.2,.5),turuncu=mat('Sinyal',(.85,.22,.02),.2,0,1),stop=mat('Stop_Kirmizi',(.36,.003,.006),.10,0,1,.05),stop_ic=mat('Stop_Ic',(.62,.008,.010),.2,.2,1,.10),stop_beyaz=mat('Stop_Beyaz',(.50,.36,.35),.15,.3,1),
 plaka=mat('Plaka_Beyaz',(.82,.82,.80),.4),mavi=mat('Plaka_Mavi',(.01,.07,.42),.4),yazi=mat('Yazi_Siyah',(.006,.006,.006),.4),disk=mat('Disk',(.35,.35,.36),.3,1),kumas=mat('Kumas',(.045,.046,.05),.85),amblem=mat('Amblem_Kirmizi',(.42,.005,.015),.2,.3,1),tekstil=mat('Tavan',(.25,.25,.24),.9))
Z3=np.zeros(3)
def dens(P,n=40):
    P=np.array(P); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.linspace(0,t[-1],n); return np.stack([np.interp(q,t,P[:,i]) for i in range(P.shape[1])],1)
def PW(*c): return Polygon(to_wrap(np.vstack(c))).buffer(0)
def PT(*c): return Polygon(to_pitch(np.vstack(c))).buffer(0)
def symW(p,s0): 
    return unary_union([p.buffer(1e-5),affinity.scale(p,-1,1,origin=(s0,0)).buffer(1e-5)]).buffer(0)
def symT(p): return unary_union([p.buffer(1e-5),affinity.scale(p,1,-1,origin=(0,0)).buffer(1e-5)]).buffer(0)
s=lambda x,z:('s',x,z); f=lambda y,z:('f',y,z); r=lambda y,z:('r',y,z); t=lambda x,y:('t',x,y)
# ---------------- ortak kesim egrileri (yariya, +y)
HLtop=pts([f(.41,.715),f(.465,.780),f(.55,.822),f(.63,.843),t(.395,.695)],26); HLtip=pts([t(.395,.695),t(.424,.742),s(.43,.80)],9)
HLbot=pts([s(.43,.80),s(.37,.727),s(.236,.685),f(.41,.655)],18); HLin=pts([f(.41,.655),f(.41,.715)],4)
HL=PW(HLtop,HLtip[1:],HLbot[1:],HLin[1:-1])
Hfront=pts([f(0,.787),f(.28,.780),f(.38,.755),f(.41,.715)],18)
Hside=pts([t(.395,.695),t(.48,.712),t(.6,.724),t(.8,.736),t(1.09,.725)],26)
Hrear=pts([t(1.09,.725),t(1.045,.5),t(1.005,.25),t(.995,0)],20)
WSb=pts([t(1.215,.690),t(1.155,.5),t(1.118,.25),t(1.108,0)],20); WSs=pts([t(1.215,.690),t(1.45,.650),t(1.7,.592),t(1.88,.545)],26); WSt=pts([t(1.88,.545),t(1.845,.3),t(1.835,0)],14)
Rs=pts([t(1.88,.545),t(2.4,.575),t(2.9,.570),t(3.32,.535)],34); Rb=pts([t(3.32,.535),t(3.355,.3),t(3.365,0)],14)
BGs=pts([t(3.32,.535),t(3.6,.585),t(3.825,.62)],16); BGb=pts([t(3.825,.62),t(3.90,.4),t(3.935,0)],14)
TRt=pts([t(3.845,.64),t(3.92,.4),t(3.955,0)],14); TRs=pts([t(3.845,.64),t(4.15,.60),t(4.33,.565),r(.52,.97),r(.487,.82),r(.455,.72),r(.42,.682)],50); TRb=pts([r(.42,.682),r(.30,.675),r(0,.675)],14)
LAMP=PW(pts([r(.325,.795),r(.322,.86),r(.338,.925),r(.365,.958),r(.43,.975),r(.53,.984),r(.63,.975),s(4.296,.950)],40),pts([s(4.296,.950),s(4.245,.90),s(4.24,.85),s(4.275,.815)],12)[1:],pts([s(4.275,.815),r(.70,.79),r(.45,.783),r(.325,.795)],24)[1:-1])
def arc(c,a0,a1,n=40,R=ARCH): a=np.radians(np.linspace(a0,a1,n)); return pts([s(c[0]+R*math.cos(q),c[1]+R*math.sin(q)) for q in a])
ARCHF=PW(arc(WF,-60,240,60)); ARCHR=PW(arc(WR,-60,240,60))
def angf(x,z,c): return math.degrees(math.atan2(z-c[1],x-c[0]))
gapF=pts([s(.43,.80),s(.505,.752),s(.60,.690),s(.66,.62)],12); gapR=pts([s(4.275,.815),s(4.22,.77),s(4.12,.725),s(3.96,.705),s(3.84,.690),s(3.78,.60)],18)
DF=pts([s(1.37,.962),s(1.315,.915),s(1.275,.85),s(1.262,.70),s(1.275,.45),s(1.285,.335)],26)
SPL=pts([s(2.366,.335),s(2.372,.57),s(2.392,.85),s(2.41,1.036)],20)
DR=pts([s(3.117,.335),s(3.175,.44),s(3.265,.60),s(3.385,.73),s(3.452,.857),s(3.462,.985),s(3.405,1.085)],30)
bx=np.linspace(1.165,3.67,60); beltc=lambda d,a=1.165,b=3.67,n=60: pts([s(x,float(Belt(x))+d) for x in np.linspace(a,b,n)])
zz=lambda z:.934+(z-.934)*.935
DLOt=pts([s(1.160,.946),s(1.40,zz(1.100)),s(1.51,zz(1.179)),s(1.656,zz(1.268)),s(1.924,zz(1.373)),s(2.22,zz(1.43)),s(2.46,zz(1.452)),s(2.755,zz(1.447)),s(3.02,zz(1.413)),s(3.184,zz(1.373)),s(3.425,zz(1.262)),s(3.69,1.108)],90)
DLO=PW(beltc(.006),DLOt[::-1])
edge=lambda a,b,n=30: pts([s(x,float(Zbot(x))+.014) for x in np.linspace(a,b,n)])
# ---------------- paneller
FE=[]
for c in (WF,WR):
    for R_ in (.497,.486,.474,.462,.450,.438): FE.append(to_wrap(arc(c,-25,205,46,R_)))
RC=[]
for z_ in (.431,.438,.446,.453,.459,.577,.584,.591,.598,.604): RC.append(to_wrap(pts([r(y_,z_) for y_ in np.linspace(0,.30,11)])))
for d_ in (.0,.007,.015,.023,.029): RC.append(to_wrap(pts([r(.335+(.56-z_)*.35-d_,z_) for z_ in np.linspace(.435,.60,8)])))
RC+=[q*[-1,1]+[2*S1,0] for q in RC]
for d in (-.0130,-.0085,-.0040,.0020,.0065,.0110,.0165): FE.append(to_wrap(pts([s(x,.462+.033*(x-1.3)+d) for x in np.linspace(1.30,3.16,58)])))
print('paneller',flush=True)
B='Govde'
hood=symT(PT(Hfront,HLtop[1:],Hside[1:],Hrear[1:])); obj('Kaput',tess(hood,T),M['boya'],B,(1.05,0,1.03))
trunkT=PT(TRt,np.array([[XEND,0,.675]]),TRb[::-1],TRs[::-1]); lampT=PT(wrap(np.array(LAMP.exterior.coords)))
obj('Bagaj_Kapagi',tess(symT(trunkT.difference(lampT.buffer(.002))),T),M['boya'],B,(3.95,0,1.1))
obj('Tavan',tess(symT(PT(WSt[::-1],Rs,Rb)),T,gap=.006,h=.05,hb=.032),M['boya'],B)
obj('On_Cam',tess(symT(PT(WSb[::-1],WSs,WSt)),T,gap=.004,off=-.003,h=.065,hb=.035),M['cam'],'Camlar'); obj('Arka_Cam',tess(symT(PT(Rb[::-1],BGs,BGb)),T,gap=.004,off=-.003,h=.065,hb=.035),M['cam'],'Camlar')
def band(polyC,w): return polyC.difference(polyC.buffer(-w,join_style=1))
ws=symT(PT(WSb[::-1],WSs,WSt)); bg=symT(PT(Rb[::-1],BGs,BGb))
obj('On_Cam_Fitil',tess(band(ws,.035),T,gap=.002,off=-.0015,rim=.02),M['siyah'],'Camlar'); obj('Arka_Cam_Fitil',tess(band(bg,.030),T,gap=.002,off=-.0015,rim=.02),M['siyah'],'Camlar')
obj('Silecek_Izgarasi',tess(symT(PT(Hrear[::-1],WSb)),T,gap=.003,off=-.016,rim=.03),M['siyah'],B)
# on tampon
def G(uv):   # izgara duzlemi
    y,z=np.asarray(uv,float).T; q=(z-.596)/.174; return np.stack([A_front(np.abs(y))*.92+.000+.066*q-.004,y,z],1)
GM=num_map(G)
def sym2(p): q=np.array(p); return np.vstack([q,(q*[-1,1])[::-1]])
def rnd(p,R): return p.buffer(-R).buffer(R,quad_segs=6)
grille=rnd(Polygon(sym2([(0,.770),(.20,.769),(.366,.757),(.338,.598),(0,.593)])),.018)
lower=rnd(Polygon(sym2([(0,.452),(.335,.452),(.300,.352),(.15,.345),(0,.343)])),.022)
fogs=Polygon([(.405,.462),(.55,.462),(.55,.362),(.415,.362)]); pod=Polygon(dens([(.525,.440),(.545,.466),(.60,.470),(.662,.462),(.700,.446),(.66,.405),(.61,.372),(.555,.360),(.530,.380),(.525,.440)],60))
def FW(p): return Polygon(to_wrap(pts([f(a,b) for a,b in np.array(p.exterior.segmentize(.02).coords)]))).buffer(0)
half=lambda p:p.intersection(Polygon([(0,0),(2,0),(2,2),(0,2)]))
a0=angf(.66,.62,WF)
bump=PW(Hfront,HLtop[1:],HLtip[1:],gapF[1:],edge(.60,.14),pts([f(.50,.283),f(.25,.300),f(0,.304)],14)[1:]).union(PW(gapF,pts([s(.66,.40),s(.45,.25)]),edge(.45,.3)))
cut=unary_union([HL,ARCHF,FW(half(grille)),FW(half(lower)),FW(fogs),FW(pod)])
bump=bump.difference(cut); bump=max(polys(bump),key=lambda p:p.area)
obj('On_Tampon',tess(symW(bump,S0),W,feat=FE+[q*[-1,1]+[2*S0,0] for q in FE[:6]]),M['boya'],B)
fender=PW(Hside,pts([t(1.09,.725),t(1.135,.715),s(1.160,.946)],8,False)[1:],pts([s(1.17,.94),s(1.27,.950),s(1.37,.962)]),DF[1:],pts([s(1.10,.335)]),pts([s(.9,.45)]),gapF[::-1],HLtip[::-1]).difference(ARCHF.union(HL))
fender=max(polys(fender),key=lambda p:p.area)
both('On_Camurluk',tess(voff(fender),W,gap=-.0022,feat=FE),M['boya'],B)
both('Marspiyel',tess(PW(pts([s(1.10,.333),s(3.30,.333)],30,False),edge(3.30,1.10,40)).difference(ARCHF.union(ARCHR)),W),M['boya'],B)
fd=PW(DF,pts([s(1.285,.335),s(2.366,.335)],12,False)[1:],SPL[1:],beltc(.006,2.41,1.37,24)[1:-1]); rd=PW(SPL[::-1],pts([s(2.366,.335),s(3.117,.335)],10,False)[1:],DR[1:],beltc(.006,3.405,2.41,20)[1:-1])
fd=fd.difference(ARCHF)
both('On_Kapi',tess(fd,W,feat=FE),M['boya'],'Kapilar',(1.30,.85,.65)); both('Arka_Kapi',tess(rd.difference(ARCHR),W,feat=FE),M['boya'],'Kapilar',(2.42,.86,.65))
frame=PW(pts([t(1.09,.725),t(1.215,.690)],6,False),WSs[1:],Rs[1:],BGs[1:],pts([t(3.825,.62),t(3.845,.64)]),TRs[1:41],gapR[:1],gapR[1:],pts([s(3.5,.5),s(3.2,.36),s(3.117,.335)]),DR[1:],beltc(.006,3.69,3.405,10)[::-1],DLOt[::-1],pts([t(1.135,.715)]))
TW=PW(TRs,TRb[1:],np.array([[XEND,1e-4,1.1],[4.2,1e-4,1.1]]))
frame=frame.difference(unary_union([LAMP,ARCHR,TW,DLO])); frame=max(polys(frame),key=lambda p:p.area)
both('Yan_Govde',tess(voff(frame),W,gap=-.0022,feat=FE),M['boya'],B)
bumpR=PW(gapR,arc(WR,0,-30,4)*1.0,edge(3.98,4.40),pts([r(.55,.345),r(.3,.345),r(0,.345)]),TRb[::-1],TRs[::-1][1:22]).difference(unary_union([ARCHR,LAMP,TW]))
bumpR=max(polys(bumpR),key=lambda p:p.area)
obj('Arka_Tampon',tess(symW(bumpR,S1),W,feat=FE+RC+[q*[-1,1]+[2*S1,0] for q in FE[6:12]]),M['boya'],B)
# ---------------- camlar / cerceve
print('camlar',flush=True)
xb=lambda *q: Polygon(q); ins=DLO.buffer(-.020)
g1=ins.intersection(xb((1.1,.8),(1.50,.8),(1.50,1.5),(1.1,1.5))); g2=ins.intersection(xb((1.54,.8),(2.300,.8),(2.318,1.05),(2.40,1.5),(1.54,1.5)))
g3=ins.intersection(xb((2.50,.8),(3.245,.8),(3.245,1.18),(3.10,1.5),(2.55,1.5))); g4=ins.intersection(xb((3.415,.8),(3.8,.8),(3.8,1.5),(3.12,1.5),(3.30,1.24),(3.415,1.09)))
gl=[rnd(g,.008) for g in (g1,g2,g3,g4)]
fr=DLO.difference(unary_union([g.buffer(.001) for g in gl]))
split=LineString(to_wrap(pts([s(2.41,1.03),s(2.455,1.25),s(2.478,1.44)],12))).buffer(.0025); rs=LineString([(3.405,1.07),(3.27,1.27),(3.16,1.42)]).buffer(.002)
both('Cam_Cercevesi',tess(fr.difference(split.union(rs)),W,gap=.0025,off=-.002,rim=.018,h=.045,hb=.032),M['siyah'],'Camlar')
for n,g in zip(('Kelebek_Cam_On','On_Kapi_Cami','Arka_Kapi_Cami','Kelebek_Cam_Arka'),gl): both(n,tess(g,W,gap=0,off=-.006,rim=.004,h=.06,hb=.03),M['cam'],'Camlar')
strip=PW(beltc(-.001,1.165,3.685),beltc(.013,1.165,3.685)[::-1]); both('Krom_Cita',tess(strip,W,h=.05,gap=.001,off=.004,rim=.01,grid=False),M['krom'],'Detay')
# ---------------- ic siyah kabuk
union=unary_union([p.buffer(.012) for p in (bump,fender,fd,rd.difference(ARCHR),frame,bumpR,LAMP)]).difference(unary_union([ARCHF,ARCHR,DLO,HL,FW(half(grille)),FW(half(lower)),FW(fogs),FW(pod)]))
both('Ic_Kabuk',tess(union.buffer(-.004),W,h=.09,gap=0,off=-.016,rim=0),M['mat_siyah'],'Ic')
for n,p in (('Kaput',hood),('Bagaj',symT(trunkT))): obj('Ic_Kabuk_'+n,tess(p.buffer(.01),T,h=.1,gap=0,off=-.018,rim=0),M['mat_siyah'],'Ic')
obj('Tavan_Ic',tess(symT(PT(WSt[::-1],Rs,Rb)).buffer(.01),T,h=.1,gap=0,off=-.02,rim=0),M['mat_siyah'],'Ic')
import pickle
exec(open('detail.py').read())
print('V',sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'),'F',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),flush=True)
def empty(n,loc=(0,0,0)): e=bpy.data.objects.new(n,None); e.location=loc; e.empty_display_size=.3; coll('Tekerlekler' if 'Teker' in n else 'Govde').objects.link(e); return e
root=empty('FIAT_LINEA'); bpy.context.view_layer.update()
hubs={}
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    if o.users_collection[0].name=='Tekerlekler':
        k='_'.join(o.name.split('_')[-2:]); 
        if k not in hubs: hubs[k]=empty('Teker_'+k,o.location); hubs[k].parent=root
        o.parent=hubs[k]; o.location=(0,0,0)
    else: o.parent=root
for f_ in list(bpy.data.fonts): bpy.data.fonts.remove(f_)
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('OUT','car.blend'))
