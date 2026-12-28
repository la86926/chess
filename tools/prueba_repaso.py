#!/usr/bin/env python3
"""Repaso en su día (PC1 y PC2) y reto diario, adelantando el reloj. Necesita: python3 -m http.server 8765 en la raíz."""
import datetime,json,sys
from playwright.sync_api import sync_playwright
mal=[]
def ok(c,t): print(('✓ ' if c else '✗ ')+t); (None if c else mal.append(t))
RES="""()=>new Promise(r=>{(function t(){if(state.freemode)return r();if(!state.busy&&state.step<state.uci.length){const u=state.uci[state.step];tryMove(u.slice(0,2),u.slice(2,4));}setTimeout(t,60);})()})"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for pg in (1,2):
        c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block',timezone_id='America/Lima');c.add_init_script("localStorage.setItem('c17_movimiento','reducido')")
        c.add_init_script("try{localStorage.setItem('pc_tutorial_visto_v1','1')}catch(e){}")
        g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
        t0=datetime.datetime(2026,12,28,23,30,tzinfo=datetime.timezone(datetime.timedelta(hours=-5)))
        def dia(n,h=0): g.clock.set_system_time(t0+datetime.timedelta(days=n,hours=h)); g.evaluate("pcPlan.pintar()")
        g.clock.set_system_time(t0);g.goto(f'http://localhost:8765/index{pg}.html');g.wait_for_timeout(1500)
        K='wp_' if pg==1 else 'wp2_';txt=lambda:g.evaluate("document.getElementById('hoy').hidden?'':document.getElementById('hoy').innerText.replace(/\\n/g,' ')")
        g.evaluate("jumpToNumber(30)");g.click('#b-hint');g.evaluate(RES)
        ok('Repasar' not in txt(),f'PC{pg}: lo fallado hoy no se repasa hoy')
        g.evaluate("jumpToNumber(30)");g.evaluate(RES)
        ok(g.evaluate("errorBook[30].clean")==0,f'PC{pg}: repetirlo el mismo día no cuenta')
        dia(0,1);ok('Repasar hoy 1' in txt(),f'PC{pg}: pasada la medianoche ya toca (hora de Lima)')
        g.evaluate("jumpToNumber(77)")
        for d,esperado in ((1,'en 3 días'),(4,'en 7 días'),(11,'Dominado')):
            if d>1:
                dia(d-1);ok('Repasar' not in txt(),f'PC{pg}: el día {d-1} todavía no')
            dia(d);g.click('[data-h=repasar]');g.wait_for_timeout(150);ok(g.evaluate("curr().n")==30,f'PC{pg}: día {d}, abre el ejercicio')
            g.evaluate(RES);ok(esperado in txt(),f'PC{pg}: día {d} → {esperado}')
            g.click('[data-h=siguiente]');g.click('[data-h=volver]');ok(g.evaluate(f"curr().n===77&&localStorage.{K}ultimo==='77'"),f'PC{pg}: vuelve al ejercicio en el que estaba')
        ok(g.evaluate("errorBook[30].mastered&&!pcPlan.hoy().length"),f'PC{pg}: dominado y fuera de la lista')
        g.evaluate("jumpToNumber(31)");g.click('#b-hint');dia(12);g.click('[data-h=repasar]');g.click('#b-hint');ok(g.evaluate("errorBook[31].clean")==0,f'PC{pg}: con pista vuelve a empezar')
        g.click('#b-next-top');ok('Repaso' not in txt(),f'PC{pg}: pasar de ejercicio cierra el repaso')
        g.evaluate("pcPlan.render()");ok(g.evaluate("document.querySelectorAll('.error-item').length")==1,f'PC{pg}: el cuaderno lista lo pendiente')
        g.evaluate("document.getElementById('b-gift').click()");g.wait_for_timeout(300);g.click('#plan-recommended');ok(g.evaluate("curr().n")!=77 and not g.is_visible('#gift-modal'),f'PC{pg}: «Ejercicio nuevo» o repaso desde el plan')
        if pg==1:
            ns=g.evaluate("[...Array(PCReto.total()+1)].map((_,i)=>PCReto.ejercicio(new Date(2026,11,24+i)))")
            ok(len(set(ns[:-1]))==len(ns)-1 and ns[0]==ns[-1],f'reto: {len(ns)-1} días sin repetir')
            for d in (20,21,22):
                dia(d);g.evaluate("pcPlan.reto()");g.wait_for_timeout(100);g.evaluate(RES);ok('Reto cumplido' in txt(),f'reto del día {d}: '+txt()[:34]);g.click('[data-h=volver]')
            ok(g.evaluate("PCReto.racha()")==3,'racha de 3');dia(23);ok(g.evaluate("PCReto.racha()")==3 and 'Reto de hoy' in txt(),'al día siguiente la racha sigue viva')
            g.evaluate("pcPlan.reto()");g.click('#b-sol');g.wait_for_function("state.freemode",timeout=60000);ok('resuélvelo tú' in txt() and not g.evaluate("PCReto.hecho()"),'ver la solución no cumple el reto')
            g.click('#b-mas');g.click('#b-reset');g.evaluate(RES);ok(g.evaluate("PCReto.hecho()"),'reiniciar y resolverlo, sí')
            dia(25);ok(g.evaluate("PCReto.racha()")==0,'si falta un día, la racha vuelve a cero')
        else: ok('Reto' not in txt(),'PC2 no muestra el reto')
        ok(not er,f'PC{pg}: sin errores '+str(er[:3]))
print('RESULTADO:','TODO CORRECTO' if not mal else f'{len(mal)} fallos')
