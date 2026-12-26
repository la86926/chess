#!/usr/bin/env python3
"""Recorre la sección Estructuras de peones en un navegador. Uso: python3 -m http.server 8765 (en la raíz) y luego python3 tools/estructuras/prueba_estructuras.py"""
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
    marco=lambda:[x for x in g.frames if 'index6' in x.url][0]
    g.goto('http://localhost:8765/index.html?metodo=6&estructura=erizo');g.wait_for_timeout(2500);f=marco()
    ok(f.inner_text('#pt-total')=='El erizo','enlace directo a una estructura')
    ok(f.evaluate("state.orient")=='b','se ve del lado de quien la forma')
    ok(f.locator('.ap-fila .ap-mano').count()==1,'la mano enseña a tocar un apartado')
    r=f.evaluate("""async()=>{
      const m=[],n={w:0,b:0},cor={w:0,b:0};
      for(const a of ESTRUCTURAS)for(const p of ['m','o','f','w','c','b','x'].concat(a.l.map((l,i)=>['l',i]))){
        apAbrir(a.id,p[0],p[1]);const v=state.orient;n[v]++;
        let q={f:'w',w:'w',c:'b',b:'b'}[p[0]]||a.y;
        if(p[0]==='l')q=(a.l[p[1]][3]||{}).y||a.y;
        if(p[0]==='x'){while(!document.getElementById('b-sig').disabled&&!document.querySelector('.ap-signo:is(.mala,.grave,.duda)'))document.getElementById('b-sig').click();q=state.game.turn();}
        if(v!==q||document.querySelector('#board .sq').dataset.sq!==(q==='w'?'a8':'h1'))m.push(a.id+' '+p+' '+v);
      }
      for(const a of ESTRUCTURAS)for(const c of 'fc')for(let i=0;i<a[c].length;i++){
        if(!/^-?[>~]?[a-h]/.test(a[c][i][1]))continue;apAbrir(a.id,c);apIr(i+1);await new Promise(r=>setTimeout(r,480));
        const x=a[c][i][1].split(' ')[0].replace(/[->~]/g,''),z=state.game.get(x.slice(0,2)),g=document.querySelector('.ap-dibujo g');if(!z||!g)continue;
        cor[z.color]++;if(g.classList.contains('mia')!==(z.color===state.orient))m.push('color '+a.id+c+i);
      }
      return {m,n,cor};}""")
    ok(not r['m'],f"cada apartado se mira desde quien lo gana y sus flechas van en verde {r}")
    f.evaluate("apAbrir('carlsbad','w')");f.click('#b-fin');ok(f.evaluate("document.getElementById('b-sig').disabled&&document.getElementById('b-fin').disabled&&!!state.game.get('e5')"),'«al final» lleva a la última posición')
    ok(not f.evaluate("((JSON.parse(localStorage.getItem('aa_estructuras_vistos')||'{}')).carlsbad||[]).includes('w')"),'y saltar no lo marca como terminado');f.click('#b-ini');ok(f.evaluate("document.getElementById('b-ini').disabled"),'«al principio» vuelve')
    E="(()=>{const b=document.getElementById('b-play');return [b.getAttribute('aria-label'),b.offsetWidth,b.offsetHeight,getComputedStyle(b.querySelector('.i-rep')).display,getComputedStyle(b.querySelector('.i-play')).display]})()"
    ok(f.evaluate(E)==['Reproducir',50,50,'none','block'],'al principio el botón dice Reproducir')
    f.click('#b-fin');ok(f.evaluate(E)==['Repetir',50,50,'grid','none'],'al terminar se convierte en Repetir y sigue cuadrado')
    f.click('#b-play');g.wait_for_timeout(2500);ok(f.evaluate("document.getElementById('b-ini').disabled") and f.evaluate(E)==['Reproducir',50,50,'none','block'],'Repetir vuelve al principio, no reproduce y el botón queda en ▶')
    f.click('#b-play');ok(f.evaluate(E)[0]=='Pausar','▶ reproduce');f.click('#b-play');ok(f.evaluate(E)[0]=='Reproducir','y se pausa')
    ok(f.evaluate("(()=>{for(const a of ESTRUCTURAS)for(const c of ['m','w','b','x']){apAbrir(a.id,c);for(let i=0;i<40&&!document.getElementById('b-sig').disabled;i++){document.getElementById('b-sig').click();if(/ (va|avanza|toma en|avanza a) /.test(' '+[...document.querySelectorAll('#ap-dicho p:not(.pt-oculto)')].map(e=>e.textContent).join('')+' ')&&/^(El|La) \\S+ (va a|avanza a|toma en) [a-h][1-8]/.test(document.querySelector('#ap-dicho p').textContent))return a.id+c+i;}}return ''})()")=='','ninguna jugada repite con palabras lo que ya se ve');f.evaluate("apAbrir('carlsbad','w')")
    f.evaluate("apAbrir('francesa','w');apIr(5)");ok(f.inner_text('#ap-dicho .ap-cab-t')=='' and f.evaluate("document.querySelector('#ap-dicho p').className")=='pt-oculto','sin comentario, el recuadro queda en blanco');f.evaluate("apAbrir('carlsbad','w')")
    f.evaluate("apAbrir('carlsbad','o')");g.wait_for_timeout(2600)
    OP="async id=>{const r=[],t0=performance.now();document.getElementById(id).click();while(performance.now()-t0<700){await new Promise(requestAnimationFrame);r.push(+getComputedStyle(document.querySelector('.sq[data-sq=g1] .pc')).opacity)}return Math.max(...r)}"
    r=[f.evaluate(OP,i) for i in ('b-sig','b-sig','b-ant','b-ini')];ok(max(r)<.12,f'en el esqueleto las piezas no parpadean al avanzar ni al retroceder {r}');f.evaluate("apAbrir('carlsbad','w')");f.wait_for_timeout(1900) if hasattr(f,'wait_for_timeout') else g.wait_for_timeout(1900);ok(f.evaluate("+getComputedStyle(document.querySelector('.sq[data-sq=e2] .pc')).opacity")==1,'y al salir vuelven del todo')
    m=f.evaluate("['b-ini','b-sig','b-ant'].map(i=>document.getElementById(i).offsetWidth)");ok(m[1]>=1.9*m[0] and m[2]>=1.9*m[0],f'‹ y › miden el doble {m}')
    c=f.evaluate("['b-play','b-ini','b-fin','b-flip','b-sound'].map(i=>{const e=document.getElementById(i);return [e.offsetWidth,e.offsetHeight]})");ok(all(x==y for x,y in c),f'los botones de icono son cuadrados {c}')
    o=f.evaluate("[...document.querySelectorAll('.pt-fila button')].filter(e=>e.offsetWidth).sort((a,b)=>a.getBoundingClientRect().x-b.getBoundingClientRect().x).map(e=>e.id)");ok(o==['b-motor','b-flip','b-sound','ap-ver'],f'orden de la fila: Stockfish, girar, silencio y Apartados {o}')
    r=f.evaluate("""async()=>{
      const malos=[];let pasos=0;soundOn=false;const L=t=>t.split('\\n').map(r=>r.split('|')[0].trim().replace(/[!?]+$/,''));
      for(const a of ESTRUCTURAS){
        const sig=document.getElementById('b-sig'),base=L(a.m),partes=['m','o','f','w','c','b','x'].concat(a.l.map((l,i)=>['l',i]));
        for(const p of partes){
          apAbrir(a.id,p[0],p[1]);const rot=()=>document.getElementById('ap-rotulo').textContent,r0=rot();let s=0;
          while(!sig.disabled&&s++<70){sig.click();pasos++;
            const t=document.getElementById('ap-dicho').textContent.trim();
            if(!t||/undefined|null|NaN/.test(t))malos.push(a.id+': '+t);
            if(rot()!==r0)malos.push(a.id+' '+p+' cambió de apartado');}
          if(!/^Fin/.test((document.querySelector('.ap-cab-t strong')||{}).textContent))malos.push(a.id+' '+p+' no avisa el final');
          let j=base;if(p[0]==='l')j=a.l[p[1]][1].split(' ');
          else if('wbx'.includes(p[0])){const e=a[p[0]],x=e.a||'+';j=(x[0]==='+'?base.concat(x.slice(1).split(' ')):x.split(' ')).filter(Boolean).concat(L(e.m));}
          const h=new Chess();j.forEach(m=>h.move(m));if(h.fen()!==state.game.fen())malos.push(a.id+' '+p+' posición final');
          await new Promise(r=>setTimeout(r,0));
        }
        const e=JSON.parse(localStorage.getItem('aa_estructuras_v1')||'{}').items||{};
        if(!e[a.id]||!e[a.id].s)malos.push(a.id+' no quedó estudiada');
      }
      return {malos,pasos};}""")
    ok(not r['malos'],f"las 16 lecciones se recorren enteras ({r['pasos']} pasos) {r['malos'][:5]}")
    g.emulate_media(reduced_motion='reduce') # sin animaciones todo se dibuja de una vez
    r=f.evaluate("""async()=>{const m=[];let n=0;
      for(const a of ESTRUCTURAS)for(const c of 'ofc')for(let i=0;i<a[c].length;i++){apAbrir(a.id,c);apIr(c==='o'?i:i+1);await new Promise(r=>setTimeout(r,20));
        const l=a[c][i][1].split(/\\s+/),q=l.filter(x=>!/[\\^=]/.test(x[0])).length,h=document.querySelectorAll('.ap-dibujo g,.ap-casilla,.ap-foco').length;n+=h;if(h!==q)m.push(a.id+c+i+' '+h+'/'+q);
        if(!document.querySelector('.ap-esqueleto'))m.push(a.id+c+i+' sin cadenas');
        const dichas=new Set(l.join(' ').match(/[a-h][1-8]/g)||[]);
        document.querySelectorAll('#board .sq').forEach(e=>{const z=state.game.get(e.dataset.sq),x=e.querySelector('.pc');if(z&&x.classList.contains('ap-fuera')!==(z.type!=='p'&&!dichas.has(e.dataset.sq)))m.push(a.id+c+i+' '+e.dataset.sq);});
        if(document.querySelector('#board .sq.last'))m.push(a.id+c+i+' resalta una jugada');}
      return {m,n};}""")
    ok(not r['m'],f"cada señal se dibuja y solo se ven los peones y la pieza del plan ({r['n']}) {r['m'][:5]}")
    r=f.evaluate("""()=>{const m=[];for(const a of ESTRUCTURAS)for(const c of 'fc'){apAbrir(a.id,c);if(!/La misma posición/.test(document.getElementById('ap-dicho').textContent))m.push(a.id+c);apIr(1);if(!/Idea 1/.test(document.getElementById('ap-dicho').textContent)||!/Misma posición/.test(document.getElementById('ap-dicho').textContent))m.push(a.id+c+1);}
      const v={};for(const a of ESTRUCTURAS)for(const c of 'wbx'){apAbrir(a.id,c);const t=(document.querySelector('.ap-misma')||{}).textContent;v[t]=(v[t]||0)+1;}return {m,v};}""")
    ok(not r['m'] and 'undefined' not in r['v'],f"cada apartado dice si es la misma posición {r['v']} {r['m'][:4]}")
    g.emulate_media(reduced_motion='no-preference')
    f.evaluate("apAbrir('stonewall','c');apIr(3)");f.click('#b-motor');g.wait_for_timeout(900);ok(f.evaluate("document.querySelectorAll('.ap-fuera').length")==0,'con Stockfish vuelven todas las piezas');f.click('#b-motor');g.wait_for_timeout(300);ok(f.evaluate("document.querySelectorAll('.ap-fuera').length")>5,'y al apagarlo se van otra vez')
    f.evaluate("apAbrir('carlsbad','w')");f.evaluate("document.querySelector('#b-motor').click()");g.wait_for_timeout(2500)
    ok(any(ch.isdigit() for ch in f.inner_text('#eng-eval')),'Stockfish evalúa: '+f.inner_text('#eng-eval'))
    f.evaluate("tryMove('b2','b4')");ok('11. ' in f.inner_text('#pt-var'),'se puede probar otra jugada: '+f.inner_text('#pt-var'));f.click('#b-volver');f.evaluate("document.querySelector('#b-motor').click()")
    f.click('#ap-ver');f.click('#pt-guardar');ok(f.inner_text('#pt-guardar span')=='Guardada','se guarda en favoritas')
    f.click('#pt-atras');f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'aparece en Favoritas')
    f.evaluate("document.querySelector('.tab[data-v=e]').click()");ok(f.locator('.pt-item').count()==16,'Estudiadas: 16')
    f.evaluate("document.querySelector('.tab[data-v=c]').click()");n=f.locator('.pt-item').count();f.evaluate("document.querySelector('.tab[data-v=a]').click()");ok(n==6 and f.locator('.pt-item').count()==10,'6 cerradas y 10 abiertas')
    g.evaluate("document.querySelector('#menu-button').click()");g.wait_for_timeout(700);ok(g.inner_text('.app-choice[data-app="6"] .ac-cifra')=='16 / 16','el menú cuenta 16 / 16');g.keyboard.press('Escape');g.wait_for_timeout(500)
    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1280,800)]:
        g.set_viewport_size({'width':w,'height':h})
        for q in ["apAbrir('espanola-cambio','m')","apAbrir('nimzo-doblados')"]:
            f.evaluate(q);g.wait_for_timeout(250);s=f.evaluate("document.documentElement.scrollWidth-innerWidth")
            if s>0: ok(False,f'{w}×{h}: se sale {s}px')
        f.click('#pt-atras');g.wait_for_timeout(200);s=f.evaluate("document.documentElement.scrollWidth-innerWidth");ok(s<=0,f'{w}×{h} sin desbordes')
    ok(not err,'sin errores de JavaScript '+str(err[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
