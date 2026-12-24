#!/usr/bin/env python3
"""Recorre la sección Finales de peones en un navegador. Uso: python3 -m http.server 8765 (en la raíz) y luego python3 tools/finales/prueba_finales.py"""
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
    g.goto('http://localhost:8765/index.html?metodo=6&final=recto-atras');g.wait_for_timeout(2500);f=marco()
    ok(f.inner_text('#pt-total')=='Retroceder en línea recta','enlace directo a un final')
    ok(f.evaluate("state.orient")=='b','se ve del lado de quien se salva')
    ok(f.locator('.ap-fila .ap-mano').count()==1,'la mano enseña a tocar un apartado')
    f.click('.ap-fila >> nth=0');ok(f.evaluate("state.game.fen().split(' ')[0]")=='8/8/8/4k3/4P3/4K3/8/8','empieza en su posición, no en la inicial')
    f.click('#b-sig');ok('1… ' in f.inner_text('.ap-san'),'si juegan negras, la primera jugada es «1…»')
    f.click('#b-sig');ok('2. ' in f.inner_text('.ap-san'),'y después «2.»')
    r=f.evaluate("""async()=>{
      const malos=[];let pasos=0;soundOn=false;const F=x=>x.split(' ').length>2?x:x+' - - 0 1';
      for(const a of FINALES){
        const sig=document.getElementById('b-sig'),partes=['m','o','f','c','x'].concat(a.k?['k']:[],a.l.map((l,i)=>['l',i]));
        for(const p of partes){
          apAbrir(a.id,p[0],p[1]);const rot=()=>document.getElementById('ap-rotulo').textContent,r0=rot();let s=0;
          while(!sig.disabled&&s++<60){sig.click();pasos++;
            const t=document.getElementById('ap-dicho').textContent.trim();
            if(!t||/undefined|null|NaN/.test(t))malos.push(a.id+': '+t);
            if(rot()!==r0)malos.push(a.id+' '+p+' cambió de apartado');}
          if(!/^Fin/.test((document.querySelector('.ap-cab-t strong')||{}).textContent))malos.push(a.id+' '+p+' no avisa el final');
          const e=p[0]==='l'?a.l[p[1]]:0,L=p[0]==='l'?e[1]:p[0]==='x'||p[0]==='k'?(a[p[0]].a+' '+a[p[0]].m.split('\\n').map(r=>r.split('|')[0].trim().replace(/[!?]+$/,'')).join(' ')).trim():p[0]==='m'?a.m.split('\\n').map(r=>r.split('|')[0].trim().replace(/[!?]+$/,'')).join(' '):null;
          if(L){const h=new Chess(F(p[0]==='l'?e[4]||a.F:(p[0]==='m'?0:a[p[0]].F)||a.F));L.split(' ').forEach(m=>h.move(m));if(h.fen()!==state.game.fen())malos.push(a.id+' '+p+' posición final');}
          else{const u=a[p[0]][a[p[0]].length-1];if(u[3]&&state.game.fen().split(' ')[0]!==u[3].split(' ')[0])malos.push(a.id+' '+p+' posición propia');}
          await new Promise(r=>setTimeout(r,0));
        }
        const e=JSON.parse(localStorage.getItem('aa_finpeones_v1')||'{}').items||{};
        if(!e[a.id]||!e[a.id].s)malos.push(a.id+' no quedó estudiado');
      }
      return {malos,pasos};}""")
    ok(not r['malos'],f"las 18 lecciones se recorren enteras ({r['pasos']} pasos) {r['malos'][:5]}")
    r=f.evaluate("""async()=>{const m=[];let n=0;
      for(const a of FINALES)for(const c of 'ofc')for(let i=0;i<a[c].length;i++){apAbrir(a.id,c);apIr(i);
        const q=(a[c][i][1]||'').split(/\\s+/).filter(Boolean).length;await new Promise(r=>setTimeout(r,260+q*440));
        const h=document.querySelectorAll('.ap-dibujo g,.ap-casilla,.ap-zona,.es-traza').length;n+=h;if(h!==q)m.push(a.id+c+i+' '+h+'/'+q);}
      return {m,n};}""")
    ok(not r['m'],f"cada señal se dibuja ({r['n']}) {r['m'][:5]}")
    f.evaluate("apAbrir('ruptura','m')");f.click('#b-sig');g.wait_for_timeout(700);ok(f.locator('.pt-escena').count()==1,'«!!» enciende la animación brillante')
    f.evaluate("apAbrir('oposicion','m')");f.evaluate("document.querySelector('#b-motor').click()");g.wait_for_timeout(2500)
    ok(any(ch.isdigit() for ch in f.inner_text('#eng-eval')) or '#' in f.inner_text('#eng-eval') or 'ate' in f.inner_text('#eng-eval'),'Stockfish evalúa: '+f.inner_text('#eng-eval'))
    f.evaluate("tryMove('e7','f8')");ok('1… ' in f.inner_text('#pt-var'),'variante propia bien numerada: '+f.inner_text('#pt-var'))
    f.evaluate("tryMove('e5','e6')");ok(f.evaluate("state.game.fen().split(' ')[0]")=='5k2/8/4K3/8/4P3/8/8/8','y sale de la posición del final');f.click('#b-volver');f.evaluate("document.querySelector('#b-motor').click()")
    f.click('#ap-ver');f.click('#pt-guardar');ok(f.inner_text('#pt-guardar span')=='Guardado','se guarda en favoritos')
    f.click('#pt-atras');f.evaluate("document.querySelector('.tab[data-v=f]').click()");ok(f.locator('.pt-item').count()==1,'aparece en Favoritos')
    f.evaluate("document.querySelector('.tab[data-v=e]').click()");ok(f.locator('.pt-item').count()==18,'Estudiados: 18')
    f.evaluate("document.querySelector('.tab[data-v=g]').click()");n=f.locator('.pt-item').count();f.evaluate("document.querySelector('.tab[data-v=s]').click()");ok(n==12 and f.locator('.pt-item').count()==6,'12 para ganar y 6 para salvar')
    ok(g.evaluate("(document.querySelector('#menu-button').click(),1)")==1,'abre el menú');g.wait_for_timeout(700);ok(g.inner_text('.app-choice[data-app="6"] .ac-cifra')=='18 / 18','el menú cuenta 18 / 18');g.keyboard.press('Escape');g.wait_for_timeout(500)
    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1280,800)]:
        g.set_viewport_size({'width':w,'height':h})
        for q in ["apAbrir('cerrar-paso','m')","apAbrir('oposicion-lejana')"]:
            f.evaluate(q);g.wait_for_timeout(250);s=f.evaluate("document.documentElement.scrollWidth-innerWidth")
            if s>0: ok(False,f'{w}×{h}: se sale {s}px')
        f.click('#pt-atras');g.wait_for_timeout(200);s=f.evaluate("document.documentElement.scrollWidth-innerWidth");ok(s<=0,f'{w}×{h} sin desbordes')
    ok(not err,'sin errores de JavaScript '+str(err[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
