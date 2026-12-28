#!/usr/bin/env python3
"""La versión de computadora hace lo mismo que la del teléfono. Uso: con un servidor en 8765, python3 tools/prueba_laptop.py
Se prueba con «Reducir movimiento» activado en el equipo, como en la laptop de Luis: las animaciones salen igual."""
from playwright.sync_api import sync_playwright
fallos=0
def ok(c,t):
    global fallos;fallos+=not c;print('✓' if c else '✗',t)
KEYS="try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}"
FEN="state.game.fen()"
ABRIR={4:"ptAbrir('byrne-fischer-1956')",5:"apAbrir('italiana','m')",6:"apAbrir('francesa','m')"}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def nuevo():
        c=b.new_context(viewport={'width':1440,'height':810},service_workers='block',reduced_motion='reduce');c.add_init_script(KEYS);return c
    c=nuevo()
    def abrir(m,extra=''):
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:200]));g.goto(f'http://localhost:8765/index.html?metodo={m}{extra}');g.wait_for_timeout(2600)
        return g,[x for x in g.frames if f'index{m}.html' in x.url][0]
    # Aprende: → y ← hacen lo de los botones › y ‹, sin clic previo; nunca cambian de lección
    g,f=abrir(3,'&leccion=N1-005&item=1');EST="[document.querySelector('.aa-eyebrow').textContent,document.querySelector('.aa-tutor-texto').textContent,state.game.fen()].join('|')"
    f.evaluate("document.getElementById('aa-pausa').getAttribute('aria-pressed')==='false'&&document.getElementById('aa-pausa').click()");g.evaluate("document.activeElement.blur();window.focus()")
    a=f.evaluate(EST);g.keyboard.press('ArrowRight');g.wait_for_timeout(1500);d=f.evaluate(EST);ok(a!=d,'Aprende: → avanza sin hacer clic antes')
    con=[d]
    for i in range(3):g.keyboard.press('ArrowRight');g.wait_for_timeout(1300);con.append(f.evaluate(EST))
    c=nuevo()
    g,f=abrir(3,'&leccion=N1-005&item=1');f.evaluate("document.getElementById('aa-pausa').getAttribute('aria-pressed')==='false'&&document.getElementById('aa-pausa').click()");bot=[]
    for i in range(4):f.locator('#aa-adelante').click();g.wait_for_timeout(1300);bot.append(f.evaluate(EST))
    ok(con==bot,'Aprende: → hace exactamente lo mismo que ›')
    for i in range(40):g.keyboard.press('ArrowRight');g.wait_for_timeout(30)
    ok('Lección 5' in f.evaluate(EST),'Aprende: con las flechas nunca se pasa a otra lección');ok(not g.er,'Aprende: sin errores '+str(g.er[:2]));g.close()
    # Partidas, Aperturas y Estructuras: intro y flechas
    for m in(4,5,6):
        g,f=abrir(m);s=f'Sección {m}: ';f.evaluate(ABRIR[m]);g.wait_for_timeout(250)
        ok(f.evaluate("!!document.querySelector('.in-marco')"),s+'sale la intro');g.wait_for_timeout(3200)
        g.evaluate("document.activeElement.blur();window.focus()");x=f.evaluate(FEN);ab=f.evaluate("document.getElementById('pt-partida').hidden")
        g.keyboard.press('ArrowRight');g.wait_for_timeout(120);ok(f.evaluate("document.getAnimations().length")>0,s+'la pieza se anima');g.wait_for_timeout(700);y=f.evaluate(FEN)
        g.keyboard.press('ArrowRight');g.wait_for_timeout(700);z=f.evaluate(FEN);g.keyboard.press('ArrowLeft');g.wait_for_timeout(700)
        ok(x!=y and y!=z and f.evaluate(FEN)==y and not ab,s+'→ y ← recorren las jugadas sin hacer clic antes')
        g.locator('#menu-button').click();g.wait_for_timeout(500);g.keyboard.press('ArrowRight');g.wait_for_timeout(400);ok(f.evaluate(FEN)==y,s+'con el menú abierto las flechas no mueven el tablero')
        g.keyboard.press('Escape');g.wait_for_timeout(500);g.keyboard.press('ArrowRight');g.wait_for_timeout(700);ok(f.evaluate(FEN)==z,s+'al cerrar el menú vuelven a funcionar');ok(not g.er,s+'sin errores '+str(g.er[:2]));g.close()
    # PC1 y PC2: las flechas recorren lo jugado y nunca cambian de ejercicio; al resolver sale el cierre
    for m in(1,2):
        g,f=abrir(m);s=f'PC{m}: '
        f.evaluate("(()=>{for(const p of (window.PC_EJERCICIOS||PUZZLES)){if(p.v===0||p.u.length!==3)continue;jumpToNumber(p.n);return;}})()");g.wait_for_timeout(400);n=f.evaluate("curr().n");g.evaluate("document.activeElement.blur();window.focus()")
        g.keyboard.press('ArrowRight');g.wait_for_timeout(300);ok(f.evaluate("curr().n")==n,s+'→ no cambia de ejercicio')
        for i in(0,2):f.evaluate("(()=>{const u=state.uci[state.step];tryMove(u.slice(0,2),u.slice(2,4));})()");g.wait_for_timeout(250 if i else 1500)
        ok(f.evaluate("!!document.querySelector('.cine-golpe,.cine-noche')"),s+'al resolver sale la animación');g.wait_for_timeout(2600)
        x=f.evaluate(FEN);g.keyboard.press('ArrowLeft');g.wait_for_timeout(600);y=f.evaluate(FEN);g.keyboard.press('ArrowRight');g.wait_for_timeout(600)
        ok(x!=y and f.evaluate(FEN)==x and f.evaluate("curr().n")==n,s+'← y → recorren las jugadas');ok(not g.er,s+'sin errores '+str(g.er[:2]));g.close()
    # cambiar de sección con el menú y usar el teclado enseguida; y el botón «Animaciones»
    g,f=abrir(5);g.locator('#menu-button').click();g.wait_for_timeout(500);g.locator('.app-choice[data-app="4"]').click();g.wait_for_timeout(4200)
    f=[x for x in g.frames if 'index4.html' in x.url][0];f.evaluate(ABRIR[4]);g.wait_for_timeout(3200);x=f.evaluate(FEN);g.keyboard.press('ArrowRight');g.wait_for_timeout(700);ok(f.evaluate(FEN)!=x,'al cambiar de sección, el teclado funciona de inmediato')
    g.locator('#menu-button').click();g.wait_for_timeout(600);g.locator('#c-mov-btn').click();g.keyboard.press('Escape');g.wait_for_timeout(500);f.evaluate("ptAbrir('morphy-1858')||1");g.wait_for_timeout(250)
    ok(f.evaluate("!document.querySelector('.in-marco')&&matchMedia('(prefers-reduced-motion: reduce)').matches"),'«Animaciones» apagado: sin intro ni movimiento');ok(not g.er,'sin errores '+str(g.er[:2]))
    b.close()
print('TODO CORRECTO' if not fallos else f'{fallos} FALLOS')
