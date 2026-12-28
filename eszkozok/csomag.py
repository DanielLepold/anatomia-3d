"""Elkészíti a letölthető csomagot: dist/anatomia-3d.zip.  Futtatás: python3 eszkozok/csomag.py"""
import os,subprocess,sys,zipfile
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(D)
subprocess.run([sys.executable,'eszkozok/egyfajl.py'],check=True)
OLV='''3D ANATÓMIA

Előbb csomagold ki a teljes zipet.

LEGEGYSZERŰBB: nyisd meg dupla kattintással az anatomia-3d.html fájlt.
Nem kell hozzá telepítés, internet vagy szerver.

LOCALHOSTON:
  Windows: dupla kattintás az inditas.bat fájlra.
    Ha a Windows figyelmeztet: További információ > Futtatás mindenképpen.
  Mac: dupla kattintás az inditas.command fájlra.
    Ha a Mac nem engedi: Rendszerbeállítások > Adatvédelem és biztonság > Megnyitás mindenképp.
  A böngésző magától megnyílik. Leállítás: zárd be a megjelenő fekete vagy fehér ablakot.

Források és licenc: program/FORRASOK.md, program/LICENSE
'''
P=['index.html','app.js','stilus.css','adat.json','sw.js','manifest.webmanifest','szerver.ps1','LICENSE','FORRASOK.md','docs/ikon-192.png','docs/ikon-512.png']+[f'{m}/{f}' for m in ('modell','three') for f in sorted(os.listdir(m)) if not f.startswith('.')]
with zipfile.ZipFile('dist/anatomia-3d.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    def be(cel,adat,jog=0o644):
        i=zipfile.ZipInfo('anatomia-3d/'+cel,(2026,1,1,0,0,0)); i.create_system=3; i.external_attr=(0o100000|jog)<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,adat)
    o=lambda f:open(f,'rb').read()
    be('OLVASSEL.txt',b'\xef\xbb\xbf'+OLV.replace('\n','\r\n').encode()); be('anatomia-3d.html',o('dist/anatomia-3d.html'))
    be('inditas.command',o('inditas.command'),0o755); be('inditas.bat',o('inditas.bat'))
    for f in P: be('program/'+f,o(f))
print('dist/anatomia-3d.zip',round(os.path.getsize('dist/anatomia-3d.zip')/1e6,1),'MB')
