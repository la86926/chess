"""Las capturas se ven igual en todas las secciones: la pieza capturada no crece, no se encoge ni se mueve antes del golpe,
y pasar a la jugada siguiente usa siempre la animación de una jugada (nunca la de cambiar de posición).
Uso: python3 tools/prueba_capturas.py  (con «python3 -m http.server 8765» en la carpeta de la web)"""
import sys
from playwright.sync_api import sync_playwright
U='http://localhost:8765/'
VIGIA="""(()=>{window.__malas=[];window.__n=0;const an=Element.prototype.animate;
Element.prototype.animate=function(k,o){const c=this.classList;
 if((c.contains('cine-trozo')&&!c.contains('eco')&&!c.contains('cine-pedazo')&&!this.style.clipPath)||(c.contains('pt-vuela')&&this.__cap)||c.contains('pc-capturada')){window.__n++;
  if(JSON.stringify(k).includes('scale(')||JSON.stringify(k).includes('translate'))window.__malas.push(c.value+' '+(window.__donde||''));}
 return an.call(this,k,o);};})()"""
fallos=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
    c.add_init_script("for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1'])localStorage.setItem(k,'1');"+VIGIA)
    g=c.new_page();g.set_default_timeout(100000);g.goto(U+'index3.html');g.wait_for_timeout(1800)
    r=g.evaluate("""async()=>{const E=AAApp.estado,F=[],N={saltos:0,capturas:0};let uso='';
      ['volar','mover','remate','corte'].forEach(k=>{const f=PCCine[k];PCCine[k]=function(){uso+=k+' ';return f.apply(this,arguments);};});
      const caso=async(ids)=>{for(const id of ids){window.__donde=id;aaAbrirLeccion(id,1);if(E.auto)document.getElementById('aa-pausa').click();
        for(let i=0;i<90;i++){await new Promise(r=>setTimeout(r,4));const x=document.getElementById('aa-adelante');if(!x||x.disabled)break;
          const a=state.game.fen(),et=E.etapa;uso='';x.click();const d=state.game.fen();
          if(a.split(' ')[0]===d.split(' ')[0])continue;const G=new Chess(a);
          const m=G.moves({verbose:true}).find(m=>{G.move(m);const s=G.fen().split(' ')[0]===d.split(' ')[0];G.undo();return s;});
          if(m){N.saltos++;if(m.captured)N.capturas++;if(!/mover|remate|corte/.test(uso)||/volar/.test(uso))F.push(id+' '+et+'→'+E.etapa+' '+m.san+' ['+uso+']');}
          if(E.id!==id&&E.lec&&E.id)break;}
        /* y de vuelta */
        for(let i=0;i<90;i++){const x=document.getElementById('aa-atras');if(!x||x.disabled)break;x.click();await new Promise(r=>setTimeout(r,2));}
      }};
      const ids=Object.keys(AA_LECCIONES);await caso(ids);return {F,N,L:ids.length,malas:[...new Set(window.__malas)],n:window.__n};}""")
    print('Aprende:',r)
    if not r or r['F'] or r['malas']:fallos.append('Aprende')
    # Partidas, Aperturas, Estructuras, PC1 y PC2: la capturada se queda en su casilla con su tamaño
    MIRA="""()=>{window.__f=[];window.__v=0;const M=()=>{document.querySelectorAll('.pc-capturada').forEach(e=>{window.__v++;const m=getComputedStyle(e).transform;if(m!=='none')window.__f.push('capturada '+m);});requestAnimationFrame(M);};M();}"""
    for n,sel in ((1,'#b-sol'),(2,'#b-sol')):
        h=c.new_page();h.goto(U+f'index{n}.html');h.wait_for_timeout(1800);h.evaluate(MIRA)
        k=h.evaluate("PUZZLES.filter(p=>p.u.length>=3&&p.ln.slice(0,3).every(x=>/x/.test(x))).slice(0,3).map(p=>p.n)")
        for x in k:h.evaluate("n=>jumpToNumber(n)",x);h.wait_for_timeout(300);h.click(sel);h.wait_for_timeout(4200)
        r=h.evaluate("({v:window.__v,f:[...new Set(window.__f)]})");print(f'PC{n}:',k,r)
        if r['f'] or not r['v']:fallos.append(f'PC{n}')
        h.close()
    b.close()
print('FALLOS: '+', '.join(fallos) if fallos else 'Todo bien.');sys.exit(bool(fallos))
