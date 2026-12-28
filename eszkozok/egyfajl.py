"""Egyetlen, szerver és internet nélkül, dupla kattintással megnyitható HTML: dist/anatomia-3d.html  Futtatás: python3 eszkozok/egyfajl.py"""
import base64,json,os,re
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f'{D}/dist',exist_ok=True)
o=lambda p:open(f'{D}/{p}',encoding='utf8').read(); b=lambda p,t:f'data:{t};base64,'+base64.b64encode(open(f'{D}/{p}','rb').read()).decode()
h=o('index.html'); m=json.loads(re.search(r'<script type="importmap">(.*?)</script>',h)[1])['imports']
be='{"adat":'+o('adat.json').replace('</','<\\/')+','+','.join(f'"{r}":"{b(f"modell/{r}.glb","model/gltf-binary")}"' for r in dict.fromkeys(e['r'] for e in json.loads(o('adat.json'))['elem']))+'}'
def cs(a,c):
    global h
    assert h.count(a)==1,a; h=h.replace(a,c)
cs(re.search(r'<script type="importmap">.*?</script>',h)[0],'<script type="importmap">'+json.dumps({'imports':{k:b(v,'text/javascript') for k,v in m.items()}})+'</script>')
cs('<link rel="stylesheet" href="stilus.css">','<style>'+o('stilus.css')+'</style>'); cs('<link rel="manifest" href="manifest.webmanifest">',''); cs('href="docs/ikon-192.png"',f'href="{b("docs/ikon-192.png","image/png")}"')
cs('<script type="module" src="app.js"></script>','<script>window.BEAGYAZVA='+be+'</script><script type="module">'+o('app.js').replace('</script','<\\/script')+'</script>')
open(f'{D}/dist/anatomia-3d.html','w',encoding='utf8').write(h); print(len(h)//2**20,'MB')
