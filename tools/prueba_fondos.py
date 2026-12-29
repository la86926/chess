#!/usr/bin/env python3
"""Fondos: la lista, una foto propia, el desenfoque en vivo y lo guardado. Requiere: python3 -m http.server 8765 en la raíz."""
import io,pathlib,re,sys
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent;mal=0
def ok(c,t,x=''):
    global mal
    mal+=not c;print('✓' if c else '✗',t,x)
h=(R/'index.html').read_text();ok((R/'c17/fondos.js').read_text().strip() in h,'la copia de fondos.js en index.html es la misma')
ids=re.findall(r"\{id:'(f\d+)'",(R/'c17/fondos.js').read_text());ok(len(ids)==24==len(set(ids)) and all((R/f'c17/fondos/{i}{s}').exists() for i in ids for s in ('.svg','-m.webp')),'24 fondos con su miniatura')
im=Image.new('RGB',(1500,2000),'#fff');d=ImageDraw.Draw(im)
for i in range(0,2000,100):d.rectangle([0,i,1500,i+50],fill='#111')
b_=io.BytesIO();im.save(b_,'JPEG');FOTO={'name':'a.jpg','mimeType':'image/jpeg','buffer':b_.getvalue()}
# cuánto cambia la imagen de una fila a otra: alto si está nítida, casi nada si está desenfocada
BORDE="""async()=>{const i=new Image();i.src=C17Fondos.hecho().u;await i.decode();const c=document.createElement('canvas');c.width=20;c.height=600;const x=c.getContext('2d');x.drawImage(i,0,0,20,600);const p=x.getImageData(10,0,1,600).data;let a=255,b=0;for(let k=800;k<1600;k+=4){a=Math.min(a,p[k]);b=Math.max(b,p[k]);}return b-a}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,alto in ((390,844),(1440,810)):
        c=b.new_context(viewport={'width':w,'height':alto},is_mobile=w<700,has_touch=w<700,service_workers='block')
        c.add_init_script("for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')")
        g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.goto('http://localhost:8765/index.html?metodo=1');g.wait_for_timeout(2500);print(f'— {w}×{alto}')
        dentro=lambda q:g.evaluate("q=>{const d=document.querySelector('iframe.app-frame.active').contentDocument;return eval(q)}",q)
        g.click('#menu-button');g.wait_for_timeout(700)
        ok(not g.is_visible('#c-fondo-des'),'sin fondo no hay barra de desenfoque')
        g.click('.fondo-op[data-fondo=f22]');g.wait_for_timeout(200)
        ok('f22.svg' in dentro("d.documentElement.style.getPropertyValue('--c-fondo')") and g.input_value('#c-fondo-nivel')=='0','un fondo de la lista se pone al instante y nítido')
        # sin desenfoque, lo que se pinta es la imagen misma, en claro y en oscuro
        mal2=[]
        for modo in ('light','dark'):
            c2=b.new_context(viewport={'width':w,'height':alto},service_workers='block',color_scheme=modo);h2=c2.new_page()
            for f in ids:
                h2.goto('http://localhost:8765/version.json');h2.evaluate("f=>localStorage.setItem('c17_fondo',f)",f);h2.goto('http://localhost:8765/index6.html');h2.wait_for_timeout(250)
                h2.add_style_tag(content='body>*{visibility:hidden!important}*{visibility:hidden!important}html,body{visibility:visible!important}');h2.wait_for_timeout(60)
                v=Image.open(io.BytesIO(h2.screenshot())).convert('RGB').resize((8,8))
                h2.goto('http://localhost:8765/version.json');h2.set_content(f'<body style="margin:0;height:{alto}px;background:url(/c17/fondos/{f}.svg) center/cover">',wait_until='load');h2.wait_for_timeout(150);q_=Image.open(io.BytesIO(h2.screenshot())).convert('RGB').resize((8,8))
                if max(abs(i-j) for A,B in zip(v.getdata(),q_.getdata()) for i,j in zip(A,B))>14:mal2.append((modo,f))
            c2.close()
        ok(not mal2,'a 0 % los 24 fondos se ven tal cual la imagen, en claro y en oscuro',mal2)
        g.set_input_files('#c-fondo-archivo',FOTO);g.wait_for_timeout(1200)
        i=g.evaluate('C17Fondos.leer()');ok(i[0]=='m' and dentro("d.documentElement.dataset.fondo")==i and 'blob:' in dentro("d.documentElement.style.getPropertyValue('--c-fondo')"),'la foto queda de fondo en la sección')
        def barra(v):
            r=g.locator('#c-fondo-nivel').bounding_box();y=r['y']+r['height']/2;x=lambda q:r['x']+13+(r['width']-26)*q/100
            g.mouse.move(x(int(g.input_value('#c-fondo-nivel'))),y);g.mouse.down();g.mouse.move(x(50),y);g.mouse.move(x(v),y);g.wait_for_timeout(300)
        g.locator('#c-fondo-des').scroll_into_view_if_needed();barra(0)
        ok(dentro("!!d.getElementById('c17-vivo')") and g.evaluate("getComputedStyle(document.querySelector('.drawer .marca')).opacity==='0'&&document.getElementById('drawer-backdrop').classList.contains('open')"),'al mover la barra se ve la página en vivo, con el menú apartado')
        g.mouse.up();g.wait_for_timeout(1500);n=g.evaluate(BORDE);barra(100);g.mouse.up();g.wait_for_timeout(1500);m=g.evaluate(BORDE)
        ok(n>200 and m<20,'0 % nítida y 100 % solo colores',[n,m])
        ok(not dentro("!!d.getElementById('c17-vivo')") and not g.evaluate("document.getElementById('drawer-backdrop').classList.contains('viendo')"),'al soltar vuelve el menú')
        # un fondo oscuro lleva la app a oscuro; uno claro devuelve la apariencia que había; lo elegido a mano manda
        M=lambda:(g.evaluate("document.documentElement.dataset.modo"),dentro("d.documentElement.dataset.modo"))
        elige=lambda f:(g.evaluate("f=>document.querySelector('.fondo-op[data-fondo='+f+']').click()",f),g.wait_for_timeout(500));r_=[]
        osc=('f01','f19','f20','f11','f18','f02','f17','f24','f10')
        for f in osc:elige(f);r_.append(M()==('oscuro','oscuro'));elige('f12');r_.append(M()==('claro','claro'))
        ok(all(r_),'los 9 fondos oscuros pasan a modo oscuro y al volver a uno claro regresa el tuyo',r_.count(False) or '')
        elige('f24');g.evaluate("document.querySelector('#tema [data-modo=claro]').click()");g.wait_for_timeout(200);x1=M();elige('f10');x2=M();elige('f12');g.evaluate("document.querySelector('#tema [data-modo=oscuro]').click()");g.wait_for_timeout(200);elige('f13');x3=M();g.evaluate("document.querySelector('#tema [data-modo=sistema]').click()");g.wait_for_timeout(200)
        ok(x1==('claro','claro') and x2==('oscuro','oscuro') and x3==('oscuro','oscuro'),'la apariencia elegida a mano se respeta',[x1,x2,x3])
        elige(i);g.wait_for_timeout(900)
        # un toque rápido en la barra y luego otro fondo: se ve el elegido, sin nada encima
        g.locator('#c-fondo-des').scroll_into_view_if_needed();r=g.locator('#c-fondo-nivel').bounding_box()
        for x in (.3,.7,.5):g.mouse.click(r['x']+r['width']*x,r['y']+r['height']/2);g.wait_for_timeout(30)
        g.keyboard.press('ArrowRight');g.keyboard.press('ArrowRight');g.wait_for_timeout(500);bien=True
        for f in ('f23','f24','f12',i):
            g.evaluate("f=>document.querySelector('.fondo-op[data-fondo='+f+']').click()",f);g.wait_for_timeout(900 if f==i else 60)
            bien=bien and dentro("d.documentElement.dataset.fondo")==f and not dentro("!!d.getElementById('c17-vivo')") and (f==i or f in dentro("d.documentElement.style.getPropertyValue('--c-fondo')"))
        g.wait_for_timeout(700);ok(bien and not dentro("!!d.getElementById('c17-vivo')"),'cada clic en un fondo se ve al instante, también después de tocar la barra')
        g.evaluate("C17Fondos.ponerNivel(C17Fondos.leer(),100);C17FondosMenu.elegir(C17Fondos.leer())");g.wait_for_timeout(900)
        g.click('.app-choice[data-app="4"]');g.wait_for_timeout(2500);ok('blob:' in dentro("d.documentElement.style.getPropertyValue('--c-fondo')"),'otra sección abre con la misma foto')
        g.reload();g.wait_for_timeout(2500);ok(g.evaluate('C17Fondos.hecho().k')==i+':100' and 'blob:' in dentro("d.documentElement.style.getPropertyValue('--c-fondo')"),'sigue ahí al volver a abrir')
        g.click('#menu-button');g.wait_for_timeout(700);g.set_input_files('#c-fondo-archivo',{'name':'x.heic','mimeType':'image/heic','buffer':b'nada'});g.wait_for_timeout(500)
        ok('no se pudo abrir' in g.inner_text('#c-fondo-nota') and g.evaluate('C17Fondos.leer()')==i,'una foto que no se puede abrir lo dice y no cambia nada')
        g.click('#c-fondo-quitar');g.wait_for_timeout(400);q=g.evaluate("(async()=>[C17Fondos.leer(),C17Fondos.fotos().length,await C17Fondos.bd('readonly',s=>s.getAllKeys())])()")
        ok(q[0]=='ninguno' and q[1]==0 and not q[2],'quitar la foto la borra',q[2])
        ok(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),'sin desbordes');ok(not E,'sin errores',E);c.close()
    b.close()
print('TODO CORRECTO' if not mal else f'{mal} FALLOS');sys.exit(bool(mal))
