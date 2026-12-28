#!/usr/bin/env python3
"""Escenas animadas (pc-escena.js): se recorren las 219 lecciones de Aprende.
   Uso: python3 tools/prueba_escenas.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
    c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}")
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.goto('http://localhost:8765/index3.html');g.wait_for_timeout(1500)
    r=g.evaluate("""async()=>{const m=[];let n=0,largo=0,peor='';soundOn=false;
      const orig=PCEscena.pintar;let ms=0,arg=null;PCEscena.pintar=o=>{const x=orig(o);if(o.anima){ms=x;arg=o;}return x;};
      for(const id in AA_LECCIONES){const L=AA_LECCIONES[id];
        for(let i=0;i<L.observa.length;i++){
          if(!i)AAApp.abrirLeccion(id,{etapa:'observa'});else document.querySelector('#aa-paso-sig').click();
          if(L.observa[i].fen&&L.observa[i].jugada&&document.querySelector('.cine-pagina'))await new Promise(r=>setTimeout(r,2300)); /* pasa la página y después juega */
          n++;const s=L.observa[i],q=(s.flechas||[]).length+(s.marcas||[]).length;
          if(q&&!PCCine.murio()&&!document.querySelector('.es-bajo'))m.push(id+' '+i+' sin escena');
          if(ms>largo){largo=ms;peor=id+' '+(i+2);}
          if(!(i%3))await new Promise(r=>setTimeout(r,8));
        }}
      return {m,n,largo,peor};}""")
    ok(not r['m'],f"las lecciones dibujan sus escenas ({r['n']} pasos; la más larga, {r['peor']}, dura {r['largo']/1000:.1f} s) {r['m'][:5]}")
    ok(not er,'sin errores de página '+str(er[:3]))
    # la regla del cuadrado se dibuja sola
    g.evaluate("AAApp.abrirLeccion('N1-036',{etapa:'practica'})");g.wait_for_timeout(300);g.evaluate("AAApp.estado.auto&&document.getElementById('aa-pausa').click();document.getElementById('aa-adelante').click()");g.wait_for_timeout(2800)
    ok(g.locator('.es-cuadrado .es-lado').count()==4,'el cuadrado del peón se traza solo desde su diagonal');ok(not er,'sin errores al final '+str(er[:3]));b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
