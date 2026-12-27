#!/usr/bin/env python3
"""Las piezas blancas y negras se distinguen en modo claro, oscuro y sistema: al coronar (seis secciones) y sobre todos los temas.
   Uso: python3 tools/prueba_piezas_modo.py [CARPETA_DE_CAPTURAS]   (con la web servida en http://localhost:8765)"""
import sys,re
from playwright.sync_api import sync_playwright
FOTOS=sys.argv[1] if len(sys.argv)>1 else '';malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
MIDE="""()=>{const L=c=>{const v=c.match(/[\\d.]+/g).map(Number);if(v.length>3&&v[3]<.99)return -1;const a=v.slice(0,3).map(x=>x/255).map(x=>x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4));return .2126*a[0]+.7152*a[1]+.0722*a[2];};
  const caja=document.querySelector('.confirm-bg.open .confirm-box').getBoundingClientRect();
  return [...document.querySelectorAll('#promo-opts button')].map(b=>{const r=b.getBoundingClientRect(),s=b.querySelector('svg').getBoundingClientRect(),l=L(getComputedStyle(b).backgroundColor);return {c:l<0?0:(l+.05)/.05,w:r.width,h:r.height,s:s.width,dentro:r.left>=caja.left&&r.right<=caja.right};});}"""
MODOS=[('claro','claro','dark'),('oscuro','oscuro','light'),('sistema de noche','sistema','dark'),('sistema de día','sistema','light')]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for ancho in (320,393,1200):
        for nombre,modo,so in MODOS:
            peor=99;mal=[];er=[]
            for n in range(1,7):
                c=b.new_context(viewport={'width':ancho,'height':852},is_mobile=ancho<700,has_touch=ancho<700,service_workers='block',color_scheme=so)
                c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano','pc_lados_visto_v1'])localStorage.setItem(k,'1');localStorage.setItem('pc_modo','%s')}catch(e){}"%modo)
                g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(900)
                esp='oscuro' if modo=='oscuro' or (modo=='sistema' and so=='dark') else 'claro'
                if g.evaluate("document.documentElement.dataset.modo")!=esp:mal.append(f'{n}: el modo no es {esp}')
                for col in 'bw':
                    g.evaluate("c=>{document.getElementById('promo-modal').classList.remove('open');state.game=new Chess(c==='b'?'8/4k3/8/8/8/8/1p6/4K3 b - - 0 1':'4k3/1P6/8/8/8/8/4K3/8 w - - 0 1');state.freemode=true;state.sel=null;tryMove(c==='b'?'b2':'b7',c==='b'?'b1':'b8');}",col);g.wait_for_timeout(350)
                    if not g.locator('#promo-modal.open').count():mal.append(f'{n}{col}: no se abrió');continue
                    m=g.evaluate(MIDE);peor=min(peor,*(x['c'] for x in m))
                    for x in m:
                        if x['c']<7:mal.append(f'{n}{col} contraste {x["c"]:.1f}')
                        if abs(x['w']-x['h'])>1 or x['w']<44 or not x['dentro'] or not .7<x['s']/x['w']<.95 or abs(x['w']-m[0]['w'])>1:mal.append(f'{n}{col} tamaño {x}')
                    if FOTOS and n in (1,4):g.screenshot(path=f'{FOTOS}/{n}{col}-{ancho}-{nombre.replace(" ","_")}.png')
                c.close()
            ok(not mal and not er,f'coronar · {ancho}px · modo {nombre}: blancas y negras se ven en las seis secciones (contraste mínimo {peor:.0f}:1) {mal[:3]}{er[:2]}')
    c=b.new_context(viewport={'width':393,'height':852},service_workers='block');g=c.new_page();g.goto('http://localhost:8765/index1.html');g.wait_for_timeout(1200)
    r=g.evaluate("""async()=>{const h=document.documentElement,css=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).map(r=>r.selectorText||'').join(' '),T=[...new Set([...css.matchAll(/data-tablero="(\\w+)"/g)].map(m=>m[1]))],sin=[];let con=0;
      const L=x=>{const v=[1,3,5].map(i=>parseInt(x.substr(i,2),16)/255).map(x=>x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4));return .2126*v[0]+.7152*v[1]+.0722*v[2];};
      for(const t of T){h.setAttribute('data-tablero',t);await new Promise(r=>setTimeout(r,0));const s=getComputedStyle(h),l=Math.min(...['--light','--dark'].map(k=>L(s.getPropertyValue(k).trim()))),f=getComputedStyle(document.querySelector('.sq .pz-b')).filter;
        const borde=/255, 255, 255/.test(f)&&h.hasAttribute('data-borde-negras');if((l+.05)/.05<3){con++;if(!borde)sin.push(t);}else if(borde)sin.push(t+' de más');}
      return {n:T.length,con,sin};}""")
    ok(not r['sin'] and r['n']>200,f"{r['n']} temas del tablero: en los {r['con']} más oscuros las negras llevan borde claro {r['sin'][:5]}")
    for t in ('ebano','carbon','grafito','bosque'):
        g.evaluate(f"document.documentElement.setAttribute('data-tablero','{t}')");g.wait_for_timeout(200)
        if FOTOS:g.locator('#board').screenshot(path=f'{FOTOS}/tema-{t}.png')
    b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
