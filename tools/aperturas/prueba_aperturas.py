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
    ok(f.locator('.ap-mano').count()==1,'la mano enseña el botón ▶ la primera vez')
    f.click('#b-play');g.wait_for_timeout(4200)
    ok(f.locator('.ap-mano').count()==0,'la mano se va al tocar')
    ok(f.evaluate("state.game.history().length")>=1 and f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ avanza solo')
    f.click('#b-play');ok(not f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ se detiene')
    # recorrido completo de las 30, paso a paso
    r=f.evaluate("""async()=>{
      const malos=[];let pasos=0;soundOn=false;
      for(const a of APERTURAS){
        apAbrir(a.id);let seguro=0;
        while(!document.getElementById('b-sig').disabled&&seguro++<400){
          document.getElementById('b-sig').click();pasos++;
          const t=document.getElementById('ap-dicho').textContent.trim();
          if(!t||/undefined|null|NaN/.test(t))malos.push(a.id+': '+t);
          if(pasos%25===0)await new Promise(r=>setTimeout(r,0));
        }
        for(let i=0;i<a.l.length;i++){apAbrir(a.id,'l',i);let s=0;
          while(!document.getElementById('b-sig').disabled&&s++<60){document.getElementById('b-sig').click();pasos++;}
          if(state.game.history().join(' ')!==a.l[i][1])malos.push(a.id+' línea '+i);
          if(!document.querySelector('.ap-fin button'))malos.push(a.id+' línea '+i+' sin final');}
        const e=JSON.parse(localStorage.getItem('aa_aperturas_v1')||'{}').items||{};
        if(!e[a.id]||!e[a.id].s)malos.push(a.id+' no quedó estudiada');
      }
      return {malos,pasos};}""")
    ok(not r['malos'],f"las 30 lecciones se recorren enteras ({r['pasos']} pasos) {r['malos'][:4]}")
    # señales: dentro del tablero y en cada idea
    r=f.evaluate("""async()=>{const m=[];let n=0;
      for(const a of APERTURAS)for(const c of 'ofc'){for(let i=0;i<a[c].length;i++){apAbrir(a.id,c);apIr(i);await new Promise(r=>setTimeout(r,1500));
        const q=(a[c][i][1]||'').split(/\\s+/).filter(Boolean).length,h=document.querySelectorAll('.ap-dibujo g,.ap-casilla').length;n+=h;if(h!==q)m.push(a.id+c+i+' '+h+'/'+q);if(a.id>'d')break;}if(a.id>'d')break;}
      return {m,n};}""")
    ok(not r['m'],f"cada señal se dibuja ({r['n']}) {r['m'][:5]}")
    # volver atrás entre capítulos
    f.evaluate("apAbrir('italiana','o')");f.click('#b-ant');g.wait_for_timeout(200)
    ok(f.get_attribute('.ap-caps [aria-pressed=true]','data-c')=='m' and f.evaluate("state.game.history().length")==12,'«anterior» vuelve al final del capítulo previo')
    # jugada brillante y mate
    f.evaluate("apAbrir('italiana','k')");f.click('#b-sig');g.wait_for_timeout(700)
    ok(f.locator('.pt-escena').count()==1,'«!!» enciende la animación brillante');g.wait_for_timeout(2300);ok(f.locator('.pt-clave').count()==1,'queda el sello «!!»')
    f.evaluate("apIr(5)");ok(f.evaluate("state.game.in_checkmate()") and f.locator('.mate-badge').count()==1,'el truco termina en mate')
    # líneas
    f.evaluate("apAbrir('italiana','l')");ok(f.locator('.ap-lineas button').count()==3,'apartado Líneas');f.click('.ap-lineas button >> nth=0')
    f.evaluate("apIr(1)");ok(f.evaluate("state.game.history().slice(-1)[0]")=='b4','el Gambito Evans parte de donde se aparta')
    TIRA="document.querySelector('.ap-tira [aria-pressed=true]').textContent"
    ok(f.evaluate(TIRA)=='1Gambito Evans' and f.locator('.ap-tira button').count()==3,'la tira dice en qué línea estás y cuáles hay')
    ok('Línea 1 de 3' in f.inner_text('#ap-dicho'),'y la explicación también: Línea 1 de 3')
    f.evaluate("document.querySelector('#b-play').click()");g.wait_for_timeout(14500)
    ok(f.evaluate(TIRA).endswith('Gambito Evans') and f.is_disabled('#b-sig') and not f.evaluate("document.querySelector('#b-play').classList.contains('on')"),'▶ se detiene al terminar la línea, sin saltar a otra')
    ok(f.inner_text('.ap-fin button')=='Siguiente línea: Giuoco Piano clásico','al final ofrece la siguiente por su nombre');f.click('.ap-fin button')
    ok(f.evaluate(TIRA)=='2Giuoco Piano clásico','y al tocarla se abre')
    f.click('[data-ir=proxima]');ok(f.evaluate(TIRA)=='3Defensa Húngara' and f.inner_text('#ap-nombre')=='Apertura Italiana','«Siguiente» cambia de línea, no de apertura')
    ok(f.is_disabled('[data-ir=proxima]'),'en la última línea no salta a otra apertura');f.click('.ap-tira button >> nth=0');ok(f.evaluate(TIRA).endswith('Gambito Evans'),'la tira cambia de línea con un toque')
    ok(g.evaluate("PC_ANDROID_BACK()") is True and f.locator('.ap-lineas').count()==1,'Atrás de Android vuelve a la lista de líneas')
    f.evaluate("apAbrir('italiana')");ok(f.inner_text('[data-ir=proxima] b')=='Española','fuera de Líneas, «Siguiente» dice qué apertura viene')
    # motor y variante propia
    f.evaluate("apAbrir('italiana')");f.evaluate("apIr(5)");f.evaluate("document.querySelector('#b-motor').click()");g.wait_for_timeout(3500)
    ok(any(ch.isdigit() for ch in f.inner_text('#eng-eval')),'Stockfish evalúa: '+f.inner_text('#eng-eval'))
    f.evaluate("tryMove('f8','e7')");ok('Tu variante' in f.inner_text('#pt-var'),'se puede probar otra jugada');f.click('#b-volver')
    ok(f.evaluate("state.game.history().length")==5,'«Volver a la lección»')
    f.evaluate("tryMove('f8','c5')");ok(f.locator('#pt-var small').count()==0 and f.evaluate("state.game.history().length")==6,'la jugada de la lección avanza la lección')
    f.evaluate("document.querySelector('#b-motor').click()")
    # favoritas
    f.click('#pt-guardar');ok(f.inner_text('#pt-guardar span')=='Guardada','se guarda en favoritas')
    f.click('#pt-atras');f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'aparece en Favoritas')
    f.fill('#pt-busca','italian');ok(f.locator('.pt-item').count()==1,'el buscador encuentra');f.fill('#pt-busca','zzz');ok('Ninguna' in f.inner_text('#pt-rejilla'),'y avisa si no hay')
    g.reload();g.wait_for_timeout(1800);f=marco();f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'sigue tras recargar')
    f.evaluate("document.querySelector('.tab[data-v=e]').click()");ok(f.locator('.pt-item').count()==30,'Estudiadas: 30')
    # las piezas dentro del texto miden como una letra, en la lista y en la lección
    GRANDES="[...document.querySelectorAll('.fig svg')].filter(e=>{const r=e.getBoundingClientRect(),h=parseFloat(getComputedStyle(e.closest('.fig').parentNode).fontSize);return r.width&&(r.height>h*1.8||r.height<h*.6)}).length"
    for v in 'wbef':
        f.evaluate(f"document.querySelector('.tab[data-v={v}]').click()");n=f.locator('.pt-carta .fig svg').count();alto=f.evaluate("Math.max(...[...document.querySelectorAll('.pt-carta')].map(e=>e.offsetHeight))")
        ok(f.evaluate(GRANDES)==0 and alto<190,f'pestaña {v}: {n} piezas en el texto con buen tamaño, tarjeta más alta {alto}px')
    f.evaluate("apAbrir('italiana')");f.evaluate("apIr(5)");ok(f.locator('.ap-san .fig svg').count()==1 and f.evaluate(GRANDES)==0,'y en la explicación también');f.click('#pt-atras')
    # tamaños: nada se sale y los controles se ven
    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1280,800),(1920,1080)]:
        g.set_viewport_size({'width':w,'height':h})
        for q in ["apAbrir('india-de-dama')","apAbrir('gambito-de-dama','l')","apAbrir('caro-kann','l',1)"]:
            f.evaluate(q);g.wait_for_timeout(250)
            s=f.evaluate("document.documentElement.scrollWidth-innerWidth");t=f.evaluate("(()=>{const r=document.querySelector('#board').getBoundingClientRect();return Math.abs(r.width-r.height)})()")
            if s>0 or t>1: ok(False,f'{w}×{h}: se sale {s}px, tablero {t}')
        f.click('#pt-atras');g.wait_for_timeout(200);s=f.evaluate("document.documentElement.scrollWidth-innerWidth");ok(s<=0,f'{w}×{h} sin desbordes')
    ok(not err,'sin errores de JavaScript '+str(err[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
