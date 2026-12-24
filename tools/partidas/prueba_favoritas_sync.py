# Favoritas de Partidas o de Aperturas entre dos dispositivos con el mismo ID (Firestore simulado). Uso: … [aperturas]
# Requiere: python3 -m http.server 8765 en la raíz.
import json, subprocess, sys, time, pathlib
from playwright.sync_api import sync_playwright
Q=pathlib.Path(__file__).parent.parent/'aprende'/'prueba-sync'
srv=subprocess.Popen([sys.executable,str(Q/'servidor_mock.py')]);time.sleep(.6)
MOCK={'firebase-app.js':'mock-app.js','firebase-auth.js':'mock-auth.js','firebase-firestore.js':'mock-firestore.js'}
N,CLAVE=('5','aa_aperturas_favoritas_v1') if 'aperturas' in sys.argv else ('4','aa_partidas_favoritas_v1')
ID='MisFavoritas01';mal=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: mal.append(m)
def esperar(f,s=15):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.25)
    return False
def disp(b):
    c=b.new_context(viewport={'width':390,'height':844})
    for k,v in MOCK.items():
        c.route('https://www.gstatic.com/firebasejs/12.18.0/'+k,lambda r,q,v=v:r.fulfill(path=str(Q/v),content_type='application/javascript'))
    c.route('https://i.ytimg.com/**',lambda r:r.abort())
    c.add_init_script("try{localStorage.setItem('pc_tutorial_visto_v1','1');localStorage.setItem('aa_tour_visto_v1','1')}catch(e){}")
    p=c.new_page();p.goto('http://localhost:8765/index.html');p.wait_for_function('!!window.PCSync',timeout=8000);time.sleep(1);return p
def entrar(p,modo):
    p.click('#menu-button');p.click('.app-choice[data-app="id"]');time.sleep(.3);p.fill('#mi-id-input',ID);p.click('.mi-id-form [data-modo="%s"]'%modo)
def partidas(p):
    p.click('#menu-button');p.click('.app-choice[data-app="%s"]'%N);p.wait_for_timeout(1500);return [f for f in p.frames if 'index'+N in f.url][0]
def favs(p): return p.evaluate("Object.entries((JSON.parse(localStorage.getItem('%s')||'{}').items)||{}).filter(e=>e[1].s).map(e=>e[0]).sort()"%CLAVE)
try:
  with sync_playwright() as w:
    b=w.chromium.launch();A=disp(b);entrar(A,'crear');ok(esperar(lambda:A.evaluate('PCSync.estado')=='ok'),'A crea su ID')
    fa=partidas(A);fa.click('.pt-fav >> nth=0');fa.click('.pt-fav >> nth=2')
    B=disp(b);entrar(B,'entrar')
    ok(esperar(lambda:favs(B)==favs(A) and len(favs(B))==2),'B recibe las 2 favoritas al entrar con el ID')
    fb=partidas(B);fb.click('.tab[data-v=f]');ok(fb.locator('.pt-carta').count()==2,'y las ve en su pestaña')
    fb.click('.pt-fav >> nth=0');fa.click('.pt-fav >> nth=4')
    ok(esperar(lambda:favs(A)==favs(B) and len(favs(A))==2,25),'B quita una y A guarda otra: quedan iguales en los dos')
    fa.click('.tab[data-v=f]');ok(fa.locator('.pt-carta').count()==2,'A muestra la lista fusionada')
    b.close()
finally: srv.terminate()
print('\nRESULTADO:','TODO CORRECTO' if not mal else 'FALLOS: %d'%len(mal));sys.exit(1 if mal else 0)
