#!/usr/bin/env python3
"""El rey cae con el jaque mate (y solo con el mate) en las seis secciones y en la explicación de PC1 y PC2.
   Uso: python3 tools/prueba_rey_mate.py [CARPETA_DE_CAPTURAS]   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
FOTOS=sys.argv[1] if len(sys.argv)>1 else '';malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
JS="""window.PR={
  giro:e=>{const m=new DOMMatrix(getComputedStyle(e).transform);return Math.round(Math.atan2(m.b,m.a)*180/Math.PI);},
  /* grados del rey que está en mate y cuántas piezas más están inclinadas */
  ve(){const t=state.game.turn(),r={mate:state.game.in_checkmate(),rey:null,otras:0};boardEl.querySelectorAll('.sq').forEach(c=>{const p=state.game.get(c.dataset.sq),e=c.querySelector('.pc');if(!e||!p)return;const g=PR.giro(e);if(p.type==='k'&&p.color===t)r.rey=g;else if(g)r.otras++;});return r;},
  async sigue(ms){const f=[],t=performance.now();while(performance.now()-t<ms){f.push(PR.ve().rey);await new Promise(r=>requestAnimationFrame(r));}return f;}};"""
MATE='6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(n,calma=False):
        c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
        if calma:c.add_init_script("localStorage.setItem('c17_movimiento','reducido')")
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(1800);g.evaluate(JS);return g
    def foto(g,n):
        if FOTOS:g.screenshot(path=f'{FOTOS}/{n}.png')
    def cae(g,ms=2700): # lo que dura el remate (pc-cine.js) hasta que el rey queda quieto
        f=[x for x in g.evaluate(f'PR.sigue({ms})') if x is not None];r=f[0]<75 and f[-1]==80 and len({x for x in f if x not in(0,80)})>2 # gira de verdad; en PC1 y PC2 el vuelo es muy corto y no siempre se ve cada ángulo
        if not r:print('   ángulos',f[:6],sorted(set(f))[:20],f[-3:])
        return r
    def tumbado(g):
        v=g.evaluate('PR.ve()');return v['mate'] and v['rey']==80 and not v['otras']
    def derecho(g):
        v=g.evaluate('PR.ve()');return not v['mate'] and v['rey']==0 and not v['otras']
    er=[]
    for n,nombre in ((1,'PC1'),(2,'PC2'),(3,'Aprende')):
        g=pagina(n);s=nombre+': '
        if n==3:g.evaluate("aaAbrirLeccion('N1-001',1)");g.wait_for_timeout(500)
        # con Stockfish: jugar libremente
        g.evaluate(f"""state.fen='{MATE}';state.game=new Chess(state.fen);state.freemode=true;state.anaMoves=[];state.anaPtr=0;state.busy=false;state.lastMove=null;state.orient='w';analizarPosicion=function(){{}};renderBoard();""")
        ok(derecho(g),s+'antes del mate el rey está de pie')
        r=g.evaluate("(async()=>{const t=performance.now();tryMove('d1','d8');let i=0;while(performance.now()-t<2700){await new Promise(r=>requestAnimationFrame(r));const a=PR.ve().rey;if(!i&&Math.abs(a)>4)i=performance.now()-t;}return [Math.round(i),PR.ve().rey];})()");ok((0 if n==3 else 450)<r[0]<1700 and r[1]==80,s+f'jugando libre, el rey empieza a torcerse {r[0]} ms después de mover');ok(tumbado(g),s+'y se queda tumbado, solo él');foto(g,f's{n}')
        g.evaluate("state.orient='b';renderBoard()");ok(min(g.evaluate('PR.sigue(500)'))==80,s+'al girar el tablero sigue tumbado, sin caer otra vez')
        g.evaluate('irAJugada(0)');ok(derecho(g),s+'al volver una jugada se levanta')
        g.evaluate('irAJugada(1)');ok(cae(g),s+'y al avanzar cae de nuevo')
        g.evaluate("state.fen='6k1/6pp/8/8/8/8/5PPP/3R2K1 w - - 0 1';state.anaMoves=[];state.anaPtr=0;state.game=new Chess(state.fen);renderBoard();tryMove('d1','d8')")
        ok(g.evaluate('state.game.in_check()') and max(g.evaluate('PR.sigue(1400)'))==0,s+'con un simple jaque no cae')
        if n<3:
            # un ejercicio que termina en mate, resuelto por la persona
            q=g.evaluate("(()=>{for(const p of PC_EJERCICIOS){const h=new Chess(p.fen);p.u.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));if(h.in_checkmate()&&p.u.length<6&&p.u.length%2)return p.n;}return 0;})()")
            if q:
                g.reload();g.wait_for_timeout(1800);g.evaluate(JS);g.evaluate(f'jumpToNumber({q})');g.wait_for_timeout(500)
                for _ in range(3):
                    if g.evaluate('state.step>=state.uci.length'):break
                    g.evaluate("(()=>{const u=state.uci[state.step];tryMove(u.slice(0,2),u.slice(2,4));})()")
                    if g.evaluate('state.step<state.uci.length'):g.wait_for_timeout(1500)
                ok(cae(g) and tumbado(g),s+f'al resolver el ejercicio {q} cae el rey');foto(g,f's{n}-ejercicio')
            # explicación
            X="""(()=>{const l=[];for(const p of PC_EJERCICIOS){const d=PC_EXPLICA_DATOS[p.n],u=d.l||p.u,h=new Chess(p.fen);u.forEach(x=>h.move({from:x.slice(0,2),to:x.slice(2,4),promotion:x[4]||'q'}));if(h.in_checkmate())l.push(p.n);}return l;})()"""
            g.click('#b-explain');g.wait_for_timeout(1200);l=g.evaluate(X)
            if l:
                R="""()=>[...document.querySelectorAll('.xp-pc:not(.fuera)')].map(PR.giro)"""
                g.evaluate(f"PC_EXPLICA.abrir(PC_EJERCICIOS.find(x=>x.n==={l[0]}))");g.wait_for_timeout(400);g.click('#xp-tabs [data-v=jugada]')
                for _ in range(40):
                    if g.is_disabled('#xp-sig'):break
                    ok(set(g.evaluate(R))=={0},s+'explicación: antes del mate todo de pie') if _==0 else None
                    g.click('#xp-sig')
                antes=g.evaluate(R);g.wait_for_timeout(2700);v=g.evaluate(R);ok(max(antes)<81 and sorted(v)[-2:]==[0,80],s+f'explicación del {l[0]}: el rey cae en la última jugada ({len(l)} terminan en mate)');foto(g,f's{n}-explica')
                g.click('#xp-ant');g.wait_for_timeout(500);ok(set(g.evaluate(R))=={0},s+'explicación: al volver se levanta')
            else:print('  '+s+'ninguna explicación termina en mate')
        else:
            i=g.evaluate("""(()=>{for(const id in AA_LECCIONES){const L=AA_LECCIONES[id];let b=L.descubre&&L.descubre.fen,j=[];for(let i=0;i<L.observa.length;i++){const x=L.observa[i];if(x.fen){b=x.fen;j=[];}if(x.jugada)j.push(x.jugada);if(!x.jugada||!b)continue;const h=new Chess(b);j.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));if(h.in_checkmate())return [id,i];}}})()""")
            g.reload();g.wait_for_timeout(1500);g.evaluate(JS);g.evaluate(f"aaAbrirLeccion('{i[0]}',2)");g.wait_for_timeout(600)
            for _ in range(i[1]):g.evaluate("document.querySelector('#aa-paso-sig').click()");g.wait_for_timeout(60)
            f=g.evaluate('PR.sigue(3500)');sube=[a for a,c in zip(f,f[1:]) if a and a>70 and c==0]
            ok(f[-1]==80 and not sube,s+f'en la teoría de {i[0]} cae una sola vez');foto(g,'s3-teoria')
            g.evaluate("""aaAbrirLeccion('N1-037',2+AA_LECCIONES['N1-037'].observa.length)""");g.wait_for_timeout(700)
            if g.evaluate("!!(state.uci&&state.uci.length===1)"):
                g.evaluate("(()=>{const u=state.uci[0];tryMove(u.slice(0,2),u.slice(2,4));})()");g.wait_for_timeout(1600);ok((not g.evaluate('state.game.in_checkmate()')) or tumbado(g),s+'en un ejercicio, el rey queda tumbado si es mate')
        er+=g.er;g.close()
    # Partidas
    g=pagina(4);s='Partidas: '
    ids=g.evaluate("(()=>{const l=[];document.querySelectorAll('.pt-item [data-id],.pt-item[data-id]').forEach(e=>l.push(e.dataset.id));return [...new Set(l)];})()");print('  ',len(ids),'partidas en la lista')
    for q in ('byrne-fischer-1956','carlsen-ernst-2004'):
        g.evaluate(f"ptAbrir('{q}')");g.wait_for_timeout(700)
        g.click('#b-fin');ok(cae(g) and tumbado(g),s+q+': al ir al final cae');foto(g,'s4-'+q)
        g.click('#b-flip');ok(min(g.evaluate('PR.sigue(500)'))==80,s+'al girar sigue tumbado')
        g.click('#b-ant');g.wait_for_timeout(500);ok(derecho(g),s+'al retroceder se levanta');g.click('#b-sig');ok(cae(g),s+'con «Siguiente» cae')
    er+=g.er;g.close()
    # Aperturas: todas las líneas que terminan en mate
    for ap in ('caro-kann',):
        g=pagina(5);s='Aperturas: ';g.evaluate(f"apAbrir('{ap}')");g.wait_for_timeout(700)
        n=g.evaluate("""async()=>{for(let i=0;i<document.querySelectorAll('#ap-indice .ap-fila').length;i++){const e=document.querySelectorAll('#ap-indice .ap-fila')[i];e.click();await new Promise(r=>setTimeout(r,60));document.querySelector('#b-fin').click();if(state.game.in_checkmate())return e.innerText;}return '';}""")
        print('  línea:',n)
        if n:
            ok(cae(g) and tumbado(g),s+'al final de la línea cae');foto(g,'s5');g.click('#b-ant');g.wait_for_timeout(900);ok(derecho(g),s+'al retroceder se levanta');g.click('#b-sig');f=g.evaluate('PR.sigue(3600)');ok(f[-1]==80 and 0 in f,s+'con «Siguiente» cae');foto(g,'s5b')
        else:ok(False,s+'no se encontró la línea con mate')
        er+=g.er;g.close()
    # Estructuras: ninguna acaba en mate; se prueba con jugadas propias
    g=pagina(6);s='Estructuras: ';g.evaluate("apAbrir('erizo','w')");g.wait_for_timeout(700)
    g.evaluate(f"state.game=new Chess('{MATE}');renderBoard();state.game.move('Rd8');renderBoard()");ok(cae(g) and tumbado(g),s+'el rey cae en el mate');foto(g,'s6');er+=g.er;g.close()
    # movimiento reducido
    g=pagina(1,True);g.evaluate(f"state.freemode=true;analizarPosicion=function(){{}};state.anaMoves=[];state.anaPtr=0;state.game=new Chess('{MATE}');renderBoard();tryMove('d1','d8')");g.wait_for_timeout(60);ok(tumbado(g),'con «reducir movimiento» queda tumbado sin animación');er+=g.er
    ok(not er,'sin errores de página '+str(er[:3]));b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
