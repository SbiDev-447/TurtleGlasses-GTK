# Arquitectura

## La idea

La primera versión del tema era un único archivo de unas 430 líneas. Cualquier
widget sin estilizar caía a los valores por defecto de GTK y rompía la armonía.
Esta versión lo convierte en un sistema con tres piezas:

1. Una **capa de tokens semánticos** que actúa como única fuente de verdad del
   color.
2. **Parciales CSS** modulares, uno por familia de widgets.
3. Un **harness de validación** que mide píxeles y contraste en lugar de opinar.

## Puntos de entrada

El tema tiene dos entradas, una por variante. Ninguna contiene reglas propias:
solo importan capas y parciales, en un orden concreto.

```
gtk-3.0/gtk.css               ← entrada clara: solo @imports, sin reglas
gtk-3.0/parts/00-tokens.css   ← capa base de tokens y alias GTK
gtk-3.0/parts/01-base.css     ← base global
gtk-3.0/parts/02-chrome.css   ← estructura de chrome (CSD, headerbar, tabs)
gtk-3.0/parts/03-controls.css ← controles interactivos
gtk-3.0/parts/04-views.css    ← vistas y listas
gtk-3.0/parts/05-menus.css    ← menús, popovers y popups
gtk-3.0/parts/06-scroll.css   ← barras de desplazamiento
gtk-3.0/parts/07-feedback.css ← retroalimentación y estados
```

La entrada oscura añade dos capas propias y reutiliza **los mismos** parciales
estructurales:

```
gtk-3.0/gtk-dark.css                        ← entrada oscura
gtk-3.0/parts/00-tokens.css                 ← capa base de tokens y alias GTK
gtk-3.0/parts-dark/00-tokens-dark.css       ← redefine los tk_* de la variante oscura
gtk-3.0/parts/01-base.css … 07-feedback.css ← parciales compartidos, sin duplicar
gtk-3.0/parts-dark/10-overrides-dark.css    ← ajustes que no resuelven los tokens
```

Y fuera de `gtk-3.0/`, una segunda carpeta de tema que solo reexporta la cadena
oscura para que los selectores de temas la ofrezcan por nombre:

```
TurtleGlasses-GTK-Dark/index.theme          ← nombre propio y metadatos
TurtleGlasses-GTK-Dark/gtk-3.0/gtk.css      ← un único @import a gtk-dark.css
```

Es el camino para escritorios sin conmutador de modo oscuro (XFCE, LXDE): el
oscuro aparece como un tema más en el selector, sin duplicar una línea de CSS.
Las dos carpetas se instalan hermanas porque el `@import` es relativo.

El orden importa: los tokens van primero porque todo lo demás los consume, y los
parciales posteriores pueden refinar reglas de los anteriores. Para ajustar un
widget editas su parcial y nada más; ninguno de los dos puntos de entrada crece
nunca.

### Cómo funciona la variante oscura

`gtk-dark.css` importa primero la capa de tokens clara y después la oscura. GTK
resuelve un alias (`theme_bg_color → @tk_bg`) con el **último** valor definido,
así que redefinir solo los `tk_*` basta: el bloque de alias de `parts/00-tokens.css`
se reutiliza tal cual y apunta a los valores nuevos.

`parts-dark/10-overrides-dark.css` existe solo para lo que el color no resuelve:
el acento navy es demasiado oscuro para los anillos de foco, el knob del switch
tiene que seguir siendo claro sobre el track, la progresión de la scrollbar
(hover más claro que reposo) se invierte en fondo oscuro, y los botones de
toolbar (`GtkToolButton`, que son `button.flat` transparentes) necesitan
superficie propia para no fundirse con la barra. No alcanza con despegarla
(`tk_button` separaba 1.11:1 y seguía leyéndose como parte de la barra): hay
apps con iconos de toolbar no simbólicos, de color oscuro incrustado, que el
tema no puede recolorear. `tk_toolbar_button` se elige en el tramo donde los
tres contrastes superan 3:1: barra 4.21:1, icono simbólico 3.89:1, icono
incrustado 3.50:1. Se importa al final, de modo que
gana por cascada a igual especificidad.

La variante clara queda intacta: `gtk.css`, `parts/00-tokens.css`, los parciales
`01..07` e `index.theme` no cambian ni una línea.

## Contrato de tokens

`parts/00-tokens.css` es la única fuente de verdad del color en la variante
clara; `parts-dark/00-tokens-dark.css` lo es de la oscura. Las reglas son
estrictas a propósito:

- Los parciales consumen tokens con la sintaxis `@token` y **no escriben nunca
  un literal de color**, ni siquiera dentro de un comentario. El harness falla
  si encuentra uno.
- Para transparencias se usa `alpha(@token, valor)`. No se introducen `rgb()` ni
  `rgba()` fuera de la capa de tokens.
- El token del fondo de ventana, `tk_bg`, es el **ancla firmada** de cada
  variante y no se toca dentro de ella. Todos los demás colores derivan de él.

El detalle de cada color, incluidos los alias GTK obligatorios, está en
[Paleta](./paleta.md).
