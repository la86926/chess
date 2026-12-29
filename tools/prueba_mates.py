#!/usr/bin/env python3
"""Todo jaque mate que se ve en la app queda con el rey caído y el fuego en la línea del mate (si lo da dama, torre o alfil), se llegue como se
   llegue: jugando, con un número, un enlace, ‹, un resumen, el final de una partida o la explicación. Nunca con flechas de colores.
   Uso: python3 tools/prueba_mates.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
JS="""window.MM={mal:[],n:0,ver(donde){if(!state.game.in_checkmate())return;this.n++;
  const k=PCCine.rey(state.game.turn()),q=PCCine.jaques(k).filter(x=>'qrb'.includes(state.game.get(x).type)),f=[...document.querySelectorAll('.cine-hoguera')].filter(e=>e.isConnected).length;
  if(!PCCine.murio()||f!==(q.length?1:0)||document.querySelector('.es-alto [marker-end],.es-ataque'))this.mal.push(donde+' '+state.game.fen()+' fuego '+f);}};soundOn=false;"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(n):
        c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano','pc_lados_visto_v1'])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(1700);g.evaluate(JS);return g
    def fin(g,s,minimo):
        r=g.evaluate('[MM.n,MM.mal]');ok(r[0]>=minimo and not r[1],f'{s}: {r[0]} mates, todos con su fuego {len(r[1])} {r[1][:4]}');ok(not g.er,f'{s}: sin errores {g.er[:2]}')
    g=pagina(3)
    g.evaluate("""async()=>{const b=document.getElementById('aa-adelante'),a=document.getElementById('aa-atras'),E=AAApp.estado;
      const hay=(fen,l)=>{const g=new Chess(fen);return l.some(u=>{g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'});return g.in_checkmate();});},pausa=()=>new Promise(r=>requestAnimationFrame(r));
      for(const id in AA_LECCIONES){const L=AA_LECCIONES[id];let f=L.descubre.fen,j=[],si=false;L.observa.forEach(p=>{if(p.fen){f=p.fen;j=[];}if(p.jugada){j.push(p.jugada);si=si||hay(f,j);}});
        ['practica','hazlo','comprueba'].map(k=>L[k]).concat(L.extra||[]).forEach(t=>{if(t&&t.linea)si=si||hay(t.fen,t.linea);});if(!si)continue;
        AAApp.abrirLeccion(id,{etapa:'descubre'});if(E.auto)document.getElementById('aa-pausa').click();
        const n=AAApp.pasos().length;
        for(let i=1;i<=n;i++){aaAbrirLeccion(id,i);if(state.game.in_checkmate()){MM.ver(id+' ítem '+i+' directo');await pausa();}}
        AAApp.abrirLeccion(id,{etapa:'descubre'});if(E.auto)document.getElementById('aa-pausa').click();
        for(let k=0;k<400&&!b.disabled;k++){b.click();MM.ver(id+' ›');if(state.game.in_checkmate()&&!a.disabled){await pausa();const f=state.game.fen();a.click();b.click();if(state.game.fen()!==f)break;MM.ver(id+' ‹ ›');}}
        await new Promise(r=>setTimeout(r,0));}}""");fin(g,'Aprende',300)
    # se ve de verdad: hay llamas pintadas y sigue ahí tres segundos después
    F="(()=>{const v=document.querySelector('.cine-hoguera canvas');if(!v)return 0;const d=v.getContext('2d').getImageData(0,0,v.width,v.height).data;let n=0;for(let i=3;i<d.length;i+=16)n+=d[i]>120;return n;})()"
    g.evaluate("aaAbrirLeccion('N1-034',9)");g.wait_for_timeout(2500);x=g.evaluate(F);g.wait_for_timeout(1500);ok(x>40 and g.evaluate(F)>40,f'Aprende: al abrir el ítem 9 de «Mate con dama y rey» arde la fila {x}')
    g.evaluate("aaAbrirLeccion('N1-034',10)");g.wait_for_timeout(2500);ok(g.evaluate(F)>40,'Aprende: en el resumen, también');g.context.close()
    for n,s,lista,abre,minimo in ((4,'Partidas','PARTIDAS','ptAbrir',12),):
        g=pagina(n)
        g.evaluate("""async()=>{for(const x of PARTIDAS){ptAbrir(x.id);await new Promise(r=>setTimeout(r,30));const f=document.getElementById('b-fin')||document.getElementById('pt-fin');for(let k=0;k<400;k++){const a=state.game.fen();if(f&&!f.disabled)f.click();else break;if(state.game.fen()===a)break;}MM.ver(x.id);renderBoard();MM.ver(x.id+' redibujado');}}""");fin(g,s,minimo);g.context.close()
    for n in (1,2):
        g=pagina(n)
        g.evaluate("""async()=>{for(const p of (window.PC_EJERCICIOS||PUZZLES)){if(p.v===0)continue;const h=new Chess(p.fen);p.u.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));if(!h.in_checkmate())continue;
          jumpToNumber(p.n);state.game=h;state.lastMove=null;renderBoard();MM.ver('n.º '+p.n);renderBoard();MM.ver('n.º '+p.n+' redibujado');PCCine.limpiar();renderBoard();MM.ver('n.º '+p.n+' otra vez');await new Promise(r=>setTimeout(r,0));}}""");fin(g,f'PC{n}',12)
        # la explicación: con la jugada, y también saltando al final sin verla
        ns=g.evaluate("(window.PC_EJERCICIOS||PUZZLES).filter(p=>{if(p.v===0)return false;const h=new Chess(p.fen);p.u.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));return h.in_checkmate();}).map(p=>p.n)")[:6]
        mal=[]
        for k in ns:
            g.evaluate("n=>{jumpToNumber(n);}",k);g.wait_for_timeout(250);g.evaluate("document.getElementById('b-explain').click()");g.wait_for_timeout(700)
            g.evaluate("document.querySelector('#xp-tabs [data-v=jugada]').click()");g.wait_for_timeout(100)
            g.evaluate("(()=>{const b=document.querySelectorAll('#xp-linea button');b[b.length-1]&&b[b.length-1].click();})()");g.wait_for_timeout(300)
            q=g.evaluate("[document.querySelectorAll('.cine-hoguera').length,document.querySelector('.xp-flechas').innerHTML.length]")
            if q!=[1,0]:mal.append((k,q))
        ok(not mal,f'PC{n}: la explicación también termina con fuego {ns} {mal}');ok(not g.er,f'PC{n}: sin errores {g.er[:2]}');g.context.close()
    b.close()
print('\nTODO CORRECTO' if not malos else f'\n{len(malos)} FALLOS');sys.exit(bool(malos))
