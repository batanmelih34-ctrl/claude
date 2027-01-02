from PIL import Image,ImageDraw,ImageFont
C=Image.new('RGBA',(512,512),(20,20,20,255)); R=Image.new('RGB',(512,512),(0,128,0)); d=ImageDraw.Draw(C); r=ImageDraw.Draw(R)
def s(v): return tuple(int(round(255*(12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055))) for c in v)
#      renk(dogrusal), puruz, metal, alfa
SW=[('siyah',(.011,.011,.012),.5,0,1),('mat_siyah',(.004,.004,.004),.95,0,1),('krom',(.78,.79,.81),.14,1,1),('gri',(.10,.10,.105),.5,0,1),('jant',(.56,.57,.59),.3,.9,1),('lastik',(.016,.016,.017),.85,0,1),('far_ic',(.42,.435,.46),.28,.85,1),('reflektor',(.88,.89,.9),.1,1,1),
('ampul',(.95,.97,1),.2,0,1),('turuncu',(.85,.22,.02),.25,0,1),('stop_beyaz',(.50,.36,.35),.2,.2,1),('disk',(.35,.35,.36),.35,.9,1),('kumas',(.045,.046,.05),.85,0,1),('amblem',(.42,.005,.015),.25,.3,1),('plaka',(.82,.82,.80),.45,0,1),('mavi',(.01,.07,.42),.45,0,1),
('yazi',(.006,)*3,.45,0,1),('yazi_acik',(.80,.80,.82),.3,.2,1),('tekstil',(.25,.25,.24),.9,0,1),('cam_opak',(.010,.012,.014),.05,0,1),('cam',(.012,.015,.018),.04,0,.80),('far_cam',(.9,.93,.96),.04,0,.13),('boya',(.235,.004,.010),.3,.2,1),('stop',(.36,.003,.006),.12,0,1),('stop_ic',(.62,.008,.010),.2,0,1),('far_ref',(.80,.81,.83),.12,1,1),('far_lens',(.48,.50,.53),.12,.75,1)]
KOD={'boya':64,'stop':128,'stop_ic':128,'far_ref':192,'far_lens':192}   # alfa = parca kodu
for i,(n,c,ro,me,a) in enumerate(SW):
    x,y=i%8*64,i//8*64; d.rectangle((x,y,x+63,y+63),fill=s(c)+(KOD.get(n,255),)); r.rectangle((x,y,x+63,y+63),fill=(0,int(ro*255),int(me*255)))
F=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',z)
def squeeze(im,t,size,box,fill,k=4):   # yaziyi kutuya sigdir
    f=F(size*k); l,t0,r_,b=f.getbbox(t); T=Image.new('L',(r_-l,b-t0),0); ImageDraw.Draw(T).text((-l,-t0),t,font=f,fill=255); x0,y0,x1,y1=box; T=T.resize((x1-x0,y1-y0),3); im.paste(Image.new('RGBA',T.size,fill),(x0,y0),T)
# amblem 0..128 x 256..384
d.rectangle((0,256,127,383),fill=s((.42,.005,.015))+(255,)); r.rectangle((0,256,127,383),fill=(0,70,70)); squeeze(C,'FIAT',60,(25,292,103,348),(228,228,232,255))
# plaka 0..512 x 406..512
d.rectangle((0,400,511,511),fill=s((.82,.82,.80))+(255,)); r.rectangle((0,400,511,511),fill=(0,110,0)); d.rectangle((0,400,46,511),fill=s((.01,.07,.42))+(255,)); d.text((23,492),'TR',font=F(22),fill=(235,235,235,255),anchor='mm'); squeeze(C,'34 LINEA 01',80,(72,426,488,492),(8,8,8,255))

# alfa kodlarini bozmadan kucult: renk ve alfa ayri
K=C.convert('RGB').resize((256,256),Image.LANCZOS); al=C.getchannel('A').resize((256,256),Image.NEAREST); K.putalpha(al)
px=K.load(); sc=C.load()
for i in range(len(SW)):
    c=sc[i%8*64+32,i//8*64+32]
    for y in range(32):
        for x in range(32): px[i%8*32+x,i//8*32+y]=c
K.save('renk.png',optimize=True); R.resize((64,64),Image.NEAREST).save('mr.png',optimize=True)
