# Rendimiento y nitidez

Dos familias de reglas sostienen el tema: una para que pinte barato y otra para
que cada píxel quede limpio. Las dos son deliberadas y conviene respetarlas al
editar.

## Rendimiento (trabajo por frame)

- Cero gradientes en superficies grandes; solo relleno sólido.
- Cero sombras con desenfoque en superficies grandes. El desenfoque se permite
  solo en superficies pequeñas y flotantes (popovers, menús, tooltips), con un
  máximo de 8 px.
- Las transiciones se limitan a `background-color`, `border-color` y `color`,
  con una duración máxima de 150 ms. Nada de animar sombras ni propiedades de
  layout.

## Nitidez (cada píxel cuenta)

- Bordes de **1 px entero**, sin decimales. El borde estructural usa color
  sólido de token, nunca `alpha()`, para evitar un antialiasing difuso.
- Los radios siguen una escala fija: **3 px** para controles densos, **6 px**
  para botones y entries, **9 px** para popovers y menús, y **12 px** para CSD.
- El anillo de foco usa `outline-offset: -4px` y un `-gtk-outline-radius` igual
  al radio del widget. Así el foco no desplaza el layout ni recorta las
  esquinas.

## Escala de diseño

- Radios: `r1 = 3px`, `r2 = 6px`, `r3 = 9px`, `r4 = 12px`.
- Espaciado: 2 / 4 / 6 / 8 / 12 px, siempre entero.
- Grosor de borde: siempre `1px` entero (escala 1.0 ⇒ píxel exacto).
