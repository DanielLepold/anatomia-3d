"""A 3D nézegető adatai (adat.json): a modell darabjai a tananyag szerint csoportosítva.
Futtatás: python3 epit.py            a leirasok.json szövegeiből
          python3 epit.py <mappa>    előbb frissíti a leirasok.json-t a jegyzet forrásából (1.txt–7.txt)"""
import json,re,html,os,struct,sys
from fnmatch import fnmatchcase
D=os.path.dirname(os.path.abspath(__file__))
def inl(s):
    s=html.escape(s.replace('\u00ad','').strip(),quote=False)
    return re.sub(r'\*(.+?)\*',r'<em>\1</em>',re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s))
if len(sys.argv)>1:
  T=sys.argv[1]
  txt={i:open(f'{T}/{i}.txt',encoding='utf8').read().splitlines() for i in range(1,8)}
  kartya={}
  for c in (5,6,7):
    for l in txt[c]:
        if l.startswith('>'):
            q=[x.strip() for x in l[2:].split(' | ')]
            kartya[q[0]]=dict(kot=l[1]=='*',lat=q[1],sor=[['Eredés',inl(q[2])],['Tapadás',inl(q[3])],['Működés',inl(q[4])],['Példa',inl(q[5])]],dia=q[6],fej=c)
  def tabla(c,cim):
    ki={};fejl=None;i=next(i for i,l in enumerate(txt[c]) if l.startswith(cim))
    for l in txt[c][i:]:
        if l.startswith('## '): sz=l[3:].strip()
        if l.startswith('| '):
            r=[x.strip() for x in l[2:].split(' | ')]
            if r[0] in('Magyar név','Ízület'): fejl=r
            else: ki[sz+'|'+re.sub(r'\s*\(.*','',r[0].replace('\u00ad',''))]=[[a,inl(b)] for a,b in zip(fejl[1:],r[1:]) if a!='Latin név' and b!='–']
    return ki
  json.dump(dict(izmok=kartya,csontok=tabla(2,'# A csontok egy táblázatban'),izuletek=tabla(3,'# Az ízületek egy táblázatban')),open(f'{D}/leirasok.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
LE=json.load(open(f'{D}/leirasok.json',encoding='utf8')); kartya,CS,IZ=LE['izmok'],LE['csontok'],LE['izuletek']
# --- a modell nevei
nevek={}
for r in ('iskelet','kas','eklem','sinir','szerv','er','nyirok','vese'):
    b=open(f'{D}/modell/{r}.glb','rb').read(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]])
    nevek[r]=[n['name'] for n in j['nodes'] if 'mesh' in n]
hasznalt=set(); csop=[]; elem=[]; hiba=[]
def cs(id,nev,szulo=None,leir=''): csop.append(dict(id=id,nev=nev,szulo=szulo,leir=inl(leir)))
def e(id,nev,lat,g,r,minta,sor=None,**k):
    """minta: 'név' vagy 'név=felirat' lista; a * bármi"""
    da=[]
    for m in ([minta] if isinstance(minta,str) else minta):
        p,_,f=m.partition('='); jo=[n for n in nevek[r] if fnmatchcase(re.sub(r'\.[lr]$','',n).strip().lower(),p.lower())]
        if not jo: hiba.append(f'{id}: nincs a modellben: {p}')
        for n in jo:
            if (r,n) in hasznalt:
                if not any(n==d[0] for d in da) and '*' not in p: hiba.append(f'{id}: kétszer: {n}')
                continue
            hasznalt.add((r,n)); da.append([n,f])
    elem.append(dict(id=id,nev=nev,lat=lat,g=g,r=r,da=da,sor=sor or [],**k))
def izom(id,kn,g,minta,er,ta,reteg,tag=(),nev=None,lat=None,sor=None,**k):
    q=kartya.get(kn,{}) if kn else {}
    e(id,nev or kn,lat or q['lat'],g,'kas',minta,sor or q.get('sor'),er=er.split(),ta=ta.split(),reteg=reteg,tag=list(tag),kot=k.pop('kot',q.get('kot',False)),fej=k.pop('fej',q.get('fej')),dia=q.get('dia',k.pop('dia','')),**k)
# ================= CSONTOK
cs('csontok','Csontok',None,'A váz: tartás, védelem, az izmok emelőkarjai.')
cs('cs-felso','Felső végtag csontjai','csontok','A vállövből, a karból, az alkarból és a kézből áll.')
cs('cs-vallov','Vállöv','cs-felso','Kulcscsont és lapocka. A felső végtag csontosan csak a szegycsont–kulcscsonti ízületben kapcsolódik a törzshöz; a lapockát izmok tartják a bordakosár hátsó felszínén.')
cs('cs-kar','Kar és alkar','cs-felso','Karcsont, orsócsont (a hüvelykujj felől), singcsont (a kisujj felől).')
cs('cs-kez','Kéz','cs-felso','8 kéztőcsont, 5 kézközépcsont, 14 ujjperc.')
cs('cs-torzs','A törzs csontjai','csontok','Gerincoszlop és mellkas.')
cs('cs-gerinc','Gerincoszlop','cs-torzs','7 nyaki, 12 háti, 5 ágyéki csigolya, keresztcsont, farokcsont.')
cs('cs-mellkas','Mellkas','cs-torzs','12 pár borda, a szegycsont és a háti csigolyák. Körbeér: elöl, oldalt és hátul is.')
cs('cs-also','Alsó végtag csontjai','csontok','A medenceövből, a combból, a lábszárból és a lábból áll.')
cs('cs-comb','Medenceöv és comb','cs-also','Medencecsont, combcsont, térdkalács. A keresztcsont a gerinchez és a medenceövhöz is tartozik.')
cs('cs-labszar','Lábszár','cs-also','Belül a sípcsont, kívül a szárkapocscsont.')
cs('cs-lab','Láb','cs-also','7 lábtőcsont, 5 lábközépcsont, 14 ujjperc: 26 csont.')
cs('cs-fej','Koponya és nyelvcsont','csontok','A tananyag nem tárgyalja részletesen.')
sz={'F':'Felső végtag','T':'Törzs','A':'Alsó végtag'}
def csont(id,h,kn,lat,g,minta,**k):
    s=CS[sz[h]+'|'+kn]; e(id,k.pop('nev',kn),lat,g,'iskelet',minta,s,fej=2,**k)
csont('clavicula','F','Kulcscsont','clavicula','cs-vallov','Clavicle')
csont('scapula','F','Lapocka','scapula','cs-vallov','Scapula')
csont('humerus','F','Karcsont','humerus','cs-kar','Humerus')
csont('radius','F','Orsócsont','radius','cs-kar','Radius')
csont('ulna','F','Singcsont','ulna','cs-kar','Ulna')
csont('carpus','F','Kéztőcsontok','carpus','cs-kez',['Scaphoid bone=Sajkacsont (scaphoideum)','Lunate bone=Holdascsont (lunatum)','Triquetrum bone=Háromszögletű csont (triquetrum)','Pisiform bone=Borsócsont (pisiforme)','Trapezium bone=Trapézcsont (trapezium)','Trapezoid bone=Trapézszerű csont (trapezoideum)','Capitate bone=Fejescsont (capitatum)','Hamate bone=Horgascsont (hamatum)'])
SO=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth']
csont('metacarpus','F','Kézközépcsontok','metacarpus','cs-kez',[f'{SO[i]} metacarpal bone={i+1}. kézközépcsont' for i in range(5)])
def ujj(v): return [f'{a} phalanx of {SO[i].lower()} finger of {v}={["hüvelykujj" if v=="hand" else "öregujj","2. ujj","3. ujj","4. ujj","5. ujj"][i]}, {b}' for i in range(5) for a,b in(('Proximal','alapperc'),('Middle','középperc'),('Distal','körömperc')) if not(i==0 and a=='Middle')]
csont('phalanx-kez','F','Ujjpercek','phalanx','cs-kez',ujj('hand'),nev='Kézujjpercek')
cg=CS['Törzs|Csigolya']
for id,nev,lat,ny in(('nyaki','Nyaki csigolyák','vertebrae cervicales',['Atlas (C1)=Atlas, fejgyám (C1)','Axis (C2)=Axis, tengelycsigolya (C2)']+[f'Vertebra C{i}={i}. nyaki csigolya (C{i})' for i in range(3,8)]),('hati','Háti csigolyák','vertebrae thoracicae',[f'Vertebra T{i}={i}. háti csigolya (Th{i})' for i in range(1,13)]),('agyeki','Ágyéki csigolyák','vertebrae lumbales',[f'Vertebra L{i}={i}. ágyéki csigolya (L{i})' for i in range(1,6)])):
    e(id,nev,lat,'cs-gerinc','iskelet',ny,cg,fej=2)
csont('sacrum','T','Keresztcsont','os sacrum','cs-gerinc','Sacrum',tag=['Medenceöv'])
csont('coccyx','T','Farokcsont','os coccygis','cs-gerinc','Coccyx')
csont('borda','T','Borda','costae','cs-mellkas',[f'{SO[i]} rib={i+1}. borda ('+('valódi borda' if i<7 else 'álborda' if i<10 else 'álborda, lengő')+')' for i in range(12)],nev='Bordák')
e('bordaporc','Bordaporcok','cartilagines costales','cs-mellkas','iskelet',[f'Costal cartilage of {SO[i].lower()} rib={i+1}. borda porca' for i in range(10)],[['Szerep','Az 1–7. borda porca közvetlenül a szegycsonthoz ér, a 8–10. bordáé a fölötte lévőhöz csatlakozik.']],fej=2,szin='porc')
csont('sternum','T','Szegycsont','sternum','cs-mellkas',['Manubrium of sternum=Markolat (manubrium)','Body of sternum=Test (corpus)','Xiphoid process=Kardnyúlvány (processus xiphoideus)'])
csont('coxae','A','Medencecsont','os coxae','cs-comb','Hip bone')
csont('femur','A','Combcsont','femur','cs-comb','Femur')
csont('patella','A','Térdkalács','patella','cs-comb','Patella')
csont('tibia','A','Sípcsont','tibia','cs-labszar','Tibia')
csont('fibula','A','Szárkapocscsont','fibula','cs-labszar','Fibula')
for id,kn,lat,m in(('talus','Ugrócsont','talus','Talus'),('calcaneus','Sarokcsont','calcaneus','Calcaneus'),('naviculare','Sajkacsont','os naviculare','Navicular bone'),('cuboideum','Köbcsont','os cuboideum','Cuboid bone')): csont(id,'A',kn,lat,'cs-lab',m,tag=['Lábtő'])
csont('cuneiforme','A','Ékcsontok','ossa cuneiformia','cs-lab',['Medial cuneiform bone=Belső ékcsont','Intermediate cuneiform bone=Középső ékcsont','Lateral cuneiform bone=Külső ékcsont'],tag=['Lábtő'])
csont('metatarsus','A','Lábközépcsontok','metatarsus','cs-lab',[f'{SO[i]} metatarsal bone={i+1}. lábközépcsont' for i in range(5)])
csont('phalanx-lab','A','Ujjpercek','phalanx','cs-lab',ujj('foot')+['Sesamoid bones of foot=Lencsecsontok (ossa sesamoidea)'],nev='Lábujjpercek')
FOG=['Upper*','Lower canine','Lower *molar*','Lower *incisor','Lower first premolar','Lower second premolar']
e('koponya','Koponya','cranium','cs-fej','iskelet',['Occipital bone=Nyakszirtcsont','Parietal bone=Falcsont','Frontal bone=Homlokcsont','Temporal bone=Halántékcsont','Sphenoid bone=Ékcsont','Ethmoid bone=Rostacsont','Maxilla=Felső állcsont','Mandible=Állkapocs','Zygomatic bone=Járomcsont','Nasal bone=Orrcsont','Lacrimal bone=Könnycsont','Palatine bone=Szájpadcsont','Vomer=Ekecsont','Inferior nasal concha bone=Alsó orrkagyló','Upper *=Felső fog','Lower *=Alsó fog'],nincs=1)
e('nyelvcsont','Nyelvcsont','os hyoideum','cs-fej','iskelet','Hyoid bone',nincs=1)
# ================= ÍZÜLETEK
cs('izuletek','Ízületek és szalagok',None,'Ami a csontokat összeköti: szalagok, porcok, tokok.')
cs('iz-felso','Felső végtag ízületei','izuletek'); cs('iz-torzs','A törzs összeköttetései','izuletek'); cs('iz-also','Alsó végtag ízületei','izuletek')
def iz(id,nev,kn,h,csontok,lista,leir=''):
    gid={'F':'iz-felso','T':'iz-torzs','A':'iz-also'}[h]; s=IZ[sz[h]+'|'+kn] if kn else []
    csop.append(dict(id=id,nev=nev,szulo=gid,leir=inl(leir),sor=s,csontok=csontok.split(),fej=3))
    for n,(a,l,m,*o) in enumerate(lista):
        o=set(o); e(f'{id}-{n}',a,l,id,'eklem',m,s,csontok=csontok.split(),fej=3,szin='porc' if 'porc' in o else 'szalag',alap=0 if 'tok' in o else 1,tok=int('tok' in o),nincs=int('nincs' in o))
TOK='capsula articularis'
iz('sc','Szegycsont–kulcscsonti ízület','Szegy–kulcscsonti','F','clavicula sternum',[('Porclemez','discus articularis','Articular disc of sternoclavicular joint','porc'),('Szalagok','ligg. sternoclavicularia, costoclaviculare, interclaviculare',['* sternoclavicular ligament','Interclavicular ligament=Kulcscsontok közötti szalag','Costoclavicular ligament=Borda–kulcscsonti szalag']),('Ízületi tok',TOK,'Articular capsule of sternoclavicular joint','tok')],'A felső végtag egyetlen csontos kapcsolata a törzzsel.')
iz('ac','Váll–kulcscsonti ízület','Váll–kulcscsonti','F','clavicula scapula',[('Váll–kulcscsonti szalag','lig. acromioclaviculare','Acromioclavicular ligament'),('Hollócsőr–kulcscsonti szalag','lig. coracoclaviculare',['Conoid ligament=Kúp alakú rész','Trapezoid ligament=Trapéz alakú rész']),('Porclemez','discus articularis','Articular disc of acromioclavicular joint','porc'),('Ízületi tok',TOK,'Articular capsule of acromioclavicular joint','tok')])
iz('vall','Vállízület','Váll','F','scapula humerus',[('Vállízületi ajak','labrum glenoidale','Glenoid labrum','porc'),('Vállboltozat','lig. coracoacromiale','Coraco-acromial ligament'),('Hollócsőr–karcsonti szalag','lig. coracohumerale','Coracohumeral ligament'),('Vápa–karcsonti szalagok','ligg. glenohumeralia','* glenohumeral ligament'),('Karcsont harántszalagja','lig. transversum humeri','Transverse humeral ligament','nincs'),('Lapocka szalagjai','ligg. transversa scapulae','* transverse scapular ligament','nincs'),('Ízületi tok',TOK,['Articular capsule of glenohumeral joint'],'tok')],'Mozgékony, de instabil: a karcsont feje jóval nagyobb a vápánál, ezért a rotátorköpeny tartja a helyén.')
iz('konyok','Könyökízület','Könyök','F','humerus radius ulna',[('Belső oldalszalag','lig. collaterale ulnare','Ulnar collateral ligament'),('Külső oldalszalag','lig. collaterale radiale','Radial collateral ligament'),('Gyűrűs szalag','lig. anulare radii','Annular ligament of radius'),('Négyszögű szalag','lig. quadratum','Quadrate ligament','nincs'),('Ízületi tok',TOK,'Articular capsule of elbow joint','tok')])
iz('alkar','Az alkarcsontok összeköttetése',None,'F','radius ulna',[('Csontközti hártya','membrana interossea antebrachii',['Interosseous membrane of forearm','Oblique cord=Ferde köteg']),('Alsó orsó–singcsonti ízület','art. radioulnaris distalis',['Articular disc of distal radio-ulnar joint=Porclemez','Dorsal radio-ulnar ligament=Kézháti szalag','Palmar radio-ulnar ligament=Tenyéri szalag'],'nincs')])
iz('csuklo','Kézcsukló','Kézcsukló','F','radius ulna carpus',[('Oldalszalagok','ligg. collateralia carpi',['Radial collateral ligament of wrist joint=Orsócsont felőli','Ulnar collateral ligament of wrist joint=Singcsont felőli']),('Csukló- és kéztőszalagok','ligg. radiocarpalia, intercarpalia',['*radiocarpal ligament','*ulnocarpal ligament','*capit*lig*','*intercarpal*','*lunotriq*','*scaph*lig*','Radiate carpal*','Ulno*lig*','Triquetro*','Trapezio*','Trapezoideo*','Piso*'],'nincs'),('Ízületi tok',TOK,'Articular capsule of radiocarpal joint','tok')])
iz('kezujj','A kéz ízületei','Kézközép–ujjperc','F','carpus metacarpus phalanx-kez',[('Oldalszalagok','ligg. collateralia',['Collateral metacarpophalangeal ligaments','Collateral interphalangeal ligaments of hand']),('Kézközép szalagjai','ligg. metacarpalia',['*carpometacarpal*','*metacarpal ligament*','Palmar interphalangeal*'],'nincs'),('Ízületi tokok',TOK,['Articular capsules of metacarpophalangeal joints','Articular capsules of distal interphalangeal joints','Articular capsules of proximal interphalangeal joints'],'tok')])
iz('gerinc','A gerinc összeköttetései','Kisízületek','T','nyaki hati agyeki sacrum',[('Porckorongok','disci intervertebrales','Intervertebral disc *','porc'),('Kocsonyás magok','nuclei pulposi','Nucleus pulposus *','porc'),('Elülső hosszanti szalag','lig. longitudinale anterius','Anterior longitudinal ligament'),('Hátsó hosszanti szalag','lig. longitudinale posterius','Posterior longitudinal ligament'),('Sárga szalagok','ligg. flava','Ligamenta flava'),('Nyúlványok közti szalagok','ligg. interspinalia, supraspinale, intertransversaria',['Interspinous ligaments=Tövisek közti','Supraspinous ligament=Tövisek fölötti','Intertransverse ligaments=Harántnyúlványok közti','Nuchal ligament=Tarkószalag'])],'Egység: a mozgásszegmentum, vagyis két szomszédos csigolya, a porckorong, a szalagok, a kisízületek és az izmok.')
iz('bordaiz','A bordák ízületei','Borda–csigolya','T','hati borda',[('Borda–csigolya szalagok','ligg. costovertebralia',['Costotransverse ligament','Radiate ligament of head of rib','Intra-articular ligament of head of rib']),('Bordaközi hártyák','membranae intercostales','* intercostal membrane','nincs')])
iz('si','Keresztcsont–csípőcsonti ízület','Keresztcsont–csípőcsonti','A','sacrum coxae',[('Keresztcsont–csípőcsonti szalagok','ligg. sacroiliaca',['* sacro-iliac ligament']),('Keresztcsont–ülőcsonti szalagok','ligg. sacrospinale, sacrotuberale',['Sacrospinous ligament','Sacrotuberous ligament'],'nincs'),('Csípő–ágyéki szalag','lig. iliolumbale','Iliolumbar ligament','nincs')])
iz('symph','Szeméremcsonti összenövés',None,'A','coxae',[('Porckorong','discus interpubicus',['Interpubic disc','Pubic symphysis'],'porc'),('Szeméremcsonti szalagok','ligg. pubica',['Inferior pubic ligament=Alsó','Superior pubic ligament=Felső'],'nincs')],'A két medencecsont porcos kapcsolata elöl.')
iz('csipo','Csípőízület','Csípő','A','coxae femur',[('Csípő–combcsonti szalag','lig. iliofemorale',['Descending part of iliofemoral ligament=Leszálló rész','Transverse part of iliofemoral ligament=Haránt rész']),('Szemérem–combcsonti szalag','lig. pubofemorale','Pubofemoral ligament'),('Ülő–combcsonti szalag','lig. ischiofemorale','Ischiofemoral ligament'),('Combfejszalag','lig. capitis femoris','Ligament of head of femur','nincs'),('Ízvápa ajka','labrum acetabuli',['Acetabular labrum','Transverse acetabular ligament=Haránt szalag'],'porc'),('Körkörös rostok','zona orbicularis','Zona orbicularis','nincs'),('Ízületi tok',TOK,'Articular capsule of hip joint','tok')],'Dióízület: a mély vápa a fej több mint felét befogadja, ezért stabil.')
iz('terd','Térdízület','Térd','A','femur tibia patella',[('Belső meniszkusz','meniscus medialis',['Medial meniscus','* meniscotibial ligament (Medial meniscus)=Rögzítő szalag'],'porc'),('Külső meniszkusz','meniscus lateralis',['Lateral meniscus','* meniscotibial ligament (Lateral meniscus)=Rögzítő szalag'],'porc'),('Elülső keresztszalag','lig. cruciatum anterius','Anterior cruciate ligament'),('Hátsó keresztszalag','lig. cruciatum posterius','Posterior cruciate ligament'),('Belső oldalszalag','lig. collaterale tibiale',['Superficial part of tibial collateral ligament=Felületes rész','Deep part of tibial collateral ligament=Mély rész']),('Külső oldalszalag','lig. collaterale fibulare','Fibular collateral ligament'),('Hátsó és egyéb szalagok','ligg. poplitea',['*popliteal ligament','Popliteofibular ligament','Transverse ligament of knee','Meniscopatellar ligament'],'nincs'),('Térdkalács alatti zsírpárna','corpus adiposum infrapatellare','Infrapatellar fat pad','nincs','tok'),('Ízületi tok',TOK,'Articular capsule of knee joint','tok')],'A szárkapocscsont nem vesz részt benne.')
iz('tibfib','Sípcsont–szárkapocs összeköttetés','Sípcsont–szárkapocs','A','tibia fibula',[('Csontközti hártya','membrana interossea cruris','Interosseous membrane of leg'),('Alsó összeköttetés szalagjai','syndesmosis tibiofibularis',['* tibiofibular ligament']),('Szárkapocsfej szalagjai','ligg. capitis fibulae','* ligament of fibular head','nincs'),('Ízületi tok',TOK,'Articular capsule of superior tibiofibular joint','tok')])
iz('boka','Boka, felső ugróízület','Boka, felső ugróízület','A','tibia fibula talus',[('Elülső szárkapocs–ugrócsonti szalag','lig. talofibulare anterius','Anterior talofibular ligament'),('Hátulsó szárkapocs–ugrócsonti szalag','lig. talofibulare posterius','Posterior talofibular ligament'),('Szárkapocs–sarokcsonti szalag','lig. calcaneofibulare','Calcaneofibular ligament'),('Deltaszalag','lig. deltoideum',['* tibiotalar ligament','Tibiocalcaneal ligament','Tibionavicular ligament'])],'Bokaránduláskor leggyakrabban az elülső szárkapocs–ugrócsonti szalag sérül.')
iz('alsougro','Alsó ugróízület','Alsó ugróízület','A','talus calcaneus naviculare',[('Ugrócsont–sarokcsonti szalagok','ligg. talocalcanea','*talocalcaneal *ligament'),('Ugrócsont–sajkacsonti szalag','lig. talonaviculare','Talonavicular ligament'),('Talpi sarok–sajkacsonti szalag','lig. calcaneonaviculare plantare','Plantar calcaneonavicular ligament')],'Inverzió és everzió.')
iz('labiz','A láb szalagjai',None,'A','calcaneus cuboideum naviculare cuneiforme metatarsus phalanx-lab',[('Hosszú talpi szalag','lig. plantare longum','Long plantar ligament'),('A lábtő és a lábközép szalagjai','ligg. tarsi, metatarsalia',['*calcaneocuboid*','Calcaneonavicular ligament','*cuboideonavicular*','*cuneo*','*intercuneiform*','*tarsometatarsal*','*metatarsal ligament*','Metatarsal interosseous*','Intersesamoid*','Plantar interphalangeal*','Plantar metatarsophalangeal*','Collateral interphalangeal ligaments of foot','Collateral metatarsophalangeal*'],'nincs'),('Ízületi tokok',TOK,['Articular capsules of * of foot','Articular capsules of metatarsophalangeal joints','Articular capsule of interphalangeal joint of great toe'],'tok')])
# ================= IZMOK
cs('izmok','Izmok',None,'Az eredés a fix, a tapadás a mozgó vég.')
cs('t','A törzs izmai','izmok','Hát, mellkas, has.')
cs('t-hatf','Felületes hátizmok','t','A törzsön vannak, de a vállövet és a kart mozgatják.')
cs('t-hatm','Mély hátizmok','t','A gerinc core izmai: a tövisnyúlványok és a bordák közötti árkot töltik ki, tartanak és forgatnak.')
cs('t-mellf','Felületes mellkasizmok','t','A kart és a lapockát mozgatják.')
cs('t-mellm','Mély mellkasizmok','t','A légzés izmai. Külső bordaközi: belégzés, belső bordaközi: kilégzés.')
cs('t-has','Hasizmok','t','A has falát adják, a törzset hajlítják, forgatják és tartják.')
cs('f','A felső végtag izmai','izmok')
cs('f-vall','Vállizmok','f','Hat izom, mind a karcsonton tapad.')
cs('f-rot','Rotátorköpeny','f-vall','A vállizmok közül négy: lapocka alatti, tövis feletti, tövis alatti, kis görgeteg. A karcsont fejét a vápában tartja.')
cs('f-kar','Karizmok','f','Elöl a hajlítók, hátul a feszítők.')
cs('f-karh','A kar hajlítói (elöl)','f-kar','Kétfejű karizom, karizom, hollócsőrkarizom. Az utóbbi csak a vállat mozgatja.')
cs('f-karf','A kar feszítői (hátul)','f-kar','Háromfejű karizom és kampóizom.')
cs('f-alkar','Alkarizmok','f','Szabállyal tanuld: a tenyéri oldalon a hajlítók, a kézháti oldalon a feszítők vannak.')
cs('f-alkh','Alkar, elülső oldal: hajlítók','f-alkar','A felületes hajlítók közös eredése a karcsont belső könyökdudora.')
cs('f-alkf','Alkar, hátsó oldal: feszítők','f-alkar','A felületes feszítők közös eredése a karcsont külső könyökdudora.')
cs('f-kez','A kéz izmai','f','Hüvelykujjpárna, kisujjpárna, tenyérközép.')
cs('a','Az alsó végtag izmai','izmok')
cs('a-csipo','Csípőizmok','a','Belső és külső csípőizmok.')
cs('a-csb','Belső csípőizmok','a-csipo','A legfontosabb a csípőhorpasz izom, a csípő legerősebb hajlítója.')
cs('a-csk','Külső csípőizmok, farizmok','a-csipo','Feszítés, távolítás, a medence tartása egy lábon.')
cs('a-comb','Combizmok','a','Három rekesz: feszítők elöl, hajlítók hátul, közelítők belül. Távolító rekesz nincs.')
cs('a-cf','Combfeszítők (elöl)','a-comb','Térdfeszítés.')
cs('a-ch','Combhajlítók, hamstring (hátul)','a-comb','A térdet hajlítják, a csípőt feszítik.')
cs('a-ck','Combközelítők (belül)','a-comb','Öt izom: fésűsizom, rövid (kis), hosszú és nagy combközelítő, karcsúizom.')
cs('a-labszar','Lábszárizmok','a','Három rekesz: feszítők elöl, hajlítók hátul, szárkapcsi izmok kívül.')
cs('a-lf','Lábszárfeszítők (elöl)','a-labszar','Dorzálflexió.')
cs('a-lh','Lábszárhajlítók (hátul)','a-labszar','Plantárflexió. Felületes réteg: háromfejű lábikraizom.')
cs('a-ts','Háromfejű lábikraizom','a-lh','*M. triceps surae*: a kétfejű lábikraizom két feje és a gázlóizom. Közös ina az Achilles-ín, a sarokcsonton tapad.')
cs('a-lp','Szárkapcsi izmok (kívül)','a-labszar','Everzió és plantárflexió.')
cs('a-lab','A láb saját izmai','a','Részt vesznek a lábboltozat tartásában.')
cs('inak','Inak és bőnyék','izmok','Az izmok kötőszövetes folytatásai.')
I=izom
I('trapezius','Csuklyásizom','t-hatf',['Descending part of trapezius muscle=Leszálló rész','Transverse part of trapezius muscle=Haránt rész','Ascending part of trapezius muscle=Felszálló rész'],'koponya nyaki hati','clavicula scapula',1)
I('latissimus','Széles hátizom','t-hatf','Latissimus dorsi muscle','hati agyeki sacrum coxae borda','humerus',1)
I('rhmin','Kis rombuszizom','t-hatf','Rhomboid minor muscle','nyaki','scapula',2)
I('rhmaj','Nagy rombuszizom','t-hatf','Rhomboid major muscle','hati','scapula',2)
I('levscap','Lapockaemelő izom','t-hatf','Levator scapulae','nyaki','scapula',2)
GF=[['Működés','egyenes testtartás, a gerinc feszítése'],['Réteg','középső réteg: gerincfeszítő izmok (<em>mm. erector spinae</em>)']]; ME=[['Működés','inkább forgatás, merevítés'],['Réteg','mély réteg, 2–3 csigolya között']]
I('spinalis',None,'t-hatm','Spinalis * muscle','nyaki hati agyeki','nyaki hati',3,nev='Tövisizom',lat='M. spinalis',sor=GF,kot=True,fej=5,dia='4/22–26',tag=['Gerincfeszítő izmok','Core'])
I('longissimus',None,'t-hatm','Longissimus * muscle','sacrum coxae agyeki hati','hati nyaki borda koponya',3,nev='Leghosszabb izom',lat='M. longissimus',sor=GF,kot=True,fej=5,dia='4/22–26',tag=['Gerincfeszítő izmok','Core'])
I('iliocostalis',None,'t-hatm','Iliocostalis * muscle','sacrum coxae borda','borda nyaki',3,nev='Csípőbordai izom',lat='M. iliocostalis',sor=GF,kot=True,fej=5,dia='4/22–26',tag=['Gerincfeszítő izmok','Core'])
I('semispinalis',None,'t-hatm','Semispinalis * muscle','nyaki hati','nyaki hati',3,nev='Féltövises izom',lat='M. semispinalis',sor=ME,fej=5,dia='4/22–26')
I('multifidus',None,'t-hatm','Multifidus * muscle','sacrum agyeki hati nyaki','agyeki hati nyaki',3,nev='Sokbahasadt izom',lat='M. multifidus',sor=ME,kot=True,fej=5,dia='4/22–26',tag=['Core'])
I('rotatores',None,'t-hatm','Rotatores','hati','hati',3,nev='Forgató izmok',lat='Mm. rotatores',sor=ME,kot=True,fej=5,dia='4/22–26',tag=['Core'])
I('pecmaj','Nagy mellizom','t-mellf',['Clavicular head of pectoralis major muscle=Kulcscsonti rész','Sternocostal head of pectoralis major muscle=Szegycsont–bordai rész','(Abdominal part of pectoralis major muscle)=Hasi rész'],'clavicula sternum bordaporc borda','humerus',1)
I('pecmin','Kis mellizom','t-mellf','Pectoralis minor muscle','borda','scapula',2)
I('serratus','Elülső fűrészizom','t-mellf','Serratus anterior muscle','borda','scapula',2)
I('intext',None,'t-mellm','External intercostal muscles','borda','borda',3,nev='Külső bordaközi izmok',lat='Mm. intercostales externi',sor=[['Eredés','felső borda alsó széle'],['Tapadás','alsó borda felső széle'],['Működés','emelik a bordát: <strong>belégzés</strong>']],kot=True,fej=5,dia='4/36–39')
I('intint',None,'t-mellm',['Internal intercostal muscles','Innermost intercostal muscles=Legbelső bordaközi izmok'],'borda','borda',3,nev='Belső bordaközi izmok',lat='Mm. intercostales interni',sor=[['Eredés','alsó borda felső széle'],['Tapadás','felső borda alsó széle'],['Működés','süllyesztik a bordát: <strong>kilégzés</strong>']],kot=True,fej=5,dia='4/36–39')
I('diaphragma',None,'t-mellm','Diaphragm','agyeki borda sternum','',3,nev='Rekeszizom',lat='Diaphragma',sor=[['Eredés','ágyéki, bordai, szegycsonti rész'],['Tapadás','inas közép (<em>centrum tendineum</em>)'],['Működés','<strong>belégzés</strong>; elválasztja a mell- és a hasüreget']],kot=True,fej=5,dia='4/43–46',tag=['Core'])
I('rectusabd','Egyenes hasizom','t-has','Rectus abdominis muscle','coxae','bordaporc sternum',2,tag=['Core'])
I('oblext','Külső ferde hasizom','t-has','External abdominal oblique muscle','borda','coxae',1,tag=['Core'])
I('oblint','Belső ferde hasizom','t-has','Internal abdominal oblique muscle','coxae','borda',2,tag=['Core'])
I('transabd','Haránt hasizom','t-has','Transversus abdominis muscle','borda coxae','',3,tag=['Core'])
I('quadlumb','Négyszögű ágyékizom','t-has','Quadratus lumborum muscle','coxae','borda agyeki',3,tag=['Mély hasizom','Core'])
I('subscap','Lapocka alatti izom','f-rot','Subscapularis muscle','scapula','humerus',3)
I('supraspin','Tövis feletti izom','f-rot','Supraspinatus muscle','scapula','humerus',2)
I('infraspin','Tövis alatti izom','f-rot','Infraspinatus muscle','scapula','humerus',2)
I('teresmin','Kis görgetegizom','f-rot','Teres minor muscle','scapula','humerus',2)
I('teresmaj','Nagy görgetegizom','f-vall','Teres major muscle','scapula','humerus',2,megj='Nem tartozik a rotátorköpenyhez.')
I('deltoideus','Deltaizom','f-vall',['Clavicular part of deltoid muscle=Elülső, kulcscsonti rész','Acromial part of deltoid muscle=Középső, vállcsúcsi rész','Scapular spinal part of deltoid muscle=Hátulsó, tövisi rész'],'clavicula scapula','humerus',1,megj='Nem tartozik a rotátorköpenyhez.')
I('biceps','Kétfejű karizom','f-karh',['Long head of biceps brachii=Hosszú fej','Short head of biceps brachii=Rövid fej'],'scapula','radius',1)
I('brachialis','Karizom','f-karh','Brachialis muscle','humerus','ulna',2)
I('coracobr','Hollócsőrkarizom','f-karh','Coracobrachialis muscle','scapula','humerus',2)
I('triceps','Háromfejű karizom','f-karf',['Long head of triceps brachii=Hosszú fej','Lateral head of triceps brachii=Külső fej','Medial head of triceps brachii=Belső fej'],'scapula humerus','ulna',1)
I('anconeus','Kampóizom','f-karf','Anconeus muscle','humerus','ulna',2)
def al(id,nev,lat,g,m,er,ta,ret,fel,rn,kot=False): I(id,None,g,m,er,ta,ret,nev=nev,lat=lat,sor=[['Működés',fel],['Réteg',rn]],kot=kot,fej=6,dia='5/43–48' if g=='f-alkh' else '5/49–55')
H,Fz='f-alkh','f-alkf'
al('pronter','Hengeres borintóizom','M. pronator teres',H,['Superficial head of pronator teres=Felületes fej','Deep head of pronator teres=Mély fej'],'humerus ulna','radius',1,'pronáció','felületes')
al('fcr','Orsócsonti csuklóhajlító','M. flexor carpi radialis',H,'Flexor carpi radialis','humerus','metacarpus',1,'a csukló flexiója','felületes',True)
al('palmlong','Hosszú tenyérizom','M. palmaris longus',H,'Palmaris longus muscle','humerus','',1,'a csukló flexiója','felületes; a tenyéri bőnyében végződik')
al('fcu','Singcsonti csuklóhajlító','M. flexor carpi ulnaris',H,['Humeral head of flexor carpi ulnaris=Karcsonti fej','Ulnar head of flexor carpi ulnaris=Singcsonti fej'],'humerus ulna','carpus metacarpus',1,'a csukló flexiója','felületes',True)
al('fds','Felületes ujjhajlító','M. flexor digitorum superficialis',H,['Humero-ulnar head of flexor digitorum superficialis=Kar–singcsonti fej','Radial head of flexor digitorum superficialis=Orsócsonti fej'],'humerus ulna radius','phalanx-kez',2,'a 2–5. ujj hajlítása','középső')
al('fpl','Hosszú hüvelykujjhajlító','M. flexor pollicis longus',H,'Flexor pollicis longus','radius','phalanx-kez',3,'a hüvelykujj hajlítása','mély')
al('fdp','Mély ujjhajlító','M. flexor digitorum profundus',H,'Flexor digitorum profundus','ulna','phalanx-kez',3,'a 2–5. ujj hajlítása','mély')
al('pronquad','Négyszögű borintóizom','M. pronator quadratus',H,'Pronator quadratus','ulna','radius',3,'pronáció','mély')
al('brachiorad','Karorsói izom','M. brachioradialis',Fz,'Brachioradialis muscle','humerus','radius',1,'az alkar forgatása, könyökhajlítás','felületes, orsócsont felől')
al('ecr','Hosszú és rövid orsócsonti csuklófeszítő','M. extensor carpi radialis longus, brevis',Fz,['Extensor carpi radialis longus=Hosszú','Extensor carpi radialis brevis=Rövid'],'humerus','metacarpus',1,'a csukló extenziója','felületes, orsócsont felől',True)
al('extdig','Közös ujjfeszítő','M. extensor digitorum',Fz,'Extensor digitorum','humerus','phalanx-kez',1,'a 2–5. ujj feszítése','felületes, singcsont felől')
al('extdigmin','Kisujjfeszítő','M. extensor digiti minimi',Fz,'Extensor digiti minimi','humerus','phalanx-kez',1,'a kisujj feszítése','felületes, singcsont felől')
al('ecu','Singcsonti csuklófeszítő','M. extensor carpi ulnaris',Fz,['Humeral head of extensor carpi ulnaris=Karcsonti fej','Ulnar head of extensor carpi ulnaris=Singcsonti fej'],'humerus ulna','metacarpus',1,'a csukló extenziója','felületes, singcsont felől',True)
al('supinator','Hanyintóizom','M. supinator',Fz,'Supinator','humerus ulna','radius',3,'szupináció','mély')
al('apl','Hosszú hüvelykujjtávolító','M. abductor pollicis longus',Fz,'Abductor pollicis longus','radius ulna','metacarpus',3,'a hüvelykujj távolítása','mély')
al('epbl','Rövid és hosszú hüvelykujjfeszítő','M. extensor pollicis brevis, longus',Fz,['Extensor pollicis brevis=Rövid','Extensor pollicis longus=Hosszú'],'radius ulna','phalanx-kez',3,'a hüvelykujj feszítése','mély')
al('extind','Mutatóujjfeszítő','M. extensor indicis',Fz,'Extensor indicis','ulna','phalanx-kez',3,'a mutatóujj feszítése','mély')
def kz(id,nev,lat,m,s): I(id,None,'f-kez',m,'','',2,nev=nev,lat=lat,sor=[['Izmai',s]],fej=6,dia='5/59–63',csontok=['carpus','metacarpus','phalanx-kez'])
kz('thenar','Hüvelykujjpárna','Thenar',['Abductor pollicis brevis=Rövid hüvelykujjtávolító','Opponens pollicis muscle=Hüvelykujj-szembefordító','Superficial head of flexor pollicis brevis=Rövid hüvelykujjhajlító, felületes fej','Deep head of flexor pollicis brevis=Rövid hüvelykujjhajlító, mély fej','Oblique head of adductor pollicis=Hüvelykujj-közelítő, ferde fej','Transverse head of adductor pollicis=Hüvelykujj-közelítő, haránt fej'],'rövid távolító, szembefordító, rövid hajlító, közelítő')
kz('hypothenar','Kisujjpárna','Hypothenar',['Abductor digiti minimi of hand=Kisujjtávolító','Flexor digiti minimi of hand=Rövid kisujjhajlító','Opponens digiti minimi muscle of hand=Kisujj-szembefordító'],'távolító, rövid hajlító, szembefordító')
kz('mesothenar','Tenyérközép','Mesothenar',['Lumbrical muscles of hand=Gilisztaizmok (mm. lumbricales)','Dorsal interossei muscles of hand=Kézháti csontközi izmok','Palmar interossei muscles=Tenyéri csontközi izmok'],'4 gilisztaizom, csontközi izmok')
I('iliopsoas','Csípőhorpasz izom','a-csb',['Psoas major=Nagy horpaszizom (m. psoas major)','Iliacus muscle=Csípőizom (m. iliacus)'],'hati agyeki coxae','femur',3)
def ny(id,nev,lat,g,m,er,ta,ret,sor=None): I(id,None,g,m,er,ta,ret,nev=nev,lat=lat,sor=sor or [['Megjegyzés','A tananyagban csak a felsorolásban szerepel.']],fej=7,dia='7/6')
ny('piriformis','Körteképű izom','M. piriformis','a-csb','Piriformis muscle','sacrum','femur',3,[['Miért fontos?','Alatta lép ki az ülőideg (<em>n. ischiadicus</em>); ha az izom feszes, nyomhatja az ideget.']])
ny('obtint','Belső elfedőizom','M. obturator internus','a-csb','Obturator internus','coxae','femur',3)
ny('gemelli','Felső és alsó ikerizom','M. gemellus superior, inferior','a-csb',['Superior gemellus muscle=Felső','Inferior gemellus muscle=Alsó'],'coxae','femur',3)
I('glutmax','Nagy farizom','a-csk','Gluteus maximus muscle','coxae sacrum coccyx','femur',1)
I('glutmed','Középső farizom','a-csk','Gluteus medius muscle','coxae','femur',2)
I('glutmin','Kis farizom','a-csk','Gluteus minimus muscle','coxae','femur',3)
I('tfl','Combpólyafeszítő izom','a-csk','Tensor fasciae latae','coxae','tibia',1)
ny('quadfem','Négyszögű combizom','M. quadratus femoris','a-csk','Quadratus femoris muscle','coxae','femur',3)
ny('obtext','Külső elfedőizom','M. obturator externus','a-csk','Obturator externus','coxae','femur',3)
PA='Lúdláb (pes anserinus)'
I('sartorius','Szabóizom','a-cf','Sartorius muscle','coxae','tibia',1,tag=[PA])
I('quadriceps','Négyfejű combizom','a-cf',['Rectus femoris muscle=Egyenes combizom (m. rectus femoris)','Vastus lateralis muscle=Külső vaskosizom (m. vastus lateralis)','Vastus medialis muscle=Belső vaskosizom (m. vastus medialis)','Vastus intermedius muscle=Középső vaskosizom (m. vastus intermedius)'],'coxae femur','patella tibia',1)
I('semitend','Féliginas izom','a-ch','Semitendinosus muscle','coxae','tibia',1,tag=[PA])
I('semimemb','Félighártyás izom','a-ch','Semimembranosus muscle','coxae','tibia',2)
I('bicepsfem','Kétfejű combizom','a-ch',['Long head of biceps femoris=Hosszú fej','Short head of biceps femoris=Rövid fej'],'coxae femur','fibula',1)
I('pectineus','Fésűsizom','a-ck','Pectineus muscle','coxae','femur',2)
I('addbrev','Rövid combközelítő izom','a-ck','Adductor brevis','coxae','femur',3)
I('addlong','Hosszú combközelítő izom','a-ck','Adductor longus','coxae','femur',2)
I('addmag','Nagy combközelítő izom','a-ck',['Adductor magnus','(Adductor minimus)=Felső, elkülönülő része (adductor minimus)'],'coxae','femur',3)
I('gracilis','Karcsúizom','a-ck','Gracilis muscle','coxae','tibia',1,tag=[PA])
I('tibant','Elülső sípcsonti izom','a-lf','Tibialis anterior muscle','tibia','cuneiforme metatarsus',1)
I('edl','Hosszú ujjfeszítő izom','a-lf',['Extensor digitorum longus','Tendon of extensor digitorum longus=Ina','Fibularis tertius muscle=Harmadik szárkapcsi izom (nincs a tananyagban)'],'tibia fibula','phalanx-lab',1)
I('ehl','Hosszú öregujjfeszítő izom','a-lf','Extensor hallucis longus','fibula','phalanx-lab',2)
I('gastro','Kétfejű lábikraizom','a-ts',['Medial head of gastrocnemius=Belső fej','Lateral head of gastrocnemius=Külső fej'],'femur','calcaneus',1)
I('soleus','Gázlóizom','a-ts','Soleus muscle','tibia fibula','calcaneus',2)
I('plantaris','Talpi izom','a-lh','Plantaris muscle','femur','calcaneus',2)
I('tibpost','Hátulsó sípcsonti izom','a-lh','Tibialis posterior muscle','tibia fibula','naviculare cuneiforme',3)
I('fdl','Hosszú ujjhajlító izom','a-lh','Flexor digitorum longus','tibia','phalanx-lab',3)
I('fhl','Hosszú öregujjhajlító izom','a-lh','Flexor hallucis longus','fibula','phalanx-lab',3)
I('popliteus','Térdárki izom','a-lh','Popliteus muscle','femur','tibia',3)
I('perlong','Hosszú szárkapcsi izom','a-lp','Fibularis longus muscle','fibula','cuneiforme metatarsus',1)
I('perbrev','Rövid szárkapcsi izom','a-lp','Fibularis brevis muscle','fibula','metatarsus',2)
I('labizmok',None,'a-lab',['Abductor hallucis','Abductor digiti minimi of foot','Flexor digitorum brevis','Extensor digitorum brevis','Extensor hallucis brevis','Quadratus plantae muscle','Lumbrical muscles of foot','* head of flexor hallucis brevis','* head of adductor hallucis','Flexor digiti minimi of foot','(Opponens digiti minimi muscle of foot)','Dorsal interossei muscles of foot','Plantar interossei muscles'],'','',2,nev='A láb saját izmai',lat='Mm. pedis',sor=[['Feladat','Az elülső és hátsó sípcsonti izmokkal és a szárkapcsi izmokkal együtt tartják a hosszanti lábboltozatot.']],fej=7,dia='6/63–71',csontok='calcaneus cuboideum naviculare cuneiforme metatarsus phalanx-lab'.split())
def inn(id,nev,lat,m,s,csontok,alap=1): e(id,nev,lat,'inak','kas',m,[['Mi ez?',s]],szin='in',reteg=1,alap=alap,csontok=csontok.split())
inn('achilles','Achilles-ín','tendo calcaneus','Calcaneal tendon','A háromfejű lábikraizom közös ina, a sarokcsonton tapad.','calcaneus')
inn('tractus','Csípő–sípcsonti köteg','tractus iliotibialis','Iliotibial tract','A combpólya megvastagodása; a combpólyafeszítő izom és a nagy farizom feszíti.','coxae tibia')
inn('linalba','Fehér vonal','linea alba','Linea alba','A hasizmok bőnyéinek középső találkozása.','sternum coxae')
inn('inguinale','Lágyékszalag','lig. inguinale','Inguinal ligament','A külső ferde hasizom bőnyéjének alsó széle.','coxae')
inn('tlf','Háti–ágyéki pólya','fascia thoracolumbalis','* layer of thoracolumbar fascia','A széles hátizom egyik eredési helye, a mély hátizmokat is beburkolja.','agyeki sacrum',0)
inn('retinac','Csuklószalagok (kéztőcsatorna)','retinaculum flexorum, extensorum',['Flexor retinaculum of wrist=Hajlítóínak leszorító szalagja: a kéztőcsatorna teteje','Extensor retinaculum of wrist=Feszítőínak leszorító szalagja'],'A csukló inait szorítják le.','carpus',0)
inn('palmapo','Tenyéri bőnye','aponeurosis palmaris','Palmar aponeurosis','A hosszú tenyérizom végződése.','metacarpus',0)
inn('plantapo','Talpi bőnye','aponeurosis plantaris','Plantar aponeurosis','A hosszanti lábboltozatot feszíti ki.','calcaneus metatarsus',0)
# ================= IDEGEK
cs('idegek','Idegek',None,'Csak a tananyagban említett idegek és a folytatásaik.')
def ideg(id,nev,lat,m,s,fej): e(id,nev,lat,'idegek','sinir',m,[['Szerep',s]],fej=fej,szin='ideg',alap=0)
ideg('ischiadicus','Ülőideg','n. ischiadicus',['Sciatic nerve','Tibial nerve=Folytatása: sípcsonti ideg','Common fibular nerve=Folytatása: közös szárkapcsi ideg','Superficial fibular nerve=Felületes szárkapcsi ideg','Deep fibular nerve=Mély szárkapcsi ideg'],'A test legvastagabb idege, a körteképű izom alatt lép ki.',7)
ideg('medianus','Középideg','n. medianus',['Median nerve','* digital branches of median nerve=Ujjak idegei','Palmar branch of median nerve'],'A tenyéren a hüvelykujj felől 7 ujjfél érzését adja. A kéztőcsatornában fut.',6)
ideg('ulnaris','Singcsonti ideg','n. ulnaris',['Ulnar nerve','* digital branches of ulnar nerve=Ujjak idegei','* branch of ulnar nerve'],'A tenyéren a kisujj felől 3, a kézháton 5 ujjfél érzését adja.',6)
ideg('radialis','Orsócsonti ideg','n. radialis',['Radial nerve','Superficial branch of radial nerve=Felületes ág','Deep branch of radial nerve=Mély ág','Dorsal digital branches of radial nerve=Ujjak idegei'],'A kézháton a hüvelykujj felől 5 ujjfél érzését adja.',6)
# ================= BELSŐ SZERVEK
# Az Élettan tananyagában (Osváth Péter: Sportélettan, sportegészségtan) szereplő szervek: oldal, leírás a könyv alapján, saját kiegészítés
EL={
'garat':('258., 283.','Felső légút: melegíti, párásítja, tisztítja a levegőt. A tápcsatornának is része, tehát <strong>közös szakasz</strong>.',''),
'gege':('258.','Porcokból épül fel. A <strong>hangadás szerve</strong>: a hangszalagok rezgése adja a hangot. A felső légutak utolsó szakasza.',''),
'gegefedo':('258.','Nyeléskor elzárja a légcső bemenetét, hogy a falat a nyelőcső felé jusson.',''),
'legcso':('258.','Az <strong>alsó légutak</strong> első szakasza, 15–25 cm hosszú, C alakú porcokból áll. Tovább melegíti, párásítja, tisztítja a levegőt.',''),
'horgok':('259.','A légcső két főhörgőre ágazik, ezek egyre kisebb hörgőkre. A végükön vannak a <strong>léghólyagocskák</strong>, ott zajlik a gázcsere.','A jobb főhörgő rövidebb és meredekebb.'),
'tudoj':('258–259.','<strong>Három lebenyből</strong> áll. A léghólyagocskákban oxigén jut a vérbe, szén-dioxid ki belőle. A mellhártya miatt követi a mellkas mozgását.',''),
'tudob':('258–259.','Csak <strong>két lebenyből</strong> áll, mert bal oldalon a szív foglal helyet. A gázcsere ugyanúgy a léghólyagocskákban zajlik.',''),
'sziv':('217–225.','Ökölnyi, 300–350 g. A pitvar <strong>fogadja</strong> a vért, a kamra <strong>kilöki</strong>. A sövény miatt a két oldal vére nem keveredik. Ritmusát a jobb pitvar falában lévő szinuszcsomó adja, percenként 70–75 ingerrel.','A bal kamra fala a legvastagabb, mert az egész testbe pumpál. A képen a jobb fél (oxigénszegény vér) kék, a bal fél (oxigéndús vér) piros.'),
'billentyuk':('217–218.','Csak egy irányba engedik a vért. Pitvar és kamra között <strong>vitorlás</strong>, kamra és nagy ütőér között <strong>zsebes</strong> billentyű van.','A jobb vitorlás háromhegyű, a bal kéthegyű. A szívhangok a billentyűk záródásából adódnak.'),
'koszoru':('233.','A szívizmot látják el vérrel. A szívizom csak aerob módon nyer energiát, ezért oxigénhiányban elhal: ez az <strong>infarktus</strong>.','Főleg diasztoléban telnek meg vérrel.'),
'aorta':('219., 226–227.','A test legnagyobb ütőere, a <strong>bal kamrából</strong> indul. Rugalmas fala a szakaszos pumpálásból folyamatos áramlást csinál: ez a <strong>szélkazánfunkció</strong>.',''),
'tudoart':('218–221.','A <strong>jobb kamrából</strong> a tüdőbe viszi az <strong>oxigénszegény</strong> vért (kisvérkör). Azért artéria, mert a szívből kifelé vezet.',''),
'tudoven':('218–221.','A tüdőből a <strong>bal pitvarba</strong> viszi az <strong>oxigéndús</strong> vért (kisvérkör). Azért véna, mert a szív felé vezet.',''),
'uresven':('218–219.','A test oxigénszegény vérét a <strong>jobb pitvarba</strong> vezetik; itt ér véget a nagyvérkör.','Szokásos magyar nevük: felső és alsó üres véna.'),
'nyakart':('237.','A közös fejverőér elágazásában (és az aortaívben) nyomásérzékelők, <strong>baroreceptorok</strong> vannak: ezek jelzik a vérnyomás változását.','A fejet és az agyat látják el. A közös fejverőéren jól tapintható a pulzus.'),
'labven':('231–232.','A vért felfelé az <strong>izompumpa</strong> segíti: a dolgozó lábizom összenyomja a vénát, a vénabillentyűk csak a szív felé engedik a vért.','Ezért jó a levezető kocogás: hirtelen megálláskor a vér a lábban marad.'),
'nyelv':('283., 299.','A szájüreg része, a tápcsatorna első szakaszán. A szájüreg receptorai érzik az ízt, az állagot és a hőmérsékletet.','A nyelésben és a beszédben is részt vesz.'),
'nyal':('298–299.','Három pár. A nyál <strong>amiláza</strong> megkezdi a keményítő bontását, a <strong>mucin</strong> összetapasztja a falatot. A nyál antibakteriális is.',''),
'nyelocso':('283–284.','<strong>Perisztaltikus</strong> mozgással továbbítja a falatot. A rekeszizmot átfúrva jut a hasüregbe, és a gyomorszájnál torkollik a gyomorba.',''),
'gyomor':('284., 300.','Tárolja és keveri a táplálékot. A <strong>sósav</strong> (pH 1–2) fertőtlenít, és aktiválja a <strong>pepszint</strong>, amely a fehérjét bontja. Az intrinsic faktor a B₁₂-vitamin felszívódásához kell. A falát mucin védi.',''),
'nyombel':('284., 301.','A vékonybél első, legrövidebb (25–30 cm) és <strong>legfontosabb</strong> szakasza. Ide ömlik a hasnyál és az epe, ezért itt egyszerre bomlik a fehérje, a szénhidrát és a zsír.',''),
'vekonybel':('284., 301–302.','Itt fejeződik be az emésztés, és itt a <strong>felszívódás fő helye</strong>. A felszínét bélbolyhok növelik. Szakaszai: patkóbél, éhbél, csípőbél.','A modellben az éhbél és a csípőbél nincs külön jelölve.'),
'vastagbel':('284., 302.','Már csak <strong>vizet és sót</strong> szív fel, a tartalma besűrűsödik. 1,5–2 m. Szakaszai: vakbél a féregnyúlvánnyal, felszálló, haránt és leszálló vastagbél, szigmabél, végbél.',''),
'maj':('290., 301.','<strong>Epét</strong> termel, és 100–150 g <strong>glikogént</strong> raktároz. Heparint is termel, amely gátolja a véralvadást (215. o.). Vérellátása nyugalomban 1500, maximális terheléskor csak 300 ml/perc (242–245. o.).','Terheléskor a glikogénből glükózt ad a vérbe.'),
'epe':('285., 301., 304.','Az epe a májban termelődik, és a patkóbélbe ömlik. <strong>Nem enzim</strong>: apró cseppekre oszlatja (emulgeálja) a zsírt, hogy a lipáz bontani tudja.','Az epehólyag tárolja és besűríti az epét.'),
'hasnyal':('301.','A <strong>hasnyál</strong> a patkóbélbe ömlik, és mindhárom tápanyaghoz van benne enzim: tripszin (fehérje), amiláz (szénhidrát), lipáz (zsír).','Hormont is termel: az inzulin csökkenti, a glukagon emeli a vércukrot.'),
'vese':('29., 209–210.','A vizelet mennyiségével szabályozza a <strong>folyadékháztartást</strong>. A vér pH-ját is őrzi, de lassan, órák–napok alatt: savat választ ki, bikarbonátot tart vissza. Vérellátása nyugalomban 1200, maximális terheléskor 250 ml/perc (242–245. o.).','A vörösvértest-képzést serkentő EPO nagy részét is a vese termeli.'),
'here':('19.','Hűvösebb hely kell neki, mint a test belső hőmérséklete, ezért van a <strong>testüregen kívül</strong>.','Hímivarsejtet és tesztoszteront termel.'),
'pajzs':('235., 297.','Hormonjai (<strong>T3, T4</strong>) felerősítik az adrenalin hatását a szíven. A hormon termeléséhez <strong>jód</strong> kell.','Az anyagcsere sebességét is szabályozzák.'),
'mellekvese':('235.','A velője <strong>adrenalint</strong> és noradrenalint termel: ezek serkentik a szívet. A kérge <strong>kortizolt</strong>, amely támogatja ezt a hatást.','A kéreg aldoszteront is termel, ez a só- és vízháztartásra hat.'),
}
cs('szervek','Belső szervek',None,'Az „Élettan” címkés szervek az élettan tananyagában is szerepelnek, a szám a tankönyv oldala. A „Kiegészítés” sorok és a „nincs a tananyagban” címkés szervek általános ismeretek. A modell férfi testet ábrázol. Az agy nincs benne.')
cs('sz-leg','Légzőrendszer','szervek','A levegő útja: orr, garat, gége, légcső, hörgők, tüdő. A belégzés fő izma a rekeszizom.')
cs('sz-sziv','Szív és erek','szervek','Nagy vérkör: bal kamra, aorta, test, fővisszerek, jobb pitvar. Kis vérkör: jobb kamra, tüdőartéria, tüdő, tüdővénák, bal pitvar.')
cs('sz-em','Emésztőrendszer','szervek','Az út: száj, garat, nyelőcső, gyomor, vékonybél, vastagbél. A máj és a hasnyálmirigy a patkóbélbe önti a váladékát.')
cs('sz-ki','Kiválasztórendszer','szervek','A vizelet útja: vese, húgyvezeték, húgyhólyag, húgycső.')
cs('sz-nemi','Férfi nemi szervek','szervek')
cs('sz-mir','Hormontermelő mirigyek','szervek','Belső elválasztású mirigyek: a hormont közvetlenül a vérbe adják le. Ide tartozik a hasnyálmirigy egy része és a here is.')
cs('sz-ny','Nyirokszervek','szervek','Az immunrendszer szervei.')
def szerv(id,nev,lat,g,m,fel,szin,r='szerv',tag=(),**k):
    if id in EL:
        o,a,b=EL.pop(id); e(id,nev,lat,g,r,m,[['Feladat',a]]+([['Kiegészítés',b]] if b else []),szin=szin,alap=0,tag=[f'Élettan: {o} o.',*tag],**k)
    else: e(id,nev,lat,g,r,m,[['Feladat',fel]],szin=szin,alap=0,nincs=1,tag=list(tag),**k)
TU,VE,AR='#d9a09a','#5b74b5','#c23b34'
szerv('garat','Garat','pharynx','sz-leg',['Nasopharynx=Orrgarat','Oropharynx=Szájgarat','Laryngopharynx=Gégei garat'],'A levegő és a táplálék közös útja.','#c98479',tag=['Emésztőrendszer'])
szerv('gege','Gége porcai','larynx','sz-leg',['Thyroid cartilage=Pajzsporc','Cricoid cartilage=Gyűrűporc','Arytenoid cartilage=Kannaporc','Corniculate cartilage=Szarvacskaporc'],'Hangképzés, és a légút védelme nyeléskor.','porc',r='iskelet')
szerv('gegefedo','Gégefedő','epiglottis','sz-leg','Epiglottis','Nyeléskor lezárja a gége bemenetét.','#d9c08a')
szerv('legcso','Légcső','trachea','sz-leg','Trachea','A levegőt a két főhörgőhöz vezeti. C alakú porcok tartják nyitva.','#c9d3cf')
szerv('horgok','Hörgők','bronchi','sz-leg',['Right main bronchus=Jobb főhörgő','Left main bronchus=Bal főhörgő','*bronchus*=Lebeny- és szegmenthörgők'],'A levegőt a tüdő lebenyeibe osztják szét. A jobb főhörgő rövidebb és meredekebb.','#b7c7c4')
szerv('tudoj','Jobb tüdő','pulmo dexter','sz-leg',['Superior lobe of right lung=Felső lebeny','Middle lobe of right lung=Középső lebeny','Inferior lobe of right lung=Alsó lebeny'],'Gázcsere: oxigén a vérbe, szén-dioxid ki. A jobb tüdőnek <strong>3 lebenye</strong> van.',TU)
szerv('tudob','Bal tüdő','pulmo sinister','sz-leg',['Superior lobe of left lung=Felső lebeny','Inferior lobe of left lung=Alsó lebeny'],'Gázcsere. A bal tüdőnek csak <strong>2 lebenye</strong> van, mert a szív helyet foglal.',TU)
szerv('sziv','Szív','cor','sz-sziv',['Right atrium=Jobb pitvar','Right ventricle=Jobb kamra','Left atrium=Bal pitvar','Left ventricle=Bal kamra'],'Pumpa. A jobb fél a tüdőbe, a bal fél a testbe küldi a vért, ezért a bal kamra fala a legvastagabb. A képen a jobb fél (oxigénszegény vér) kék, a bal fél (oxigéndús vér) piros.','#a83f3a',r='er')
szerv('billentyuk','Szívbillentyűk','valvae cordis','sz-sziv',['* leaflet of right atrioventricular valve=Jobb vitorlás (háromhegyű) billentyű','* leaflet of left atrioventricular valve=Bal vitorlás (kéthegyű) billentyű','* leaflet of pulmonary valve=A tüdőartéria zsebes billentyűje','* coronary leaflet=Aortabillentyű (zsebes)','Non-coronary leaflet=Aortabillentyű (zsebes)','* papillary muscle of * ventricle=Szemölcsizom'],'Csak egy irányba engedik a vért. A szívhangok a záródásukból adódnak.','#ead9b8',r='er')
szerv('koszoru','Koszorúerek','aa. et vv. coronariae','sz-sziv',['Right coronary artery=Jobb koszorúartéria','Left coronary artery=Bal koszorúartéria','Anterior interventricular artery=Elülső leszálló ág','Circumflex artery of heart=Körbefutó ág','Great cardiac vein=Nagy szívvéna','Middle cardiac vein=Középső szívvéna','Coronary sinus=Szív gyűjtőere'],'A szívizom saját vérellátása. Elzáródása szívinfarktus.','#d9722e',r='er')
szerv('aorta','Aorta','aorta','sz-sziv',['Ascending aorta=Felszálló szakasz','Aortic arch=Aortaív','Thoracic aorta=Mellkasi szakasz','Abdominal aorta=Hasi szakasz'],'A test legnagyobb artériája, a bal kamrából indul.',AR,r='er')
szerv('tudoart','Tüdőartéria','truncus pulmonalis','sz-sziv',['Pulmonary trunk=Közös törzs','Bifurcation of pulmonary trunk=Elágazás','Right pulmonary artery=Jobb ág','Left pulmonary artery=Bal ág'],'Oxigénben <strong>szegény</strong> vért visz a jobb kamrából a tüdőbe. Artéria, mert a szívből kifelé vezet.',VE,r='er')
szerv('tudoven','Tüdővénák','vv. pulmonales','sz-sziv','* pulmonary vein','Oxigénben <strong>gazdag</strong> vért hoznak a tüdőből a bal pitvarba.',AR,r='er')
szerv('uresven','Fővisszerek (üres vénák)','v. cava superior, inferior','sz-sziv',['Superior vena cava=Felső fővisszér','Inferior vena cava (thoracic part)=Alsó fővisszér, mellkasi szakasz','Inferior vena cava (abdominal part)=Alsó fővisszér, hasi szakasz'],'A test vérét a jobb pitvarba vezetik.',VE,r='er')
szerv('nyakart','A nyak artériái','aa. carotides','sz-sziv',['Brachiocephalic trunk=Kar–fej törzs','* common carotid artery=Közös fejverőér','Internal carotid artery=Belső fejverőér','External carotid artery=Külső fejverőér'],'A fejet és az agyat látják el. A közös fejverőéren jól tapintható a pulzus.',AR,r='er')
szerv('nyakven','A nyak és a kar nagy vénái','v. jugularis, subclavia','sz-sziv',['Internal jugular vein=Belső torkolati véna','* subclavian vein=Kulcscsont alatti véna','* brachiocephalic vein=Kar–fej véna','Axillary vein=Hónalji véna','Cephalic vein=Orsócsont felőli bőrvéna (v. cephalica)','Basilic vein=Singcsont felőli bőrvéna (v. basilica)','Median cubital vein=Könyökhajlati véna: innen vesznek vért'],'A fej és a kar vérét vezetik vissza a felső fővisszérbe.',VE,r='er')
szerv('karart','A kar artériái','aa. membri superioris','sz-sziv',['* subclavian artery=Kulcscsont alatti artéria','Axillary artery=Hónalji artéria','Brachial artery=Kari artéria: itt mérik a vérnyomást','Radial artery=Orsócsonti artéria: csuklópulzus','Ulnar artery=Singcsonti artéria'],'Egymás folytatásai a kulcscsonttól a kézig.',AR,r='er')
szerv('labart','A láb artériái','aa. membri inferioris','sz-sziv',['Common iliac artery=Közös csípőartéria','External iliac artery=Külső csípőartéria','Femoral artery=Combartéria','Deep femoral artery=Mély combartéria','Popliteal artery=Térdárki artéria','Anterior tibial artery=Elülső sípcsonti artéria','Posterior tibial artery=Hátsó sípcsonti artéria','Dorsalis pedis artery=Lábháti artéria'],'Egymás folytatásai a medencétől a lábfejig.',AR,r='er')
szerv('labven','A láb vénái','vv. membri inferioris','sz-sziv',['Common iliac vein=Közös csípővéna','External iliac vein=Külső csípővéna','Femoral vein=Combvéna','Popliteal vein=Térdárki véna','Great saphenous vein=Nagy rózsavéna','Small saphenous vein=Kis rózsavéna'],'A vért felfelé az <strong>izompumpa</strong> és a billentyűk segítik: a dolgozó vádli kipréseli a vénákat.',VE,r='er')
szerv('hasierek','A hasi szervek erei','truncus coeliacus, aa. mesentericae, v. portae','sz-sziv',['Coeliac trunk=Hasi törzs','Superior mesenteric artery=Felső bélfodri artéria','Inferior mesenteric artery=Alsó bélfodri artéria','* renal artery=Veseartéria','Hepatic portal vein=Májkapuvéna','* renal vein=Vesevéna'],'A májkapuvéna a belekből felszívott tápanyagot a májba viszi.','#b5527a',r='er')
szerv('nyelv','Nyelv','lingua','sz-em','Tongue','Rágás, nyelés, ízérzés, beszéd.','#c9706c')
szerv('nyal','Nyálmirigyek','gll. salivariae','sz-em',['Parotid gland=Fültőmirigy','Submandibular gland=Állkapocs alatti mirigy','Sublingual gland=Nyelv alatti mirigy'],'A nyál amiláza megkezdi a keményítő bontását.','#dcb98c')
szerv('nyelocso','Nyelőcső','oesophagus','sz-em','Oesophagus','Perisztaltikával a gyomorba továbbítja a falatot. A rekeszizmon át lép a hasüregbe.','#c58a7d')
szerv('gyomor','Gyomor','gaster','sz-em','Stomach','Sósavval és pepszinnel megkezdi a fehérjék emésztését, és adagolja a gyomortartalmat.','#cf8f80')
szerv('nyombel','Patkóbél (nyombél)','duodenum','sz-em','Duodenum','A vékonybél első szakasza: ide ömlik az epe és a hasnyál.','#d7a05f')
szerv('vekonybel','Vékonybél','jejunum, ileum','sz-em','Jejunum','A tápanyagok fő felszívódási helye. A modellben az éhbél és a csípőbél nincs külön jelölve.','#dba48f')
szerv('vastagbel','Vastagbél','colon','sz-em',['Vermiform appendix=Féregnyúlvány','Ascending colon=Vakbél és felszálló vastagbél','Transverse colon=Haránt vastagbél','Descending colon=Leszálló vastagbél','Sigmoid colon=Szigmabél és végbél'],'Víz és ásványi sók visszaszívása, a széklet kialakítása.','#b98a6a')
szerv('maj','Máj','hepar','sz-em','Liver','Glikogént raktároz, szabályozza a vércukrot, epét termel, méregtelenít. Terheléskor glükózt ad a vérbe.','#7d3b2e')
szerv('epe','Epehólyag és epevezeték','vesica biliaris, ductus choledochus','sz-em',['Gallbladder=Epehólyag','Bile duct=Epevezeték'],'Tárolja és besűríti az epét, amely a zsírok emésztését segíti.','#6f8f3c')
szerv('hasnyal','Hasnyálmirigy','pancreas','sz-em','Pancreas','Kettős mirigy: emésztőenzimeket termel a nyombélbe, <strong>inzulint és glukagont</strong> a vérbe.','#dfb56c',tag=['Hormontermelő mirigy'])
szerv('vese','Vese','ren','sz-ki','Kidney','Szűri a vért, beállítja a víz- és sóháztartást, hat a vérnyomásra, és <strong>eritropoetint (EPO)</strong> termel.','#8c4238',r='vese')
szerv('hugyvez','Húgyvezeték','ureter','sz-ki','Ureter','A vizeletet a veséből a húgyhólyagba vezeti.','#e0c27a')
szerv('holyag','Húgyhólyag','vesica urinaria','sz-ki','Urinary bladder','Tárolja a vizeletet.','#dcc08f')
szerv('hugycso','Húgycső','urethra','sz-ki','Urethra','A vizelet kivezetése.','#cda66a')
szerv('here','Here és mellékhere','testis, epididymis','sz-nemi',['Testis=Here','Epididymis=Mellékhere'],'Hímivarsejtet és <strong>tesztoszteront</strong> termel.','#d8b9a4',tag=['Hormontermelő mirigy'])
szerv('ondo','Ondóvezeték és ondóhólyag','ductus deferens, gl. seminalis','sz-nemi',['Ductus deferens=Ondóvezeték','Ejaculatory duct=Kilövellő cső','Seminal gland=Ondóhólyag'],'A hímivarsejtek szállítása, az ondófolyadék termelése.','#d9c4a0')
szerv('prosztata','Dülmirigy','prostata','sz-nemi','Prostate','A húgyhólyag alatt a húgycsövet veszi körül; az ondó egy részét termeli.','#c98f77')
szerv('agyalapi','Agyalapi mirigy','hypophysis','sz-mir',['Adenohypophysis=Elülső lebeny','Neurohypophysis=Hátsó lebeny'],'A hormonrendszer karmestere: többek között növekedési hormont (elöl) és ADH-t (hátul) ad le.','#d98fb0')
szerv('toboz','Tobozmirigy','gl. pinealis','sz-mir','Pineal gland','Melatonint termel, az alvás–ébrenlét ritmusát szabályozza.','#b795c9')
szerv('pajzs','Pajzsmirigy','gl. thyroidea','sz-mir','Thyroid gland','Hormonjai (T3, T4) az anyagcsere sebességét szabályozzák.','#b8574f')
szerv('mellekpajzs','Mellékpajzsmirigyek','gll. parathyroideae','sz-mir',['Superior parathyroid gland=Felső','Inferior parathyroid gland=Alsó'],'Parathormonjuk emeli a vér kalciumszintjét.','#e0a94f')
szerv('mellekvese','Mellékvese','gl. suprarenalis','sz-mir','Suprarenal gland','Kérge kortizolt és aldoszteront, velője <strong>adrenalint</strong> termel.','#e0b04a')
szerv('lep','Lép','splen','sz-ny','Spleen','Kiszűri az elöregedett vörösvértesteket, és részt vesz az immunvédekezésben.','#7a3a55',r='nyirok')
szerv('csecsemo','Csecsemőmirigy','thymus','sz-ny',['Right lobe of thymus=Jobb lebeny','Left lobe of thymus=Bal lebeny'],'Itt érnek a T-limfociták. Felnőttkorra visszafejlődik.','#e3bfa5',r='nyirok')
szerv('mandula','Torokmandula','tonsilla palatina','sz-ny','Palatine tonsil','A garat bejáratánál védekezik a kórokozók ellen.','#c77f86',r='nyirok')
if EL: hiba.append(f'ismeretlen szerv az EL-ben: {list(EL)}')
# ================= a modell többi izma: külön, alapból kikapcsolva
KI=['*bursa*','*sheath*','*fascia*','*septum*','*retinaculum*','*tarsus','*ring','*arch*','Trochlea*','Epicranial*','Superficial transverse*','Transversalis*','Intermediate tendon*','Tendinous*']
cs('egyeb','Nincs a tananyagban',None,'A modellben megvannak, de a tananyag nem tárgyalja őket. Ezeknél csak az angol név szerepel.')
cs('egy-izom','Többi izom (fej, nyak, medencefenék…)','egyeb')
mar={}
for n in nevek['kas']:
    a=re.sub(r'\.[lr]$','',n).strip()
    if ('kas',n) not in hasznalt and not any(fnmatchcase(a.lower(),p.lower()) for p in KI): mar.setdefault(a,[]).append([n,''])
for i,(a,d) in enumerate(sorted(mar.items())): elem.append(dict(id=f'x{i}',nev=a,lat='',g='egy-izom',r='kas',da=d,sor=[],alap=0,nincs=1,reteg=2)); hasznalt|={('kas',n) for n,_ in d}
# „Mivel ízesül?” gomb: csont -> szomszédok. Egy szomszéd: 'elem elem|felirat|darab szűrője|mas'; a mas a másik oldali párja
SZOM={'clavicula':'sternum;scapula|Lapocka (vállcsúcs)','scapula':'clavicula;humerus','humerus':'scapula;radius;ulna','radius':'humerus;ulna;carpus','ulna':'humerus;radius',
'carpus':'radius;metacarpus','metacarpus':'carpus;phalanx-kez','phalanx-kez':'metacarpus',
'nyaki':r'koponya|Koponya (az atlasszal);hati|1. háti csigolya|^1\.','hati':r'nyaki|7. nyaki csigolya|^7\.;agyeki|1. ágyéki csigolya|^1\.;borda','agyeki':r'hati|12. háti csigolya|^12\.;sacrum',
'sacrum':r'agyeki|5. ágyéki csigolya|^5\.;coxae;coccyx','coccyx':'sacrum','borda':'hati;bordaporc;sternum|Szegycsont (az 1–7. pár, porccal)','sternum':r'clavicula;borda bordaporc|1–7. borda (porccal)|^[1-7]\.',
'coxae':'sacrum;femur;coxae|A másik medencecsont (symphysis)||mas','femur':'coxae;tibia;patella','patella':'femur','tibia':'femur;fibula;talus','fibula':'tibia;talus',
'talus':'tibia;fibula;calcaneus;naviculare','calcaneus':'talus;cuboideum','naviculare':'talus;cuneiforme','cuboideum':r'calcaneus;cuneiforme|Külső ékcsont|^Külső;metatarsus|4–5. lábközépcsont|^[45]\.',
'cuneiforme':r'naviculare;metatarsus|1–3. lábközépcsont|^[1-3]\.;cuboideum|Köbcsont (a külső ékcsonttal)','metatarsus':'cuneiforme;cuboideum;phalanx-lab','phalanx-lab':'metatarsus'}
ID={x['id']:x for x in elem}
for k,v in SZOM.items():
    ID[k]['szom']=[]
    for s in v.split(';'):
        a,b,c,m=(s.split('|')+['']*3)[:4]; a=a.split()
        if c and not any(re.search(c,d[1]) for i in a for d in ID[i]['da']): hiba.append(f'SZOM {k}: nincs ilyen darab: {s}')
        ID[k]['szom'].append([a,b or ID[a[0]]['nev'],c,int(m=='mas')])
for x in elem:
    if any(s[0]=='Mivel ízesül?' for s in x['sor'])!=('szom' in x): hiba.append(f"SZOM: {x['id']} kimaradt, vagy nincs ilyen sora")
# a csontok megnevezett részei: eszkozok/pontok.py
for k,v in json.load(open(f'{D}/pontok.json',encoding='utf8')).items(): next(x for x in elem if x['id']==k)['pont']=v
# ellenőrzés
idk={x['id'] for x in elem}; gk={x['id'] for x in csop}
for x in elem:
    if x['g'] not in gk: hiba.append(f"{x['id']}: rossz csoport")
    for k in('er','ta','csontok'):
        for c in x.get(k,[]):
            if c not in idk: hiba.append(f"{x['id']}: ismeretlen csont {c}")
hasz_k={x['nev'] for x in elem}; hiba+=[f'tankönyvi izom kimaradt: {k}' for k in kartya if k not in hasz_k and k!='Háromfejű lábikraizom']
next(c for c in csop if c['id']=='a-ts').update(sor=kartya['Háromfejű lábikraizom']['sor'],kot=True,fej=7)
print(len(elem),'elem',len(csop),'csoport',sum(len(x['da']) for x in elem),'modelldarab'); print('\n'.join(hiba) or 'nincs hiba')
for r in('iskelet','eklem'): print(r,'kimaradt:',sorted({re.sub(r'\.[lr]$','',n) for n in nevek[r] if (r,n) not in hasznalt}))
json.dump(dict(csop=csop,elem=elem),open(f'{D}/adat.json','w',encoding='utf8'),ensure_ascii=False)
