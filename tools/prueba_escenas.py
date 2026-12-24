#!/usr/bin/env python3
"""Escenas animadas (pc-escena.js): se recorren las 219 lecciones de Aprende y se traza la diagonal con el dedo en Aprende y en Finales.
   Uso: python3 tools/prueba_escenas.py   (con la web servida en http://localhost:8765)"""
import os,sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
def arrastrar(g,cdp,de,a,pasos=12):
    c=lambda q:g.evaluate("q=>{const r=cellOf(q).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",q)
    A,B=c(de),c(a);t=lambda k,p:cdp.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':p})
    t('touchStart',[{'x':A[0],'y':A[1]}])
    for i in range(1,pasos+1):
        t('touchMove',[{'x':A[0]+(B[0]-A[0])*i/pasos*1.06,'y':A[1]+(B[1]-A[1])*i/pasos*1.06}]);g.wait_for_timeout(25)
    t('touchEnd',[])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
    c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_finpeones_mano','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}")
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));cdp=c.new_cdp_session(g)
    g.goto('http://localhost:8765/index3.html');g.wait_for_timeout(1500)
    r=g.evaluate("""async()=>{const m=[];let n=0,largo=0,peor='';soundOn=false;
      const orig=PCEscena.pintar;let ms=0,arg=null;PCEscena.pintar=o=>{const x=orig(o);if(o.anima){ms=x;arg=o;}return x;};
      for(const id in AA_LECCIONES){const L=AA_LECCIONES[id];
        for(let i=0;i<L.observa.length;i++){
          if(!i)aaAbrirLeccion(id,2);else document.querySelector('#aa-paso-sig').click();
          n++;const s=L.observa[i],q=(s.flechas||[]).length+(s.marcas||[]).length;
          if(q&&!document.querySelector('.es-bajo'))m.push(id+' '+i+' sin escena');
          if(ms>largo){largo=ms;peor=id+' '+(i+2);}
          if(!(i%3))await new Promise(r=>setTimeout(r,8));
        }}
      return {m,n,largo,peor};}""")
    ok(not r['m'],f"las lecciones dibujan sus escenas ({r['n']} pasos; la más larga, {r['peor']}, dura {r['largo']/1000:.1f} s) {r['m'][:5]}")
    ok(not er,'sin errores de página '+str(er[:3]))
    i=g.evaluate("2+AA_LECCIONES['N1-036'].observa.length+1")
    g.evaluate(f"aaAbrirLeccion('N1-036',{i})");g.wait_for_timeout(700)
    if not g.locator('.es-traza').count():g.evaluate(f"aaAbrirLeccion('N1-036',{i-1})");g.wait_for_timeout(700)
    ok(g.locator('.es-traza .es-guia').count()==1,'Aprende pide trazar la diagonal');fen=g.evaluate('state.game.fen()')
    arrastrar(g,cdp,'b4','d6');g.wait_for_timeout(200);ok(g.locator('.es-traza .es-guia').count()==1,'si se suelta a medio camino, se vuelve a intentar')
    arrastrar(g,cdp,'b4','f8');g.wait_for_timeout(300);ok(g.locator('.es-cuadrado .es-lado').count()==4,'al llegar a la última fila salen los cuatro lados');g.wait_for_timeout(900)
    ok(g.locator('.es-cuadrado .es-lado').count()==4 and g.evaluate('state.game.fen()')==fen,'el cuadrado queda y la posición no cambia')
    ok('salió el cuadrado' in g.inner_text('body'),'aparece el mensaje de ejercicio resuelto')
    if os.path.exists(os.path.join(os.path.dirname(__file__),'..','index6.html')):
        g.goto('http://localhost:8765/index6.html');g.wait_for_timeout(1200)
        g.evaluate("apAbrir('cuadrado','o')");g.wait_for_timeout(600)
        ok(g.locator('.es-traza .es-guia').count()==1,'Finales pide trazar la diagonal')
        g.evaluate("boardEl.scrollIntoView({block:'center'})");arrastrar(g,cdp,'a4','e8');g.wait_for_timeout(1100);ok(g.locator('.es-lado').count()==4,'y de ella salen los cuatro lados')
        g.click('#b-sig');g.wait_for_timeout(300);ok(g.locator('.es-traza').count()==0 and g.locator('.es-cuadrado').count()==1,'el paso siguiente lo dibuja solo')
        g.evaluate("apAbrir('cuadrado','o')");g.wait_for_timeout(400);g.evaluate("document.querySelector('#b-play').click()");g.wait_for_timeout(2300);ok(g.locator('.es-traza .es-lado').count()==4,'con ▶ la diagonal se traza sola')
    ok(not er,'sin errores al final '+str(er[:3]));b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
