"""A vesék a BodyParts3D-ből (FMA7204 jobb, FMA7205 bal), mert a Z-Anatomy veséje csak nem kereskedelmi célra adható tovább.
Futtatás: python3 eszkozok/vese.py <FMA7204.stl> <FMA7205.stl>   ->  modell/vese.glb"""
import json,os,struct,sys
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# A két modell csontváza közös eredetű: a 11. háti–5. ágyéki csigolya és a 11–12. borda összevetéséből adódó eltolás és méretarány.
K=(0,1.082,0.070); E=(.0012,.0478,-.0990); M=1.03
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[],meshes=[],accessors=[],bufferViews=[]); bi=b''
for i,(p,nev) in enumerate(zip(sys.argv[1:3],('Kidney.r','Kidney.l'))):
    b=open(p,'rb').read(); V={};T=[]
    for k in range(struct.unpack_from('<I',b,80)[0]):
        f=struct.unpack_from('<9f',b,96+50*k); t=[V.setdefault(tuple((q-c)*M+c+e for q,c,e in zip((x/1000,z/1000,-y/1000),K,E)),len(V)) for x,y,z in(f[:3],f[3:6],f[6:])]
        if len(set(t))==3: T+=t
    P=list(V); a,c=b''.join(struct.pack('<3f',*q) for q in P),struct.pack(f'<{len(T)}I',*T); n=len(j['accessors'])
    for x,cel in((a,34962),(c,34963)): j['bufferViews'].append(dict(buffer=0,byteOffset=len(bi),byteLength=len(x),target=cel)); bi+=x
    j['accessors']+=[dict(bufferView=n,componentType=5126,count=len(P),type='VEC3',min=[min(q[d] for q in P) for d in range(3)],max=[max(q[d] for q in P) for d in range(3)]),dict(bufferView=n+1,componentType=5125,count=len(T),type='SCALAR')]
    j['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=n),indices=n+1)])); j['nodes'].append(dict(name=nev,mesh=i)); print(nev,len(P),'csúcs',len(T)//3,'háromszög')
j['buffers']=[dict(byteLength=len(bi))]; s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4)
open(f'{D}/modell/vese.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(bi))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(bi),b'BIN\0')+bi)
