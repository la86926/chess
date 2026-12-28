#!/usr/bin/env python3
"""Abre todas las explicaciones de PC1 o PC2 y revisa la pantalla.
Uso: python3 tools/prueba_explicacion.py pc1|pc2   (necesita python3 -m http.server 8765 en la raíz)"""
import sys
from playwright.sync_api import sync_playwright
CUAL=sys.argv[1] if len(sys.argv)>1 else 'pc2'; UNO=CUAL=='pc1'
mal=[]
def ok(c,t): print(('✓ ' if c else '✗ ')+t); (None if c else mal.append(t))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':375,'height':740},is_mobile=True,has_touch=True,service_workers='block');c.add_init_script("localStorage.setItem('c17_movimiento','reducido')")
    c.add_init_script("try{localStorage.setItem('pc_tutorial_visto_v1','1')}catch(e){}")
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost:8765/index'+('1' if UNO else '2')+'.html');g.wait_for_timeout(2000)
    g.evaluate("jumpToNumber(5)");g.click('#b-explain');g.wait_for_timeout(900)
    ok(g.inner_text('#explain-title')!='','se abre con su título')
    r=g.evaluate("""async()=>{
      const f=[],esperado=(us,fen)=>{const h=new Chess(fen);us.forEach(u=>h.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}));return h;};
      const visto=()=>[...document.querySelectorAll('.xp-pc:not(.fuera)')].map(e=>e.style.left+e.style.top).sort().join();
      const toca=n=>{let h=[];n.board().forEach((r,y)=>r.forEach((q,x)=>{if(q)h.push([x,y]);}));return h;};
      const D=PC_EXPLICA_DATOS,ev=(s)=>document.querySelector(s);
      for(const p of PC_EJERCICIOS){
        const d=D[p.n];PC_EXPLICA.abrir(p);
        for(const v of d.a?['posicion','jugada','otra']:['posicion','jugada']){
          ev('#xp-tabs [data-v='+v+']').click();
          const us=v==='posicion'?[]:v==='jugada'?(d.l||p.u):d.a[0];
          if(us.length){const l=[...document.querySelectorAll('#xp-linea [data-i]')];if(l.length!==us.length)f.push(p.n+v+' jugadas');l[l.length-1].click();
            if(!ev('#xp-sig').disabled)f.push(p.n+v+' > sigue activo al final');}
          const g=esperado(us,p.fen),neg=p.o==='b',s=toca(g).map(([x,y])=>(neg?7-x:x)*12.5+'%'+(neg?7-y:y)*12.5+'%').sort().join();
          if(visto()!==s)f.push(p.n+v+' tablero');
          if(d.k&&v==='jugada'){if(d.k.length!==us.length||d.k.some(t=>!t))f.push(p.n+' frases');
            document.querySelectorAll('#xp-linea [data-i]').forEach((b,i)=>{if(i%5===0){document.querySelectorAll('#xp-linea [data-i]')[i].click();if(ev('#xp-texto').innerText.trim().length<4)f.push(p.n+' frase '+i);}});}
          if(!ev('#xp-texto').innerText.trim())f.push(p.n+v+' sin texto');
          if(document.querySelectorAll('#xp-texto b[data-t]').length===0&&v!=='otra')f.push(p.n+v+' sin casillas');
        }
      }
      return f;}""")
    r=[x for x in r if 'sin casillas' not in x] ; ok(not r,'las '+str(g.evaluate('PC_EJERCICIOS.length'))+': tablero, jugadas y texto correctos '+str(r[:8]))
    g.evaluate("PC_EXPLICA.abrir(PC_EJERCICIOS["+('1118' if UNO else '6')+"])");g.click('#xp-tabs [data-v=jugada]');g.wait_for_timeout(500)
    y=lambda:g.evaluate("[document.getElementById('xp-sig').getBoundingClientRect().top,document.getElementById('xp-ant').getBoundingClientRect().top]")
    a=y();[g.click('#xp-sig') for _ in range(8)];ok(a==y(),'los botones no se mueven al avanzar')
    g.click('#xp-tabs [data-v=posicion]');ok(g.is_disabled('#xp-sig'),'en «Posición» las flechas quedan apagadas')
    g.click('#xp-texto b[data-t]');ok(g.evaluate("!!document.querySelector('.xp-pulso')"),'tocar una casilla del texto la ilumina')
    ok(g.evaluate("document.querySelector('#explain-modal .workspace-shell').scrollWidth<=document.querySelector('#explain-modal .workspace-shell').clientWidth+1"),'sin desbordes a lo ancho')
    if not UNO:
        ok(g.is_visible('#xp-video'),'botón de video donde hay video')
        g.evaluate("PC_EXPLICA.abrir(PC_EJERCICIOS[0])");ok(not g.is_visible('#xp-video'),'y oculto donde no hay')
    g.keyboard.press('ArrowRight');ok(g.evaluate("curr().n")==5,'las flechas del teclado no cambian de ejercicio')
    g.go_back();g.wait_for_timeout(300);ok(not g.is_visible('#explain-modal'),'Atrás cierra la explicación')
    ok(not er,'sin errores '+str(er[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{len(mal)} fallos')
