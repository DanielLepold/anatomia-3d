"""A letöltött GLB-kből kiveszi azokat a darabokat, amelyekre az adat.json nem hivatkozik.  Futtatás: python3 eszkozok/karcsusit.py"""
import json,struct,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kell={}
for e in json.load(open(f'{D}/adat.json',encoding='utf8'))['elem']: kell.setdefault(e['r'],set()).update(n for n,_ in e['da'])
for r,nevek in kell.items():
    p=f'{D}/modell/{r}.glb'; b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bi=b[28+l:]
    for n in j['nodes']:
        if 'mesh' in n and n['name'] not in nevek: del n['mesh']
    def szur(kulcs,hiv):   # hiv: a hivatkozások (szótár, kulcs) listája
        ids=sorted({d[k] for d,k in hiv}); uj={a:i for i,a in enumerate(ids)}
        for d,k in hiv: d[k]=uj[d[k]]
        j[kulcs]=[j[kulcs][i] for i in ids]
    szur('meshes',[(n,'mesh') for n in j['nodes'] if 'mesh' in n])
    pr=[q for m in j['meshes'] for q in m['primitives']]
    szur('accessors',[(q['attributes'],k) for q in pr for k in q['attributes']]+[(q,'indices') for q in pr if 'indices' in q])
    szur('bufferViews',[(a,'bufferView') for a in j['accessors']])
    ki=bytearray()
    for v in j['bufferViews']:
        o=v.get('byteOffset',0); ki+=b'\0'*(-len(ki)%4); v['byteOffset']=len(ki); ki+=bi[o:o+v['byteLength']]
    ki+=b'\0'*(-len(ki)%4); j['buffers'][0]['byteLength']=len(ki)
    js=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    open(p,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(ki))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(ki),b'BIN\0')+ki)
    print(r,len(b)//1024,'->',os.path.getsize(p)//1024,'kB')
