#!/usr/bin/env python3
"""Recorre la sección Aperturas en un navegador. Uso: python3 -m http.server 8765 (en la raíz) y luego python3 tools/aperturas/prueba_aperturas.py"""
import sys
from playwright.sync_api import sync_playwright
mal=0
def ok(c,t):
    global mal
    if not c: mal+=1
    print('✓' if c else '✗',t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,service_workers='block')
    c.add_init_script("try{localStorage.setItem('pc_tutorial_visto_v1','1')}catch(e){}")
    g=c.new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)))
    marco=lambda:[x for x in g.frames if 'index5' in x.url][0]
    g.goto('http://localhost:8765/index.html?metodo=5&apertura=caro-kann');g.wait_for_timeout(2500);f=marco()
    ok(f.inner_text('#pt-total')=='Defensa Caro-Kann','enlace directo a una defensa')
    ok(f.evaluate("state.orient")=='b','la defensa se ve del lado de las negras')
    ok(f.locator('.ap-fila .ap-mano').count()==1,'la mano enseña a tocar un apartado')
    ok(f.is_visible('#ap-indice') and not f.is_visible('.board') and f.locator('.ap-fila').count()==14,'primero se ve el índice de apartados, sin tablero')
    f.click('.ap-fila >> nth=0');ok(f.is_visible('.board') and not f.is_visible('#ap-indice'),'al tocar uno se abre el tablero, sin el índice')
    ok(f.locator('#b-play .ap-mano').count()==1,'y la mano enseña ▶')
    f.click('#b-play');g.wait_for_timeout(3500)
    ok(f.locator('.ap-mano').count()==0,'la mano se va al tocar')
    ok(f.evaluate("state.game.history().length")>=1 and f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ avanza solo')
    f.click('#b-play');ok(not f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ se detiene')
    f.click('#ap-ver');ok(f.is_visible('#ap-indice') and not f.is_visible('.board'),'«Apartados» vuelve al índice')
    # recorrido completo de las 30, paso a paso
    r=f.evaluate("""async()=>{
      const malos=[];let pasos=0;soundOn=false;
      for(const a of APERTURAS){
        const sig=document.getElementById('b-sig');
        for(const p of ['m','o','f','c','x','k'].concat(a.l.map((l,i)=>['l',i]))){
          apAbrir(a.id,p[0],p[1]);const rot=()=>document.getElementById('ap-rotulo').textContent,r0=rot();let s=0;
          while(!sig.disabled&&s++<60){sig.click();pasos++;
            const t=document.getElementById('ap-dicho').textContent.trim();
            if(!t||/undefined|null|NaN/.test(t))malos.push(a.id+': '+t);
            if(rot()!==r0)malos.push(a.id+' '+p+' cambió de apartado');}
          sig.click();if(rot()!==r0)malos.push(a.id+' '+p+' se pasó');
          if(!/^Fin/.test((document.querySelector('.ap-cab-t strong')||{}).textContent))malos.push(a.id+' '+p+' no avisa el final');
          if(p[0]==='l'&&state.game.history().join(' ')!==a.l[p[1]][1])malos.push(a.id+' línea '+p[1]);
          await new Promise(r=>setTimeout(r,0));
        }
        const e=JSON.parse(localStorage.getItem('aa_aperturas_v1')||'{}').items||{};
        if(!e[a.id]||!e[a.id].s)malos.push(a.id+' no quedó estudiada');
      }
      return {malos,pasos};}""")
    ok(not r['malos'],f"las 30 lecciones se recorren enteras ({r['pasos']} pasos) {r['malos'][:4]}")
    # señales: dentro del tablero y en cada idea
    g.evaluate("document.getElementById('c-mov-btn').click()");g.reload();g.wait_for_timeout(1800);f=marco()
    r=f.evaluate("""async()=>{const m=[];let n=0;
      for(const a of APERTURAS)for(const c of 'ofc'){for(let i=0;i<a[c].length;i++){apAbrir(a.id,c);apIr(i);await new Promise(r=>setTimeout(r,1500));
        const q=(a[c][i][1]||'').split(/\\s+/).filter(Boolean).length,h=document.querySelectorAll('.ap-dibujo g,.ap-casilla,.ap-foco').length;n+=h;if(h!==q)m.push(a.id+c+i+' '+h+'/'+q);if(a.id>'d')break;}if(a.id>'d')break;}
      return {m,n};}""")
    ok(not r['m'],f"cada señal se dibuja ({r['n']}) {r['m'][:5]}")
    g.evaluate("document.getElementById('c-mov-btn').click()");g.reload();g.wait_for_timeout(1800);f=marco()
    # jugada brillante y mate
    f.evaluate("apAbrir('italiana','k')");f.click('#b-sig');g.wait_for_timeout(700)
    ok(f.locator('.pt-escena').count()==1,'«!!» enciende la animación brillante');g.wait_for_timeout(2300);ok(f.locator('.pt-clave').count()==1,'queda el sello «!!»')
    f.evaluate("apIr(5)");ok(f.evaluate("state.game.in_checkmate()") and f.locator('.mate-badge').count()==1,'el truco termina en mate')
    # apartados y líneas: nada cambia solo
    R="document.getElementById('ap-rotulo').textContent"
    f.evaluate("apAbrir('italiana')");ok([x.inner_text() for x in f.locator('#ap-indice h3').all()]==['La base','Error y truco','Otras líneas'],'el índice tiene tres grupos')
    ok(f.inner_text('.ap-fila >> nth=0').split('\n')[:2]==['Giuoco Pianissimo','Línea principal · 6 jugadas'],'la línea principal lleva su nombre')
    f.click('.ap-fila:has-text("Gambito Evans")');ok(f.evaluate(R)=='Línea 1 de 3Gambito Evans','sobre el tablero dice qué línea es y cuántas hay')
    f.click('#b-play');g.wait_for_timeout(24000)
    ok(f.evaluate(R).endswith('Gambito Evans') and f.is_disabled('#b-sig') and not f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ se detiene al terminar y › queda apagado')
    ok(f.inner_text('.ap-cab-t strong')=='Fin de la línea','avisa «Fin de la línea»')
    g.keyboard.press('ArrowRight');f.evaluate("document.querySelector('.board').focus?.()");ok(f.evaluate(R).endswith('Gambito Evans'),'las teclas tampoco se pasan')
    ok(f.locator('.ap-texto button').count()==0,'al acabar no aparece ningún botón que lleve a otro apartado')
    f.click('#b-play');g.wait_for_timeout(200);ok(f.is_disabled('#b-ini') and f.evaluate("document.getElementById('b-play').className")=='play' and f.evaluate(R).endswith('Gambito Evans'),'Repetir deja la misma línea al principio, sin reproducir')
    ok(g.evaluate("PC_ANDROID_BACK()") is True and f.is_visible('#ap-indice'),'Atrás de Android vuelve al índice')
    ok(f.locator('.ap-fila:has-text("Gambito Evans") .hecho').count()==1,'y lo terminado lleva un visto')
    f.click('[data-ir=proxima]');ok(f.inner_text('#ap-hero h2')=='Apertura Española','abajo del índice se pasa a otra apertura')
    # tocar › muchas veces seguidas en el mismo punto de la pantalla nunca cambia de apartado
    malos=[]
    for w,h in [(320,568),(393,714),(430,780)]:
        g.set_viewport_size({'width':w,'height':h})
        for a,q in [('italiana',"'m'"),('italiana',"'o'"),('espanola',"'k'"),('caro-kann',"'x'"),('caro-kann',"'l',1"),('siciliana',"'c'")]:
            f.evaluate(f"apAbrir('{a}',{q})");g.wait_for_timeout(60);f.evaluate("document.querySelector('#b-sig').scrollIntoView({block:'end'})")
            r0=f.evaluate(R);b0=f.locator('#b-sig').bounding_box();x,y=b0['x']+b0['width']/2,b0['y']+b0['height']/2
            for _ in range(26): g.mouse.click(x,y)
            b1=f.locator('#b-sig').bounding_box()
            if f.evaluate(R)!=r0 or not f.is_disabled('#b-sig') or abs(b1['y']-b0['y'])>.6: malos.append((w,a,q,b1['y']-b0['y']))
    ok(not malos,f'26 toques seguidos en › se quedan en el apartado y el botón no se mueve {malos}');g.set_viewport_size({'width':390,'height':844})
    # motor y variante propia
    f.evaluate("apAbrir('italiana','m')");f.evaluate("apIr(5)");f.evaluate("document.querySelector('#b-motor').click()");g.wait_for_timeout(3500)
    ok(any(ch.isdigit() for ch in f.inner_text('#eng-eval')),'Stockfish evalúa: '+f.inner_text('#eng-eval'))
    f.evaluate("tryMove('f8','e7')");ok('Tu variante' in f.inner_text('#pt-var'),'se puede probar otra jugada');f.click('#b-volver')
    ok(f.evaluate("state.game.history().length")==5,'«Volver al apartado»')
    f.evaluate("tryMove('f8','c5')");ok(f.locator('#pt-var small').count()==0 and f.evaluate("state.game.history().length")==6,'la jugada de la lección avanza la lección')
    f.evaluate("document.querySelector('#b-motor').click()")
    # favoritas
    f.click('#ap-ver');f.click('#pt-guardar');ok(f.inner_text('#pt-guardar span')=='Guardada','se guarda en favoritas')
    f.click('#pt-atras');f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'aparece en Favoritas')
    f.fill('#pt-busca','italian');ok(f.locator('.pt-item').count()==1,'el buscador encuentra');f.fill('#pt-busca','zzz');ok('Ninguna' in f.inner_text('#pt-rejilla'),'y avisa si no hay')
    g.reload();g.wait_for_timeout(1800);f=marco();f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'sigue tras recargar')
    f.evaluate("document.querySelector('.tab[data-v=e]').click()");ok(f.locator('.pt-item').count()==30,'Estudiadas: 30')
    # las piezas dentro del texto miden como una letra, en la lista y en la lección
    GRANDES="[...document.querySelectorAll('.fig svg')].filter(e=>{const r=e.getBoundingClientRect(),h=parseFloat(getComputedStyle(e.closest('.fig').parentNode).fontSize);return r.width&&(r.height>h*1.8||r.height<h*.6)}).length"
    for v in 'wbef':
        f.evaluate(f"document.querySelector('.tab[data-v={v}]').click()");n=f.locator('.pt-carta .fig svg').count();alto=f.evaluate("Math.max(...[...document.querySelectorAll('.pt-carta')].map(e=>e.offsetHeight))")
        ok(f.evaluate(GRANDES)==0 and alto<190,f'pestaña {v}: {n} piezas en el texto con buen tamaño, tarjeta más alta {alto}px')
    f.evaluate("apAbrir('italiana','m')");f.evaluate("apIr(5);PCIntro.cortar()");g.wait_for_timeout(300);ok(f.locator('.k-jug .fig svg').count()==1 and f.evaluate(GRANDES)==0,'y en la explicación también');f.click('#pt-atras');f.click('#pt-atras')
    # tamaños: nada se sale y los controles se ven
    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1280,800),(1920,1080)]:
        g.set_viewport_size({'width':w,'height':h})
        for q in ["apAbrir('india-de-dama','l',1)","apAbrir('caro-kann')"]:
            f.evaluate(q);g.wait_for_timeout(250)
            s=f.evaluate("document.documentElement.scrollWidth-innerWidth");t=f.evaluate("(()=>{const r=document.querySelector('#board').getBoundingClientRect();return Math.abs(r.width-r.height)})()")
            if s>0 or t>1: ok(False,f'{w}×{h}: se sale {s}px, tablero {t}')
        f.click('#pt-atras');g.wait_for_timeout(200);s=f.evaluate("document.documentElement.scrollWidth-innerWidth");ok(s<=0,f'{w}×{h} sin desbordes')
    ok(not err,'sin errores de JavaScript '+str(err[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
