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
    ok(f.locator('.pt-carta').count()==60,'60 memorables')
    a=f.evaluate("[...document.querySelectorAll('.pt-carta .anio')].map(x=>+x.textContent)");ok(a==sorted(a),'ordenadas por año')
    f.click('.tab[data-v=c]');ok(f.locator('.pt-carta').count()==40,'40 Mundiales')
    todas=f.evaluate("PARTIDAS.map(p=>({id:p.id,r:p.r,n:p.s.length}))")
    # cada partida: orientación hacia el ganador, avanza hasta el final sin errores y coincide el FEN
    r=f.evaluate("""()=>{const o=[];for(const p of PARTIDAS){ptAbrir(p.id);const abajo=document.querySelector('.sq').dataset.sq==='a8'?'w':'b';if(abajo!==p.r)o.push(p.id+' orientación');
      if(!document.getElementById('pt-abajo').textContent.includes(p.r==='w'?'Ganaron blancas':'Ganaron negras'))o.push(p.id+' ganador');
      const g=new Chess();p.s.forEach(s=>g.move(s));ptIr(p.s.length);if(state.game.fen()!==g.fen())o.push(p.id+' fen');}return o;}""")
    ok(r==[],'100 partidas: tablero del lado del ganador y llegan al final '+str(r[:4]))
    f.click('#pt-atras');f.click('.tab[data-v=v]');ok(f.locator('.pt-carta').count()==100,'todas pasaron a Vistas')
    f.click('.tab[data-v=m]');ok(f.locator('.pt-carta').count()==0 and f.locator('.pt-vacio').count()==1,'«Por ver» queda vacía')
    f.click('[data-f=todas]');ok(f.locator('.pt-carta').count()==60,'«Todas» las muestra')
    f.click('.pt-carta[data-id="paulsen-morphy-1857"]');f.click('#pt-visto');f.click('#pt-atras');f.click('[data-f=ver]');ok(f.locator('.pt-carta').count()==1,'desmarcar la devuelve a «Por ver»')
    f.click('.pt-carta');f.click('#b-play');g.wait_for_timeout(9500);n=f.evaluate('state.game.history().length');ok(2<=n<=8,'reproduce sola (%d jugadas)'%n)
    f.click('#b-play');g.wait_for_timeout(1300);ok(f.evaluate('state.game.history().length')==n,'pausa')
    f.evaluate("ptAbrir('levitsky-marshall-1912')");ok(f.is_visible('#pt-porque') and 'Qué mirar' in f.inner_text('#pt-porque'),'la partida con textos empieza con «Qué mirar»')
    y=f.evaluate("document.getElementById('b-sig').getBoundingClientRect().top");[f.click('#b-sig') for _ in range(5)];ok(f.inner_text('#pt-porque')=='','sin nada que explicar, queda en blanco')
    f.click('#b-sig');ok('c5' in f.inner_text('#pt-porque') and f.evaluate("document.getElementById('b-sig').getBoundingClientRect().top")==y,'explica la jugada y los botones no se mueven')
    f.evaluate("ptAbrir('paulsen-morphy-1857')");ok(f.evaluate("PARTIDAS.every(p=>PARTIDAS_TEXTOS[p.id]&&PARTIDAS_TEXTOS[p.id][0])"),'las 100 partidas explican el porqué')
    f.click('#b-fin');ok(f.get_attribute('#b-play','aria-label')=='Repetir','al final dice Repetir');f.click('#b-play');g.wait_for_timeout(2300);ok(f.is_disabled('#b-ini') and f.get_attribute('#b-play','aria-label')=='Reproducir','Repetir vuelve al principio sin reproducir');[f.click('#b-sig') for _ in range(n)]
    f.click('#b-ant');ok(f.evaluate('state.game.history().length')==n-1,'retrocede una');f.click('#b-sig');ok(f.evaluate('state.game.history().length')==n,'avanza una')
    f.click('#b-clave');g.wait_for_timeout(1300);ok(f.locator('.pt-escena').count()==1,'la jugada brillante se anima')
    g.wait_for_timeout(2300);ok(f.evaluate("state.game.history().length")==34 and f.locator('.pt-clave').count()==1 and f.locator('.pt-escena').count()==0 and f.evaluate("getComputedStyle(cellOf('f3').querySelector('.pc')).visibility")=='visible','queda el sello !! y la pieza en su sitio')
    f.click('#b-ant');f.click('#b-sig');g.wait_for_timeout(200);f.click('#b-ant');g.wait_for_timeout(700);ok(f.locator('.pt-escena,.pt-clave').count()==0 and f.evaluate("document.querySelectorAll('.pc[style*=hidden]').length")==0,'se puede cortar la animación')
    f.click('#b-sig')
    f.click('#b-flip');ok(f.evaluate("document.querySelector('.sq').dataset.sq")=='a8','girar')
    ok(f.locator('.pt-poner').count()==1 and 'Buscar más videos' in f.inner_text('#pt-video'),'video y «Buscar más videos»')
    ok(f.locator('#movelist').count()==0,'sin la notación')
    f.evaluate("ptAbrir('mundial-1972')");f.evaluate("marcada=document.getElementById('pt-visto').getAttribute('aria-pressed')==='true'");
    if not f.evaluate('marcada'): f.click('#pt-visto')
    ok(f.inner_text('#pt-visto').strip()=='Marcada como vista','«Marcada como vista»')
    f.evaluate("document.querySelector('.tab[data-v=m]').click()");f.click('[data-f=todas]');f.click('.pt-carta >> nth=0')
    ok(f.is_disabled('.pt-ir[data-ir=previa]') and not f.is_disabled('.pt-ir[data-ir=proxima]'),'primera partida: «Anterior» apagado')
    f.click('.pt-ir[data-ir=proxima]');n1=f.inner_text('#pt-nombre');f.click('.pt-ir[data-ir=previa]');ok(n1!=f.inner_text('#pt-nombre')=='Los tres peones','pasar y volver entre partidas')
    f.click('.pt-ir[data-ir=proxima]');f.evaluate("document.querySelector('.tab[data-v=m]').click()");f.click('.pt-carta >> nth=59');ok(f.is_disabled('.pt-ir[data-ir=proxima]'),'última partida: «Siguiente» apagado')
    ok(f.locator('.pt-enlace').all_inner_texts()==['Buscar más videos','Ver en YouTube'],'botones de video')
    ok(f.evaluate("PARTIDAS.every(p=>{ptAbrir(p.id);const t=document.getElementById('pt-datos').innerText;return t.includes(p.a)&&t.includes(p.d)})"),'todas con apertura y defensa')
    f.evaluate("ptAbrir('mundial-1987')");ok(f.locator('.pt-poner').count()==0 and 'Buscar video en español' in f.inner_text('#pt-video') and not f.is_visible('#b-clave'),'sin video: solo buscar; sin jugada brillante: sin botón !!')
    f.evaluate("ptAbrir('kasparov-topalov-1999')");f.click('.pt-poner');g.wait_for_timeout(300);ok('vnf-ktmpjjw' in f.get_attribute('.pt-marco iframe','src'),'abre el video')
    f.click('.pt-jug button >> nth=0');ok(f.inner_text('#pt-titulo')=='Veselin Topalov' and f.locator('.pt-carta').count()==4,'tocar un nombre abre sus partidas: '+f.inner_text('#pt-titulo'))
    f.click('.pt-carta >> nth=0')
    at=[g.evaluate('PC_ANDROID_BACK()') for _ in range(4)];ok(at==[True,True,True,False],'botón Atrás de Android por pasos '+str(at))
    g.goto('http://localhost:8765/index.html?metodo=4&partida=levitsky-marshall-1912');g.wait_for_timeout(1500)
    f=[x for x in g.frames if 'index4' in x.url][0];ok(f.inner_text('#pt-nombre')=='La lluvia de oro','enlace directo a una partida')
    g.goto('http://localhost:8765/index.html');g.wait_for_timeout(1200);ok('index4' in g.frames[1].url or any('index4' in x.url for x in g.frames),'recuerda la sección al volver')
    # favoritas: corazón en la tarjeta y en la partida, pestaña, búsqueda, orden y copia al recargar
    f=[x for x in g.frames if 'index4' in x.url][0];f.click('.tab[data-v=f]',force=True) if f.is_visible('#tabs') else f.evaluate("document.querySelector('.tab[data-v=f]').click()")
    ok(f.locator('.pt-vacio').count()==1 and not f.is_visible('#pt-buscar'),'Favoritas empieza vacía')
    f.click('.tab[data-v=m]');f.click('[data-f=todas]');f.click('.pt-fav[data-id="kasparov-topalov-1999"]');ok(f.is_visible('#pt-lista') and f.get_attribute('.pt-item .pt-fav[data-id="kasparov-topalov-1999"]','aria-pressed')=='true','el corazón guarda sin abrir la partida')
    for i in ('mundial-1972','shirov-polgar-1994','wei-bruzon-2015'):
        f.evaluate("i=>ptAbrir(i)",i);f.click('#pt-guardar')
    ok(f.inner_text('#pt-guardar').strip()=='Guardada','corazón dentro de la partida');f.click('#pt-atras');f.click('.tab[data-v=f]')
    ids=lambda:f.evaluate("[...document.querySelectorAll('.pt-carta')].map(x=>x.dataset.id)")
    ok(ids()==['mundial-1972','shirov-polgar-1994','kasparov-topalov-1999','wei-bruzon-2015'],'pestaña Favoritas por año')
    for q,n in (('polgar',1),('SICILIANA',2),('1999',1),('siciliana wei',1),('zzz',0)):
        f.fill('#pt-busca',q);ok(len(ids())==n,'buscar «%s»: %d'%(q,n))
    f.fill('#pt-busca','');f.click('[data-o=apertura]');ok(f.evaluate("[...document.querySelectorAll('.pt-grupo')].map(x=>x.textContent)")==['Apertura de Peón de Rey','Gambito de Dama'],'agrupa por apertura')
    f.click('[data-o=defensa]');ok(f.evaluate("[...document.querySelectorAll('.pt-grupo')].map(x=>x.textContent)")==['Defensa Pirc','Defensa Siciliana','Gambito de Dama rehusado'],'agrupa por defensa')
    f.click('.pt-item .pt-fav[data-id="mundial-1972"]');ok(len(ids())==4 and f.inner_text('#pt-cuenta')=='3 partidas','quitar no hace saltar la lista')
    f.click('.tab[data-v=m]');f.click('.tab[data-v=f]');ok(len(ids())==3,'y al volver ya no está')
    f.click('.pt-carta >> nth=0');ok(f.inner_text('#pt-atras').strip()=='Favoritas','volver a Favoritas');f.click('#pt-atras')
    g.reload();g.wait_for_timeout(1200);f=[x for x in g.frames if 'index4' in x.url][0];f.click('.tab[data-v=f]');ok(len(ids())==3,'se conservan al recargar')
    # Stockfish: analiza, deja mover, guarda la variante aparte y vuelve a la partida
    f=[x for x in g.frames if 'index4' in x.url][0];f.evaluate("ptAbrir('kasparov-topalov-1999')")
    def hasta(js,s=20):
        for _ in range(s*5):
            if f.evaluate(js): return True
            g.wait_for_timeout(200)
        return False
    f.evaluate('ptIr(46)');ok(not f.is_visible('#engine-box'),'Stockfish empieza apagado')
    f.click('#b-motor');ok(hasta("document.getElementById('eng-line').textContent.startsWith('Mejor línea')&&!!document.querySelector('.eng-arrow')"),'Stockfish analiza: '+f.inner_text('#eng-eval')+' '+f.inner_text('#eng-line').replace('\n',' '))
    toca=lambda *c:[(f.locator('.sq[data-sq="%s"]'%q).tap(),g.wait_for_timeout(120)) for q in c]
    toca('a5','c6');ok(f.is_visible('#b-volver') and f.evaluate('state.game.history().length')==47 and 'Tu variante' in f.inner_text('#pt-var'),'mover otra pieza abre una variante')
    ok(hasta("document.getElementById('eng-line').textContent.startsWith('Mejor línea')"),'analiza la variante')
    toca('a8','c6');f.click('#b-ant');ok(f.evaluate('state.game.history().length')==47,'atrás dentro de la variante');f.click('#b-sig');ok(f.evaluate('state.game.history().length')==48 and f.is_disabled('#b-sig'),'adelante dentro de la variante')
    f.click('#b-volver');ok(f.evaluate('state.game.history().length')==46 and not f.is_visible('#b-volver'),'volver a la partida')
    toca('d1','d4');g.wait_for_timeout(300);ok(f.locator('.pt-escena').count()==1 and not f.is_visible('#b-volver') and f.evaluate('state.game.history().length')==47,'acertar la jugada brillante sigue la partida y la anima')
    # comparar siempre con la posición visible al pasar jugadas deprisa
    for _ in range(9): f.click('#b-sig')
    ok(hasta("document.getElementById('eng-line').textContent.startsWith('Mejor línea')") and f.evaluate("fenAnalizado===state.game.fen()&&(()=>{const u=document.querySelector('.eng-arrow');return !!u})()"),'pasar jugadas deprisa: analiza la última')
    f.evaluate("ptAbrir('larsen-spassky-1970')");ok(not f.is_visible('#engine-box') and not f.evaluate('state.freemode'),'otra partida: Stockfish apagado')
    f.evaluate("ptAbrir('mundial-1929')");f.evaluate('ptIr(60)');f.click('#b-motor');ok(hasta("document.getElementById('eng-line').textContent.includes('Jaque mate')"),'en el mate lo dice')
    f.evaluate("ptAbrir('bogoljubow-alekhine-1922')");f.click('#b-motor');k=f.evaluate("abiertaK=(()=>{const p=PARTIDAS.find(p=>p.id==='bogoljubow-alekhine-1922');return p.s.findIndex(s=>s.includes('='))})()");f.evaluate('ptIr(%d)'%k);g.wait_for_timeout(300)
    m=f.evaluate("(()=>{const m=state.game.moves({verbose:true}).find(m=>m.promotion);return [m.from,m.to]})()");toca(*m);ok(f.is_visible('#promo-modal'),'pregunta a qué pieza coronar');f.click('[data-promo=n]');ok('=N' in f.evaluate('state.game.history().slice(-1)[0]') and f.is_visible('#b-volver'),'corona en caballo');f.click('#b-motor');ok(not f.is_visible('#engine-box') and f.evaluate('state.game.history().length')==k,'apagar vuelve a la partida')
    f.evaluate("ptAbrir('capablanca-marshall-1918')");f.click('#b-motor')
    ok(f.evaluate("document.getElementById('b-motor').offsetWidth>110&&!document.getElementById('b-motor').getAttribute('style')"),'la portada no cambia el botón Stockfish')
    for w,h in [(320,568),(375,667),(768,1024),(1024,700),(1440,900)]:
        g.set_viewport_size({'width':w,'height':h});f=[x for x in g.frames if 'index4' in x.url][0]
        for q in ("ptAbrir('capablanca-marshall-1918')","document.querySelector('.tab[data-v=j]').click()","document.querySelector('.tab[data-v=c]').click()","document.querySelector('.tab[data-v=f]').click()"):
            f.evaluate(q);g.wait_for_timeout(120)
            z=f.evaluate("""()=>{const o=[...document.querySelectorAll('.tabs .tab,#pt-orden button,.pt-ir,.pt-sf,.pt-enlace')].filter(t=>t.offsetParent&&(t.scrollWidth>t.clientWidth+1||t.getBoundingClientRect().right>innerWidth)).map(t=>t.textContent+' '+t.scrollWidth+'/'+t.clientWidth);
              if(document.documentElement.scrollWidth>innerWidth+1)o.push('página '+document.documentElement.scrollWidth);return o;}""")
            if z: ok(False,'desborde a %d px: %s %s'%(w,q,z))
    ok(not err,'sin errores de JavaScript '+' | '.join(err[:3]))
    b.close()
print('\nRESULTADO:','TODO CORRECTO' if not mal else 'FALLOS: %d'%len(mal));sys.exit(1 if mal else 0)
