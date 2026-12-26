#!/usr/bin/env python3
"""Comprueba aperturas-datos.js: jugadas legales, textos, señales sobre el tablero, videos y repetidos.
   python3 tools/aperturas/validar.py              (necesita python-chess y node)
   python3 tools/aperturas/validar.py --motor RUTA (además revisa errores, trucos y líneas con Stockfish)"""
import chess, chess.engine, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]
A = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.APERTURAS))", str(R/'aperturas-datos.js')]))
mal = []; no = lambda *x: (mal.append(x), print('✗', *x))
def pasos(txt):
    for r in txt.strip().split('\n'):
        p = [x.strip() for x in r.split('|')] + ['', '']
        yield p[0], p[1], p[2]
def limpio(s): return re.sub(r'[!?]+$', '', s)
def jugar(b, s, d):
    try: m = b.parse_san(limpio(s))
    except Exception as e: no(d, 'jugada', s, e); return False
    if b.san(m) != limpio(s): no(d, 'escritura', s, b.san(m))
    b.push(m); return True
def senales(b, t, d):
    for s in t.split():
        m = re.fullmatch(r'(-?)([>~/]?)((?:[a-h][1-8])+)', s)
        if m and len(m[3]) >= 4:
            q = [chess.parse_square(m[3][i:i+2]) for i in range(0, len(m[3]), 2)]
            camina = m[2] == '>'; p = b.piece_at(q[0]) or (b.piece_at(q[-1]) if camina else None)
            if not p: no(d, 'flecha sin pieza', s, b.fen()); continue
            if m[2] == '~':  # rayos X: la línea existe aunque haya piezas en medio
                v = chess.Board(None); v.set_piece_at(q[0], p)
                if q[1] not in v.attacks(q[0]) or q[1] in b.attacks(q[0]): no(d, 'rayos X', s)
                continue
            for x, y in zip(q, q[1:]):
                c = b.copy(stack=False); c.remove_piece_at(q[0])
                if camina and not b.piece_at(q[0]): c.remove_piece_at(q[-1])
                c.set_piece_at(x, p); ok = y in c.attacks(x)
                if p.piece_type == chess.PAWN:
                    avance = chess.square_file(x) == chess.square_file(y) and not c.piece_at(y) and (chess.square_rank(y)-chess.square_rank(x))*(1 if p.color else -1) in (1, 2)
                    ok = avance or ok
                if p.piece_type == chess.KING and chess.square_distance(x, y) == 2: ok = True
                if camina and ok and c.piece_at(y) and c.piece_at(y).color == p.color and y != q[-1]: ok = False
                if camina and ok and c.piece_at(y) and c.piece_at(y).color == p.color and b.piece_at(q[0]): ok = False
                if not ok: no(d, 'señal imposible', s, b.board_fen())
        elif not re.fullmatch(r'[*!][a-h][1-8]', s): no(d, 'señal', s)
ids, vid = set(), set(); n = 0
for a in A:
    d = a['id']
    if d in ids: no(d, 'repetida')
    ids.add(d)
    if a.get('v'):
        if a['v'] in vid or not re.fullmatch(r'[\w-]{11}', a['v']): no(d, 'video', a['v'])
        vid.add(a['v'])
    for k in 'tgnpeqim': 
        if not a.get(k): no(d, 'falta', k)
    b = chess.Board(); T = [a['i']]
    for s, t, z in pasos(a['m']):
        if not jugar(b, s, d): break
        T.append(t); senales(b, z, d+' m '+s); n += 1
    M = [limpio(p[0]) for p in pasos(a['m'])]
    for c in 'ofc':
        if not a.get(c): no(d, 'falta', c)
        for x in a[c]:
            e = b
            if len(x) > 2:
                e = chess.Board()
                for s in M[:x[2]]: e.push_san(s)
            T.append(x[0]); senales(e, x[1], d+' '+c); n += 1
    for c in 'xk':
        x = a[c]; e = chess.Board()
        for s in x['a'].split(): jugar(e, s, d+' '+c)
        T += [x['i'], x.get('z', '')]
        for s, t, z in pasos(x['m']):
            if not jugar(e, s, d+' '+c): break
            T.append(t); senales(e, z, d+' '+c+' '+s); n += 1
        if not re.search(r'!!?|\?', x['m']): no(d, c, 'sin jugada marcada')
    # cada línea (también la principal, «r») lleva su propio nombre y termina en una posición distinta
    nombres = [a.get('r', '')] + [l[0] for l in a['l']]
    if not all(nombres) or len(set(nombres)) < len(nombres) or max(map(len, nombres)) > 34: no(d, 'nombres de las líneas', nombres)
    e = chess.Board(); [e.push_san(limpio(s)) for s, _, _ in pasos(a['m'])]; finales = [e.epd()]
    for l in a['l']:
        e = chess.Board(); T.append(l[2]); n += 1; notas = dict(l[3]) if len(l) > 3 else {}
        for i, s in enumerate(l[1].split(), 1):
            jugar(e, s, d+' '+l[0]); x = notas.pop(str(i), None)
            if x: x = [y.strip() for y in x.split('|')]+['']; T.append(x[0]); senales(e, x[1], d+' '+l[0]+' '+s)
        if notas: no(d, l[0], 'notas fuera de la línea', notas)
        finales.append(e.epd())
    if len(set(finales)) < len(finales): no(d, 'dos líneas llegan a la misma posición')
    for t in T:
        if len(t) > 120: no(d, 'texto largo', len(t), t)
        if t and not re.search(r'[.…?]$', t): no(d, 'sin punto', t)
if '--motor' in sys.argv:
    E = chess.engine.SimpleEngine.popen_uci(sys.argv[sys.argv.index('--motor')+1]); E.configure({'Threads': 2, 'Hash': 256}); L = chess.engine.Limit(time=.5)
    ev = lambda b: E.analyse(b, L)
    pt = lambda i, c: i['score'].pov(c).score(mate_score=10000)
    for a in A:
        for c in 'xk':
            e = chess.Board(); [e.push_san(s) for s in a[c]['a'].split()]
            for s, _, _ in pasos(a[c]['m']):
                g = re.search(r'[!?]+$', s)
                if g:
                    t = e.turn; i = ev(e); p = pt(i, t); e.push_san(limpio(s)); q = pt(ev(e), t) if not e.is_checkmate() else 10000
                    malo = (g[0][0] == '!' and p-q > 60) or (g[0] in ('?', '??') and p-q < (150 if g[0] == '??' else 40))
                    print('  ⚠' if malo else '   ', a['id'], c, s, p, '→', q)
                else: e.push_san(s)
        e = chess.Board()
        for s, _, _ in pasos(a['m']): e.push_san(limpio(s))
        v = pt(ev(e), True); print('  ⚠' if abs(v) > 90 else '   ', a['id'], 'principal', v)
        for l in a['l']:
            e = chess.Board(); [e.push_san(s) for s in l[1].split()]; v = pt(ev(e), True); print('  ⚠' if abs(v) > 130 else '   ', a['id'], l[0], v)
    E.quit()
print('FALLOS: %d' % len(mal) if mal else 'TODO CORRECTO: %d aperturas y defensas, %d pasos, %d con video' % (len(A), n, len(vid)))
sys.exit(1 if mal else 0)
