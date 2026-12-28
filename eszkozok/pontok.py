"""A csontok megnevezett részei (pontok.json) a Z-Anatomy címkepontjaiból, a csont felszínére igazítva.
Futtatás: python3 eszkozok/pontok.py <bone_landmarks_v2.json> [<skeleton_landmarks_v2.json>]   (forrás: FORRASOK.md)"""
import json,math,os,re,struct,sys
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# elem: csontdarab (l/r nélkül), majd: név a forrásban | magyar | latin | a tananyag „Fontos részei” között van-e (*)
L='''clavicula:Clavicle
Sternal end|Szegycsonti vég|extremitas sternalis*
Body of clavicle|Test|corpus claviculae*
Acromial end|Vállcsúcsi vég|extremitas acromialis*
scapula:Scapula
Spine of scapula|Lapockatövis|spina scapulae*
Acromion|Vállcsúcs|acromion*
Coracoid process|Hollócsőrnyúlvány|processus coracoideus*
Glenoid fossa|Vállízületi árok|cavitas glenoidalis*
Supraspinous fossa|Tövis feletti árok|fossa supraspinata
Infraspinous fossa|Tövis alatti árok|fossa infraspinata
Subscapular fossa|Lapocka alatti árok|fossa subscapularis
Superior angle of scapula|Felső szöglet|angulus superior
Inferior angle of scapula|Alsó szöglet|angulus inferior
Medial border of scapula|Belső szél|margo medialis
Lateral border of scapula|Külső szél|margo lateralis
humerus:Humerus
Head of humerus|Fej|caput humeri*
Greater tubercle|Nagy gumó|tuberculum majus*
Lesser tubercle|Kis gumó|tuberculum minus*
Deltoid tuberosity|Deltaizom érdessége|tuberositas deltoidea*
Lateral epicondyle of humerus|Külső könyökdudor|epicondylus lateralis*
Medial epicondyle of humerus|Belső könyökdudor|epicondylus medialis*
Trochlea of humerus|Trochlea|trochlea humeri*
Capitulum of humerus|Fejecske|capitulum humeri*
radius:Radius
Head of radius|Fej|caput radii*
Neck of radius|Nyak|collum radii*
Radial tuberosity|Orsócsonti érdesség|tuberositas radii*
Radial styloid process|Íróvesszőnyúlvány|processus styloideus radii*
Carpal articular surface|Kéztői ízületi felszín|facies articularis carpalis*
ulna:Ulna
Olecranon|Könyökcsúcs|olecranon*
Coronoid process of ulna|Koronanyúlvány|processus coronoideus*
Tuberosity of ulna|Singcsonti érdesség|tuberositas ulnae*
Head of ulna|Fej|caput ulnae*
Ulnar styloid process|Íróvesszőnyúlvány|processus styloideus ulnae*
agyeki:Vertebra L3
Vertebral body|Csigolyatest|corpus vertebrae*
Lamina of vertebral arch|Csigolyaív|arcus vertebrae*
Spinous process|Tövisnyúlvány|processus spinosus*
Transverse process|Harántnyúlvány|processus transversus*
Superior articular process of vertebra|Felső ízületi nyúlvány|processus articularis superior*
Inferior articular facet of vertebra|Alsó ízületi nyúlvány|processus articularis inferior*
Vertebral foramen|Csigolyalyuk|foramen vertebrale
sacrum:Sacrum
Base of sacrum|Alap|basis ossis sacri*
Apex of sacrum|Csúcs|apex ossis sacri*
Auricular surface of sacrum|Fül alakú ízületi felszín|facies auricularis*
Sacral canal|Csatorna|canalis sacralis*
Anterior sacral foramina|Keresztcsonti lyukak (4 pár)|foramina sacralia*
borda:Sixth rib
Head of rib|Fej|caput costae*
Neck of rib|Nyak|collum costae*
Tubercle of rib|Gumó|tuberculum costae*
coxae:Hip bone
Ala of ilium|Csípőcsont|os ilium*
Ischium|Ülőcsont|os ischii*
Pubis|Szeméremcsont|os pubis*
Acetabulum|Ízvápa|acetabulum*
Iliac crest|Csípőtaréj|crista iliaca
Anterior superior iliac spine|Elülső felső csípőtövis|spina iliaca anterior superior
Anterior inferior iliac spine|Elülső alsó csípőtövis|spina iliaca anterior inferior
Iliac fossa|Csípőárok|fossa iliaca
Ischial tuberosity|Ülőgumó|tuber ischiadicum
Auricular surface of ilium|Fül alakú ízületi felszín|facies auricularis
femur:Femur
Head of femur|Fej|caput femoris*
Neck of femur|Nyak|collum femoris*
Greater trochanter|Nagytompor|trochanter major*
Lesser trochanter|Kistompor|trochanter minor*
Lateral condyle of femur|Külső ízületi bütyök|condylus lateralis*
Medial condyle of femur|Belső ízületi bütyök|condylus medialis*
Gluteal tuberosity|Farizom érdessége|tuberositas glutea
Linea aspera|Érdes vonal|linea aspera
tibia:Tibia
Tibial plateau|Tibiaplató|facies articularis superior*
Lateral condyle of tibia|Külső ízületi bütyök|condylus lateralis*
Medial condyle of tibia|Belső ízületi bütyök|condylus medialis*
Tibial tuberosity|Sípcsonti érdesség|tuberositas tibiae*
Medial malleolus|Belső boka|malleolus medialis*
fibula:Fibula
Head of fibula|Fej|caput fibulae*
Lateral malleolus|Külső boka|malleolus lateralis*
talus:Talus
Trochlea of talus|Pörgő|trochlea tali*
calcaneus:Calcaneus
Calcaneal tuberosity|Sarokgumó, itt tapad az Achilles-ín|tuber calcanei*'''
b=open(f'{D}/modell/iskelet.glb','rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bi=b[28+l:]; N=j['nodes']; szulo={c:i for i,n in enumerate(N) for c in n.get('children',[])}
def olvas(i,n):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; f,s={5126:('f',4),5125:('I',4),5123:('H',2),5121:('B',1)}[a['componentType']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',s*n)
    return [struct.unpack_from(f'<{n}{f}',bi,o+k*st) for k in range(a['count'])]
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def halo(nev):
    i=next(i for i,n in enumerate(N) if n['name']==nev); P=[];T=[]
    for p in j['meshes'][N[i]['mesh']]['primitives']:
        e=len(P); P+=olvas(p['attributes']['POSITION'],3); ix=[x[0]+e for x in olvas(p['indices'],1)]; T+=zip(ix[::3],ix[1::3],ix[2::3])
    k=i
    while k is not None:
        n=N[k]; x,y,z,w=n.get('rotation',[0,0,0,1]); s=n.get('scale',[1,1,1]); t=n.get('translation',[0,0,0])
        M=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
        P=[[sum(M[r][c]*s[c]*p[c] for c in range(3))+t[r] for r in range(3)] for p in P]; k=szulo.get(k)
        if s[0]*s[1]*s[2]<0: T=[(a,c,b) for a,b,c in T]
    return P,T
def kozeli(p,a,b,c):   # a háromszög p-hez legközelebbi pontja (Ericson)
    ab,ac,ap=sub(b,a),sub(c,a),sub(p,a); d1,d2=dot(ab,ap),dot(ac,ap)
    if d1<=0 and d2<=0: return a
    bp=sub(p,b); d3,d4=dot(ab,bp),dot(ac,bp)
    if d3>=0 and d4<=d3: return b
    le=lambda o,u,k:[o[i]+u[i]*k for i in range(3)]
    vc=d1*d4-d3*d2
    if vc<=0 and d1>=0 and d3<=0: return le(a,ab,d1/((d1-d3) or 1))
    cp=sub(p,c); d5,d6=dot(ab,cp),dot(ac,cp)
    if d6>=0 and d5<=d6: return c
    vb=d5*d2-d1*d6
    if vb<=0 and d2>=0 and d6<=0: return le(a,ac,d2/((d2-d6) or 1))
    va=d3*d6-d5*d4
    if va<=0 and d4-d3>=0 and d5-d6>=0: return le(b,sub(c,b),(d4-d3)/(((d4-d3)+(d5-d6)) or 1))
    m=(va+vb+vc) or 1; return [a[i]+ab[i]*vb/m+ac[i]*vc/m for i in range(3)]
def felszin(H,p):
    P,T=H; jo=(1e9,p)
    for t in T:
        a,b_,c=(P[i] for i in t)
        if min(math.dist(p,a),math.dist(p,b_),math.dist(p,c))>jo[0]+.03: continue
        q=kozeli(p,a,b_,c); d=math.dist(p,q)
        if d<jo[0]: jo=(d,q)
    # a környék átlagos kifelé mutató iránya: innen néz majd rá a kamera
    n=[0,0,0]
    for t in T:
        a,b_,c=(P[i] for i in t)
        if math.dist(a,jo[1])<.009: n=[x+y for x,y in zip(n,cross(sub(b_,a),sub(c,a)))]
    h=math.sqrt(dot(n,n)) or 1; return jo[0],jo[1],[x/h for x in n]
# Ahol a forrás pontja nem elég pontos, ott a csont alakja adja meg a helyet (jobb oldali csontra; +x: a test közepe felé, +y: fel, +z: előre).
def szelso(P,irany,feltetel=lambda p:True): return max((p for p in P if feltetel(p)),key=lambda p:dot(p,irany))
def lent(P): return min(p[1] for p in P)
def fent(P): return max(p[1] for p in P)
def kozep(P,i,k=.5): a=[p[i] for p in P]; return min(a)+(max(a)-min(a))*k
JAV={('scapula','Hollócsőrnyúlvány'):lambda P:szelso(P,(0,0,1)),
 ('clavicula','Szegycsonti vég'):lambda P:szelso(P,(1,0,0)),
 ('humerus','Fej'):lambda P:szelso(P,(.75,.6,0),lambda p:p[1]>fent(P)-.05),
 ('humerus','Fejecske'):lambda P:szelso(P,(0,0,1),lambda p:p[1]<lent(P)+.03 and p[0]<kozep([q for q in P if q[1]<lent(P)+.03],0,.42)),
 ('radius','Orsócsonti érdesség'):lambda P:szelso(P,(1,0,.4),lambda p:.026<fent(P)-p[1]<.042),
 ('ulna','Koronanyúlvány'):lambda P:szelso(P,(0,0,1),lambda p:.024<fent(P)-p[1]<.045),
 ('ulna','Fej'):lambda P:szelso(P,(-1,0,.5),lambda p:.004<p[1]-lent(P)<.018),
 ('sacrum','Alap'):lambda P:szelso(P,(0,1,.6),lambda p:abs(p[0])<.012),
 ('sacrum','Csúcs'):lambda P:szelso(P,(0,-1,0),lambda p:abs(p[0])<.012),
 ('sacrum','Keresztcsonti lyukak (4 pár)'):lambda P:(min(p[0] for p in P)*.25,kozep(P,1,.35),max(p[2] for p in P if abs(p[1]-kozep(P,1,.35))<.006)),
 ('borda','Fej'):lambda P:szelso(P,(1,0,0)),
 ('coxae','Elülső felső csípőtövis'):lambda P:szelso(P,(0,0,1),lambda p:p[1]>kozep(P,1,.6)),
 ('tibia','Tibiaplató'):lambda P:(kozep([p for p in P if p[1]>fent(P)-.02],0,.72),fent(P)+.01,kozep([p for p in P if p[1]>fent(P)-.02],2))}
nyers=[x for f in sys.argv[1:] for x in json.load(open(f,encoding='utf8'))]
kulcs=lambda s:re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
ki={}; elem=None
kerek=lambda v,n:[round(x,n) for x in v]
for sor in L.splitlines():
    if '|' not in sor: elem,csont=sor.split(':'); ki[elem]=[]; parok=[s for s in('.r','.l','') if any(n['name']==csont+s for n in N)]; HA={s:halo(csont+s) for s in parok}; continue
    en,hu,lat=sor.split('|'); fo=lat.endswith('*'); mert={}
    for s in parok:
        c=[(p[0]/1000,p[2]/1000,-p[1]/1000) for x in nyers if x['en']==en and x['boneId']==kulcs(csont+s) for p in [x['pos']]]
        if not c: print('NINCS PONT',csont+s,en); continue
        mert[s]=min((felszin(HA[s],p) for p in c),key=lambda r:r[0])
    if not mert: continue
    # a két oldal közül a felszínhez közelebbi pont számít, a másik oldal ennek a tükörképe
    jo=min(mert,key=lambda s:mert[s][0]); d,q,n=mert[jo]
    if (elem,hu) in JAV:
        jo=parok[0]; d,q,n=felszin(HA[jo],JAV[elem,hu](HA[jo][0]))
    if d>.008 and (elem,hu) not in JAV: print(f'{csont} {en}: a pont {d*1000:.0f} mm-re volt a felszíntől')
    for s in parok:
        q2,n2=(q,n) if s==jo else felszin(HA[s],(-q[0],q[1],q[2]))[1:]
        ki[elem].append([csont+s,hu,lat.rstrip('*'),int(fo),*kerek(q2,4),*kerek(n2,2)])
# a bordanyak a fej és a gumó között van
def hely(e,s,hu): return next(q for q in ki[e] if q[0].endswith(s) and q[1]==hu)
for s in('.r','.l'):
    a,b_,ny=(hely('borda',s,x) for x in('Fej','Gumó','Nyak')); _,q,n=felszin(halo('Sixth rib'+s),[(a[i]+b_[i])/2 for i in(4,5,6)]); ny[4:]=[*kerek(q,4),*kerek(n,2)]
# a combnyak a fej és a nagytompor között van
for s in('.r','.l'):
    H=halo('Femur'+s); a,b_,ny=(hely('femur',s,x) for x in('Fej','Nagytompor','Nyak')); _,q,n=felszin(H,[a[4]*.5+b_[4]*.5,a[5]*.45+b_[5]*.55,max(a[6],b_[6])+.02]); ny[4:]=[*kerek(q,4),*kerek(n,2)]
# A háti és nyaki csigolyához nincs címkepont: ezek a nyúlványok a csont legkiállóbb pontjai, ezért alakból is egyértelműek.
for elem,csont in(('hati','Vertebra T6'),('nyaki','Vertebra C5')):
    H=halo(csont); P=H[0]; ki[elem]=[]; kz=[p for p in P if abs(p[0])<.004]
    for hu,lat,p in(('Csigolyatest','corpus vertebrae',max(kz,key=lambda p:p[2])),('Tövisnyúlvány','processus spinosus',min(P,key=lambda p:p[2])),('Harántnyúlvány','processus transversus',min(P,key=lambda p:p[0]))):
        _,q,n=felszin(H,p); ki[elem].append([csont,hu,lat,1,*kerek(q,4),*kerek(n,2)])
for s in('.r','.l'):
    H=halo('Patella'+s); P=H[0]; k=[sum(p[i] for p in P)/len(P) for i in range(3)]; _,q,n=felszin(H,[k[0],k[1]+.004,min(p[2] for p in P)]); ki.setdefault('patella',[]).append(['Patella'+s,'Ízületi felszín (hátul)','facies articularis',1,*kerek(q,4),*kerek(n,2)])
json.dump(ki,open(f'{D}/pontok.json','w',encoding='utf8'),ensure_ascii=False,indent=0); print(sum(len(v) for v in ki.values()),'pont',len(ki),'csonton')
