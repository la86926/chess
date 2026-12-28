# Chess de L

Web en GitHub Pages y app Android con el mismo contenido. Publicar = subir a `main`.

## En cada versión nueva
Los números van seguidos y todas las versiones se anotan en la lista, también las de un retoque («Corrección de errores»). El tercer número llega a 40: después de 2.0.40 va 2.1.1.
1. `python3 tools/version.py "frase" "frase"` (hasta 4 frases cortas, en lenguaje sencillo; sin frases pone «Corrección de errores»). Sube la versión en `index.html`, `version.json` y `c17/cambios.js`.
2. Si cambió un archivo, subir su `?v=` donde se carga; si cambió `index1/2/3/4/5.html`, subir `?v=c17-NN` en `index.html`.

3. Al final, `python3 tools/lista-offline.py` (lista de archivos para usar la web sin internet).

La compilación se detiene si falta una versión en la lista (`python3 tools/version.py --comprobar`) o si esa lista no coincide. El APK, `ChessDeL-web.zip` y `app-version.json` se publican solos en la release `apk-latest`; la app instalada se actualiza con esos dos últimos (ver `Actualizador.java`).

## Laptop y teléfono, siempre iguales
Todo cambio va a la vez en teléfono, app y computadora (animaciones, intros, botones y textos), sin que haya que pedirlo. Antes de publicar: `python3 tools/prueba_laptop.py` y mirar cada pantalla nueva a 1440×810.
- Las animaciones salen aunque el equipo tenga «Reducir movimiento»: `c17/movimiento.js` (se carga antes que todo) responde a `prefers-reduced-motion` con lo elegido en «Animaciones», en el menú (clave `c17_movimiento`). En las pruebas sin movimiento se pone esa clave en `reducido`.
- Teclado: → y ← hacen lo de los botones › y ‹ en todas las secciones, sin clic previo y sin cambiar nunca de lección ni de ejercicio. `c17/shell.js` da el foco a la sección visible y le pasa las teclas.
- El comentario es la misma tarjeta en toda la app: `pc-comenta.css` (`.pt-porque`, `.ap-texto` y, en Aprende y en la explicación de PC1 y PC2, `.comenta`); el encabezado con la jugada, `PT.cabeza`. Avanzar y retroceder llevan el color del tablero (`--c-avanza`).
- Botones de PC1 y PC2: `pc-mando.js` y `pc-mando.css`; lo que no se usa a cada rato va en «Más» (`#b-mas`). El tema del tablero, claro/oscuro y las animaciones se cambian en el menú.
- El color de Partidas es lima (`--c-lima`, `--c-pt`); nada de crema con naranja.

## Código
- Común a PC1, PC2 y Aprende: `pc-*.js` y `pc-*.css`. PC1 y Aprende comparten además `pc-tactica.*`.
- `pc-tablero.js` y `pc-motor.js` (arranque de Stockfish) los usan las cinco secciones. `pt-comun.js` (y `partidas.css`) es común a Partidas y Aperturas: tablero, «!!», Stockfish con variantes, video, lo guardado y el texto que se escribe solo (`PT.escribir`). `pt-dibujo.js` tiene los dibujos sobre el tablero de Partidas, Aperturas y Estructuras; las señales se explican arriba del archivo.
- El rey cae con el jaque mate (nunca con un jaque) en todas las secciones: `caerRey` y `tumbarRey` en `pc-tablero.js`; `pc-explica.js` usa `tumbarRey`. Prueba: `tools/prueba_rey_mate.py`.
- El remate del mate, en todas las secciones y en la explicación de PC1 y PC2: `remate` en `pc-cine.js`. La pieza hace solo su jugada, nunca pasa por el rey; mientras viaja, la corriente sale de quien da el mate y sacude al rey; en el instante en que ella cae (`RM.cae`) salen a la vez la X, el temblor y la explosión que parte al rey, que queda tumbado en `RM.suelo`. Ahí termina: al rey muerto no se le hace nada más (ni señales, ni flechas, ni temblor) y queda sobre el vidrio roto (`grietas(…,true)`, `quedar`) hasta que cambia la posición. En los ejercicios de PC1 y PC2 va más rápido (`state.remateCorto`, `RITMO`); en su explicación y en las demás secciones, entero. Lo lanza `caerRey` (Aprende lo pide en `verJugada`). Prueba: `tools/prueba_remate.py`.
- Cierre de un ejercicio resuelto en PC1 y PC2 sin mate (estallido, «¡PERFECTO!» o «¡RESUELTO!» y la racha): `victoria` en `pc-cine.js`, lo lanza `onSolved`. No bloquea: `load` lo quita al pasar al siguiente. Ya no hay papelitos.
- Tocar el lado derecho o izquierdo del tablero avanza o retrocede cuando solo se mira (`LADOS`, `ladosTablero` y la mano que lo enseña, en `pc-tablero.js`); al resolver o con Stockfish encendido, el tablero mueve piezas. Prueba: `tools/prueba_lados.py`.
- Las piezas se dibujan siempre sobre casillas del tablero elegido, también al coronar (`#promo-opts`): sobre un panel oscuro las negras no se ven. En los temas muy oscuros llevan borde claro (`data-borde-negras`). Prueba: `tools/prueba_piezas_modo.py`.
- Los textos dicen el porqué; si la jugada se entiende sola, van en blanco. Toda casilla o jugada que un texto nombre debe verse en sus señales: `python3 tools/revisar_textos.py`.
- Partidas (`index4.html`): `partidas.js`, `partidas-datos.js` y el porqué de las jugadas en `partidas-textos.js`; validar con `node tools/partidas/validar.cjs`. Lo visto se guarda en `aa_partidas_v1` y lo favorito en `aa_partidas_favoritas_v1`.
- Aperturas (`index5.html`): `aperturas.js`, `aperturas.css`, `aperturas-datos.js` (el formato se explica arriba del archivo); validar con `python3 tools/aperturas/validar.py`. Claves `aa_aperturas_v1` y `aa_aperturas_favoritas_v1`.
- Estructuras de peones (`index6.html`): usa el mismo visor, `aperturas.js` y `aperturas.css` (lo que cambia está en `SECCION`), con `estructuras-datos.js`; validar con `python3 tools/estructuras/validar.py --motor RUTA_DE_STOCKFISH`. Claves `aa_estructuras_v1` y `aa_estructuras_favoritas_v1`. Prueba: `tools/estructuras/prueba_estructuras.py`.
- Aprende Ajedrez se aprende viendo: nada pide mover ni responder. La teoría y los ejemplos se ven solos; los textos de los ejemplos («antes» y «después») se escriben en `tools/aprende/vistas/nX.txt` y `python3 tools/aprende/vistas.py` arma `aa-vistas.js`, que no se edita. Revisar con `node tools/aprende/revisar_vistas.cjs`; prueba: `tools/aprende/prueba_ver.py`.
- El movimiento de las piezas en Aprende (entrada, vuelo, estela, choque, cámara y rótulos): `pc-cine.js` y `pc-cine.css`. Las señales (flechas, escudos, jaques): `pc-escena.js` y `pc-escena.css`; cada paso lleva `flechas` y `marcas`, y el motor añade lo que se deduce de la posición; validar con `node tools/aprende/validar.cjs --sin-motor`. Solo brilla la jugada que se enseña (la del bando de la lección y todo mate); la respuesta del rival y los errores se deslizan sin efectos. Para cambiarlo en un paso: `brilla:0` o `brilla:1` (función `brilla` en `aa-app.js`). El rayo del jaque sale de quien da el jaque de verdad (`jaques` en `pc-cine.js`), no de la pieza que se movió. Al cambiar posiciones, comprobar con Stockfish todas las jugadas, también las de las demostraciones: `python3 tools/aprende/motor.py`. El cuadrado del peón se traza siempre desde su diagonal. Prueba: `tools/prueba_escenas.py`.
- La entrada de Partidas (duelo con VS), Aperturas (nombre y jugadas) y Estructuras (chocan los peones): `pc-intro.js` y `pc-intro.css`, sobre `pc-cine`. No bloquea nada y se va al primer toque; PC1 y PC2 no llevan. Prueba: `tools/prueba_intro.py`.
- Explicación de PC1 y PC2: visor común `pc-explica.js` y `pc-explica.css`; los datos, `pc1-explica-datos.js` y `pc2-explica-datos.js`, no se editan: los arman `tools/pc1/generar.py` y `tools/pc2/generar.py` con los textos escritos uno por uno (`tools/pc1/textos/`, `tools/pc2/textos/`) y el análisis de Stockfish. Después: `python3 tools/pc1/validar.py`, `python3 tools/pc2/validar.py` y `python3 tools/prueba_explicacion.py pc1|pc2`. Aprende conserva el resumen de `pc-tactica.js`.
- «Tu entrenamiento», repaso en su día (1, 3 y 7 días) y la cinta bajo el tablero de PC1 y PC2: `pc-plan.js`, `pc-plan.css`. Reto diario: `pc-reto.js` (menú y PC1); su lista la arma `python3 tools/pc1/reto.py`. Prueba: `tools/prueba_repaso.py`.
- Sincronización: `pc-fusion.js` (PC1 y PC2, dato por dato) y `aa-datos.js` (Aprende, Partidas y Aperturas).
- Menú con el dedo (deslizar): `c17/gestos.js`; prueba `tools/prueba_gesto_menu.py`.
- Sin internet: `sw.js` (no se usa en la app Android).
- Copia para probar sin publicar: `python3 tools/copia-de-prueba.py CARPETA DIRECCION`.
- Pruebas: `tools/aprende/`, `tools/partidas/`, `tools/aperturas/`.
