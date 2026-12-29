#!/usr/bin/env python3
"""Abrir y ocultar el menú lateral con el dedo, en las cinco secciones. Requiere: python3 -m http.server 8765 en la raíz."""
import sys
from playwright.sync_api import sync_playwright
mal=0
def ok(c,t):
    global mal
    mal+=not c;print('✓' if c else '✗',t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':393,'height':760},has_touch=True,is_mobile=True,service_workers='block')
    c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}")
    g=c.new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)));cdp=c.new_cdp_session(g)
    def dedo(x0,y0,x1,y1,n=12,pausa=16,suelta=True):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]})
        for i in range(1,n+1):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/n,'y':y0+(y1-y0)*i/n}]});g.wait_for_timeout(pausa)
        if suelta: cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});g.wait_for_timeout(700)
    ab=lambda:g.evaluate("document.getElementById('drawer-backdrop').classList.contains('open')")
    limpio=lambda:g.evaluate("(()=>{const f=document.getElementById('drawer-backdrop'),d=f.querySelector('.drawer');return !f.classList.contains('arrastra')&&!f.style.getPropertyValue('--p')&&!d.style.transform})()")
    izq=lambda:g.evaluate("document.querySelector('.drawer').getBoundingClientRect().left")
    for m in '12345':
        g.goto('http://localhost:8765/index.html?metodo='+m);g.wait_for_timeout(2800)
        y0=520 if m=='1' else 120 # en PC1, a esa altura hay una pieza
        dedo(30,y0,300,y0+8);a=ab() and abs(izq()-8)<2 and limpio()
        dedo(300,300,60,310);z=not ab() and izq()<-300 and limpio()
        ok(a and z,f'sección {m}: deslizar abre y deslizar oculta')
        dedo(30,300,42,620);dedo(230,120,380,125);ok(not ab(),f'sección {m}: ni bajar la página ni deslizar por el centro abren el menú')
    g.goto('http://localhost:8765/index.html?metodo=1');g.wait_for_timeout(2800)
    dedo(40,120,300,122);ok(not ab(),'en PC1, mover una pieza no abre el menú')
    dedo(40,200,300,202);ok(ab(),'en PC1, desde una casilla vacía del borde sí');dedo(300,300,60,300)
    g.goto('http://localhost:8765/index.html?metodo=5');g.wait_for_timeout(2500)
    dedo(30,120,75,121,n=10,pausa=60);ok(not ab() and limpio(),'un recorrido corto y lento no lo abre')
    dedo(30,120,190,121,suelta=False);ok(-260<izq()<-120,'el menú sigue al dedo')
    ok(g.evaluate("(()=>{const f=document.getElementById('drawer-backdrop'),d=f.querySelector('.drawer'),c=getComputedStyle(d);return getComputedStyle(f).opacity==='1'&&c.opacity==='1'&&/^rgb\\(/.test(c.backgroundColor)})()"),'y es opaco mientras se desliza');cdp.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});g.wait_for_timeout(600);ok(not ab() and limpio(),'si el sistema corta el gesto, vuelve a su sitio')
    dedo(30,120,300,121);dedo(200,500,206,350);ok(ab(),'desplazar el menú hacia abajo no lo cierra')
    y=g.evaluate("(()=>{const e=[...document.querySelectorAll('.drawer *')].find(e=>/auto|scroll/.test(getComputedStyle(e).overflowX)&&e.scrollWidth>e.clientWidth+4);if(!e)return 0;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return r.top+r.height/2})()")
    if y: dedo(300,y,120,y);ok(ab(),'deslizar los fondos no cierra el menú')
    g.keyboard.press('Escape');g.wait_for_timeout(600)
    # sobre el tablero: desde el borde abre el menú y no mueve; por el centro pasa de jugada
    f=[x for x in g.frames if 'index5' in x.url][0];f.evaluate("apAbrir('italiana','m')");f.evaluate("apIr(4)");g.wait_for_timeout(900)
    r=f.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect();return r.top+r.height*.45})()");n=lambda:f.evaluate("state.game.history().length")
    dedo(28,r,300,r);ok(ab() and n()==4,'desde el borde del tablero abre el menú y no cambia la jugada');dedo(300,200,60,200) # más arriba que los fondos, que ahí se deslizan
    dedo(150,r,300,r);ok(not ab() and n()==3,'por el centro del tablero vuelve una jugada, como siempre')
    ok(not err,'sin errores '+str(err[:2]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
