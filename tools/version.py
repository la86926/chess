#!/usr/bin/env python3
"""Numeración de versiones, sin saltos: el tercer número llega a 40 y la siguiente cambia el segundo (2.0.40 → 2.1.1).
Uso: python3 tools/version.py "frase 1" "frase 2"   sube la versión en los tres archivos y la anota (sin frases: «Corrección de errores»)
     python3 tools/version.py --comprobar            falla si falta alguna versión en la lista o no coinciden"""
import datetime, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
TOPE = 40
I, V, C = R/'index.html', R/'version.json', R/'c17/cambios.js'
num = lambda v: tuple(map(int, v.split('.')))
def siguiente(v):
    a, b, c = num(v)
    return f'{a}.{b}.{c+1}' if c < TOPE else f'{a}.{b+1}.1'
actual = json.loads(V.read_text(encoding='utf-8'))['v']
if '--comprobar' in sys.argv:
    L = re.findall(r"\{v:'([\d.]+)'", C.read_text(encoding='utf-8'))
    mal = [f'después de {x} va {siguiente(x)}, no {y}' for y, x in zip(L, L[1:]) if siguiente(x) != y]
    if L[0] != actual: mal.append(f'la lista empieza en {L[0]} y version.json dice {actual}')
    if I.read_text(encoding='utf-8').count(actual) != 3: mal.append('index.html no lleva la versión en sus tres lugares')
    if mal: sys.exit('Versiones: ' + '; '.join(mal))
    print('versiones seguidas, de', L[-1], 'a', L[0]); sys.exit()
nueva, frases = siguiente(actual), sys.argv[1:] or ['Corrección de errores']
if len(frases) > 4: sys.exit('Hasta 4 frases')
s = I.read_text(encoding='utf-8'); assert s.count(actual) == 3, 'index.html'
I.write_text(s.replace(actual, nueva), encoding='utf-8')
V.write_text(json.dumps({'v': nueva, 'novedades': frases}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
hoy = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5)))  # hora de Perú
f = f"{hoy.day} {'ene feb mar abr may jun jul ago sep oct nov dic'.split()[hoy.month-1]} {hoy.year}"
c = C.read_text(encoding='utf-8'); k = 'window.C17_CAMBIOS=[\n'; assert c.count(k) == 1
C.write_text(c.replace(k, k + f"  {{v:'{nueva}',f:'{f}',c:{json.dumps(frases, ensure_ascii=False)}}},\n"), encoding='utf-8')
print(actual, '→', nueva)
