#!/usr/bin/env python3
"""PC1 y PC2 aceptan todas las jugadas que resuelven (otraSolucion en pc-tablero.js): las de pcN-otras.js y cualquier mate directo; una mala no.
   Uso: python3 tools/prueba_soluciones.py   (con la web servida en http://localhost:8765)"""
import sys
from playwright.sync_api import sync_playwright
malos=[]
def ok(c,t):
    print(('✓ ' if c else '✗ ')+t)
    if not c:malos.append(t)
JS="""async()=>{soundOn=false;const r={otras:0,mates:0,mal:[],malas:0};
  const llega=(p,s)=>{jumpToNumber(p.n);if(curr().n!==p.n)return false;for(let i=0;i<s;i++){const u=p.u[i];if(!state.game.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}))return false;state.step++;}renderBoard();return true;};
  const prueba=(p,s,u,que)=>{if(!llega(p,s)){r.mal.push(p.n+' no llega');return;}tryMove(u.slice(0,2),u.slice(2,4));const si=state.freemode;if(si!==que)r.mal.push(p.n+' turno '+s+' '+u+(que?' no se acepta':' se acepta'));};
  let k=0;for(const p of PC_EJERCICIOS){if(p.v===0)continue;const o=(window.PC_OTRAS||{})[p.n]||{};
    for(const s in o)for(const u of o[s]){if(u.slice(0,4)===p.u[+s].slice(0,4)||++k%6)continue;prueba(p,+s,u,true);r.otras++;}
    if(p.n%9===0){const g=new Chess(p.fen),b=p.u[0];const m=g.moves({verbose:true}).find(m=>m.from+m.to!==b.slice(0,4)&&!(o[0]||[]).some(x=>x.slice(0,4)===m.from+m.to)&&(p.alt||[]).indexOf(m.from+m.to)<0&&!/#/.test(m.san));if(m){prueba(p,0,m.from+m.to,false);r.malas++;}}
    /* dos torres o dos caminos: cada mate directo distinto del libro */
    const g=new Chess(p.fen);p.u.forEach((u,i)=>{if(i%2===0)for(const m of g.moves({verbose:true}))if(/#/.test(m.san)&&m.from+m.to!==u.slice(0,4)){prueba(p,i,m.from+m.to,true);r.mates++;}g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'});});
    if(p.n%20===0)await new Promise(r=>setTimeout(r,0));}
  return r;}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for n in(1,2):
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block');c.add_init_script("for(const k of ['pc_tutorial_visto_v1','aa_tour_visto_v1','pc_lados_visto_v1'])localStorage.setItem(k,'1');localStorage.setItem('c17_movimiento','reducido')")
        g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.goto(f'http://localhost:8765/index{n}.html');g.wait_for_timeout(2000)
        r=g.evaluate(JS);ok(not r['mal'] and r['otras']>10,f"PC{n}: {r['otras']} jugadas distintas de la del libro y {r['mates']} mates directos se aceptan; {r['malas']} jugadas malas, no {len(r['mal'])} {r['mal'][:6]}")
        ok(not er,f'PC{n}: sin errores {er[:2]}');c.close()
    b.close()
print('\nTODO CORRECTO' if not malos else f'\n{len(malos)} FALLOS');sys.exit(bool(malos))
