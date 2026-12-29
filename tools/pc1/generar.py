#!/usr/bin/env python3
"""Arma pc1-explica-datos.js (explicación de PC1).
A mano, en textos/*.txt: título, qué ver en la posición (p) y la idea de la primera jugada (j).
De las reglas del ajedrez y del análisis de Stockfish (analisis.jsonl.gz): lo que hace cada jugada
siguiente, el saldo final y la defensa alternativa del rival."""
import json,re,gzip,glob,os,chess
A=os.path.dirname(os.path.abspath(__file__));RAIZ=os.path.join(A,'..','..')
def datos(f):
    t=open(os.path.join(RAIZ,f),encoding='utf8').read()
    m=re.search(r"JSON\.parse\('(.*?[\]}])'\)",t,re.S).group(1);return json.loads(m.replace("\\'","'"))
EJ={x['n']:x for x in datos('pc1-ejercicios.js')};LIBRO=datos('tools/pc1/comentarios.js');R={}
if os.path.exists(os.path.join(A,'analisis.jsonl.gz')):
    for l in gzip.open(os.path.join(A,'analisis.jsonl.gz'),'rt'): r=json.loads(l);R[r['n']]=r
N={1:'peón',2:'caballo',3:'alfil',4:'torre',5:'dama',6:'rey'};VAL={1:1,2:3,3:3,4:5,5:9,6:100}
PL={1:'peones',2:'caballos',3:'alfiles',4:'torres',5:'damas'}
sq=chess.square_name
def es(s): return re.sub(r'^[KQRBN]|=[QRBN]',lambda m:m.group(0).translate(str.maketrans('KQRBN','RDTAC')),s).replace('O','0')
def san(b,m): return es(b.san(m))
def fem(t): return t in (4,5)
def may(t): return t[:1].upper()+t[1:]
def y(a): return '' if not a else a[0] if len(a)==1 else ', '.join(a[:-1])+' y '+a[-1]
class V:
    def __init__(s,b,yo): s.b,s.yo=b,yo
    def el(s,q):
        p=s.b.piece_at(q);return ('tu ' if p.color==s.yo else 'la ' if fem(p.piece_type) else 'el ')+N[p.piece_type]+' de '+sq(q)
    def al(s,q):
        p=s.b.piece_at(q);return ('a tu ' if p.color==s.yo else 'a la ' if fem(p.piece_type) else 'al ')+N[p.piece_type]+' de '+sq(q)
def comida(b,m): return 1 if b.is_en_passant(m) else b.piece_type_at(m.to_square)
def presas(b,q,c):
    """piezas rivales que la de q ataca con provecho (y el rey, si está en jaque)"""
    t=b.piece_type_at(q);o=[]
    for x in b.attacks(q):
        z=b.piece_at(x)
        if z and z.color!=c and (z.piece_type==6 or VAL[z.piece_type]>VAL[t] or (not b.attackers(not c,x) and z.piece_type>1)): o.append(x)
    return sorted(o,key=lambda x:-VAL[b.piece_type_at(x)])
def amenaza(a,c):
    """mate en una que amenaza el bando c si el otro pasara"""
    if a.is_check(): return None
    z=a.copy(stack=False);z.push(chess.Move.null())
    for m in z.legal_moves:
        z.push(m);x=z.is_checkmate();z.pop()
        if x: return m,san(z,m)
    return None
def encierro(a,q,yo):
    """por qué el rey no escapa: lo que tapan sus piezas y lo que cuidan las tuyas"""
    r=a.king(not yo);va=V(a,yo);tap=[x for x in chess.SquareSet(chess.BB_KING_ATTACKS[r]) if a.piece_at(x) and a.color_at(x)!=yo]
    z=a.copy(stack=False);z.remove_piece_at(r);cui={}
    for x in chess.SquareSet(chess.BB_KING_ATTACKS[r]):
        if x in tap: continue
        for g in sorted(z.attackers(yo,x),key=lambda g:g==q): cui.setdefault(g,[]).append(x);break
    f=[];o=sorted(((g,c) for g,c in cui.items() if g!=q),key=lambda t:-len(t[1]))[:2]
    for g,c in o: f.append(va.el(g)+' le quita '+y([sq(x) for x in sorted(c)]))
    if tap: f.append(('su propia pieza de ' if len(tap)==1 else 'sus propias piezas de ')+y([sq(x) for x in sorted(tap)])+(' le estorba' if len(tap)==1 else ' le estorban'))
    return y(f[:2]) if f else 'el rey de '+sq(r)+' no tiene adónde ir'
def mia(b,m,yo,j=False):
    """lo que hace una jugada propia, dicho en una o dos frases"""
    a=b.copy(stack=False);a.push(m);va=V(a,yo);cap=comida(b,m) if b.is_capture(m) else None;q=m.to_square;h=[]
    if a.is_checkmate():
        return ('Capturas en '+sq(q)+' y es' if cap else 'Es')+' mate: '+encierro(a,q,yo)+'.'
    if m.promotion: h.append('Coronas en '+sq(q)+(' con jaque' if a.is_check() else '')+(' y pides '+('un ' if m.promotion in (2,3) else 'una ')+N[m.promotion] if m.promotion!=5 else ''))
    ch=list(a.checkers()) if a.is_check() else []
    if cap and not m.promotion: h.append('Te llevas '+('la ' if fem(cap) else 'el ')+N[cap]+' de '+sq(q if not b.is_en_passant(m) else chess.square(chess.square_file(q),chess.square_rank(m.from_square)))+(' con jaque' if ch else ''))
    if len(ch)==2: h=[*h[:0],(h[0]+' doble' if h and 'jaque' in h[0] else 'Jaque doble')+': solo puede mover el rey']
    elif ch and ch[0]!=q: h.append('Jaque a la descubierta '+('de tu ')+N[a.piece_type_at(ch[0])]+' de '+sq(ch[0]))
    pr=presas(a,q,yo);otros=[x for x in pr if a.piece_type_at(x)!=6]
    if ch and q in ch and otros: h.append('Doble ataque: al rey y '+va.al(otros[0]) if not cap else 'Además ataca '+va.al(otros[0]))
    elif len(otros)>1: h.append(('Ataca a la vez ' if not h else 'Ataca además ')+va.al(otros[0])+' y '+va.al(otros[1]))
    elif otros and not (cap and VAL[cap]>=5): h.append('Ataca '+va.al(otros[0]))
    if not ch:
        t=amenaza(a,yo)
        if t: h.append('Amenaza '+t[1].replace('#','')+' mate')
        for x in a.piece_map():
            if a.color_at(x)!=yo and a.piece_type_at(x)>1 and a.piece_type_at(x)<6 and a.is_pinned(not yo,x) and not b.is_pinned(not yo,x):h.append(may(va.el(x))+' queda '+('clavada' if fem(a.piece_type_at(x)) else 'clavado'));break
    if not h:
        if ch:
            n=len(list(a.legal_moves));h.append('Jaque'+(': solo hay una respuesta' if n==1 else ' que obliga al rey' if all(a.piece_type_at(k.from_square)==6 for k in a.legal_moves) else ''))
        elif b.is_castling(m): h.append('Enrocas y metes la torre en juego')
        elif m.from_square in [k for k in [m.from_square] if a.attackers(not yo,m.from_square) and b.attackers(not yo,m.from_square) and b.piece_type_at(m.from_square)>1]: h.append('Tu '+N[b.piece_type_at(m.from_square)]+' sale del ataque')
        else: h.append('Tu '+N[b.piece_type_at(m.from_square)]+' va a '+sq(q))
    return '. '.join(h[:2])+'.'
def suya(b,m,yo):
    a=b.copy(stack=False);a.push(m);t=b.piece_type_at(m.from_square);cap=comida(b,m) if b.is_capture(m) else None;q=m.to_square;una=len(list(b.legal_moves))==1;ch=b.is_check()
    if cap: s='Toma '+('tu ')+N[cap]+(' con el rey' if t==6 else ' con '+('la ' if fem(t) else 'el ')+N[t])
    elif t==6 and not b.is_castling(m): s='El rey se va a '+sq(q)
    elif b.is_castling(m): s='Enroca'
    elif ch: s='Se tapa del jaque con '+('la ' if fem(t) else 'el ')+N[t]+' en '+sq(q)
    elif m.promotion: s='Corona en '+sq(q)
    else: s=('La ' if fem(t) else 'El ')+N[t]+' va a '+sq(q)
    if a.is_check(): s+=' con jaque'
    if una: s+='; no tenía otra jugada'
    return s+'.'
def tablas(b,us):
    o=[];b=b.copy(stack=False)
    for u in us:
        m=chess.Move.from_uci(u)
        if m not in b.legal_moves: raise ValueError('ilegal '+u)
        o.append((b.copy(stack=False),m));b.push(m)
    return o,b
def fuerza(b,c): return {t:len(b.pieces(t,c)) for t in range(1,6)}
def saldo(b0,b1,yo):
    """qué se ganó y qué se dio entre dos posiciones (piezas netas)"""
    g={};d={}
    for t in range(1,6):
        n=(fuerza(b1,yo)[t]-fuerza(b0,yo)[t])-(fuerza(b1,not yo)[t]-fuerza(b0,not yo)[t])
        if n>0: g[t]=n
        if n<0: d[t]=-n
    pts=sum(VAL[t]*n for t,n in g.items())-sum(VAL[t]*n for t,n in d.items())
    f=lambda D:y([(('una ' if fem(t) else 'un ')+N[t]) if n==1 else {2:'dos',3:'tres',4:'cuatro',5:'cinco'}.get(n,str(n))+' '+PL[t] for t,n in sorted(D.items(),reverse=True)])
    return f(g),f(d),pts
def rel(cp,c): return cp if c else -cp
def cierre(b0,b1,yo,ev=None,cae=0):
    """la última frase: con qué te quedas"""
    if b1.is_checkmate(): return ''
    g,d,p=saldo(b0,b1,yo)
    if b1.is_stalemate(): return 'El rey queda ahogado: tablas.'
    if ev is not None and abs(ev)>=9000: return 'El mate ya no se puede evitar.' if ev>0 else ''
    if cae and p<2 and ev is not None and ev>150: return 'Una de las dos cae.' if cae>1 else 'No tiene buena defensa.'
    if g and d and p>0: return 'Has ganado '+g+' por '+d+'.'
    if g and not d: return 'Has ganado '+g+'.'
    if g and d and ev is not None and ev>150: return 'Diste '+d+' por '+g+', y la posición está ganada.'
    if ev is not None and ev>150: return ('Diste '+d+', y la posición está ganada.' if d else 'El material sigue igual, pero la posición está ganada.')
    if ev is not None and ev>60: return 'Quedas mejor.'
    if ev is not None and ev>=-60 and d: return 'Con eso basta para sostener la partida.'
    return ''
def corta(b,us,yo,tope=8):
    """recorta una línea del motor cuando ya se ve la ganancia y no queda nada colgando"""
    L,_=tablas(b,us[:tope]);mejor=None
    for i,(p,m) in enumerate(L):
        a=p.copy(stack=False);a.push(m)
        if a.is_checkmate(): return us[:i+1]
    k=len(L)
    while k>2 and L[k-1][0].turn!=yo: k-=1
    c=k
    while c>3:
        z=tablas(b,us[:c-2])[1]
        if saldo(b,z,yo)[2]>=saldo(b,tablas(b,us[:k])[1],yo)[2] and not z.is_capture(chess.Move.from_uci(us[c-2])): c-=2
        else: break
    return us[:max(c,3)]
def otra(x,r,b,yo):
    """la defensa que uno se pregunta: comerse la pieza si no se la comen, o la mejor alternativa del rival"""
    us=x['u'];m1=chess.Move.from_uci(us[0]);a=b.copy(stack=False);a.push(m1)
    if a.is_game_over(): return None
    ev=None;C=[]
    for e in (r.get('D') or [])+(r.get('K') or []):
        if not e[1] or (len(us)>1 and e[1][0]==us[1]): continue
        m=chess.Move.from_uci(e[1][0]);v=rel(e[0],yo);come=a.is_capture(m) and m.to_square==m1.to_square
        C.append(((0 if come else 1),v,e[1],v))
    if not C: return None
    C.sort(key=lambda t:(t[0],t[1]))
    c=C[0]
    if c[0]==1: c=min(C,key=lambda t:t[1])
    if c[3]<60 and rel(r['A'][0][0],yo)>150: return None      # no presumir de una refutación que no lo es
    us2=[us[0]]+c[2]
    if len(us2)<3: return None
    us2=[us[0]]+[u for u in us2[1:]]
    us2=corta(b,us2,yo);L,z=tablas(b,us2)
    pal=[('come' if a.is_capture(L[1][1]) else 'juega'),san(a,L[1][1])]
    t=(f"Si {'toma con '+('el rey' if a.piece_type_at(L[1][1].from_square)==6 else ('la ' if fem(a.piece_type_at(L[1][1].from_square)) else 'el ')+N[a.piece_type_at(L[1][1].from_square)]) if L[1][1].to_square==m1.to_square and a.is_capture(L[1][1]) else 'responde '+san(a,L[1][1])}, ")
    sig=[san(p,m) for p,m in L[2:]]
    t+=('sigue ' if len(sig)>0 else '')+' '.join(sig[:5])+'.' if sig else ''
    f='Es mate.' if z.is_checkmate() else cierre(b,z,yo,c[3])
    return us2,(t+' '+f).strip()
def manual():
    M={}
    for f in sorted(glob.glob(os.path.join(A,'textos','*.txt'))):
        n=None
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\n')
            if not l.strip(): continue
            if l[0]=='#': n,t=l[1:].split(' ',1);n=int(n);assert n not in M,n;M[n]={'t':t.strip()}
            else: M[n][l[0]]=l[2:].strip()
    return M
def arma(n,h):
    x=EJ[n];r=R[n];b=chess.Board(x['fen']);yo=b.turn;L,z=tablas(b,x['u']);d=dict(t=h['t'],g=f"{x['w']} – {x['b']} · {x['ev']}",p=h['p'])
    K=[]
    for i,(p,m) in enumerate(L):
        K.append(h['j'] if i==0 else (mia(p,m,yo) if p.turn==yo else suya(p,m,yo)))
    ev=rel(r['A'][0][0],yo) if r['A'][0][1] and r['A'][0][1][0]==x['u'][0] else None
    u=L[-1];cae=0
    if u[0].turn==yo and not z.is_game_over(): cae=len([q for q in presas(z,u[1].to_square,yo) if z.piece_type_at(q)!=6])
    c=h.get('f') or cierre(b,z,yo,ev,cae)
    if len(L)==1 and 'f' not in h and not c.startswith('Has ganado'): c=''
    if c and c not in K[-1]: K[-1]+=' '+c
    d['k']=K
    if 'a' in h: # escrita a mano: «a jugadas | texto»
        l,t=[s.strip() for s in h['a'].split('|')];d['a']=[l.split(),t,1]
    else:
        o=otra(x,r,b,yo)
        if o: d['a']=[o[0],o[1],1]
    return d
def main():
    M=manual();D={n:arma(n,h) for n,h in sorted(M.items())}
    t=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('\\','\\\\').replace("'","\\'")
    open(os.path.join(RAIZ,'pc1-explica-datos.js'),'w',encoding='utf8').write("/* Explicación de PC1. No se edita: lo arma tools/pc1/generar.py */\nwindow.PC_EXPLICA_DATOS=JSON.parse('"+t+"');\n")
    f=[n for n in EJ if n not in M];print(len(D),'explicaciones; faltan',len(f),f[:5])
if __name__=='__main__': main()
