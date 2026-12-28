#!/usr/bin/env python3
"""El remate del jaque mate (pc-cine.js) en todas las secciones: sale con el mate y no con un jaque, la pieza hace su recorrido sin pasar
   por la casilla del rey, la corriente sale de quien da el mate, sigue si el tablero se redibuja y al terminar solo quedan el vidrio roto y el fuego sobre la línea del mate.
   Uso: python3 tools/prueba_remate.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
JS="""window.RR={hay:()=>!!document.querySelector('.cine-noche'),
  limpio:()=>!document.querySelector('.cine-noche,.cine-tajo,.cine-grieta,.cine-corriente:not(.cine-llama),.cine-pedazo,.cine-fuego,.cine-humo,.cine-herida,.cine-remate,.cine-autor,.cine-herido,.cine-vuela')&&[...boardEl.querySelectorAll('.pc')].every(e=>getComputedStyle(e).opacity==='1'&&e.style.visibility!=='hidden'),
  /* distancia de la pieza a la recta de su jugada, en casillas, y al rey, mientras dura */
  async sigue(q,k,desde,ms){const c=x=>{const r=x.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2];};let lejos=0,rey=9,rayos=0;const t=performance.now();
    while(performance.now()-t<ms){const W=boardEl.getBoundingClientRect().width/8,P=c(cellOf(q).querySelector('.pc')),A=c(cellOf(desde)),B=c(cellOf(q)),K=c(cellOf(k)),dx=B[0]-A[0],dy=B[1]-A[1],l=Math.hypot(dx,dy)||1;
      lejos=Math.max(lejos,Math.abs((P[0]-A[0])*dy-(P[1]-A[1])*dx)/l/W);rey=Math.min(rey,Math.hypot(P[0]-K[0],P[1]-K[1])/W);const v=document.querySelector('.cine-corriente');if(v)rayos++;await new Promise(r=>requestAnimationFrame(r));}
    return {lejos,rey,rayos};}};"""
LIBRE="state.fen='%s';state.game=new Chess(state.fen);state.freemode=true;state.anaMoves=[];state.anaPtr=0;state.busy=false;state.lastMove=null;state.orient='w';state.remateAparte=false;analizarPosicion=function(){};renderBoard();"
CASOS=[('torre','6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1','d1','d8','g8',.9),('caballo','6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1','g5','f7','h8',.9),('dama que captura','r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5Q2/PPPP1PPP/RNB1K1NR w KQkq - 0 1','f3','f7','e8',.9)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(n,calma=False):
        c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
        if calma:c.add_init_script("localStorage.setItem('c17_movimiento','reducido')")
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano','pc_lados_visto_v1'])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(1700);g.evaluate(JS);return g
    ABRE={4:"ptAbrir(PARTIDAS[0].id)",5:"apAbrir('italiana');document.querySelector('.ap-fila').click()",6:"apAbrir('erizo');document.querySelector('.ap-fila').click()"}
    for n,s in ((1,'PC1'),(2,'PC2'),(3,'Aprende'),(4,'Partidas'),(5,'Aperturas'),(6,'Estructuras')):
        g=pagina(n)
        if n==3:g.evaluate("AAApp.abrirLeccion('N1-023',{etapa:'descubre'});if(AAApp.estado.auto)document.getElementById('aa-pausa').click()");g.wait_for_timeout(2600)
        if n in ABRE:g.evaluate(ABRE[n]);g.wait_for_timeout(2700)
        for nombre,fen,a,z,k,minimo in CASOS:
            g.evaluate(LIBRE%fen);g.wait_for_timeout(100);g.evaluate(f"(()=>{{state.game.move({{from:'{a}',to:'{z}',promotion:'q'}});renderBoard();}})()")
            hay=g.evaluate('RR.hay()');junto=g.evaluate("""()=>{const D=PCCine.LARGO.cae,d=e=>e.getAnimations()[0].effect.getTiming().delay,t=boardEl.parentNode.getAnimations().map(a=>a.effect.getTiming().delay);return document.querySelectorAll('.cine-pedazo').length===4&&[...document.querySelectorAll('.cine-tajo path')].every(e=>Math.abs(d(e)-D)<=60)&&t.includes(D);}""");r=g.evaluate(f"RR.sigue('{z}','{k}','{a}',1500)")
            ok(junto,f'{s}: mate de {nombre}, al caer la pieza salen a la vez la X, el temblor y los pedazos del rey')
            ok(hay and r['lejos']<1.4 and r['rey']>minimo and r['rayos']>5,f"{s}: mate de {nombre}, la pieza no pisa al rey (a {r['rey']:.1f} casillas) y le pasa corriente")
        g.evaluate(LIBRE%fen);g.evaluate(f"(()=>{{state.game.move({{from:'{a}',to:'{z}'}});renderBoard();}})()");g.wait_for_timeout(500)
        g.evaluate('renderBoard()');ok(g.evaluate('RR.hay()'),s+': si el tablero se redibuja, el remate sigue')
        g.evaluate("state.game.undo();renderBoard()");g.wait_for_timeout(500);ok(g.evaluate('RR.limpio()&&!document.querySelector(".cine-hoguera")'),s+': al volver una jugada queda limpio, sin fuego')
        g.evaluate(f"(()=>{{state.game.move({{from:'{a}',to:'{z}'}});renderBoard();}})()");q=g.evaluate('''async()=>{const R=PCCine.RM,k=[...boardEl.querySelectorAll('.pc')].find(e=>/80deg/.test(e.style.transform)),m=()=>{const r=k.getBoundingClientRect();return [r.left,r.top,r.width].map(v=>v.toFixed(1)).join()+getComputedStyle(k).opacity;};
            await new Promise(r=>setTimeout(r,R.suelo+200));const v=new Set();const t=performance.now();while(performance.now()-t<3400){v.add(m());await new Promise(r=>requestAnimationFrame(r));}
            const roto=document.querySelectorAll('.cine-grieta').length;document.querySelectorAll('.cine-grieta.roto').forEach(e=>e.classList.remove('cine-grieta'));const limpio=RR.limpio();document.querySelectorAll('.roto').forEach(e=>e.classList.add('cine-grieta'));return {v:v.size,roto:roto,limpio:limpio,fin:R.fin};}''')
        ok(q['v']==1,f"{s}: después de caer, al rey no se le hace nada más ({q['v']} posturas)");ok(q['limpio'] and q['roto']==1,s+': al terminar solo queda el vidrio roto bajo el rey')
        ok((q['fin']<1600)==(n<3),f"{s}: el remate dura {q['fin']} ms");g.evaluate('renderBoard()');ok(g.evaluate("document.querySelectorAll('.cine-grieta.roto').length===1"),s+': si se vuelve a dibujar, el vidrio sigue roto')
        F="(()=>{const c=[...document.querySelectorAll('.cine-hoguera')].filter(e=>e.isConnected);if(c.length!==1)return -c.length;const v=c[0].querySelector('canvas'),d=v.getContext('2d').getImageData(0,0,v.width,v.height).data;let n=0;for(let i=3;i<d.length;i+=16)n+=d[i]>120;return n;})()"
        x=[]
        for _ in range(3):x.append(g.evaluate(F));g.wait_for_timeout(400)
        ok(min(x)>40 and len(set(x))>1,s+f': el fuego sigue ardiendo en la línea del mate {x}')
        g.evaluate("state.orient='b';renderBoard()");ok(not g.evaluate('RR.hay()'),s+': al girar no se repite')
        g.wait_for_timeout(500);ok(g.evaluate(F)>40,s+': al girar, el fuego se prende en su nueva línea')
        g.evaluate(LIBRE%'6k1/6pp/8/8/8/8/5PPP/3R2K1 w - - 0 1');g.evaluate("state.game.move({from:'d1',to:'d8'});renderBoard()");ok(not g.evaluate('RR.hay()'),s+': con un jaque no sale')
        ok(not g.er,s+': sin errores '+str(g.er[:2]));g.context.close()
    for n in (1,2): # ejercicio que no acaba en mate: cierre de pelea, sin papelitos, y no estorba al siguiente
        g=pagina(n);g.evaluate("(()=>{for(const p of (window.PC_EJERCICIOS||PUZZLES)){if(p.v===0||p.u.length>1)continue;const h=new Chess(p.fen);p.u.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));if(!h.in_checkmate()){jumpToNumber(p.n);return;}}})()");g.wait_for_timeout(300)
        J="(()=>{const u=state.uci[state.step];tryMove(u.slice(0,2),u.slice(2,4));})()";V="!!document.querySelector('.cine-golpe')";g.evaluate(J)
        ok(g.evaluate(V) and g.evaluate("!document.querySelector('.confeti')"),f'PC{n}: al resolver sin mate sale el cierre de pelea');g.wait_for_timeout(300);g.evaluate("go(1)");ok(not g.evaluate(V),f'PC{n}: al pasar al siguiente se quita');ok(not g.er,f'PC{n}: sin errores '+str(g.er[:2]))
        g.evaluate("go(-1)");g.wait_for_timeout(200);g.evaluate("load(curr())");g.evaluate(J);g.wait_for_timeout(2300);ok(not g.evaluate(V) and g.evaluate('RR.limpio()'),f'PC{n}: el cierre se va solo');g.context.close()
    g=pagina(1);g.evaluate("(()=>{for(const p of PC_EJERCICIOS){const h=new Chess(p.fen);p.u.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));if(h.in_checkmate()&&p.u.length===3){jumpToNumber(p.n);return;}}})()");g.wait_for_timeout(300);g.click('#b-explain');g.wait_for_timeout(1300);g.click('#xp-tabs [data-v=jugada]');g.wait_for_timeout(900)
    for _ in range(4):
        if g.is_disabled('#xp-sig'):break
        g.evaluate("document.getElementById('xp-sig').click()");hay=g.evaluate("!!document.querySelector('#explain-board .cine-noche')")
        if hay:break
        g.wait_for_timeout(500)
    ok(hay,'Explicación: sale al llegar al mate');g.wait_for_timeout(700);g.evaluate("document.getElementById('xp-ant').click()");ok(g.evaluate("!document.querySelector('#explain-board .cine-noche,.cine-remate')"),'Explicación: al volver queda limpia');ok(not g.er,'Explicación: sin errores '+str(g.er[:2]));g.context.close()
    g=pagina(1,True);g.evaluate(LIBRE%CASOS[0][1]);g.evaluate("state.game.move({from:'d1',to:'d8'});renderBoard()");ok(not g.evaluate('RR.hay()'),'con «reducir movimiento» no sale');b.close()
print('\nTODO CORRECTO' if not malos else f'\n{len(malos)} FALLOS');sys.exit(bool(malos))
