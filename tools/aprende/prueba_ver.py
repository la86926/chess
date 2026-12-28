#!/usr/bin/env python3
"""Aprende Ajedrez se aprende viendo: nada pide una respuesta y todo avanza solo.
   Uso: python3 tools/aprende/prueba_ver.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def pagina(calma=False):
        c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
        if calma:c.add_init_script("localStorage.setItem('c17_movimiento','reducido')")
        c.add_init_script("try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1'])localStorage.setItem(k,'1')}catch(e){}")
        g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto('http://localhost:8765/index3.html');g.wait_for_timeout(1500);return g
    TODO="""async()=>{const m=[],t=document.getElementById('aa-dice'),b=document.getElementById('aa-adelante');let n=0;soundOn=false;
      for(const id in AA_LECCIONES){AAApp.abrirLeccion(id,{etapa:'descubre'});let k=0;
        for(;k<400;k++){n++;const x=t.textContent;
          if(!x.trim()||/¿|undefined|null/.test(x))m.push(id+' texto: '+x);if(t.scrollHeight>t.clientHeight+2)m.push(id+' no cabe: '+x);
          if(state.freemode)m.push(id+' tablero libre');if(b.disabled)break;b.click();}
        if(k>398)m.push(id+' no termina');
        const L=AA_LECCIONES[id],T=['practica','hazlo','comprueba'].filter(z=>L[z]).map(z=>L[z]).concat(L.extra||[]),u=T[T.length-1],g=new Chess(u.fen);(u.linea||[]).forEach(z=>g.move({from:z.slice(0,2),to:z.slice(2,4),promotion:z[4]||'q'}));
        if(g.fen()!==state.game.fen())m.push(id+' no acaba en la última posición');
        await new Promise(r=>setTimeout(r,0));}
      return {n,m};}"""
    g=pagina();r=g.evaluate(TODO);ok(not r['m'],f"las 217 lecciones se recorren enteras ({r['n']} pasos) sin preguntas {r['m'][:5]}")
    # solo brilla la jugada que se enseña: la respuesta del rival se desliza sin estela, aro ni tablero apagado
    BRILLO="""async()=>{const m=[],b=document.getElementById('aa-adelante'),E=AAApp.estado;let si=0,no=0;
      for(const id in AA_LECCIONES){AAApp.abrirLeccion(id,{etapa:'descubre'});if(E.auto)document.getElementById('aa-pausa').click();
        for(let k=0;k<400&&!b.disabled;k++){
          const f0=state.game.fen(),n0=E.ej?E.ej.n:-1;b.click();const h=state.game.history({verbose:true}),mv=h[h.length-1];
          if(!mv||state.game.fen()===f0||!E.capa.jugada||E.capa.jugada.san!==mv.san)continue;
          const S=!E.ej&&E.demo&&E.demo[E.paso].paso,h0=E.ej?E.ej.lado:(AA_LECCIONES[id].observa[0].orient||AA_LECCIONES[id].descubre.orient||AA_LECCIONES[id].descubre.fen.split(' ')[1]);
          const toca=state.game.in_checkmate()||(E.ej&&E.ej.def.error!==undefined?false:S&&S.brilla!==undefined?!!S.brilla:mv.color===h0),ve=!!document.querySelector('.cine-estela,.cine-noche'),mas=!!document.querySelector('.cine-foco,.cine-onda,.es-foco,.cine-rayo,.cine-mota');
          toca?si++:no++;if(toca!==ve||(!toca&&mas))m.push(id+' '+mv.san);
          if(state.game.in_checkmate()&&!/[kq]/.test(mv.flags)&&!document.querySelector('.cine-noche'))m.push(id+' sin remate '+mv.san);
          if(toca&&state.game.in_check()&&!document.querySelector('.cine-noche')&&document.querySelectorAll('.cine-rayo').length!==PCCine.jaques(PCCine.rey(state.game.turn())).length)m.push(id+' rayo '+mv.san);}
        await new Promise(r=>setTimeout(r,0));}
      return {m,si,no};}"""
    r=g.evaluate(BRILLO);ok(not r['m'] and r['si']>800 and r['no']>200,f"brillan {r['si']} jugadas que se enseñan y {r['no']} respuestas o errores van sencillas {r['m'][:6]}")
    # una lección sola, sin tocar nada
    g.evaluate("AAApp.estado.velocidad=1.5;AAApp.abrirLeccion('N1-023',{etapa:'descubre'})");g.evaluate("AAApp.estado.auto||document.getElementById('aa-pausa').click()")
    visto=[];
    for _ in range(140):
        g.wait_for_timeout(500);x=g.evaluate("[AAApp.paso(),AAApp.pasos().length,AAApp.estado.ej?AAApp.estado.paso+'/'+AAApp.estado.ej.n:'']")
        if not visto or visto[-1]!=x:visto.append(x)
        if x[0]==x[1]-1 and x[2] and x[2].split('/')[0]==x[2].split('/')[1]:break
    ok(visto[0][0]==0 and visto[-1][0]==visto[-1][1]-1 and len(visto)>=8,f'la lección 23 avanza sola hasta el final {[v[0]+1 for v in visto]}');g.wait_for_timeout(6500)
    ok(g.evaluate("AADatos.leer(AADatos.CLAVES.progreso).lecciones['N1-023'].estado")=='completada','al verla entera queda completada')
    ok(not g.is_visible('#b-hint') and not g.is_visible('#b-sol') and not g.is_visible('#aa-opciones'),'sin pista, solución ni opciones')
    # el tablero no mueve piezas: solo se tocan los lados
    g.evaluate("AAApp.estado.auto&&document.getElementById('aa-pausa').click();AAApp.abrirLeccion('N2-005',{etapa:'descubre'});if(AAApp.estado.auto)document.getElementById('aa-pausa').click();for(let i=0;i<20&&!AAApp.estado.ej;i++)document.getElementById('aa-adelante').click()");g.wait_for_timeout(500)
    r=g.locator('#board').bounding_box();E=lambda:g.evaluate("[AAApp.estado.paso,state.game.history().length]")
    a=E();g.touchscreen.tap(r['x']+r['width']*.8,r['y']+90);g.wait_for_timeout(200);d=E();g.touchscreen.tap(r['x']+r['width']*.2,r['y']+90);g.wait_for_timeout(200);e=E()
    ok(a==[0,0] and d==[1,1] and e==[0,0],f'en un ejemplo, la derecha avanza una jugada y la izquierda vuelve {a}{d}{e}')
    g.keyboard.press('ArrowRight');g.wait_for_timeout(200);ok(E()==[1,1],'flechas del teclado')
    # Repaso
    g.click('.tab[data-v=discover]');g.wait_for_timeout(300);g.select_option('#aa-descubre-nivel','2');g.click('#aa-descubre-empezar');g.wait_for_timeout(500);t0=g.inner_text('#aa-titulo')
    for _ in range(20):
        if g.evaluate("AAApp.estado.paso>=AAApp.estado.ej.n"):break
        g.evaluate("document.getElementById('aa-adelante').click()");g.wait_for_timeout(60)
    ok(t0=='Una táctica' and g.inner_text('#aa-titulo') not in ('','Una táctica'),'Repaso: se mira y al final dice qué táctica era ('+g.inner_text('#aa-titulo')+')')
    f=g.evaluate("AAApp.estado.descubreItem.clave");g.click('#b-next-top');g.wait_for_timeout(400);ok(g.evaluate("AAApp.estado.descubreItem.clave")!=f,'«Otra posición» trae otra')
    ok(not g.er,'sin errores '+str(g.er[:3]));g.close()
    g=pagina(True);r=g.evaluate(TODO);ok(not r['m'] and not g.er and not g.locator('.cine-marco,.cine-onda').count(),'con «reducir movimiento» también se recorre todo '+str(r['m'][:3]+g.er[:2]));b.close()
print('TODO CORRECTO' if not malos else 'FALLOS: %d'%len(malos));sys.exit(bool(malos))
