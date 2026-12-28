# 1) Cambios hechos sin internet en dos dispositivos: al volver se suman.  2) La web abre y funciona sin servidor.
# No necesita nada antes: levanta sus propios servidores.
import subprocess, sys, time, pathlib, json
from playwright.sync_api import sync_playwright
AQUI=pathlib.Path(__file__).parent;RAIZ=AQUI.parent.parent.parent
srv=subprocess.Popen([sys.executable,str(AQUI/'servidor_mock.py')])
web=subprocess.Popen([sys.executable,'-m','http.server','8771'],cwd=RAIZ,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
MOCK={'firebase-app.js':'mock-app.js','firebase-auth.js':'mock-auth.js','firebase-firestore.js':'mock-firestore.js'}
URL='http://localhost:8771/index.html';mal=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: mal.append(m)
def ctx(b,init=''):
    c=b.new_context(viewport={'width':1100,'height':800})
    for k,v in MOCK.items(): c.route('https://www.gstatic.com/firebasejs/12.18.0/'+k,lambda r,req,v=v:r.fulfill(path=str(AQUI/v),content_type='application/javascript'))
    c.add_init_script("try{localStorage.setItem('pc_tutorial_visto_v1','1')}catch(e){};"+init);return c
def ls(g,k): return g.evaluate("k=>localStorage.getItem(k)",k)
def esperar(f,s=12):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.2)
    return False
def marco(g,n): return [f for f in g.frames if n in f.url][0]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');err=[]
    A=ctx(b);a=A.new_page();B=ctx(b);z=B.new_page()
    for g in (a,z): g.on('pageerror',lambda e:err.append(str(e)))
    a.goto(URL+'?metodo=1');esperar(lambda:a.evaluate('!!window.PCSync'))
    marco(a,'index1').evaluate("localStorage.setItem('wp_solved','[1,2]')")
    a.evaluate("PCSync.crear('SinRed123')");esperar(lambda:a.evaluate("PCSync.estado")=='ok')
    z.goto(URL+'?metodo=1');esperar(lambda:z.evaluate('!!window.PCSync'));z.evaluate("PCSync.entrar('SinRed123')")
    ok(esperar(lambda:ls(z,'wp_solved')=='[1,2]'),'B recibe lo de A')
    print('1. Sin internet los dos: cada uno avanza por su lado')
    for g in (a,z): g.evaluate("window.__sinRed=true")
    fa,fz=marco(a,'index1'),marco(z,'index1')
    fa.evaluate("localStorage.setItem('wp_solved','[1,2,7]');localStorage.setItem('wp_hist_log','[{\"n\":7,\"t\":1000}]')");time.sleep(.3)
    fz.evaluate("localStorage.setItem('wp_solved','[1,2,9]');localStorage.setItem('wp_hist_log','[{\"n\":9,\"t\":2000}]')");time.sleep(.3)
    fa.evaluate("localStorage.setItem('pc_mascota_elegida','gato')");time.sleep(.3)
    fz.evaluate("localStorage.setItem('pc_modo','oscuro')");fz.evaluate("localStorage.setItem('aa_partidas_v1','{\"v\":1,\"items\":{\"mundial-1972\":{\"s\":1,\"t\":5}}}')");time.sleep(1.2)
    for g in (a,z): g.evaluate("window.__sinRed=false;window.dispatchEvent(new Event('online'))")
    j=lambda g,k:json.loads(ls(g,k) or 'null')
    ok(esperar(lambda:all(sorted(j(g,'wp_solved'))==[1,2,7,9] for g in (a,z))),'los ejercicios de los dos se suman')
    ok(esperar(lambda:all(len(j(g,'wp_hist_log'))==2 for g in (a,z))),'el historial de los dos se suma')
    ok(esperar(lambda:all(ls(g,'pc_mascota_elegida')=='gato' for g in (a,z))),'la mascota de A llega a B aunque B cambió otra cosa después')
    ok(esperar(lambda:all(ls(g,'pc_modo')=='oscuro' for g in (a,z))),'la apariencia de B llega a A')
    ok(esperar(lambda:'mundial-1972' in (ls(a,'aa_partidas_v1') or '')),'la partida vista en B aparece en A')
    time.sleep(6);v1=a.evaluate("fetch('http://127.0.0.1:8799/doc/sinred123').then(r=>r.json()).then(j=>j.version)");time.sleep(5);v2=a.evaluate("fetch('http://127.0.0.1:8799/doc/sinred123').then(r=>r.json()).then(j=>j.version)")
    ok(v1==v2,'en reposo no hay subidas de ida y vuelta (%s → %s)'%(v1,v2))
    print('2. Abrir la app ya sin internet y recuperar la conexión')
    z.add_init_script("if(!sessionStorage.getItem('red'))window.__sinRed=true")
    z.goto(URL+'?metodo=1');esperar(lambda:z.evaluate("window.PCSync&&PCSync.estado")=='error')
    marco(z,'index1').evaluate("localStorage.setItem('wp_solved',JSON.stringify(JSON.parse(localStorage.getItem('wp_solved')).concat([20])))");time.sleep(.5)
    z.evaluate("sessionStorage.setItem('red','1');window.__sinRed=false;window.dispatchEvent(new Event('online'))")
    ok(esperar(lambda:20 in j(a,'wp_solved')),'se conecta sola y sube lo hecho sin internet')
    ok(not err,'sin errores de JavaScript '+' | '.join(err[:3]))
    print('3. La web completa sin servidor')
    C=ctx(b,"window.C17_PROBAR_SW=1");c=C.new_page();e2=[];c.on('pageerror',lambda e:e2.append(str(e)))
    c.goto(URL+'?metodo=1');ok(esperar(lambda:c.evaluate("caches.keys().then(async k=>{for(const n of k){const x=await caches.open(n);if(await x.match(new URL('sw-lista.json',location)))return true}return false})"),40),'guarda todo en segundo plano')
    web.terminate();web.wait();time.sleep(.3)
    for m,f,q in [('1','index1',"!!document.querySelector('#board .pc')"),('2','index2',"!!document.querySelector('#board .pc')"),('3','index3',"!!(window.AAApp&&AAApp.listo)"),('4','index4',"document.querySelectorAll('.pt-carta').length===60"),('5','index5',"document.querySelectorAll('.pt-carta').length===12")]:
        try: c.goto(URL+'?metodo='+m,timeout=15000);r=esperar(lambda:marco(c,f).evaluate(q))
        except Exception as e: r=False;print(e)
        ok(r,'sección '+m+' abre sin internet')
    c.goto(URL+'?metodo=1');esperar(lambda:marco(c,'index1').evaluate("!!document.querySelector('#board .pc')"));f=marco(c,'index1')
    f.click('#b-mas');f.click('#b-edit');f.wait_for_timeout(300)
    ok(esperar(lambda:'Stockfish apagado' not in f.inner_text('#eng-line') and len(f.inner_text('#eng-eval'))>1,25),'Stockfish analiza sin internet: '+f.inner_text('#eng-eval'))
    r=c.evaluate("fetch('Move.mp3',{headers:{Range:'bytes=0-9'}}).then(async r=>[r.status,(await r.arrayBuffer()).byteLength])");ok(r==[206,10],'audio por trozos (iPhone)')
    falt=c.evaluate("(async()=>{const o=[];for(const u of ['mascotas/corgi-3.webp','c17/fondos/f12.webp','c17/cambios.js?v=9','c17/qrcode.js?v=1','pc1-comentarios.js?v=1','pc2-comentarios.js?v=1'])try{const r=await fetch(u);if(!r.ok)o.push(u)}catch(e){o.push(u)}return o})()");ok(falt==[],'lo que se carga después también está '+str(falt))
    ok(not e2,'sin errores de JavaScript '+' | '.join(e2[:3]))
    b.close()
finally:
    srv.terminate();web.terminate()
print('\nRESULTADO:','TODO CORRECTO' if not mal else 'FALLOS: %d'%len(mal));sys.exit(1 if mal else 0)
