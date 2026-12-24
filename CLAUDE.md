# Chess de L

Web en GitHub Pages y app Android con el mismo contenido. Publicar = subir a `main`.

## En cada versión nueva
1. `index.html`: `v2.0.x` junto a la marca, `Versión 2.0.x` y `window.C17_VERSION`.
2. `version.json`: `v` y `novedades` (hasta 4 frases cortas, en lenguaje sencillo).
3. `c17/cambios.js`: una entrada arriba de todo, con las mismas frases.
   Retoque que no se quiere anunciar: `novedades` vacío, sin entrada en `cambios.js`, y `window.C17_ANUNCIADA` en `index.html` con la última versión que sí la tiene (quitarlo en la siguiente versión anunciada).
4. Si cambió un archivo, subir su `?v=` donde se carga; si cambió `index1/2/3/4/5.html`, subir `?v=c17-NN` en `index.html`.

5. Al final, `python3 tools/lista-offline.py` (lista de archivos para usar la web sin internet).

La compilación se detiene si las versiones o esa lista no coinciden. El APK, `ChessDeL-web.zip` y `app-version.json` se publican solos en la release `apk-latest`; la app instalada se actualiza con esos dos últimos (ver `Actualizador.java`).

## Código
- Común a PC1, PC2 y Aprende: `pc-*.js` y `pc-*.css`. PC1 y Aprende comparten además `pc-tactica.*`.
- `pc-tablero.js` y `pc-motor.js` (arranque de Stockfish) los usan las cinco secciones. `pt-comun.js` (y `partidas.css`) es común a Partidas y Aperturas: tablero, «!!», Stockfish con variantes, video y lo guardado.
- Partidas (`index4.html`): `partidas.js`, `partidas-datos.js`; validar con `node tools/partidas/validar.cjs`. Lo visto se guarda en `aa_partidas_v1` y lo favorito en `aa_partidas_favoritas_v1`.
- Aperturas (`index5.html`): `aperturas.js`, `aperturas.css`, `aperturas-datos.js` (el formato se explica arriba del archivo); validar con `python3 tools/aperturas/validar.py`. Claves `aa_aperturas_v1` y `aa_aperturas_favoritas_v1`.
- Finales de peones (`index6.html`): usa el mismo visor, `aperturas.js` y `aperturas.css` (lo que cambia está en `SECCION`), con `finales-datos.js`; validar con `python3 tools/finales/validar.py --motor RUTA_DE_STOCKFISH`. Claves `aa_finpeones_v1` y `aa_finpeones_favoritas_v1`. Prueba: `tools/finales/prueba_finales.py`.
- Escenas animadas sobre el tablero (Aprende, Aperturas y Finales): `pc-escena.js` y `pc-escena.css`. En Aprende cada paso lleva `flechas` y `marcas`, y el motor añade lo que se deduce de la posición (quién da el jaque, por qué el rey no tiene salida); validar con `node tools/aprende/validar.cjs --sin-motor`. El cuadrado del peón se traza siempre desde su diagonal. Prueba: `tools/prueba_escenas.py`.
- Explicación de PC1 y PC2: visor común `pc-explica.js` y `pc-explica.css`; los datos, `pc1-explica-datos.js` y `pc2-explica-datos.js`, no se editan: los arman `tools/pc1/generar.py` y `tools/pc2/generar.py` con los textos escritos uno por uno (`tools/pc1/textos/`, `tools/pc2/textos/`) y el análisis de Stockfish. Después: `python3 tools/pc1/validar.py`, `python3 tools/pc2/validar.py` y `python3 tools/prueba_explicacion.py pc1|pc2`. Aprende conserva el resumen de `pc-tactica.js`.
- «Tu entrenamiento», repaso en su día (1, 3 y 7 días) y la cinta bajo el tablero de PC1 y PC2: `pc-plan.js`, `pc-plan.css`. Reto diario: `pc-reto.js` (menú y PC1); su lista la arma `python3 tools/pc1/reto.py`. Prueba: `tools/prueba_repaso.py`.
- Sincronización: `pc-fusion.js` (PC1 y PC2, dato por dato) y `aa-datos.js` (Aprende, Partidas y Aperturas).
- Menú con el dedo (deslizar): `c17/gestos.js`; prueba `tools/prueba_gesto_menu.py`.
- Sin internet: `sw.js` (no se usa en la app Android).
- Copia para probar sin publicar: `python3 tools/copia-de-prueba.py CARPETA DIRECCION`.
- Pruebas: `tools/aprende/`, `tools/partidas/`, `tools/aperturas/`.
