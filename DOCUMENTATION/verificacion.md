# Verificación

## Cómo ejecutarla

Desde la raíz del tema:

```bash
python3 tools/check-theme.py
```

El harness renderiza galerías fuera de pantalla con `gtk-theme-name` puesto en
`TurtleGlasses-GTK`, mide píxeles y calcula contraste WCAG a partir de los
tokens. Debe terminar con **«26 passed, 0 failed»** y código de salida 0.

## Qué comprueba

**Estático (sin renderizar):**

- `tokens-layer` — que exista y se resuelva la capa de tokens.
- `parse-gtk-css` — 0 errores de parseo al cargar `gtk-3.0/gtk.css`.
- `import-*` — que los **8 parciales** estén importados en `gtk.css`.
- `stray-hex` — ningún literal de color fuera de `parts/00-tokens.css`,
  contando también los comentarios.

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

## Recargar el tema tras editarlo

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'Adwaita'
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

O reinicia la aplicación. Detalles en [Instalación](./instalacion.md).
