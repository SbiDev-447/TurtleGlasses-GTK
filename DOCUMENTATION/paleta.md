# Paleta

Todos los colores viven en `gtk-3.0/parts/00-tokens.css`. Esta página es la
referencia de qué hace cada uno.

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

## Alias GTK obligatorios

`00-tokens.css` incluye el bloque de alias estándar que GTK espera (`theme_*`,
`borders`, `unfocused_borders`, `error_color`, `warning_color`, `success_color`,
`content_view_bg`, `placeholder_text_color`, el juego `wm_*`, etc.). Todos
apuntan a tokens `tk_*` y nunca se redefinen con hexadecimal.
