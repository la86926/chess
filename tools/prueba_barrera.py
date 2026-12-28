#!/usr/bin/env python3
"""La barrera del rey, el paso de página entre posiciones y el fuego del remate.
   Uso: python3 tools/prueba_barrera.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
KEYS="try{for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1'])localStorage.setItem(k,'1')}catch(e){}"
SIG="document.getElementById('aa-adelante').click()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for nom,vp,mv in (('teléfono',(390,844),True),('laptop',(1440,810),False)):
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},is_mobile=mv,has_touch=mv,service_workers='block');c.add_init_script(KEYS)
        g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost:8765/index3.html');g.wait_for_timeout(1500)
        def abre(i,paso):
            g.evaluate("([i,p])=>{AAApp.abrirLeccion(i,{etapa:'observa',paso:p});AAApp.estado.auto&&document.getElementById('aa-pausa').click()}",[i,paso]);g.wait_for_timeout(300)
        muro=lambda:g.evaluate("(()=>{const m=PCEscena.barrera(AAApp.estado.ej?AAApp.estado.ej.lado:AAApp.estado.lec.descubre.fen.split(' ')[1]);return [m&&m.q.join(' '),document.querySelectorAll('.es-barrera').length]})()")
        # el paso a otra posición: dos tableros que se deslizan y ninguna pieza que viaje
        abre('N1-034',1);g.evaluate(SIG)
        ok(g.evaluate("document.querySelectorAll('.cine-pagina').length")==2 and g.evaluate("[...board.querySelectorAll('.pc')].every(e=>!e.getAnimations().length)"),nom+': de Rf7 a «varias jugadas después» pasa la página, sin mover piezas')
        ok('Varias' in g.inner_text('.cine-letrero') ,nom+': con su rótulo');g.wait_for_timeout(2600)
        ok(not g.query_selector('.cine-pagina'),nom+': al terminar solo queda el tablero')
        g.evaluate("document.getElementById('aa-atras').click()");ok(g.evaluate("document.querySelectorAll('.cine-pagina').length")==2 and not g.query_selector('.cine-letrero'),nom+': al volver, pasa la página al revés');g.wait_for_timeout(900)
        abre('N2-020',4);ok(not g.query_selector('.cine-letrero'),nom+': al abrir un número suelto no sale rótulo')
        abre('N1-034',2);g.evaluate(SIG);ok(not g.query_selector('.cine-pagina'),nom+': una jugada normal no pasa la página')
        # posición nueva y jugada en el mismo paso: primero se ve la posición
        abre('N1-035',1);g.evaluate(SIG);ok(g.evaluate("state.game.fen().split(' ')[0]")=='1k6/8/1K6/8/8/8/8/3Q4',nom+': «Volvemos atrás» enseña la posición antes de jugar');g.wait_for_timeout(2400)
        ok(g.evaluate("state.game.in_checkmate()"),nom+': y luego llega Dd8#')
        abre('N1-035',1);g.evaluate(SIG);g.evaluate(SIG);g.wait_for_timeout(400);ok(g.evaluate("state.game.in_checkmate()&&AAApp.estado.etapa")=='comprende',nom+': avanzar deprisa no se salta la jugada')
        # la barrera nace con el rey y se queda hasta después del mate
        abre('N1-034',1);ok(muro()==[None,0],nom+': con los reyes lejos no hay tabla')
        g.evaluate(SIG);g.wait_for_timeout(300);ok(muro()==['d6 e6 f6',1],nom+': al acercarse el rey aparece su tabla');z=[]
        for _ in range(2):g.evaluate(SIG);g.wait_for_timeout(300);z.append(muro())
        ok(z==[['d6 e6 f6',1]]*2,nom+f': y no se borra mientras tanto {z}')
        g.evaluate(SIG);g.wait_for_timeout(1100);ok(muro()==['d7 e7 f7',1],nom+': Re6 pinta d7, e7 y f7');ok(g.evaluate("document.querySelectorAll('.es-fantasma').length")==1,nom+': y el rey negro choca con ella')
        g.evaluate(SIG);g.evaluate(SIG);g.wait_for_timeout(4200);ok(muro()==['d7 e7 f7',1] and g.evaluate("state.game.in_checkmate()"),nom+': sigue pintada después del mate')
        # finales de peones: la tabla del rey en la oposición y al lado del peón, siempre puesta
        abre('N2-035',0);z=[muro()[0]]
        for _ in range(2):g.evaluate(SIG);g.wait_for_timeout(150);z.append(muro()[0])
        ok(z==['d6 e6 f6','d6 e6 f6','e5 e6 e7'],nom+f': la oposición y luego la escolta del peón {z}')
        # el fuego: dama, torre y alfil; el caballo no
        for i,e,quema in (('N1-008','comprueba',1),('N1-005','comprueba',1),('N3-016','practica',1),('N2-021','practica',0)):
            n=g.evaluate("([i,e])=>{AAApp.abrirLeccion(i,{etapa:e});AAApp.estado.auto&&document.getElementById('aa-pausa').click();const E=AAApp.estado.ej;for(let j=0;j<E.n;j++)document.getElementById('aa-adelante').click();return document.querySelectorAll('.cine-corriente').length}",[i,e])
            ok(n==2+quema,f'{nom}: {i}, '+('con fuego y rayos' if quema else 'el caballo solo lleva rayos'))
        # un número se da por visto a la cuarta parte de su paso, y la celebración espera al final
        hechas=lambda i:g.evaluate("i=>{const p=AADatos.leer(AADatos.CLAVES.progreso).lecciones[i];return p?p.etapasHechas:[]}",i)
        abre('N2-014',0);g.wait_for_timeout(150);a='observa:0' in hechas('N2-014');g.wait_for_timeout(1900);ok(not a and 'observa:0' in hechas('N2-014'),nom+': la teoría se marca a la cuarta parte, no al instante')
        et=g.evaluate("(()=>{const L=AA_LECCIONES,o=[];for(const i in L)for(const e of ['practica','hazlo','comprueba'])if(L[i][e]&&(L[i][e].linea||[]).length===5)return [i,e]})()")
        g.evaluate("([i,e])=>{AAApp.abrirLeccion(i,{etapa:e});AAApp.estado.auto&&document.getElementById('aa-pausa').click()}",et);g.evaluate(SIG);a=et[1] in hechas(et[0]);g.evaluate(SIG)
        ok(not a and et[1] in hechas(et[0]),nom+f': el ejemplo de 5 jugadas ({et[0]}) se marca en la segunda')
        g.evaluate("()=>{AADatos.actualizarLeccion('N1-034',r=>{r.estado='iniciada';r.etapasHechas=['practica','hazlo']});AAApp.abrirLeccion('N1-034',{etapa:'comprueba'});AAApp.estado.auto&&document.getElementById('aa-pausa').click()}")
        g.wait_for_timeout(5200)
        ok('comprueba' in hechas('N1-034') and not g.evaluate("[...document.querySelectorAll('.cine-letrero')].some(e=>/COMPLETA/.test(e.textContent))"),nom+': sin mover nada también cuenta, y no tapa el tablero');g.evaluate(SIG)
        try:g.wait_for_function("[...document.querySelectorAll('.cine-letrero')].some(e=>/COMPLETA/.test(e.textContent))",timeout=9000);z=True
        except Exception:z=False
        ok(z,nom+': «¡Lección completa!» sale al terminar')
        # avance de versiones anteriores: se completa lo que ya se abrió, no lo que nunca se vio
        g.evaluate('''()=>{localStorage.removeItem('aa_visto25_v1');const T=(i,n)=>AAApp.abrirLeccion(i,{etapa:'descubre'})||AAApp.pasos().map(p=>p.clave).slice(0,n);
          const pon=(i,n,e)=>{const h=T(i,n);AADatos.actualizarLeccion(i,r=>{r.estado='iniciada';r.completadaEn=0;r.etapa=e;r.etapasHechas=h});};
          pon('N1-021',-1,'descubre');pon('N1-022',-3,'comprueba');pon('N1-033',-3,'practica');pon('N1-035',2,'observa');AAApp.abrirLeccion('N1-001',{etapa:'descubre'});}''');g.wait_for_timeout(500);g.reload();g.wait_for_timeout(1500)
        L=g.evaluate("(()=>{const p=AADatos.leer(AADatos.CLAVES.progreso).lecciones;return ['N1-021','N1-022','N1-033','N1-035'].map(i=>[p[i].estado,p[i].etapasHechas.length])})()")
        ok(L[0][0]==L[1][0]=='completada' and L[2][0]==L[3][0]=='iniciada' and L[3][1]==2,nom+f': los últimos números ya vistos quedan completados {L}')
        # el fuego: nada mientras la pieza viaja; al caer, solo sobre la línea del mate (aquí, la columna h)
        g.evaluate("AAApp.abrirLeccion('N1-008',{etapa:'comprueba'});AAApp.estado.auto&&document.getElementById('aa-pausa').click();document.getElementById('aa-adelante').click()")
        MIRA='''async()=>{const R=PCCine.RM,h=document.querySelector('.cine-noche').getAnimations()[0],c=document.querySelector('.cine-llama'),o={viaje:0,fuera:0,rey:0,torre:0};
          for(;;){const t=h.currentTime;if(t===null||t>R.suelo)break;const W=c.width,H=c.height,d=c.getContext('2d').getImageData(0,0,W,H).data,b=board.getBoundingClientRect(),m=c.getBoundingClientRect(),q=b.width/8,z=W/m.width;let en=(x,y,w,a)=>{let n=0,k=0;for(let j=Math.max(0,y*z|0);j<Math.min(H,(y+a)*z);j+=4)for(let i=Math.max(0,x*z|0);i<Math.min(W,(x+w)*z);i+=4){k++;if(d[(j*W+i)*4+3]>70)n++;}return k?n/k:0;};
            const X=b.left-m.left,Y=b.top-m.top;if(t<R.cae-15)o.viaje=Math.max(o.viaje,en(0,0,m.width,m.height));else{o.fuera=Math.max(o.fuera,en(X,Y,q*5.4,q*8));o.rey=Math.max(o.rey,en(X+q*7,Y,q,q));o.torre=Math.max(o.torre,en(X+q*7,Y+q*5,q,q));}
            await new Promise(r=>setTimeout(r,25));}
          return o;}'''
        o=g.evaluate(MIRA);ok(o['viaje']==0 and o['fuera']<.01 and o['rey']>.3 and o['torre']>.2,nom+f': el fuego espera a que caiga la torre, va por su columna y llega al rey { {k:round(v,2) for k,v in o.items()} }')
        # favoritos: guardar con la lección en marcha deja pintado el corazón del ítem guardado
        g.evaluate("AAApp.abrirLeccion('N1-034',{etapa:'observa',paso:1});AAApp.estado.auto||document.getElementById('aa-pausa').click()")
        g.evaluate("document.getElementById('aa-corazon').click()");g.wait_for_timeout(6000);g.evaluate("document.querySelector('#aa-fav-modal [role=checkbox]').click();document.getElementById('aa-fv-guardar').click()");g.wait_for_timeout(3000)
        ok(g.evaluate("AAApp.estado.paso===1&&document.getElementById('aa-corazon').classList.contains('lleno')"),nom+': al guardar un favorito el corazón queda pintado')
        g.evaluate("AAApp.abrirLeccion('N1-034',{etapa:'observa',paso:2});AAApp.estado.auto||document.getElementById('aa-pausa').click();document.getElementById('aa-corazon').click()");z=g.evaluate("AAApp.estado.auto");g.evaluate("document.getElementById('aa-fv-cancelar').click()")
        ok(not z and g.evaluate("AAApp.estado.auto"),nom+': si se cancela, la lección sigue');g.evaluate("document.getElementById('aa-pausa').click()")
        # casillas clave: dependen de la fila del peón y suben con él
        for paso,n in((0,3),(1,3),(2,3),(3,6),(4,6),(5,2)):
            g.evaluate("p=>AAApp.abrirLeccion('N3-028',{etapa:'observa',paso:p})",paso);g.wait_for_timeout(300)
            z=g.evaluate("document.querySelectorAll('.con-claves .es-casilla').length");ok(z>=n,nom+f': casillas clave, paso {paso+1}: {z}')
        # el fuego es solo del mate: un jaque no lo lleva
        g.evaluate("AAApp.abrirLeccion('N1-033',{etapa:'observa',paso:1});AAApp.estado.auto&&document.getElementById('aa-pausa').click()");g.evaluate(SIG)
        ok(g.evaluate("state.game.in_check()&&!state.game.in_checkmate()&&!document.querySelector('.cine-corriente')"),nom+': un jaque que no es mate no lleva fuego')
        ok(not er,nom+f': sin errores {er[:3]}');c.close()
    b.close()
print('TODO CORRECTO' if not malos else f'{len(malos)} fallos');sys.exit(bool(malos))
