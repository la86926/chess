#!/usr/bin/env python3
"""El menú lateral reúne tablero, fondo, apariencia y mascota; en las secciones ya no hay barra con persiana ni botones repetidos.
Requiere: python3 -m http.server 8765 en la raíz."""
import sys
from playwright.sync_api import sync_playwright
mal=0
def ok(c,t,v=''):
    global mal
    mal+=not c;print('✓' if c else '✗',t,v if not c else '')
VISTOS="for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1','aa_aperturas_mano','pc_mascota_aviso_v2'])localStorage.setItem(k,'1')"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h in ((390,844),(1440,810)):
        print(f'— {w}×{h}');c=b.new_context(viewport={'width':w,'height':h},is_mobile=w<700,has_touch=w<700,service_workers='block');c.add_init_script(VISTOS)
        g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:d.accept())
        def marco(m):return [x for x in g.frames if f'index{m}.html' in x.url][0]
        def abre():
            if not g.evaluate("document.getElementById('drawer-backdrop').classList.contains('open')"):g.click('#menu-button');g.wait_for_timeout(500)
        for m in '123456':
            g.goto('http://localhost:8765/index.html?metodo='+m);g.wait_for_timeout(2300);f=marco(m)
            ok(not f.evaluate("!!document.querySelector('#b-banner,#b-gift,.pcm-boton,#pc-tablero-btn,#pc-modo,#gift-modal,#v-guide,#v-method,#v-motifs')"),f'sección {m}: sin persiana ni botones repetidos')
            if m in '12':ok(not f.evaluate("!!document.querySelector('.topbar')") and f.evaluate("document.querySelectorAll('.view').length")==1,f'sección {m}: solo queda entrenar')
            ok(f.evaluate("document.documentElement.scrollWidth<=innerWidth"),f'sección {m}: sin desbordes')
            abre();ok(g.is_visible('#c-tablero') and g.inner_text('#c-tablero-nombre')=='Cielo' and g.is_visible('#c-mascotas .masc[aria-checked=true]') and g.is_visible('#c-fondo-subir'),f'sección {m}: tablero, «Sube tu foto» y mascota en el menú')
            g.click('#c-tablero');g.wait_for_timeout(900);ok(f.evaluate("(()=>{const e=document.querySelector('.pc-tema');return !!e&&e.getBoundingClientRect().width>0})()"),f'sección {m}: el menú abre los tableros')
        for m in '123':
            g.goto('http://localhost:8765/index.html?metodo='+m);g.wait_for_timeout(2300);f=marco(m)
            if m=='3':f.evaluate("AAApp.abrirLeccion('N1-012')");g.wait_for_timeout(1200)
            pose=lambda:f.evaluate("(document.querySelector('#pc-mascota .p0')||{getAttribute:()=>null}).getAttribute('src')")
            abre();g.click('.masc[data-m=gato]');g.wait_for_timeout(1500);ok(pose()=='mascotas/gato-0.webp' and g.inner_text('#c-mascota-nombre')=='Gatito',f'sección {m}: elegir una la cambia al instante',pose())
            q=g.evaluate("(()=>{const f=document.getElementById('c-mascotas-fila'),s=document.querySelector('.masc.sin'),x=()=>s.getBoundingClientRect().left,a=x();f.scrollLeft=9999;const r=[f.scrollLeft>50,x()===a,s.getBoundingClientRect().right<=f.getBoundingClientRect().left+6];f.scrollLeft=0;return r})()");ok(all(q),f'sección {m}: «Sin mascota» queda fijo y las caritas se deslizan',q)
            for x in ('zorro','panda','buho'):g.evaluate("x=>document.querySelector('.masc[data-m='+x+']').click()",x)
            g.wait_for_timeout(1800);ok(pose()=='mascotas/buho-0.webp' and f.locator('#pc-mascota').count()==1,f'sección {m}: tocando varias seguidas queda la última',pose())
            if m=='3':ok('buho-cara' in f.evaluate("document.querySelector('#aa-tutor-cara img').src"),'la del globo es la misma')
            g.click('.masc[data-m=""]');g.wait_for_timeout(700);ok(pose() is None and g.inner_text('#c-mascota-nombre')=='Sin mascota',f'sección {m}: se puede quitar')
            elegido=lambda:g.evaluate("(document.querySelector('#c-mascota-cuanto [aria-pressed=true]')||{dataset:{}}).dataset.c")
            ok(g.is_visible('#c-mascota-cuanto') and elegido()=='vez',f'sección {m}: al quitarla queda en «Solo esta vez»',elegido())
            g.click('.masc[data-m=""]');g.wait_for_timeout(1500);ok(pose()=='mascotas/buho-0.webp' and not g.is_visible('#c-mascota-cuanto'),f'sección {m}: tocando otra vez vuelve la misma',pose())
            def reabrir(): # otra pestaña del mismo dispositivo: lo mismo que cerrar la app y abrirla
                global g
                v=g;g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:d.accept());v.close();g.goto('http://localhost:8765/index.html?metodo='+m);g.wait_for_timeout(2500)
                if m=='3':marco(3).evaluate("AAApp.abrirLeccion('N1-012')");g.wait_for_timeout(900)
                return marco(m)
            g.click('.masc[data-m=""]');g.wait_for_timeout(600);f=reabrir();ok(pose()=='mascotas/buho-0.webp',f'sección {m}: «Solo esta vez» y al abrir de nuevo ya volvió',pose())
            abre();g.click('.masc[data-m=""]');g.click('#c-mascota-cuanto [data-c=siempre]');g.wait_for_timeout(600);f=reabrir();ok(pose() is None,f'sección {m}: «Siempre» sigue quitada al abrir de nuevo',pose())
            abre();ok(elegido()=='siempre',f'sección {m}: el menú lo recuerda');g.click('.masc[data-m=""]');g.wait_for_timeout(1500);ok(pose()=='mascotas/buho-0.webp',f'sección {m}: y se recupera con un toque',pose())
            abre();g.click('.masc[data-m=pajaro]');g.wait_for_timeout(1500);ok(pose()=='mascota.png',f'sección {m}: al elegir una, vuelve')
            g.keyboard.press('Escape');g.wait_for_timeout(600)
            if m=='3':f.evaluate("AAApp.abrirLeccion('N1-012')");g.wait_for_timeout(1200)
            r=f.locator('#pc-mascota').bounding_box();x,y=r['x']+r['width']/2,r['y']+r['height']/2
            for _ in (1,2):(g.touchscreen.tap if w<700 else g.mouse.click)(x,y);g.wait_for_timeout(90)
            g.wait_for_timeout(1300);q=g.locator('#c-mascotas').bounding_box();ok(g.evaluate("document.getElementById('drawer-backdrop').classList.contains('open')") and 0<q['y']<h-40,f'sección {m}: doble toque sobre ella abre el menú en «Mascota»',q);g.keyboard.press('Escape');g.wait_for_timeout(500)
        # tutorial: cada paso señala algo que existe
        for m in '13':
            g.goto('http://localhost:8765/index.html?metodo='+m);g.wait_for_timeout(2300);m=='3' and marco(3).evaluate("document.querySelector('.tab[data-v=levels]').click()");g.evaluate("PCTutorial.abrir()");r_=[]
            for _ in range(14):
                g.wait_for_timeout(120);r_.append((g.inner_text('#tuto-titulo') if g.locator('#tuto-titulo').count() else '',g.evaluate("!!document.querySelector('.con-foco')")))
                if g.inner_text('#tuto-sig')=='Empezar':break
                g.click('#tuto-sig')
            sin=[t for t,c_ in r_[1:-1] if not c_];ok(len(r_)>4 and not sin,f'sección {m}: el tutorial señala todo lo que nombra',sin)
        ok(not E,'sin errores',E[:3]);c.close()
    b.close()
print('TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(1 if mal else 0)
