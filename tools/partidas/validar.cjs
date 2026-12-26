// Comprueba partidas-datos.js: jugadas legales, resultado, jugada clave, campos y repetidos.
// node tools/partidas/validar.cjs
const fs=require('fs'),path=require('path'),vm=require('vm'),R=path.join(__dirname,'../..');
const {Chess}=require('../aprende/chess.cjs');
const c={window:{}};vm.runInNewContext(fs.readFileSync(path.join(R,'partidas-datos.js'),'utf8'),c);
const P=c.window.PARTIDAS,ids={},vid={},jug={};let mal=0;const no=(p,m)=>{console.log('✗',p.id,m);mal++;};
P.forEach((p,n)=>{
  if(ids[p.id])no(p,'repetida');ids[p.id]=1;
  if(p.v){if(vid[p.v])no(p,'video repetido');vid[p.v]=1;if(!/^[\w-]{11}$/.test(p.v))no(p,'video');}
  if(n&&P[n-1].y>p.y)no(p,'fuera de orden');
  for(const k of ['w','b','l','e','n','a','d','i','m'])if(!p[k])no(p,'falta '+k);
  if(p.t==='c'&&!p.g)no(p,'falta el campeón');if(p.i&&p.i.length>90)no(p,'idea larga');
  if(!'wb'.includes(p.r))no(p,'resultado');
  const g=new Chess(),s=p.m.split(' ');if('c' in p&&!(p.c>0&&p.c<=s.length&&(p.c%2?'w':'b')===p.r))no(p,'la jugada brillante debe ser del ganador');
  for(const x of s){let r=null;try{r=g.move(x);}catch(e){}if(!r){no(p,'jugada '+x);break;}}
  const mate=(g.in_checkmate||g.isCheckmate).call(g);if(mate&&g.turn()===p.r)no(p,'el mate no coincide con el ganador');
  jug[p.w]=jug[p.b]=1;
});
Object.keys(c.window.CAMPEONES).forEach(n=>{if(!jug[n]){console.log('✗ campeón sin partida:',n);mal++;}});
/* el porqué de las jugadas */
vm.runInNewContext(fs.readFileSync(path.join(R,'partidas-textos.js'),'utf8'),c);
const T=c.window.PARTIDAS_TEXTOS;let nt=0;
for(const id in T){const p=P.find(x=>x.id===id);if(!p){console.log('✗ texto sin partida:',id);mal++;continue;}
  const n=p.m.split(' ').length;for(const k in T[id]){nt++;if(+k<0||+k>n)no(p,'texto en una jugada que no existe: '+k);if(T[id][k].length>130)no(p,'texto largo en '+k+': '+T[id][k].length);}}
console.log(Object.keys(T).length+' partidas con el porqué, '+nt+' textos');
console.log(mal?'FALLOS: '+mal:'TODO CORRECTO: '+P.length+' partidas, '+Object.keys(vid).length+' con video');process.exit(mal?1:0);
