#!/usr/bin/env python3
"""Genera sw-lista.js: todo lo que la web guarda para funcionar sin internet.
Uso: python3 tools/lista-offline.py            (escribe)
     python3 tools/lista-offline.py --comprobar (falla si está desactualizada)"""
import hashlib, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
FUERA = {'android-app', 'tools', '.github', '.git'}
version = json.loads((R/'version.json').read_text(encoding='utf-8'))['v']
arch = {p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file() and p.relative_to(R).parts[0] not in FUERA
        and p.suffix in {'.html', '.js', '.css', '.png', '.webp', '.svg', '.mp3', '.wasm', '.woff2', '.webmanifest'}}
arch -= {'sw.js', 'sw-lista.js'}
# direcciones con su ?v= tal como las piden las páginas
pedidas = {}
for a in sorted(arch):
    if not a.endswith(('.html', '.js', '.css')): continue
    t = (R/a).read_text(encoding='utf-8', errors='ignore')
    for m in re.finditer(r'''([\w./-]+\.(?:html|js|css|png|webp|svg|mp3|wasm|woff2))(\?v=[\w.-]+)''', t):
        for base in (pathlib.PurePosixPath(a).parent, pathlib.PurePosixPath('.')):
            f = (base/m[1]).as_posix()
            if f in arch: pedidas.setdefault(f, set()).add(f + m[2]); break
    # partes unidas en el código: href+'?v=8' tras new URL('archivo',…)
    for m in re.finditer(r"new URL\('([\w./-]+)',location\.href\)\.href\+'(\?v=[\w.-]+)'", t):
        if m[1] in arch: pedidas.setdefault(m[1], set()).add(m[1] + m[2])
lista = {}
for a in sorted(arch):
    h = hashlib.sha256((R/a).read_bytes()).hexdigest()[:10]
    for u in sorted(pedidas.get(a, {a})): lista[u] = h
js = ('/* Generado por tools/lista-offline.py: no editar a mano */\nself.SW_VERSION=%s;\nself.SW_LISTA=%s;\n'
      % (json.dumps(version), json.dumps(lista, indent=0, ensure_ascii=False)))
d = R/'sw-lista.js'
if '--comprobar' in sys.argv:
    if not d.exists() or d.read_text(encoding='utf-8') != js: sys.exit('sw-lista.js está desactualizada: ejecuta python3 tools/lista-offline.py')
    print('sw-lista.js al día'); sys.exit()
d.write_text(js, encoding='utf-8')
print(len(lista), 'archivos,', round(sum((R/u.split('?')[0]).stat().st_size for u in lista)/1e6, 1), 'MB, versión', version)
varias = {k: v for k, v in pedidas.items() if len(v) > 1}
if varias: print('con más de un ?v=:', varias)
