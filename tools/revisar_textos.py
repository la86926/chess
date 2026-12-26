#!/usr/bin/env python3
"""Cada casilla que un texto nombra y no se ve en el tablero (está vacía) debe salir en las señales: si se dice «b4 y b5», se animan b4 y b5.
Revisa Aperturas, Estructuras y Partidas; además comprueba las señales de Partidas y el largo de los textos.
Uso: python3 tools/revisar_textos.py [estructuras|aperturas|partidas] [id]"""
import json, pathlib, re, subprocess, sys, chess
R = pathlib.Path(__file__).resolve().parent.parent
def datos(f, v):
    return json.loads(subprocess.check_output(['node', '-e', f"global.window={{}};require({json.dumps(str(R/f))});console.log(JSON.stringify(window.{v}))"]))
quiero, solo = sys.argv[1] if len(sys.argv) > 1 else '', sys.argv[2] if len(sys.argv) > 2 else ''
mal, n = [], 0
limpio = lambda s: re.sub(r'[!?]+$', '', s)
def pos(js, F=None):
    b = chess.Board(F) if F else chess.Board()
    for s in js: b.push_san(limpio(s))
    return b
def mirar(d, b, t, z):
    """texto t con señales z en la posición b"""
    global n
    if not t: return
    n += 1
    u = b.peek().uci() if b.move_stack else ''
    ya = set(re.findall(r'[a-h][1-8]', z)) | {u[:2], u[2:4]}
    # casillas que recorre una línea recta también se ven
    for a, c in re.findall(r'(?<![a-h1-8])[~/]?([a-h][1-8])([a-h][1-8])(?= |$)', z):
        ya |= {chess.square_name(x) for x in chess.SquareSet.between(chess.parse_square(a), chess.parse_square(c))}
    falta = [q for q in dict.fromkeys(re.findall(r'(?<![a-z])(?:[RDTAC]?[a-h]?x?)([a-h][1-8])(?![0-9])', t)) if q not in ya and not b.piece_at(chess.parse_square(q))]
    if falta: mal.append(f'{d}: no se ve {" ".join(falta)} | {t} | {z}')
def senal(d, b, z):
    """solo Partidas: que cada señal sea posible"""
    b = b.copy(stack=False)
    for s in z.split():
        if re.fullmatch(r'[*!][a-h][1-8]', s): continue
        m = re.fullmatch(r'([>~/]?)((?:[a-h][1-8]){2,})', s)
        if not m: mal.append(f'{d}: señal {s}'); continue
        q = [chess.parse_square(m[2][i:i+2]) for i in range(0, len(m[2]), 2)]; p = b.piece_at(q[0])
        if not p: mal.append(f'{d}: {s} no sale de una pieza'); continue
        if m[1] == '~':
            v = chess.Board(None); v.set_piece_at(q[0], p)
            if q[1] not in v.attacks(q[0]): mal.append(f'{d}: {s} imposible')
            elif q[1] in b.attacks(q[0]): mal.append(f'{d}: {s} no necesita ~')
            continue
        for x, y in zip(q, q[1:]):
            c = b.copy(stack=False); c.remove_piece_at(q[0]); c.set_piece_at(x, p); ok = y in c.attacks(x)
            if p.piece_type == chess.PAWN:
                k = (chess.square_rank(y)-chess.square_rank(x))*(1 if p.color else -1)
                if chess.square_file(x) == chess.square_file(y): ok = m[1] == '>' and (k == 1 or (k == 2 and chess.square_rank(x) == (1 if p.color else 6)))
            if p.piece_type == chess.KING and m[1] == '>' and abs(chess.square_file(x)-chess.square_file(y)) == 2: ok = True
            if not ok: mal.append(f'{d}: {s} imposible')
        if m[1] == '>': b.remove_piece_at(q[0]); b.set_piece_at(q[-1], p)
filas = lambda t: [[c.strip() for c in r.split('|')]+['', ''] for r in t.strip().split('\n')]
def seccion(f, v, es):
    for a in datos(f, v):
        if solo and a['id'] != solo: continue
        d, M = a['id'], []
        for r in filas(a['m']): M.append(limpio(r[0])); mirar(d+' m '+r[0], pos(M, a.get('F')), r[1], r[2])
        for c in 'ofc':
            for x in a[c]: mirar(d+' '+c, pos([] if len(x) > 3 else M[:x[2]] if len(x) > 2 and x[2] is not None else M, x[3] if len(x) > 3 else a.get('F')), x[0], x[1] if len(x) > 1 else '')
        for c in 'wbxk':
            x = a.get(c)
            if not isinstance(x, dict): continue
            p = x.get('a', '+'); js = (M+p[1:].split()) if p[0] == '+' else p.split(); F = x.get('F') or a.get('F')
            for r in filas(x['m']): js.append(limpio(r[0])); mirar(d+' '+c+' '+r[0], pos(js, F), r[1], r[2])
        for l in a['l']:
            js = l[1].split(); F = l[4] if len(l) > 4 else a.get('F')
            for k, t in (l[3] if len(l) > 3 and isinstance(l[3], dict) else {}).items():
                if k != 'y': r = [c.strip() for c in t.split('|')]+['']; mirar(d+' l '+l[0]+' '+js[int(k)-1], pos(js[:int(k)], F), r[0], r[1])
if quiero in ('', 'estructuras'): seccion('estructuras-datos.js', 'ESTRUCTURAS', True)
if quiero in ('', 'aperturas'): seccion('aperturas-datos.js', 'APERTURAS', False)
if quiero in ('', 'partidas'):
    P = {p['id']: p for p in datos('partidas-datos.js', 'PARTIDAS')}; T = datos('partidas-textos.js', 'PARTIDAS_TEXTOS')
    for i, x in T.items():
        if solo and i != solo: continue
        js = P[i]['m'].split(); b = chess.Board(); ps = [b.copy()]
        for s in js: b.push_san(s); ps.append(b.copy())
        for k, t in x.items():
            r = [c.strip() for c in t.split('|')]+['']; d = f"{i} {k} {js[int(k)-1] if int(k) else 'inicio'}"
            mirar(d, ps[int(k)], r[0], r[1]); senal(d, ps[int(k)], r[1])
            if len(r[0]) > 130: mal.append(f'{d}: largo {len(r[0])}')
            if not re.search(r'[.…?]$', r[0]): mal.append(f'{d}: sin punto final')
    faltan = [i for i in P if i not in T]
    if faltan and not solo: print(len(faltan), 'partidas sin textos')
for m in mal: print('✗', m)
print(f'{n} textos, {len(mal)} por corregir' if mal else f'TODO CORRECTO: {n} textos')
sys.exit(1 if mal else 0)
