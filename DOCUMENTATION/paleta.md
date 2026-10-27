# Paleta

Los colores de la variante clara viven en `gtk-3.0/parts/00-tokens.css`; los de
la oscura, en `gtk-3.0/parts-dark/00-tokens-dark.css`. Esta página es la
referencia de qué hace cada uno. Las tablas siguientes muestran primero el claro
y, cuando cambia, el valor oscuro entre paréntesis.

## Superficies

| Token | Valor | Uso |
|---|---|---|
| `tk_bg` | `#f0e9d2` | Fondo de ventana. **Ancla firmada**: no se toca. |
| `tk_ivory` | `#e9e0c3` | Áreas de texto (entries, views). |
| `tk_chrome` | `#d8cb9e` | Headerbars, toolbars, pestañas. |
| `tk_panel` | `#e3d8b8` | Sidebars y paneles secundarios. |
| `tk_sunken` | `#dcd0aa` | Troughs y superficies hundidas. |

Estados de control: `tk_button` `#f6f2e3` (reposo), `tk_hover` `#e7ddbe`
(hover) y `tk_active` `#d8cb9e` (pulsado o marcado).

## Acento

| Token | Valor | Uso |
|---|---|---|
| `tk_accent` | `#2a3d5c` | Navy TurtleGlasses: selección, foco, acentos. |
| `tk_accent_hover` | `#3a4a6e` | Acento en hover. |
| `tk_accent_active` | `#1e2e45` | Acento pulsado. |
| `tk_on_accent` | `#f8f6f0` | Texto sobre el acento. |

## Texto

| Token | Valor | Uso |
|---|---|---|
| `tk_fg` | `#2a2a2a` | Texto principal. |
| `tk_fg_secondary` | `#555555` | Texto secundario. |
| `tk_fg_muted` | `#857e70` | Texto atenuado. |
| `tk_fg_disabled` | `#9a8f7c` | Texto deshabilitado. |

## Bordes

| Token | Valor | Uso |
|---|---|---|
| `tk_border` | `#b8b0a0` | Borde principal. |
| `tk_border_soft` | `#cdc6b6` | Separadores y bordes suaves. |
| `tk_border_strong` | `#a19683` | Énfasis. |

## Semánticos

La capa semántica separa forma y texto. Error, warning, success y gold tienen los
dos tokens; info solo tiene el de forma.

| Forma | Valor | Texto | Valor |
|---|---|---|---|
| `tk_error` | `#b85a7a` | `tk_error_text` | `#813f55` |
| `tk_warning` | `#a67c1c` | `tk_warning_text` | `#7f6526` |
| `tk_success` | `#5b7a4c` | `tk_success_text` | `#4d6642` |
| `tk_info` | `#4d8fa8` | — | — |
| `tk_gold` | `#b8860b` | `tk_gold_text` | `#815e08` |

## Cómo se usan los semánticos

- Formas, bordes, rellenos de progreso y puntos indicadores usan la capa de
  **forma** (`tk_error`, `tk_warning`, `tk_success`, `tk_info`, `tk_gold`).
  Contraste mínimo 3:1.
- Cualquier texto semántico (mensajes de error, `entry.warning`, etiquetas de
  infobar) usa la capa de **texto** (`tk_*_text`), con contraste AA de al menos
  4.5:1 sobre beige y marfil. La capa de forma nunca se usa como color de texto.
- Un botón destructivo usa `tk_error_fill` `#a3465f` de fondo con `tk_on_accent`
  encima, que da un contraste de 5.40:1.

## Resto de tokens

- **Enlaces:** `tk_link` `#23607d` y `tk_link_hover` `#2a6f8f`.
- **Backdrop** (ventana sin foco): `tk_bg_backdrop`, `tk_ivory_backdrop`,
  `tk_chrome_backdrop`, `tk_fg_backdrop`, `tk_border_backdrop`.
- **Sombras:** `tk_shadow` y `tk_shadow_soft`.

## Variante oscura

`parts-dark/00-tokens-dark.css` redefine los mismos 40 tokens `tk_*` con la
paleta del tema Dark del editor. El acento navy se mantiene como identidad; el
cian de enlace (`tk_link`) pasa a marcar foco, progreso y arrastre porque el
navy no contrasta sobre fondo oscuro.

### Superficies

| Token | Valor | Uso |
|---|---|---|
| `tk_bg` | `#06080f` | Fondo de ventana. **Ancla firmada** de esta variante. |
| `tk_ivory` | `#0b1019` | Áreas de texto (entries, views). |
| `tk_chrome` | `#141821` | Headerbars, toolbars, pestañas. |
| `tk_panel` | `#0f141d` | Sidebars y paneles secundarios. |
| `tk_sunken` | `#04060b` | Troughs y superficies hundidas. |

Estados de control: `tk_button` `#1b2130`, `tk_hover` `#232a40`, `tk_active`
`#263356`.

Botones de toolbar: `tk_toolbar_button` `#6478bf` y `tk_toolbar_button_hover`
`#7489d1`. Son deliberadamente claros: los iconos de toolbar no simbólicos
traen color oscuro incrustado y solo se leen sobre superficie clara. La
superficie queda en 4.21:1 contra `tk_chrome`, 3.89:1 contra `tk_fg` y 3.50:1
contra un icono incrustado `#282828`.

### Acento, texto y bordes

| Token | Valor | Uso |
|---|---|---|
| `tk_accent` | `#263356` | Selección y acentos. |
| `tk_accent_hover` | `#2f3f68` | Acento en hover. |
| `tk_accent_active` | `#1d2740` | Acento pulsado. |
| `tk_on_accent` | `#f3f6f9` | Texto sobre el acento (11.45:1). |
| `tk_fg` | `#f3f6f9` | Texto principal (18.45:1 sobre `tk_bg`). |
| `tk_fg_secondary` | `#96a2b0` | Texto secundario (7.71:1). |
| `tk_fg_muted` | `#5c6170` | Texto atenuado (3.24:1). |
| `tk_fg_disabled` | `#4a5162` | Texto deshabilitado (2.52:1). |
| `tk_border` | `#2f3a52` | Borde principal. |
| `tk_border_soft` | `#232a40` | Separadores y bordes suaves. |
| `tk_border_strong` | `#3a4a75` | Énfasis. |

### Semánticos

| Forma | Valor | Texto | Valor |
|---|---|---|---|
| `tk_error` | `#cb7c94` | `tk_error_text` | `#e6a0b4` |
| `tk_warning` | `#d9a441` | `tk_warning_text` | `#ffe066` |
| `tk_success` | `#7aa89f` | `tk_success_text` | `#b7cc85` |
| `tk_info` | `#7fb4ca` | — | — |
| `tk_gold` | `#e0c15a` | `tk_gold_text` | `#e0c15a` |

El botón destructivo usa `tk_error_fill` `#a3465f` con `tk_on_accent` encima
(5.38:1).

### Resto

- **Enlaces:** `tk_link` `#7fb4ca` y `tk_link_hover` `#a3cfe0`.
- **Backdrop:** `tk_bg_backdrop` `#04060b`, `tk_ivory_backdrop` `#080c14`,
  `tk_chrome_backdrop` `#10141c`, `tk_fg_backdrop` `#7c8698`,
  `tk_border_backdrop` `#1b2130`.
- **Sombras:** `tk_shadow` y `tk_shadow_soft`, en negro translúcido (las
  marrones del tema claro no tienen sentido sobre azul tinta).

Los ajustes que no se resuelven con tokens viven en
`parts-dark/10-overrides-dark.css`: anillos de foco en cian, knob del switch
claro, progreso en cian y la progresión de la scrollbar sin invertir.

## Alias GTK obligatorios

`00-tokens.css` incluye el bloque de alias estándar que GTK espera (`theme_*`,
`borders`, `unfocused_borders`, `error_color`, `warning_color`, `success_color`,
`content_view_bg`, `placeholder_text_color`, el juego `wm_*`, etc.). Todos
apuntan a tokens `tk_*` y nunca se redefinen con hexadecimal. La variante oscura
reutiliza ese mismo bloque: al redefinir solo los `tk_*`, los alias heredan los
valores oscuros sin duplicarse.
