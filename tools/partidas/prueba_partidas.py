# Prueba de la sección Partidas dentro de la portada. Requiere: python3 -m http.server 8765 en la raíz.
import sys, json
from playwright.sync_api import sync_playwright
mal=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: mal.append(m)
V="try{localStorage.setItem('pc_tutorial_visto_v1','1')}catch(e){}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True);c.add_init_script(V);g=c.new_page();err=[]
    g.on('pageerror',lambda e:err.append(str(e)))
    g.route('https://www.youtube-nocookie.com/**',lambda r:r.fulfill(body='<p>video</p>',content_type='text/html'))
    g.route('https://i.ytimg.com/**',lambda r:r.abort())
    g.goto('http://localhost:8765/index.html');g.wait_for_timeout(1200)
    g.click('#menu-button');g.wait_for_timeout(400);g.screenshot(path='/tmp/w/menu4.png');g.click('.app-choice[data-app="4"]');g.wait_for_timeout(1200)
    f=[x for x in g.frames if 'index4' in x.url][0]
    ok(f.locator('.pt-carta').count()==31,'31 memorables')
    a=f.evaluate("[...document.querySelectorAll('.pt-carta .anio')].map(x=>+x.textContent)");ok(a==sorted(a),'ordenadas por año')
    f.click('.tab[data-v=c]');ok(f.locator('.pt-carta').count()==40,'40 Mundiales')
    todas=f.evaluate("PARTIDAS.map(p=>({id:p.id,r:p.r,n:p.s.length}))")
    # cada partida: orientación hacia el ganador, avanza hasta el final sin errores y coincide el FEN
    r=f.evaluate("""()=>{const o=[];for(const p of PARTIDAS){ptAbrir(p.id);const abajo=document.querySelector('.sq').dataset.sq==='a8'?'w':'b';if(abajo!==p.r)o.push(p.id+' orientación');
      if(!document.getElementById('pt-abajo').textContent.includes(p.r==='w'?'Ganaron blancas':'Ganaron negras'))o.push(p.id+' ganador');
      const g=new Chess();p.s.forEach(s=>g.move(s));document.querySelector('[data-k="'+p.s.length+'"]').click();if(state.game.fen()!==g.fen())o.push(p.id+' fen');}return o;}""")
    ok(r==[],'71 partidas: tablero del lado del ganador y llegan al final '+str(r[:4]))
    f.click('#pt-atras');f.click('.tab[data-v=v]');ok(f.locator('.pt-carta').count()==71,'todas pasaron a Vistas')
    f.click('.tab[data-v=m]');ok(f.locator('.pt-carta').count()==0 and f.locator('.pt-vacio').count()==1,'«Por ver» queda vacía')
    f.click('[data-f=todas]');ok(f.locator('.pt-carta').count()==31,'«Todas» las muestra')
    f.click('.pt-carta >> nth=0');f.click('#pt-visto');f.click('#pt-atras');f.click('[data-f=ver]');ok(f.locator('.pt-carta').count()==1,'desmarcar la devuelve a «Por ver»')
    f.click('.pt-carta');f.click('#b-play');g.wait_for_timeout(2700);n=f.evaluate('state.game.history().length');ok(2<=n<=4,'reproduce sola (%d jugadas)'%n)
    f.click('#b-play');g.wait_for_timeout(1300);ok(f.evaluate('state.game.history().length')==n,'pausa')
    f.click('#b-ant');ok(f.evaluate('state.game.history().length')==n-1,'retrocede una');f.click('#b-sig');ok(f.evaluate('state.game.history().length')==n,'avanza una')
    f.click('#b-clave');g.wait_for_timeout(1300);ok(f.locator('.pt-escena').count()==1,'la jugada brillante se anima')
    g.wait_for_timeout(2300);ok(f.evaluate("state.game.history().length")==34 and f.locator('.pt-clave').count()==1 and f.locator('.pt-escena').count()==0 and f.evaluate("getComputedStyle(cellOf('f3').querySelector('.pc')).visibility")=='visible','queda el sello !! y la pieza en su sitio')
    f.click('#b-ant');f.click('#b-sig');g.wait_for_timeout(200);f.click('#b-ant');g.wait_for_timeout(700);ok(f.locator('.pt-escena,.pt-clave').count()==0 and f.evaluate("document.querySelectorAll('.pc[style*=hidden]').length")==0,'se puede cortar la animación')
    f.click('#b-sig')
    f.click('#b-flip');ok(f.evaluate("document.querySelector('.sq').dataset.sq")=='a8','girar')
    ok(f.locator('.pt-poner').count()==1 and 'Buscar más videos' in f.inner_text('#pt-video'),'video y «Buscar más videos»')
    f.evaluate("ptAbrir('mundial-1987')");ok(f.locator('.pt-poner').count()==0 and 'Buscar video en español' in f.inner_text('#pt-video') and not f.is_visible('#b-clave'),'sin video: solo buscar; sin jugada brillante: sin botón !!')
    f.evaluate("ptAbrir('kasparov-topalov-1999')");f.click('.pt-poner');g.wait_for_timeout(300);ok('vnf-ktmpjjw' in f.get_attribute('.pt-marco iframe','src'),'abre el video')
    f.click('.pt-jug button >> nth=0');ok(f.inner_text('#pt-titulo')=='Veselin Topalov' and f.locator('.pt-carta').count()==4,'tocar un nombre abre sus partidas: '+f.inner_text('#pt-titulo'))
    f.click('.pt-carta >> nth=0')
    at=[g.evaluate('PC_ANDROID_BACK()') for _ in range(4)];ok(at==[True,True,True,False],'botón Atrás de Android por pasos '+str(at))
    g.goto('http://localhost:8765/index.html?metodo=4&partida=levitsky-marshall-1912');g.wait_for_timeout(1500)
    f=[x for x in g.frames if 'index4' in x.url][0];ok(f.inner_text('#pt-nombre')=='La lluvia de oro','enlace directo a una partida')
    g.goto('http://localhost:8765/index.html');g.wait_for_timeout(1200);ok('index4' in g.frames[1].url or any('index4' in x.url for x in g.frames),'recuerda la sección al volver')
    for w,h in [(320,568),(375,667),(768,1024),(1024,700),(1440,900)]:
        g.set_viewport_size({'width':w,'height':h});f=[x for x in g.frames if 'index4' in x.url][0]
        for q in ("ptAbrir('capablanca-marshall-1918')","document.querySelector('.tab[data-v=j]').click()","document.querySelector('.tab[data-v=c]').click()"):
            f.evaluate(q);g.wait_for_timeout(120)
            if f.evaluate('document.documentElement.scrollWidth>innerWidth+1'): ok(False,'desborde a %d px: %s'%(w,q))
    ok(not err,'sin errores de JavaScript '+' | '.join(err[:3]))
    b.close()
print('\nRESULTADO:','TODO CORRECTO' if not mal else 'FALLOS: %d'%len(mal));sys.exit(1 if mal else 0)
