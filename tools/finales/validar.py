#!/usr/bin/env python3
"""Comprueba finales-datos.js: jugadas legales, textos, señales, ahogados y videos.
   python3 tools/finales/validar.py                 (necesita python-chess y node)
   python3 tools/finales/validar.py --motor RUTA    (además, con Stockfish: ninguna jugada de quien enseña cambia el
   resultado, salvo la marcada como error, y cada línea termina como debe)"""
import chess, chess.engine, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]
A = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.FINALES))", str(R/'finales-datos.js')]))
mal = []; no = lambda *x: (mal.append(x), print('✗', *x))
E = None
if '--motor' in sys.argv:
    E = chess.engine.SimpleEngine.popen_uci(sys.argv[sys.argv.index('--motor')+1]); E.configure({'Threads': 2, 'Hash': 256})
memo = {}
def valor(b):
    """1 ganan las blancas, 0 tablas, -1 ganan las negras"""
    if b.is_checkmate(): return -1 if b.turn else 1
    if b.is_stalemate() or b.is_insufficient_material(): return 0
    k = b.epd()
    if k not in memo:
        s = 0
        for t in (.25, 1, 3):
            s = E.analyse(b, chess.engine.Limit(time=t))['score'].white().score(mate_score=10000)
            if abs(s) > 900 or abs(s) < 5: break
        memo[k] = (1 if s > 0 else -1) if abs(s) > 300 else 0
    return memo[k]
fen = lambda f: chess.Board(f if len(f.split()) > 2 else f+' - - 0 1')
def pasos(txt):
    for r in txt.strip().split('\n'):
        p = [x.strip() for x in r.split('|')]+['', '']; yield p[0], p[1], p[2]
limpio = lambda s: re.sub(r'[!?]+$', '', s)
def jugar(b, s, d):
    try: m = b.parse_san(limpio(s))
    except Exception as e: no(d, 'jugada', s, e, b.fen()); return False
    if b.san(m) != limpio(s): no(d, 'escritura', s, b.san(m))
    b.push(m); return True
Q = lambda s: [chess.parse_square(s[i:i+2]) for i in range(0, len(s), 2)]
def senales(b, t, d):
    for s in t.split():
        if re.fullmatch(r'[*!][a-h][1-8]', s): continue
        if re.fullmatch(r'(-?#|\?)([a-h][1-8]){2}', s):
            a, z = Q(re.sub(r'[^a-h1-8]', '', s)); p = b.piece_at(a)
            if abs(chess.square_file(a)-chess.square_file(z)) != abs(chess.square_rank(a)-chess.square_rank(z)): no(d, 'no es una diagonal', s)
            if p and p.piece_type == chess.PAWN and chess.square_rank(z) != (7 if p.color else 0): no(d, 'la diagonal no llega a la última fila', s)
            continue
        if re.fullmatch(r'=([a-h][1-8]){2}', s):
            a, z = Q(s[1:]); r = {b.king(True), b.king(False)}
            n = chess.square_distance(a, z)-1; recta = chess.square_file(a) == chess.square_file(z) or chess.square_rank(a) == chess.square_rank(z)
            if {a, z} != r or not recta or n % 2 == 0: no(d, 'oposición', s, b.fen())
            continue
        m = re.fullmatch(r'(-?)([>~]?)((?:[a-h][1-8]){2,})', s)
        if not m: no(d, 'señal', s); continue
        q = Q(m[3]); p = b.piece_at(q[0]) or (b.piece_at(q[-1]) if m[2] == '>' else None)
        if not p: no(d, 'flecha sin pieza', s, b.fen()); continue
        hero = Y if not m[1] else not Y
        if p.color != hero: no(d, 'flecha del otro color', s)
        if m[2] == '~':
            v = chess.Board(None); v.set_piece_at(q[0], p)
            if q[1] not in v.attacks(q[0]): no(d, 'rayos X', s)
            continue
        for x, y in zip(q, q[1:]):
            c = b.copy(stack=False); c.remove_piece_at(q[0]); c.set_piece_at(x, p); ok = y in c.attacks(x)
            if p.piece_type == chess.PAWN and chess.square_file(x) == chess.square_file(y):
                dy = (chess.square_rank(y)-chess.square_rank(x))*(1 if p.color else -1); ini = chess.square_rank(x) == (1 if p.color else 6)
                ok = dy == 1 or (dy == 2 and ini)
            if not ok: no(d, 'señal imposible', s, b.fen())
def linea(F, previas, lista, d, espera=None):
    """lista: (jugada con signo, texto, señales). Devuelve el tablero final."""
    b = fen(F)
    for s in previas.split(): jugar(b, s, d)
    v = valor(b) if E else None; meta = v
    for s, t, z in lista:
        turno = b.turn
        if not jugar(b, s, d): return b
        T.append(t); senales(b, z, d+' '+s)
        if b.is_stalemate() and not re.search('tablas', t): no(d, 'ahogado sin decirlo', s)
        if t.startswith('Ahogado') and not b.is_stalemate(): no(d, 'dice ahogado', s)
        if E:
            w = valor(b); g = re.search(r'[!?]+$', s); mala = g and g[0] in ('?', '??')
            if turno == Y:
                peor = (w < v) if Y else (w > v)
                if peor and not mala: no(d, 'cambia el resultado', s, v, '→', w, b.fen())
                if mala and not peor: no(d, 'marcada como error y no lo es', s, v, '→', w)
            v = w
    return b
ids, vid = set(), set(); n = 0
for a in A:
    d = a['id']; Y = a['y'] == 'w'
    if d in ids: no(d, 'repetido')
    ids.add(d); T = [a['i']]
    if a.get('v'):
        if a['v'] in vid or not re.fullmatch(r'[\w-]{11}', a['v']): no(d, 'video', a['v'])
        vid.add(a['v'])
    for k in 'tyFgneqirmofcxl':
        if not a.get(k): no(d, 'falta', k)
    quiere = 0 if a['t'] == 's' else (1 if Y else -1)
    b0 = fen(a['F'])
    if not b0.is_valid(): no(d, 'posición', a['F'])
    if E and valor(b0) != quiere: no(d, 'resultado de partida', valor(b0))
    M = list(pasos(a['m'])); n += len(M); b = linea(a['F'], '', M, d+' m'); fin = [b.epd()]
    if E and valor(b) != quiere: no(d, 'final de la línea principal', valor(b), b.fen())
    for c in 'ofc':
        for x in a[c]:
            e = fen(x[3]) if len(x) > 3 else fen(a['F'])
            if not e.is_valid(): no(d, c, 'posición', x[3])
            for s, _, _ in (M[:x[2]] if len(x) > 2 else []): e.push_san(limpio(s))
            T.append(x[0]); senales(e, x[1], d+' '+c+' '+x[0][:20]); n += 1
    for c in 'xk':
        if not a.get(c): continue
        x = a[c]; F = x.get('F', a['F']); L = list(pasos(x['m'])); n += len(L); T += [x['i'], x.get('z', '')]
        if not fen(F).is_valid(): no(d, c, 'posición', F)
        e = linea(F, x['a'], L, d+' '+c)
        if E:
            print('   ', d, c, x['n'], '→', valor(e), e.epd())
            if c == 'x' and (valor(e) == quiere if 'F' not in x else False): no(d, 'x termina bien')
        if c == 'x' and '??' not in x['m']: no(d, 'x sin ??')
        if c == 'k' and '!' not in x['m']: no(d, 'k sin !')
    nom = [a['r']]+[l[0] for l in a['l']]
    if len(set(nom)) < len(nom) or max(map(len, nom)) > 36: no(d, 'nombres', nom)
    for l in a['l']:
        F = l[4] if len(l) > 4 else a['F']; T.append(l[2]); n += 1
        if not fen(F).is_valid(): no(d, 'posición', F)
        e = fen(F)
        v = valor(e) if E else None
        for s in l[1].split():
            t = e.turn
            if not jugar(e, s, d+' '+l[0]): break
            if E:
                w = valor(e)
                if t == Y and ((w < v) if Y else (w > v)) and 'se pierde' not in l[0]: no(d, l[0], 'cambia el resultado', s, v, '→', w)
                v = w
        if E: print('   ', d, l[0], '→', v, 'ahogado' if e.is_stalemate() else '', '·', l[2])
        if re.search('ahogado', l[2]) and not e.is_stalemate(): no(d, l[0], 'dice ahogado')
        fin.append(e.epd())
    if len(set(fin)) < len(fin): no(d, 'dos líneas iguales')
    for t in T:
        if len(t) > 105: no(d, 'texto largo', len(t), t)
        if t and not re.search(r'[.…?]$', t): no(d, 'sin punto', t)
if E: E.quit()
print('FALLOS: %d' % len(mal) if mal else 'TODO CORRECTO: %d finales, %d pasos, %d con video' % (len(A), n, len(vid)))
sys.exit(1 if mal else 0)
