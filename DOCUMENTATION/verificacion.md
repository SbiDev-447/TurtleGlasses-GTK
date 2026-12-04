# Verificación

## Cómo ejecutarla

Desde la raíz del tema:

```bash
python3 tools/check-theme.py
```

El harness renderiza galerías fuera de pantalla con `gtk-theme-name` puesto en
`TurtleGlasses-GTK`, mide píxeles y calcula contraste WCAG a partir de los
tokens. Cubre las dos variantes: 37 comprobaciones obligatorias del claro y 43
de la oscura. Debe terminar con **«80 passed, 0 failed»** y código de salida 0.
Las dos comprobaciones informativas se imprimen, pero no se incluyen en el total.

La galería oscura no depende de que la variante esté instalada: carga
`gtk-3.0/gtk-dark.css` directamente en un `Gtk.CssProvider` con prioridad de
aplicación y renderiza sobre él.

## Qué comprueba

**Estático (sin renderizar):**

- `tokens-layer` — que exista y se resuelva la capa de tokens.
- `parse-gtk-css` — 0 errores de parseo al cargar `gtk-3.0/gtk.css`.
- `import-*` — que los **8 parciales** estén importados en `gtk.css`.
- `stray-hex` — ningún literal de color fuera de las capas de tokens
  (`parts/00-tokens.css` y `parts-dark/00-tokens-dark.css`), contando también
  los comentarios.

**Renderizado fuera de pantalla:**

- `render-gallery` — la galería se genera sin errores.
- `frozen-beige` — el píxel del fondo de ventana es `#f0e9d2` exacto.
- `button-border` — el borde del botón mide exactamente 1 px, con interior y
  exterior del color esperado.
- `scrollbar-steppers` — la barra clásica no tiene steppers (0 píxeles de color
  de botón), la tira mide 15 px y el slider 8 px.
- `color-selection`, `color-text`, `color-ivory`, `color-chrome` — presencia
  exacta de los tokens clave.
- `chrome-no-stray` — sin restos del antiguo color de selección en la zona del
  chrome.

**Contraste WCAG 2.1:**

- `contrast-fg-bg` y `contrast-fg-ivory` — texto principal sobre fondo y marfil.
- `contrast-on-accent` — texto sobre el acento.
- `contrast-secondary-bg` y `contrast-secondary-ivory` — texto secundario.
- `contrast-muted-bg` — texto atenuado.
- `contrast-disabled-bg` — texto deshabilitado (informativo).

**Variante oscura — estático:**

- `dark-entry` — que exista `gtk-3.0/gtk-dark.css`.
- `dark-tokens-layer` — que exista y se resuelva la capa `parts-dark/00-tokens-dark.css`.
- `dark-token-completeness` — que **todos** los `tk_*` del tema claro estén
  redefinidos en la capa oscura (los alias se heredan).
- `dark-distinct` — que `tk_bg` oscuro y claro no coincidan.
- `dark-parse` — 0 errores de parseo al cargar `gtk-dark.css`.
- `dark-imports` — que la entrada oscura importe tokens base, tokens oscuros,
  los 7 parciales estructurales y el archivo de overrides.
- `dark-theme-selectable` — que `TurtleGlasses-GTK-Dark/index.theme` declare su
  propio `GtkTheme` y que su `gtk.css` reexporte `gtk-dark.css` resolviendo con
  las dos carpetas instaladas como hermanas.

**Variante oscura — renderizado:**

- `dark-render-gallery` — la galería oscura se genera sin errores.
- `dark-window-bg` — el píxel del fondo es `#06080f` exacto.
- `dark-button-border` — el borde del botón mide 1 px con interior `#1b2130` y
  exterior `#06080f`.
- `dark-toolbar-buttons` — que la superficie normal mantenga al menos 3:1
  respecto a la barra y los iconos simbólicos y fijos claros/oscuros.
- `dark-switch-knob` — el knob claro (`tk_fg`) y el track de acento (`tk_accent`)
  existen dentro de la asignación del switch.

**Variante oscura — contraste WCAG 2.1:**

- `dark-contrast-fg-bg`, `dark-contrast-fg-ivory`, `dark-contrast-on-accent`,
  `dark-contrast-secondary-bg`, `dark-contrast-secondary-ivory`.
- `dark-contrast-muted-bg` y `dark-contrast-disabled-bg` (informativo).
- `dark-contrast-focus` — cian de foco sobre fondo (mínimo 3:1).
- `dark-contrast-knob` — knob claro sobre track de acento (mínimo 4.5:1).
- `dark-contrast-fg-chrome` — texto sobre chrome (mínimo 4.5:1).

## Added contrast regression coverage

- CSS selector contracts verify the foreground and background declarations for
  headerbar subtitles, notebook tabs, menu accelerators, warning labels, and
  calendar highlights in both variants, including backdrop states.
- Menu accelerators are checked on both the normal ivory menu and its backdrop
  surface.
- Normal small text is required to reach 4.5:1; the warning text must reach
  4.5:1 on both `tk_bg` and `tk_ivory`.
- Dark toolbar states (`normal`, `hover`, `active`, `checked`, active/checked
  backdrop, and disabled combinations including disabled+checked+backdrop)
  compare symbolic foregrounds plus fixed light (`#ebdbb2`) and dark (`#282828`)
  glyph samples with their actual declared surfaces. Active/checked borders
  provide a state cue; hover uses a contrasting border. Disabled fixed-color
  glyphs are rendered off-screen and sampled after CSS opacity is applied.

## Recargar el tema tras editarlo

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'Adwaita'
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

O reinicia la aplicación. Detalles en [Instalación](./instalacion.md).
