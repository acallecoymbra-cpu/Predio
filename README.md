# Predio

Demo de un edificio interactivo de preventa. El comprador gira el edificio, elige piso y departamento, ve precio, disponibilidad y plano, entra en 360 grados y consulta por WhatsApp con la unidad ya escrita. La empresa cambia precios y estados desde un panel.

**Edificio Urucú es ficticio**, igual que sus precios y su disponibilidad.

## Abrir

Doble clic en `Abrir demo.bat`, o `npm start`. Necesita Node 24 y no instala nada más.

- Página: http://localhost:4180
- Panel: http://localhost:4180/panel. La clave se crea sola la primera vez, en `datos/local/clave-panel.txt`, y no se sube al repositorio.

## Un solo plano para todo

`datos/proyecto.json` tiene las medidas en metros: ambientes, muros, puertas, ventanas y balcones. De ahí salen el edificio 3D, los interiores, el plano de la ficha y las superficies. `pruebas/plano.py` comprueba que las áreas sumen, que nada se superponga y que cada ambiente tenga puerta y ventana donde corresponde.

| Carpeta | Contenido |
|---|---|
| `datos/` | Plano del proyecto y contornos de cada unidad |
| `3d/` | Escenas de Blender y armado de imágenes |
| `servidor/` | Página, panel y base SQLite, sin dependencias |
| `web/` | Página pública y panel |
| `pruebas/` | Plano, servidor y recorrido en navegador |

## Recorrido por dentro

El tipo A se camina de punto en punto, con flechas o tocando un ambiente en el plano. `muebles` y `recorrido`, en `datos/proyecto.json`, definen los muebles, los puntos y los pasos; `pruebas/plano.py` comprueba que nada tape una puerta y que se llegue a todos. Las unidades espejadas (C) ven el recorrido espejado. Los tipos B y D tienen por ahora un solo punto. Para calcular solo algunos: `360:A:sala,dorm1`.

## Volver a calcular las imágenes

`bash 3d/render.sh` (Blender 5.3). Se puede cortar y retomar. Los renders quedan en `renders/`, fuera del repositorio.

## Probar

`npm test` revisa plano y servidor. `pruebas/pagina.js` y `pruebas/recorrido.js` recorren la página completa con Playwright, usando datos temporales.

## Publicar en GitHub Pages

`node publicar.mjs <carpeta>` arma una página fija, sin panel, con los precios del momento. Se sube a la rama `gh-pages`. Si cambias precios en el panel, hay que publicarla otra vez.

## Antes de publicarla con el panel

- Definir `PANEL_CLAVE`, `ANFITRION=0.0.0.0`, `DATOS_DIR` en un disco persistente y `HTTPS=1` detrás de un proxy con HTTPS. El bloqueo de intentos usa la dirección que ve el servidor: con proxy hay que limitar también ahí.
- Cargar el WhatsApp real en el panel.
- Con un proyecto real: aprobación escrita de planos e imágenes, y datos del registro inmobiliario si corresponde.

Tipografía Manrope, licencia SIL OFL.
