#!/usr/bin/env python3
"""Arma una copia de la web para verla antes de publicar.
Uso: python3 tools/copia-de-prueba.py CARPETA https://…/direccion/
La copia guarda sus datos aparte (cada copia nueva empieza con el avance de ese navegador, sin el ID),
así que probarla nunca cambia el avance real aunque esté en el mismo dominio."""
import pathlib, re, shutil, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parent.parent
D, WEB = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
if D.exists(): shutil.rmtree(D)
shutil.copytree(R, D, ignore=shutil.ignore_patterns('.git', '.github', 'android-app', 'tools', 'CLAUDE.md', 'firestore.rules', '__pycache__'))
AISLAR = '''<meta name="robots" content="noindex"><script>
/* Copia de prueba: su propio almacenamiento, separado del de la web publicada */
(function(){
  var real=window.localStorage,P='prueba:';
  if(real.getItem(P+'__copiado')!=='SELLO'){
    for(var ks=[],i=0;i<real.length;i++)ks.push(real.key(i));
    ks=ks.filter(function(k){if(k.indexOf(P)===0){real.removeItem(k);return false;}return true;});
    ks.forEach(function(k){if(/^(wp2?_|aa_|pc_|c17_)/.test(k)&&k.indexOf('pc_cloud_')!==0)real.setItem(P+k,real.getItem(k));});
    real.setItem(P+'__copiado','SELLO');
  }
  function llaves(){for(var o=[],i=0;i<real.length;i++){var k=real.key(i);if(k.indexOf(P)===0&&k!==P+'__copiado')o.push(k.slice(P.length));}return o;}
  var s={getItem:function(k){return real.getItem(P+k);},setItem:function(k,v){real.setItem(P+k,v);},removeItem:function(k){real.removeItem(P+k);},key:function(i){var l=llaves();return i<l.length?l[i]:null;},clear:function(){llaves().forEach(function(k){real.removeItem(P+k);});},get length(){return llaves().length;}};
  Object.defineProperty(window,'localStorage',{value:s,configurable:true});
  window.addEventListener('storage',function(e){
    if(!e.isTrusted)return;e.stopImmediatePropagation();
    if(e.key&&e.key.indexOf(P)===0)window.dispatchEvent(new StorageEvent('storage',{key:e.key.slice(P.length),oldValue:e.oldValue,newValue:e.newValue}));
  },true);
})();
</script>'''.replace('SELLO', str(int(time.time())))
for f in D.glob('*.html'):
    t = f.read_text(encoding='utf-8')
    t = t.replace('<head>', '<head>' + AISLAR, 1)
    if f.name == 'index.html':
        t = re.sub(r'data-web="[^"]*"', 'data-web="%s"' % WEB, t, count=1)
        t = re.sub(r'(<span class="marca-version"[^>]*>)v([\d.]+)', r'\1Prueba \2', t, count=1)
        t = t.replace('<title>Chess de L</title>', '<title>Prueba · Chess de L</title>')
    f.write_text(t, encoding='utf-8')
(D/'tools').mkdir(); shutil.copy(R/'tools/lista-offline.py', D/'tools'); subprocess.run([sys.executable, D/'tools/lista-offline.py'], check=True); shutil.rmtree(D/'tools')
