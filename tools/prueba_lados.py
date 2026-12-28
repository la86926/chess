#!/usr/bin/env python3
"""Tocar los lados del tablero (y las flechas del teclado) recorre las jugadas en todas las secciones cuando solo se mira;
   al resolver o con Stockfish encendido, el tablero mueve piezas.
   Uso: python3 tools/prueba_lados.py [CARPETA_DE_CAPTURAS]   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
FOTOS=sys.argv[1] if len(sys.argv)>1 else '';malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(n,ancho=390,visto=True):
        c=b.new_context(viewport={'width':ancho,'height':844},is_mobile=ancho<700,has_touch=ancho<700,service_workers='block')
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano'"+(",'pc_lados_visto_v1'" if visto else '')+"])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(1700);return g
    def toca(g,lado,caja='#board',fila=.55):
        r=g.locator(caja).bounding_box();x,y=r['x']+r['width']*(.8 if lado=='d' else .2),r['y']+r['height']*fila
        (g.touchscreen.tap if g.viewport_size['width']<700 else g.mouse.click)(x,y);g.wait_for_timeout(230)
    n_=lambda g:g.evaluate('state.game.history().length')
    def foto(g,n):
        if FOTOS:g.screenshot(path=f'{FOTOS}/{n}.png')
    for ancho in (390,1200):
        for n,s in ((1,'PC1'),(2,'PC2')):
            g=pagina(n,ancho);s=f'{s} {ancho}: ';q=g.evaluate("PC_EJERCICIOS.find(p=>p.u.length>=5).n");g.evaluate(f'jumpToNumber({q})');g.wait_for_timeout(300);f0=g.evaluate('state.game.fen()')
            toca(g,'d');ok(g.evaluate('state.game.fen()')==f0 and not g.evaluate('state.freemode'),s+'resolviendo, tocar no adelanta la solución')
            g.evaluate("(()=>{state.sel=null;clearMarks();const u=state.uci[0];tryMove(u.slice(0,2),u.slice(2,4));})()");g.wait_for_timeout(900)
            g.keyboard.press('ArrowLeft');g.wait_for_timeout(200);ok(n_(g)==1 and g.evaluate('state.viewBack&&curr().n')==q,s+'← repasa la jugada anterior sin cambiar de ejercicio')
            toca(g,'d');ok(n_(g)==2 and not g.evaluate('state.viewBack'),s+'tocar a la derecha vuelve a donde ibas');ok(g.evaluate('myTurn()'),s+'y se puede seguir resolviendo')
            g.click('#b-mas');g.click('#b-reset');g.wait_for_timeout(200);g.evaluate("document.getElementById('b-sol').click()");g.wait_for_timeout(1300);k=n_(g);toca(g,'d');ok(n_(g)==k+1,s+f'durante la solución, la derecha avanza ({k}→{n_(g)})');g.wait_for_timeout(1300);ok(n_(g)==k+1,s+'y la reproducción se detiene')
            toca(g,'i');toca(g,'i');ok(n_(g)==max(0,k-1),s+'la izquierda retrocede');t=g.evaluate('state.anaMoves.length')
            for _ in range(t+2):toca(g,'d')
            ok(n_(g)==t and t==g.evaluate('state.uci.length'),s+'llega al final y ahí se queda')
            g.keyboard.press('ArrowLeft');g.wait_for_timeout(200);ok(n_(g)==t-1,s+'flechas del teclado')
            f=g.evaluate('state.game.fen()');g.evaluate("motorOn=true");m=g.evaluate("(()=>{const m=state.game.moves({verbose:true}).find(m=>!m.promotion);return [m.from,m.to]})()")
            c=lambda q:g.evaluate("q=>{const r=cellOf(q).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",q)
            for q2 in m:
                x,y=c(q2);(g.touchscreen.tap if ancho<700 else g.mouse.click)(x,y);g.wait_for_timeout(250)
            ok(g.evaluate("state.anaMoves[state.anaPtr-1].from+state.anaMoves[state.anaPtr-1].to")==''.join(m),s+'con Stockfish encendido, tocar mueve las piezas');g.evaluate("motorOn=false")
            g.evaluate("importarTextoAjedrez('1. e4 e5 2. Nf3 Nc6 *')");g.wait_for_timeout(200);toca(g,'i');ok(n_(g)==3,s+'una partida importada también se recorre')
            g.evaluate(f'jumpToNumber({q})');g.click('#b-explain');g.wait_for_timeout(1300);P=lambda:g.evaluate("[document.querySelector('#xp-tabs [aria-selected=true]').dataset.v,[...document.querySelectorAll('#xp-linea [data-i]')].findIndex(b=>b.classList.contains('now'))]")
            toca(g,'d','#explain-board');g.wait_for_timeout(700);a=P();toca(g,'d','#explain-board');d=P();toca(g,'i','#explain-board');e=P();ok(a==['jugada',0] and d==['jugada',1] and e==['jugada',0],s+f'explicación: la derecha avanza y la izquierda retrocede {a}{d}{e}')
            toca(g,'i','#explain-board');toca(g,'i','#explain-board');ok(P()[0]=='posicion',s+'explicación: al principio vuelve a la posición')
            ok(not g.er,s+'sin errores '+str(g.er[:2]));g.close()
        for n,ab,s in ((4,"ptAbrir('byrne-fischer-1956')",'Partidas'),(5,"apAbrir('caro-kann','l',0)",'Aperturas'),(6,"apAbrir('erizo','w')",'Estructuras')):
            g=pagina(n,ancho);s=f'{s} {ancho}: ';g.evaluate(ab);g.wait_for_timeout(900);L=lambda:g.evaluate("[document.getElementById('b-ant').disabled,state.game.fen()+(document.querySelector('.ap-pasos i.aqui,.ap-pasos .aqui')?[...document.querySelectorAll('.ap-pasos i')].findIndex(i=>i.classList.contains('aqui')):'')]")
            a=L();toca(g,'d');d=L();toca(g,'i');e=L();ok(a[1]!=d[1] and e[1]==a[1],s+'derecha avanza, izquierda retrocede');g.keyboard.press('ArrowRight');g.wait_for_timeout(250);ok(L()[1]==d[1],s+'flechas del teclado');ok(not g.er,s+'sin errores '+str(g.er[:2]));g.close()
        g=pagina(3,ancho);s=f'Aprende {ancho}: ';g.evaluate("aaAbrirLeccion('N1-008',2)");g.wait_for_timeout(700);I=lambda:g.evaluate("document.querySelector('#aa-paso-n').textContent");a=I();toca(g,'d');d=I();toca(g,'i');ok(a!=d and I()==a,s+f'derecha avanza, izquierda retrocede ({a}→{d})');g.keyboard.press('ArrowRight');g.wait_for_timeout(250);ok(I()==d,s+'flechas del teclado');ok(not g.er,s+'sin errores '+str(g.er[:2]));g.close()
    # la mano que lo enseña: una sola vez
    g=pagina(4,390,False);g.evaluate("ptAbrir('byrne-fischer-1956')");g.wait_for_timeout(1700);ok(g.locator('.pc-lados').count()==0,'la mano espera a que termine la entrada');g.wait_for_timeout(2400);ok(g.locator('.pc-lados').count()==1,'la primera vez, una mano enseña los dos lados');foto(g,'mano1');g.wait_for_timeout(1400);foto(g,'mano2')
    toca(g,'d');ok(g.locator('.pc-lados').count()==0 and n_(g)==1,'al tocar desaparece y la jugada avanza');foto(g,'toque');g.reload();g.wait_for_timeout(1500);g.evaluate("ptAbrir('byrne-fischer-1956')");g.wait_for_timeout(1600);ok(g.locator('.pc-lados').count()==0,'y no vuelve a salir');g.close()
    b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
