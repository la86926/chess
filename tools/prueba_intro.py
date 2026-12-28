#!/usr/bin/env python3
"""La entrada de Partidas, Aperturas y Estructuras (pc-intro.js): sale en su sección, con todo el texto dentro del tablero, se va sola
   o al primer toque, no estorba a los botones y no existe en PC1 ni PC2 ni con «reducir movimiento».
   Uso: python3 tools/prueba_intro.py [CARPETA_DE_CAPTURAS]   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
FOTOS=sys.argv[1] if len(sys.argv)>1 else '';malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
# lo que se sale del tablero, o los nombres que pisan al rey, con las animaciones en el momento T
MIDE="""T=>{const m=document.querySelector('.in-marco');if(!m)return ['no sale'];
  document.getAnimations().forEach(a=>{try{a.pause();a.currentTime=T;}catch(e){}});
  const R=m.getBoundingClientRect(),mal=[],caja=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect();};
  m.querySelectorAll('small,.in-banda b,.in-lado b,.in-pie,.in-jugadas').forEach(e=>{const r=caja(e);if(r.width&&(r.left<R.left+2||r.right>R.right-2||r.top<R.top||r.bottom>R.bottom))mal.push('se sale: '+e.textContent);});
  m.querySelectorAll('.in-lado').forEach(l=>{const a=caja(l.querySelector('b')),k=l.querySelector('.in-rey').getBoundingClientRect(),p=k.width*.12;if(a.right>k.left+p&&a.left<k.right-p)mal.push('pisa al rey: '+l.querySelector('b').textContent);});
  return mal;}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(n,ancho=390,**mas):
        c=b.new_context(viewport={'width':ancho,'height':844},is_mobile=ancho<700,has_touch=ancho<700,service_workers='block',**mas)
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','aa_aperturas_mano'])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(1400);return g
    hay=lambda g:g.locator('.in-marco').count()
    ENTRAR={4:"ptAbrir(PARTIDAS[3].id)",5:"apAbrir('italiana');document.querySelector('.ap-fila').click()",6:"apAbrir('erizo');document.querySelector('.ap-fila').click()"}
    NOMBRE={4:'Partidas',5:'Aperturas',6:'Estructuras'}
    for ancho in (320,390,1200):
        for tema in ('light','dark'):
            for n in (4,5,6):
                g=pagina(n,ancho,color_scheme=tema);s=f'{NOMBRE[n]} {ancho} {tema}: ';g.evaluate(ENTRAR[n])
                r=g.evaluate(MIDE,1300);ok(not r,s+'sale y cabe '+'; '.join(r))
                if FOTOS:g.screenshot(path=f'{FOTOS}/{n}-{ancho}-{tema}.png')
                g.context.close()
    # todos los nombres, en el teléfono angosto
    g=pagina(4,320);mal=[]
    for i in range(g.evaluate('PARTIDAS.length')):
        g.evaluate('i=>ptAbrir(PARTIDAS[i].id)',i);mal+=g.evaluate(MIDE,1300)
    ok(not mal,'los nombres de todas las partidas caben '+'; '.join(mal[:6]));g.context.close()
    for n in (5,6):
        g=pagina(n,320);mal=[];total=0
        for a in g.evaluate("(window.APERTURAS||window.ESTRUCTURAS||[]).map(a=>a.id)"):
            g.evaluate('a=>apAbrir(a)',a)
            for i in range(g.locator('.ap-fila').count()):
                g.evaluate("i=>document.querySelectorAll('.ap-fila')[i].click()",i);mal+=g.evaluate(MIDE,900);total+=1
        ok(total and not mal,f'{NOMBRE[n]}: los {total} apartados caben '+'; '.join(sorted(set(mal))[:6]));g.context.close()
    # se va sola, se va al tocar y no estorba
    for n in (4,5,6):
        g=pagina(n);s=NOMBRE[n]+': ';g.evaluate(ENTRAR[n]);ok(hay(g)==1 and not g.locator('.pc-lados').count(),s+'sale sola, sin la mano encima')
        g.wait_for_timeout(2900);ok(hay(g)==0,s+'desaparece sola');ok(g.evaluate("[...document.querySelectorAll('#board .pc')].every(e=>getComputedStyle(e).opacity==='1'||e.closest('.ap-fuera'))"),s+'las piezas quedan en su sitio')
        g.context.close()
        g=pagina(n);g.evaluate("try{localStorage.setItem('pc_lados_visto_v1','1')}catch(e){}");g.evaluate(ENTRAR[n]);g.wait_for_timeout(500);k=g.evaluate('state.game.history().length')
        r=g.locator('#board').bounding_box();g.touchscreen.tap(r['x']+r['width']*.85,r['y']+r['height']*.5);g.wait_for_timeout(350)
        ok(hay(g)==0 and g.evaluate('state.game.history().length')>=k,s+'al tocar se va y el tablero responde');ok(not g.er,s+'sin errores '+' | '.join(g.er[:2]));g.context.close()
        g=pagina(n);g.evaluate("localStorage.setItem('c17_movimiento','reducido')");g.evaluate(ENTRAR[n]);ok(hay(g)==0,s+'con «reducir movimiento» no sale');g.context.close()
    for n in (1,2):
        g=pagina(n);ok(not g.evaluate('!!window.PCIntro'),f'PC{n} no lleva entrada');g.context.close()
print('\nTODO CORRECTO' if not malos else f'\n{len(malos)} FALLOS');sys.exit(bool(malos))
