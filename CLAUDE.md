# Chess de L

Web en GitHub Pages y app Android con el mismo contenido. Publicar = subir a `main`.

## En cada versión nueva
1. `index.html`: `v2.0.x` junto a la marca, `Versión 2.0.x` y `window.C17_VERSION`.
2. `version.json`: `v` y `novedades` (hasta 4 frases cortas, en lenguaje sencillo).
3. `c17/cambios.js`: una entrada arriba de todo, con las mismas frases.
4. Si cambió un archivo, subir su `?v=` donde se carga; si cambió `index1/2/3.html`, subir `?v=c17-NN` en `index.html`.

La compilación se detiene si las versiones no coinciden. El APK, `ChessDeL-web.zip` y `app-version.json` se publican solos en la release `apk-latest`; la app instalada se actualiza con esos dos últimos (ver `Actualizador.java`).

## Código
- Común a PC1, PC2 y Aprende: `pc-*.js` y `pc-*.css`. PC1 y Aprende comparten además `pc-tactica.*`.
- Pruebas: `tools/aprende/`.
