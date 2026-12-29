#!/usr/bin/env python3
"""Arma pc2-explica-datos.js: textos escritos a mano (textos/*.txt) y, donde aún no los hay,
los que salen de analizar la posición (analisis.jsonl.gz, hecho con Stockfish)."""
import json,re,sys,gzip,glob,os,chess
A=os.path.dirname(os.path.abspath(__file__));RAIZ=os.path.join(A,'..','..')
def datos(f,v=0):
    t=open(os.path.join(RAIZ,f),encoding='utf8').read()
    m=re.search(r"JSON\.parse\('(.*?[\]}])'\)",t,re.S).group(1);return json.loads(m.replace("\\'","'"))
EJ={x['n']:x for x in datos('pc2-ejercicios.js')};LIBRO=datos('tools/pc2/comentarios.js')
R={}
for l in gzip.open(os.path.join(A,'analisis.jsonl.gz'),'rt'):
    r=json.loads(l);R[r['n']]=r
FICHA=json.load(open(os.path.join(A,'partidas.json'),encoding='utf8'))
W,B=chess.WHITE,chess.BLACK
N={1:'peón',2:'caballo',3:'alfil',4:'torre',5:'dama',6:'rey'};VAL={1:1,2:3,3:3,4:5,5:9,6:100}
sq=chess.square_name
def es(s): return re.sub(r'^[KQRBN]|=[QRBN]',lambda m:m.group(0).translate(str.maketrans('KQRBN','RDTAC')),s).replace('O','0')
def san(b,m): return es(b.san(m))
def en(s): return re.sub(r'^[RDTAC]|=[DTAC]',lambda m:m.group(0).translate(str.maketrans('RDTAC','KQRBN')),s).replace('0','O')
def leer(fen,texto):
    b=chess.Board(fen);o=[]
    for t in re.findall(r'(?:\d+\.|\d+…)?([^\s\d.…][^\s]*|0-0(?:-0)?)',re.sub(r'\d+(\.|…)',' ',texto)):
        m=b.parse_san(en(t));o.append(m.uci());b.push(m)
    return o
class V:
    """Una posición contada desde el lado que resuelve."""
    def __init__(s,b,yo): s.b,s.yo=b,yo
    def fem(s,q): return s.b.piece_type_at(q) in (4,5)
    def el(s,q):
        p=s.b.piece_at(q);return ('tu ' if p.color==s.yo else ('la ' if p.piece_type in (4,5) else 'el '))+N[p.piece_type]+' de '+sq(q)
    def al(s,q):
        p=s.b.piece_at(q)
        if p.color==s.yo: return 'a tu '+N[p.piece_type]+' de '+sq(q)
        return ('a la ' if p.piece_type in (4,5) else 'al ')+N[p.piece_type]+' de '+sq(q)
    def de(s,q):
        p=s.b.piece_at(q);return ('de tu ' if p.color==s.yo else 'de la ' if p.piece_type in (4,5) else 'del ')+N[p.piece_type]+' de '+sq(q)
def lado(c): return 'las blancas' if c else 'las negras'
def Lado(c): return 'Las blancas' if c else 'Las negras'
def adj(c,m=1): return ('blanco' if c else 'negro') if m else ('blanca' if c else 'negra')
def may(t): return t[:1].upper()+t[1:]
def y(a):
    a=[x for x in a if x];return '' if not a else a[0] if len(a)==1 else ', '.join(a[:-1])+(' e ' if re.match(r'i|hi',a[-1]) else ' y ')+a[-1]
def peones(b,c): return list(b.pieces(1,c))
def F(q): return chess.square_file(q)
def K(q,c): return chess.square_rank(q) if c else 7-chess.square_rank(q)   # fila vista desde el color
def hueco(b,q,c):
    """c puede quedarse en q: ningún peón rival podrá atacarla nunca"""
    return not any(abs(F(p)-F(q))==1 and K(p,c)>K(q,c) for p in peones(b,not c))
def aislado(b,p,c): return not any(abs(F(x)-F(p))==1 for x in peones(b,c))
def doblados(b,c): return [f for f in range(8) if sum(F(x)==f for x in peones(b,c))>1]
def pasado(b,p,c): return not any(abs(F(x)-F(p))<=1 and K(x,c)>K(p,c) for x in peones(b,not c))
def atrasado(b,p,c):
    if any(abs(F(x)-F(p))==1 and K(x,c)<=K(p,c) for x in peones(b,c)): return False
    q=p+(8 if c else -8)
    if not 0<=q<64: return False
    return any(b.piece_type_at(a)==1 for a in b.attackers(not c,q)) and not any(F(x)==F(p) for x in peones(b,not c))
def abierta(b,f): return not any(F(x)==f for x in peones(b,W)+peones(b,B))
def semi(b,f,c): return not any(F(x)==f for x in peones(b,c)) and any(F(x)==f for x in peones(b,not c))
def rutas(b,q): return len([x for x in b.attacks(q) if not b.piece_at(x) or b.piece_at(x).color!=b.piece_at(q).color])
def colgada(b,q):
    """la pieza de q está atacada de verdad: por algo de menos valor, o sin defensa suficiente"""
    p=b.piece_at(q);at=[VAL[b.piece_type_at(a)] for a in b.attackers(not p.color,q) if not b.is_pinned(not p.color,a) or b.piece_type_at(a)!=6]
    if not at: return False
    return min(at)<VAL[p.piece_type] or not b.attackers(p.color,q)
def presas(b,q):
    """piezas rivales que la pieza de q ataca con sentido"""
    p=b.piece_at(q);o=[]
    for x in b.attacks(q):
        z=b.piece_at(x)
        if z and z.color!=p.color and z.piece_type!=6 and (VAL[z.piece_type]>VAL[p.piece_type] or not b.attackers(z.color,x) or (z.piece_type in (2,3) and p.piece_type in (2,3))): o.append(x)
    return sorted(o,key=lambda x:-VAL[b.piece_type_at(x)])
def destapa(b,a,m,c):
    """piezas de línea propias que ganan casillas porque se movió otra"""
    o=[]
    for q in chess.SquareSet(a.occupied_co[c]):
        if q==m.to_square or a.piece_type_at(q) not in (3,4,5) or b.piece_at(q)!=a.piece_at(q): continue
        g=chess.SquareSet(a.attacks(q))-chess.SquareSet(b.attacks(q))
        g=[x for x in g if chess.square_distance(q,x)>chess.square_distance(q,m.from_square)-0 or x==m.from_square]
        if len(g)>=2: o.append((q,sorted(g,key=lambda x:chess.square_distance(q,x))))
    return sorted(o,key=lambda t:-len(t[1]))
def motivo(v,m,ult=None):
    """por qué se juega m, en pocas palabras (v.b es la posición antes de m)"""
    b=v.b;c=b.turn;a=b.copy(stack=False);a.push(m);va=V(a,v.yo);t=b.piece_type_at(m.from_square);mia=c==v.yo
    if a.is_checkmate(): return 'es mate'
    if b.is_castling(m): return 'pone el rey a salvo y activa la torre'
    h=[]
    cap=b.piece_at(m.to_square) if not b.is_en_passant(m) else chess.Piece(1,not c)
    if cap:
        if ult is not None and ult==m.to_square: h.append('recupera la pieza' if cap.piece_type>1 else 'recupera el peón')
        else: h.append('captura '+('el ' if cap.piece_type not in (4,5) else 'la ')+N[cap.piece_type]+' de '+sq(m.to_square))
        if a.is_check(): h.append('da jaque')
    elif a.is_check(): h.append('da jaque')
    pr=[x for x in presas(a,m.to_square)][:2]
    if pr and not (cap and len(h)>1): h.append(('ataca ')+y([va.al(x) for x in pr]))
    if not h or (len(h)<2 and not cap and not pr):
        if colgada(b,m.from_square) and t!=1: h.append('sale del ataque '+v.de(min(b.attackers(not c,m.from_square),key=lambda x:VAL[b.piece_type_at(x)])))
        else:
            d=destapa(b,a,m,c)
            sost=[x for x in a.attacks(m.to_square) if a.color_at(x)==c and a.piece_type_at(x)!=6 and colgada(b,x) and not colgada(a,x)]
            if sost: h.append('defiende '+va.al(sost[0]))
            elif t==1:
                con=[x for x in a.attacks(m.to_square) if a.piece_at(x) and a.color_at(x)!=c and a.piece_type_at(x)==1]
                if con: h.append('entra en contacto con '+y([va.el(x) for x in con]))
                elif d: h.append('abre camino '+va.al(d[0][0]))
                else: h.append('gana espacio')
            elif t==4 and abierta(a,F(m.to_square)): h.append('ocupa la columna '+'abcdefgh'[F(m.to_square)]+' abierta')
            elif t==4 and semi(a,F(m.to_square),c): h.append('presiona por la columna '+'abcdefgh'[F(m.to_square)])
            elif d and len(d[0][1])>2: h.append('abre camino '+va.al(d[0][0]))
            elif t in (2,3) and hueco(a,m.to_square,c) and K(m.to_square,c)>=3: h.append('llega a una casilla que ningún peón puede atacar')
            elif t in (2,3) and K(m.from_square,c)==0: h.append('entra en juego')
            elif t==6: h.append('acerca el rey' if K(m.to_square,c)>K(m.from_square,c) and len(b.pieces(5,W)|b.pieces(5,B))==0 else 'aparta el rey')
            elif t==4: h.append('pasa a la columna '+'abcdefgh'[F(m.to_square)] if F(m.to_square)!=F(m.from_square) else 'cambia de fila para tener más juego')
            else:
                nu=sorted([z for z in a.attacks(m.to_square) if z not in b.attacks(m.from_square) and K(z,c)>=2 and not a.color_at(z)==c],key=lambda z:-(K(z,c)+(2 if F(z) in (2,3,4,5) else 0)))[:2]
                h.append('apunta a '+y([sq(z) for z in nu]) if nu else 'espera el momento')
    return y(h[:2])
CONJ={'captura':('capturan','capturas'),'recupera':('recuperan','recuperas'),'ataca':('atacan','atacas'),'gana':('ganan','ganas'),'defiende':('defienden','defiendes'),
 'pone':('ponen','pones'),'activa':('activan','activas'),'da':('dan','das'),'abre':('abren','abres'),'ocupa':('ocupan','ocupas'),'presiona':('presionan','presionas'),'acerca':('acercan','acercas'),'aparta':('apartan','apartas'),'espera':('esperan','esperas')}
def enlaza(mo,tuya):
    """«contestan cxb4 y capturan el peón» · «sigues con Dg4 y atacas al peón» · si el verbo es de la pieza: «Ac6, que apunta a d5»"""
    if mo.split()[0] not in CONJ: return ', y '+mo if mo.startswith('es ') else ', que '+mo
    i=1 if tuya else 0;p=re.split(r' y (?=(?:da|ataca|recupera|activa)\b)',mo)
    p=[CONJ[x.split()[0]][i]+x[len(x.split()[0]):] for x in p]
    return ' y '+p[0] if len(p)==1 else ', '+p[0]+' y '+' y '.join(p[1:])
def cuenta(b,c): return sum(VAL[t]*(len(b.pieces(t,c))-len(b.pieces(t,not c))) for t in range(1,6))
def jug(b,us):
    o=[];b=b.copy(stack=False)
    for u in us:
        m=chess.Move.from_uci(u)
        if m not in b.legal_moves: break
        o.append((b.copy(stack=False),m));b.push(m)
    return o,b
def nulo(b):
    c=b.copy(stack=False);c.push(chess.Move.null());return c
def rel(x,c): return x if c else -x
def variante(b,us):  # alarga las soluciones de una sola jugada con la continuación del motor
    return us
def linea(x,r):
    us=list(x['u'])
    if len(us)>1: return us
    c=[l[1] for l in r['A'] if l[1] and l[1][0]==us[0] and len(l[1])>1]+([us+r['B'][0][1]] if r.get('B') and r['B'][0][1] else [])
    c=max(c,key=len,default=us);return c[:5] if len(c)>=5 else c[:4] if len(c)%2==0 and len(c)>2 else c
def alternativa(x,r,b):
    """la otra jugada: la del libro si la hay; si no, la siguiente del motor que sea claramente peor"""
    c=b.turn;u=x['u'][0];mejor=max([rel(l[0],c) for l in r['A'] if l[1] and l[1][0]==u]+[rel(r['B'][0][0],c)] if r.get('B') else [rel(r['A'][0][0],c)])
    for e,pv,_ in r['A']:
        if pv and pv[0]!=u and mejor-rel(e,c)>=30 and len(pv)>1: return pv[:4],mejor,rel(e,c)
    return None,mejor,None
def peoncitos(b,c): 
    o=[]
    for p in peones(b,c):
        k='aislado' if aislado(b,p,c) else 'retrasado' if atrasado(b,p,c) else None
        if k: o.append((p,k))
    return o
def auto(x,r):
    b=chess.Board(x['fen']);c=b.turn;m=chess.Move.from_uci(x['u'][0]);us=linea(x,r);pasos,fin=jug(b,us)
    a=b.copy(stack=False);a.push(m);v,va=V(b,c),V(a,c);t=b.piece_type_at(m.from_square);riv=lado(not c);o=m.from_square;q=m.to_square
    mejor=rel(r['A'][0][0],c);alt,ev,ea=alternativa(x,r,b)
    propias={p[1].from_square for p in pasos if p[0].turn==c}|{p[1].to_square for p in pasos if p[0].turn==c}
    # ---- lo que quiere el rival
    tm=None;tv=None
    if r.get('T') and r['T'][0][1]:
        n=nulo(b);k=chess.Move.from_uci(r['T'][0][1][0])
        if k in n.legal_moves: tm=k;tv=V(n,c);tdif=ev-rel(r['T'][0][0],c)
    impide=False
    if tm:
        z=a
        if tm not in z.legal_moves: impide=True
        elif z.is_attacked_by(c,tm.to_square) and not nulo(b).is_attacked_by(c,tm.to_square): impide=True
    # ---- posición
    P=[]
    def dice(p,t,s=()): P.append((p+(2 if set(s)&propias else 0),t,set(s)))
    if tm and tdif>=70:
        w=motivo(tv,tm);dice(9 if impide else 6,f"{Lado(not c)} {'amenazan' if tdif>=150 else 'quieren'} {san(tv.b,tm)}, que {w}.",[tm.to_square])
    if t not in (1,6):
        if colgada(b,o):
            z=min(b.attackers(not c,o),key=lambda k:VAL[b.piece_type_at(k)]);dice(8,f"{may(v.el(o))} está atacad{'a' if v.fem(o) else 'o'} por {v.el(z)}.",[o])
        elif t in (2,3) and rutas(b,o)<=2: dice(6,f"{may(v.el(o))} casi no trabaja: {'apenas tiene una casilla útil' if rutas(b,o)==1 else 'no tiene ninguna casilla útil' if rutas(b,o)==0 else 'tiene muy pocas casillas'}.",[o])
    d=destapa(b,a,m,c)
    if d: dice(7,f"{may(v.el(o))} le cierra el paso {v.al(d[0][0])}.",[o,d[0][0]])
    if t in (2,3,4) and hueco(b,q,c) and K(q,c)>=3 and not b.piece_at(q): dice(6,f"Ningún peón {adj(not c)} puede controlar {sq(q)}.",[q])
    for p,k in peoncitos(b,not c):
        at=[z for z in b.attackers(c,p)]
        dice(4+min(len(at),2)+(1 if p in a.attacks(q) else 0),f"El peón de {sq(p)} está {k}"+(f" y {v.el(at[0])} ya lo ataca" if len(at)==1 else f" y ya lo atacan {y([v.el(z) for z in at[:2]])}" if at else '')+'.',[p])
    for p in peones(b,not c):
        if pasado(b,p,not c) and K(p,not c)>=4: dice(5,f"El peón de {sq(p)} es pasado: si avanza, tendrás que frenarlo.",[p])
    for p in peones(b,c):
        if pasado(b,p,c) and K(p,c)>=3: dice(5+(1 if K(p,c)>=4 else 0),f"Tu peón de {sq(p)} es pasado: ningún peón rival puede detenerlo.",[p])
        elif aislado(b,p,c) and b.attackers(not c,p): dice(4,f"Tu peón de {sq(p)} está aislado y {v.el(list(b.attackers(not c,p))[0])} lo ataca.",[p])
    rk=b.king(not c);dam=bool(b.pieces(5,c))
    if dam and F(rk) in (3,4) and K(rk,not c)==0 and len(b.pieces(5,not c)): dice(5.5,f"El rey {adj(not c)} sigue en {sq(rk)}, sin enrocar.",[rk])
    elif dam and K(rk,not c)==0:
        falta=[f for f in range(max(0,F(rk)-1),min(7,F(rk)+1)+1) if not any(F(p)==f for p in peones(b,not c))]
        cerca=[z for z in chess.SquareSet(b.occupied_co[c]) if b.piece_type_at(z) in (2,3,4,5) and any(chess.square_distance(w,rk)<=1 for w in b.attacks(z))]
        if falta: dice(4+(1.5 if len(cerca)>1 else 0),f"El rey de {sq(rk)} no tiene peón en la columna {'abcdefgh'[falta[0]]}"+(f", y hacia allí miran {y([v.el(z) for z in cerca[:2]])}" if len(cerca)>1 else '')+'.',[rk])
        elif len(cerca)>1: dice(4.5,f"{may(y([v.el(z) for z in cerca[:2]]))} apuntan hacia el rey de {sq(rk)}.",[rk])
    for f in range(8):
        if abierta(b,f):
            mt=[z for z in (b.pieces(4,c)|b.pieces(5,c)) if F(z)==f];tt=[z for z in (b.pieces(4,not c)|b.pieces(5,not c)) if F(z)==f];l='abcdefgh'[f]
            if t in (4,5) and F(q)==f and not mt: dice(7,f"La columna {l} está abierta"+(f" y la ocupa {v.el(tt[0])}" if tt else ' y todavía no es de nadie')+'.',[q])
            elif mt and not tt: dice(3.6,f"La columna {l} está abierta y es de {v.el(mt[0])}.",[mt[0]])
            elif tt and not mt: dice(3.8,f"{may(v.el(tt[0]))} domina la columna {l}, que está abierta.",[tt[0]])
    for col in (not c,c):
        for z in b.pieces(3,col):
            tap=[p for p in peones(b,col) if chess.BB_SQUARES[p]&(chess.BB_LIGHT_SQUARES if chess.BB_SQUARES[z]&chess.BB_LIGHT_SQUARES else chess.BB_DARK_SQUARES) and chess.square_distance(p,z)<=3 and 2<=K(p,col)<=5]
            if len(tap)>=3 and rutas(b,z)<=4: dice(4.4,f"{may(v.el(z))} está encerrado por sus propios peones de {y([sq(p) for p in tap[:3]])}.",[z])
    if len(b.pieces(3,c))==2 and len(b.pieces(3,not c))<2: dice(3.2,"Tienes la pareja de alfiles.")
    if len(b.pieces(3,not c))==2 and len(b.pieces(3,c))<2: dice(3.4,f"{Lado(not c)} tienen la pareja de alfiles.")
    casa=[z for z in (chess.SquareSet(b.occupied_co[c])) if (b.piece_type_at(z),z) in ([(2,1),(2,6),(3,2),(3,5)] if c else [(2,57),(2,62),(3,58),(3,61)])]
    casar=[z for z in (chess.SquareSet(b.occupied_co[not c])) if (b.piece_type_at(z),z) in ([(2,1),(2,6),(3,2),(3,5)] if not c else [(2,57),(2,62),(3,58),(3,61)])]
    if casa: dice(2.6,f"Todavía no has sacado {y([v.el(z).replace('tu ','el ') for z in casa[:2]])}.",casa[:2])
    if casar: dice(2.7,f"{Lado(not c)} aún no han sacado {y([v.el(z) for z in casar[:2]])}.",casar[:2])
    if b.king(c) in (4,60) and len(b.pieces(5,not c)): dice(2.9,f"Tu rey sigue en {sq(b.king(c))}, sin enrocar.",[b.king(c)])
    ten=[(p,z) for p in peones(b,c) for z in b.attacks(p) if b.piece_at(z) and b.color_at(z)!=c and b.piece_type_at(z)==1]
    if ten: dice(3.3,f"Los peones de {sq(ten[0][0])} y {sq(ten[0][1])} están en contacto: cualquiera de los dos puede tomar.",ten[0])
    ce=[z for z in (27,28,35,36) if b.piece_type_at(z)==1]
    if len([z for z in ce if b.color_at(z)==c])==2: dice(3.1,f"Tus peones de {y([sq(z) for z in ce if b.color_at(z)==c])} ocupan el centro.",ce)
    elif len([z for z in ce if b.color_at(z)!=c])==2: dice(3.1,f"{Lado(not c)} ocupan el centro con los peones de {y([sq(z) for z in ce if b.color_at(z)!=c])}.",ce)
    lej=[z for z in chess.SquareSet(b.occupied_co[c]) if b.piece_type_at(z) in (2,3) and rutas(b,z)<=2 and z!=o and z not in casa]
    if lej: dice(2.8,f"{may(v.el(lej[0]))} tiene muy pocas casillas.",lej[:1])
    lr=[z for z in chess.SquareSet(b.occupied_co[not c]) if b.piece_type_at(z)==2 and F(z) in (0,7)]
    if lr: dice(3.0,f"{may(v.el(lr[0]))} está en el borde, lejos del centro.",lr[:1])
    fu=[z for z in chess.SquareSet(b.occupied_co[not c]) if b.piece_type_at(z) in (2,3) and K(z,not c)>=3 and F(z) not in (0,7) and hueco(b,z,not c)]
    if fu: dice(3.9,f"{may(v.el(fu[0]))} está muy bien colocado: ningún peón tuyo puede echarlo.",fu[:1])
    dm=b.pieces(5,W)|b.pieces(5,B)
    if not dm: dice(2.5,'Ya no hay damas, así que los reyes también pueden jugar.')
    dg=[(z,w) for z in b.pieces(3,c)|b.pieces(3,not c) for w in b.attacks(z) if b.piece_type_at(w)==3 and b.color_at(w)!=b.color_at(z) and b.color_at(z)==c]
    if dg: dice(3.0,f"{may(v.el(dg[0][0]))} y {v.el(dg[0][1])} se miran en la misma diagonal.",dg[0])
    df=[f for f in doblados(b,not c)]
    if df: dice(3.7,f"{Lado(not c)} tienen peones doblados en la columna {'abcdefgh'[df[0]]}.")
    P.sort(key=lambda z:-z[0]);el=[];usa=set()
    for p,tx,s in P:
        if len(el)==3: break
        if s and s<=usa: continue
        el.append(tx);usa|=s
    pos=' '.join(el) or f"La posición está equilibrada: {y([v.el(z) for z in list(b.pieces(4,c)|b.pieces(5,c))[:2]])} buscan un objetivo."
    # ---- jugada
    J=[];cap=b.piece_at(q) if not b.is_en_passant(m) else chess.Piece(1,not c);pr=presas(a,q);def_=a.attackers(not c,q);tit=None
    et={1:'El peón',2:'El caballo',3:'El alfil',4:'La torre',5:'La dama',6:'El rey'}[t]
    con=[z for z in a.attacks(q) if t==1 and a.piece_at(z) and a.color_at(z)!=c and a.piece_type_at(z)==1]
    if a.is_checkmate(): J.append('Es mate.');tit='Mate en una jugada'
    elif b.is_castling(m): J.append('El rey se pone a salvo y la torre entra en juego en la misma jugada.');tit='Enrocar en el momento justo'
    elif cap:
        cn=('la ' if cap.piece_type in (4,5) else 'el ')+N[cap.piece_type]
        if def_ and VAL[t]>VAL[cap.piece_type]+1: J.append(f"Entregas {'la' if t in (4,5) else 'el'} {N[t]} por {cn} de {sq(q)}.");tit=f"{et} por {cn} de {sq(q)}"
        elif def_ and t==1 and cap.piece_type==1: J.append(f"Tomas en {sq(q)} y cambias la forma del centro." if F(q) in (2,3,4,5) else f"Tomas en {sq(q)} y abres el juego en ese flanco.");tit=f"Resolver la tensión en {sq(q)}"
        elif def_: J.append(f"Cambias {'la' if t in (4,5) else 'el'} {N[t]} por {cn} de {sq(q)}.");tit=f"Cambiar {cn} de {sq(q)}"
        else: J.append(f"{et} captura {cn} de {sq(q)}.");tit=f"Tomar en {sq(q)}"
        if len(pasos)>1 and pasos[1][1].to_square==q:
            z=pasos[1][0].copy(stack=False);z.push(pasos[1][1])
            nv=[f for f in doblados(z,not c) if f not in doblados(b,not c)];sin=[p for p,k in peoncitos(z,not c) if p not in [w for w,_ in peoncitos(b,not c)]]
            if nv: J.append(f"Cuando recuperen, {riv} quedarán con peones doblados en la columna {'abcdefgh'[nv[0]]}.")
            elif sin: J.append(f"Cuando recuperen, el peón de {sq(sin[0])} quedará débil.")
    elif t==1 and pr: J.append(f"El peón avanza y ataca {va.al(pr[0])}: tiene que moverse.");tit=f"Echar {va.al(pr[0])}"
    elif t==1 and con: J.append(f"El peón choca con {y([va.el(z) for z in con])} y obliga a decidir: cambiar o dejar que cambies tú.");tit=f"Romper contra {y([sq(z) for z in con])}"
    elif t==1:
        J.append(f"El peón gana espacio y pasa a controlar {y([sq(z) for z in a.attacks(q)])}.");tit=f"Ganar espacio con el peón de {sq(o)}"
    else:
        lug=f"{et} {'vuelve' if K(q,c)<K(o,c) else 'va'} a {sq(q)}"
        if pr: J.append(f"{lug} y ataca {y([va.al(z) for z in pr[:2]])}.");tit=f"{et} contra {y([va.el(z) for z in pr[:1]])}"
        elif t in (2,3) and hueco(a,q,c) and K(q,c)>=3: J.append(f"{lug} y se queda: ningún peón {adj(not c)} puede echarlo.");tit=f"{'Un caballo' if t==2 else 'Un alfil'} firme en {sq(q)}"
        elif t==4 and abierta(a,F(q)): J.append(f"{et} toma la columna {'abcdefgh'[F(q)]}, que está abierta.");tit=f"La torre a la columna {'abcdefgh'[F(q)]}"
        elif t==4 and semi(a,F(q),c):
            ob=[p for p in peones(a,not c) if F(p)==F(q)];J.append(f"{et} se pone frente al peón de {sq(ob[0])}.");tit=f"La torre contra {sq(ob[0])}"
        elif t==6: J.append(f"{lug}: "+('sin damas en el tablero, es una pieza más.' if not (b.pieces(5,W)|b.pieces(5,B)) else 'se aparta antes de que lo molesten.'));tit='El rey también juega' if not (b.pieces(5,W)|b.pieces(5,B)) else 'Poner el rey a salvo'
        else:
            g=rutas(a,q)-rutas(b,o);nu=[z for z in a.attacks(q) if z not in b.attacks(o) and K(z,c)>=3][:3]
            J.append(lug+(f", donde tiene {rutas(a,q)} casillas en lugar de {rutas(b,o)}" if g>=2 else '')+(f"{' y' if g>=2 else ' para'} mira{'' if g>=2 else 'r'} hacia {y([sq(z) for z in nu])}" if nu else '')+'.');tit=f"Mejorar {'la' if t in (4,5) else 'el'} {N[t]} de {sq(o)}"
    if r.get('U') and r['U'][0][1] and not a.is_check():
        n=nulo(a);k=chess.Move.from_uci(r['U'][0][1][0])
        if k in n.legal_moves and rel(r['U'][0][0],c)-ev>=90 and not (pr and k.to_square in pr[:2] and k.from_square==q):
            (lambda w: J.append(f"Amenaza {san(n,k)}, que {w}.") if re.match('captura|ataca|da jaque|es mate|recupera',w) else None)(motivo(V(n,c),k))
    if impide and tdif>=70:
        pz=b.piece_at(tm.to_square)
        if pz:
            if tm.to_square!=o and a.color_at(tm.to_square)==c:
                J.append(f"{'Además' if len(J)>1 else 'Y sobre todo'} deja a salvo {va.el(tm.to_square)}.")
                if not (pr or con or cap): tit=f"Salvar {va.al(tm.to_square)}".replace('a tu','tu')
        else:
            J.append(f"{'Además' if len(J)>1 else 'Y sobre todo'} impide {san(tv.b,tm)}.")
            if not cap and (t!=1 or not (pr or con)): tit=f"Impedir {san(tv.b,tm)}"
    if d and len(J)<4: J.append(f"De paso le abre camino {va.al(d[0][0])} hasta {sq(d[0][1][-1])}.")
    if t==1 and len(J)<3:
        quita=[(z,w) for w in a.attacks(q) if not a.piece_at(w) for z in a.pieces(2,not c) if w in a.attacks(z)]
        if quita: J.append(f"Le quita {sq(quita[0][1])} {va.al(quita[0][0])}.")
        if pasado(a,q,c): J.append('Y es un peón pasado: ningún peón rival puede detenerlo.')
    if len(J)<3 and t!=1 and colgada(b,o) and not cap: J.append('Y sale del ataque que tenía.')
    if len(J)<2 and len(pasos)>2: J.append(f"El siguiente paso es {san(*pasos[2])}: {motivo(V(pasos[2][0],c),pasos[2][1],pasos[1][1].to_square)}.")
    # ---- cómo sigue
    S=[]
    for i,(z,k) in enumerate(pasos[1:5 if len(pasos)>5 else 4],1):
        ult=pasos[i-1][1].to_square if pasos[i-1][0].piece_at(pasos[i-1][1].to_square) else None
        mo=motivo(V(z,c),k,ult);w=san(z,k)
        S.append((f"{Lado(z.turn)} responden {w}{enlaza(mo,0)}." if i==1 else f"Tú sigues con {w}{enlaza(mo,1)}." if z.turn==c and i==2 else f"Después, {w} {mo}." if z.turn!=c else f"Con {w}, {mo}."))
    bal=cuenta(fin,c)-cuenta(b,c);r_=[]
    if fin.is_checkmate(): r_.append('la línea acaba en mate')
    quieta=len(pasos)>2 and not pasos[-1][0].piece_at(pasos[-1][1].to_square)
    if quieta and bal in (1,3) and not fin.is_checkmate(): r_.append('ganas '+{1:'un peón',3:'una pieza'}[bal])
    nd=[p for p,k in peoncitos(fin,not c) if p not in [w for w,_ in peoncitos(b,not c)] and fin.piece_at(p)]
    if nd: r_.append(f"el peón de {sq(nd[0])} queda débil")
    np=[p for p in peones(fin,c) if pasado(fin,p,c) and K(p,c)>=3 and not (b.piece_at(p) and pasado(b,p,c))]
    if np: r_.append(f"tienes un peón pasado en {sq(np[0])}")
    if r_ and len(pasos)>2: S.append(f"Al final, {y(r_[:2])}.")
    sig=' '.join(S[:5])
    d_={'t':tit,'p':pos,'j':' '.join(J[:4])}
    if sig: d_['s']=sig
    # ---- la otra jugada
    if alt:
        k=chess.Move.from_uci(alt[0]);z=b.copy(stack=False);z.push(k);rr=chess.Move.from_uci(alt[1])
        if rr in z.legal_moves:
            ult=k.to_square if b.piece_at(k.to_square) else None;kn='Si enrocas' if b.is_castling(k) else 'Si juegas '+san(b,k)
            tx=f"{kn}, {riv} contestan {san(z,rr)}{enlaza(motivo(V(z,c),rr,ult),0)}."
            ag=[w for w in pr if z.piece_at(w)==b.piece_at(w) and not z.is_attacked_by(c,w)] if t!=6 else []
            if tm and rr==tm: tx+=' Es justo lo que querían, y la solución no lo permitía.'
            elif ag: tx+=f" Nadie molesta ya {V(z,c).al(ag[0])}."
            elif d and z.piece_at(o)==b.piece_at(o): tx+=f" Y {v.el(d[0][0])} sigue sin salida detrás {v.de(o)}."
            elif con and all(z.piece_type_at(w)==1 for w in con): tx+=f" El peón de {sq(con[0])} se queda firme en su sitio."
            elif len(alt)>2:
                g_=z.copy(stack=False);g_.push(rr);k3=chess.Move.from_uci(alt[2])
                if k3 in g_.legal_moves: tx+=f" Tienes que seguir con {san(g_,k3)}, y tu plan llega más tarde."
            dif=ev-ea
            tx+=(' La posición pasa a ser peor para ti.' if ea<-60 and ev>-30 else ' Tu ventaja desaparece.' if ea<30 and ev>60 else ' Es bastante menos de lo que consigues con la solución.' if dif>=80 else '')
            d_['a']=[alt,tx];d_['v']=[ev,ea]
    if us!=x['u']: d_['l']=us
    return d_
def manual():
    o={}
    for f in sorted(glob.glob(os.path.join(A,'textos','*.txt'))):
        for l in open(f,encoding='utf8'):
            l=l.rstrip()
            if not l: continue
            if l[0]=='#': n,t=l[1:].split(' ',1);n=int(n);o[n]={'t':t}
            else: o[n][l[0]]=l[2:]
    return o
def main():
    M=manual();S={};falta=[]
    evs=json.load(open(os.path.join(A,'alternativas.json'))) if os.path.exists(os.path.join(A,'alternativas.json')) else {}
    for n,x in EJ.items():
        r=R.get(n)
        if not r: falta.append(n);continue
        if n in M:
            h=dict(M[n]);b=chess.Board(x['fen']);c=b.turn;_,ev,_=alternativa(x,r,b);us=linea(x,r)
            if us!=x['u']: h['l']=us
            if n>150:   # lo que no se escribió a mano (cómo sigue, la otra jugada…) sale del análisis
                for k,w in auto(x,r).items(): h.setdefault(k,w)
            if 'a' in h and isinstance(h['a'],str):
                li,tx=h['a'].split('|');us=leer(x['fen'],li);h['a']=[us,tx.strip()]
                e=next((rel(l[0],c) for l in r['A'] if l[1] and l[1][0]==us[0]),None)
                if e is None: e=evs.get(f'{n}:{us[0]}')
                if e is None: falta.append((n,us[0]))
                elif ev-e<15: del h['a']   # para Stockfish valen lo mismo: no se presenta como peor
                else: h['v']=[ev,e]
        else: h=auto(x,r)
        f=FICHA.get(str(n))
        if f: h.update(f)
        S[n]=h
    t=json.dumps(S,ensure_ascii=False,separators=(',',':')).replace('\\','\\\\').replace("'","\\'")
    open(os.path.join(RAIZ,'pc2-explica-datos.js'),'w',encoding='utf8').write("/* Explicaciones de PC2 (ver pc-explica.js). Lo genera tools/pc2/generar.py: los textos se escriben en tools/pc2/textos/.\n   t título · p posición · j jugada · s cómo sigue · a [jugadas, texto] de la otra jugada · v ventaja de cada una en centipeones\n   l línea alargada con Stockfish · g partida · y videos */\nwindow.PC_EXPLICA_DATOS=JSON.parse('"+t+"');\n")
    print(len(S),'explicaciones;',len([n for n in S if n in M]),'a mano; faltan',falta[:20],len(falta))
if __name__=='__main__': main()
