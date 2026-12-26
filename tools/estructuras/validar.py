#!/usr/bin/env python3
"""Comprueba estructuras-datos.js: jugadas legales, textos, señales, videos y repetidos.
   python3 tools/estructuras/validar.py              (necesita python-chess y node)
   python3 tools/estructuras/validar.py --motor RUTA (además repasa con Stockfish cada plan: una jugada que pierde
   bastante tiene que llevar su signo, y un «?» o «!» tiene que merecerlo)"""
import chess, chess.engine, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]
A = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.ESTRUCTURAS))", str(R/'estructuras-datos.js')]))
mal = []; no = lambda *x: (mal.append(x), print('✗', *x))
limpio = lambda s: re.sub(r'[!?]+$', '', s)
def pasos(txt):
    for r in txt.strip().split('\n'):
        p = [x.strip() for x in r.split('|')]+['', '']; yield p[0], p[1], p[2]
def jugar(b, s, d):
    try: m = b.parse_san(limpio(s))
    except Exception as e: no(d, 'jugada', s, e); return False
    if b.san(m) != limpio(s): no(d, 'escritura', s, b.san(m))
    b.push(m); return True
def senales(b, t, d, idea=False):
    b = b.copy(stack=False)
    for s in t.split():
        if re.fullmatch(r'=[a-h][1-8]', s):
            if not b.piece_at(chess.parse_square(s[1:])): no(d, 'no hay pieza que mostrar', s)
            continue
        if re.fullmatch(r'[*!][a-h][1-8]', s) or (s == '^' and idea): continue
        m = re.fullmatch(r'(-?)([>~]?)((?:[a-h][1-8]){2,})', s)
        if not m: no(d, 'señal', s); continue
        q = [chess.parse_square(m[3][i:i+2]) for i in range(0, len(m[3]), 2)]; camina = m[2] == '>'
        p = b.piece_at(q[0]) or (b.piece_at(q[-1]) if camina else None)
        if not p: no(d, 'flecha sin pieza', s, b.board_fen()); continue
        if p.color != (Y if not m[1] else not Y): no(d, 'flecha del otro color', s)
        if m[2] == '~':
            v = chess.Board(None); v.set_piece_at(q[0], p)
            if q[1] not in v.attacks(q[0]): no(d, 'rayos X', s)
            if b.piece_at(q[0]) and q[1] in b.attacks(q[0]): no(d, 'no hay nada en medio: sin ~', s)
            continue
        for x, y in zip(q, q[1:]):
            c = b.copy(stack=False); c.remove_piece_at(q[0]); c.set_piece_at(x, p); ok = y in c.attacks(x)
            if p.piece_type == chess.PAWN and chess.square_file(x) == chess.square_file(y):
                dy = (chess.square_rank(y)-chess.square_rank(x))*(1 if p.color else -1)
                ok = dy == 1 or (dy == 2 and chess.square_rank(x) == (1 if p.color else 6))
            if not ok: no(d, 'señal imposible', s, b.board_fen())
        if camina and b.piece_at(q[0]): b.remove_piece_at(q[0]); b.set_piece_at(q[-1], p)
E = None
if '--motor' in sys.argv:
    E = chess.engine.SimpleEngine.popen_uci(sys.argv[sys.argv.index('--motor')+1]); E.configure({'Threads': 2, 'Hash': 256})
def ev(b):
    if b.is_checkmate(): return -10000 if b.turn else 10000
    i = E.analyse(b, chess.engine.Limit(time=.4)); return i['score'].white().score(mate_score=10000)
def tablero(jugadas, d):
    b = chess.Board()
    for s in jugadas: jugar(b, s, d)
    return b
ids, vid = set(), set(); n = 0
for a in A:
    d = a['id']; Y = a['y'] == 'w'; T = [a['i']]
    if d in ids: no(d, 'repetida')
    ids.add(d)
    for k in 'tyegnqirmofcxlwb':
        if not a.get(k): no(d, 'falta', k)
    if a.get('v'):
        if a['v'] in vid or not re.fullmatch(r'[\w-]{11}', a['v']): no(d, 'video', a['v'])
        vid.add(a['v'])
    b = chess.Board(); M = []
    for s, t, z in pasos(a['m']):
        jugar(b, s, d); M.append(limpio(s)); T.append(t); senales(b, z, d+' m '+s); n += 1
    fin = [b.epd()]
    if E: print('   ', d, 'principal', ev(b))
    for c in 'ofc':
        for x in a[c]:
            T.append(x[0]); senales(b, x[1], d+' '+c+' '+x[0][:24], c == 'o'); n += 1
            if (c == 'o') != x[1].startswith('^'): no(d, c, 'el esqueleto lleva ^ y los planes no', x[1])
    for c in 'wbx':
        x = a[c]; p = x.get('a', '+'); p = M+p[1:].split() if p[0] == '+' else p.split()
        e = tablero(p, d+' '+c); T += [x['i'], x.get('z', '')]; v = ev(e) if E else 0; L = list(pasos(x['m']))
        if c in 'wb' and e.turn and L[0][0] in ('',): no(d, c, 'vacío')
        for s, t, z in L:
            turno = e.turn
            if not jugar(e, s, d+' '+c): break
            T.append(t); senales(e, z, d+' '+c+' '+s); n += 1
            if E:
                w = ev(e); pierde = (v-w)*(1 if turno else -1); g = re.search(r'[!?]+$', s); g = g[0] if g else ''
                if (pierde > 85 and '?' not in g and abs(v) < 200 and not (c == 'x' and g == '' and s != limpio(L[0][0]))) or ('?' in g and pierde < 40) or (g in ('!', '!!') and pierde > 55): print('  ⚠', d, c, s, v, '→', w)
                v = w
        if E: print('   ', d, c, x['n'], '→', v)
        if c == 'x' and '?' not in x['m']: no(d, 'x sin ?')
        fin.append(e.epd())
    nom = [a['r']]+[a[c]['n'] for c in 'wbx']+[l[0] for l in a['l']]
    if len(set(nom)) < len(nom) or max(map(len, nom)) > 38: no(d, 'nombres', nom)
    for l in a['l']:
        e = tablero(l[1].split(), d+' '+l[0]); T.append(l[2]); fin.append(e.epd()); n += 1
        if E and abs(ev(e)) > 120: print('  ⚠', d, l[0], ev(e))
    if len(set(fin)) < len(fin): no(d, 'dos líneas iguales')
    for t in T:
        if len(t) > 105: no(d, 'texto largo', len(t), t)
        if t and not re.search(r'[.…?]$', t): no(d, 'sin punto', t)
if E: E.quit()
print('FALLOS: %d' % len(mal) if mal else 'TODO CORRECTO: %d estructuras, %d pasos, %d con video' % (len(A), n, len(vid)))
sys.exit(1 if mal else 0)
