/* Comprueba aa-vistas.js contra las posiciones: cada «alfil de c4» existe ahí, y ningún texto pide responder.
   Uso: node tools/aprende/revisar_vistas.cjs */
global.window=global;const fs=require('fs'),R=__dirname+'/../../',{Chess}=require('./chess.cjs');
for(let i=1;i<=6;i++)eval(fs.readFileSync(R+'aa-lecciones-n'+i+'.js','utf8'));eval(fs.readFileSync(R+'aa-vistas.js','utf8'));
const T={rey:'k',dama:'q',torre:'r',alfil:'b',caballo:'n','peón':'p'},K={practica:'p',hazlo:'h',comprueba:'c'};let mal=0,n=0;
const di=(x)=>{mal++;console.log(x);};
function mira(id,k,texto,pos){
  if(!texto)return;n++;
  if(/¿|\b[Tt]oca\b|\b[Ee]ncuentra\b|\b[Jj]uega\b/.test(texto))di(id+' '+k+' pide algo: '+texto);
  for(const m of texto.matchAll(/(rey|dama|torre|alfil|caballo|peón)( negr[oa]| blanc[oa])?(?: de| en|, en) ([a-h][1-8])(?![-–])/g))
    if(!pos.some(g=>{const p=g.get(m[3]);return p&&p.type===T[m[1]]&&(!m[2]||(m[2].trim()[0]==='n'?'b':'w')===p.color);}))di(id+' '+k+' «'+m[0]+'»: '+texto);
}
for(const id in AA_LECCIONES){
  const L=AA_LECCIONES[id],V=AA_VISTAS[id]||{};mira(id,'D',V.D,[new Chess(L.descubre.fen)]);
  Object.entries(K).map(([a,b])=>[b,L[a]]).concat((L.extra||[]).map((t,i)=>['e'+i,t])).forEach(([k,t])=>{
    if(!t)return;if(!V[k])di(id+' falta '+k);
    const g=new Chess(t.fen),P=[new Chess(t.fen)];(t.linea||[]).forEach(u=>{if(!g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'}))di(id+' '+k+' jugada ilegal '+u);P.push(new Chess(g.fen()));});
    mira(id,k,V[k],P);mira(id,k+'>',V[k+'>'],P);
    const f=V[k+'>']||t.bien||'';if(/[Mm]ate[!:]|^¡Mate/.test(f)&&!/Mate parado/.test(f)&&(t.linea||[]).length&&!g.in_checkmate())di(id+' '+k+' dice mate y no lo es: '+f);
  });
}
console.log(n+' textos · '+(mal?mal+' para mirar (pueden hablar del pasado o de una posibilidad)':'todo correcto'));
