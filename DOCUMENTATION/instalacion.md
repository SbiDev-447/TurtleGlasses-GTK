# Instalación

## Requisitos

GTK 3.24 o superior. El tema no tiene dependencias propias: no hay que compilar
nada ni instalar paquetes extra. El harness de verificación (opcional) necesita
Python 3 con las introspecciones de GTK (`python3-gi`).

## Instalar el tema

GTK localiza los temas por el nombre de su carpeta, así que la carpeta tiene que
llamarse exactamente `TurtleGlasses-GTK`.

```bash
cp -r TurtleGlasses-GTK ~/.local/share/themes/
cp -r TurtleGlasses-GTK/TurtleGlasses-GTK-Dark ~/.local/share/themes/
```

Si prefieres mantener el repositorio como fuente y no copiar, un enlace
simbólico hace el mismo trabajo y te deja editar el tema en vivo:

```bash
ln -s "$(pwd)" ~/.local/share/themes/TurtleGlasses-GTK
ln -s "$(pwd)/TurtleGlasses-GTK-Dark" ~/.local/share/themes/TurtleGlasses-GTK-Dark
```

`TurtleGlasses-GTK-Dark` es opcional y solo contiene un `index.theme` y un
`gtk.css` que reexporta la cadena oscura del tema principal. Sirve para que los
selectores de temas ofrezcan el oscuro por nombre en escritorios que no tienen
conmutador de modo oscuro. Las dos carpetas tienen que quedar **hermanas**, con
esos nombres exactos: el `@import` de la oscura es relativo a la clara.

## Activar el tema

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

También puedes seleccionarlo desde tu centro de control habitual. El valor
`GtkTheme` de `index.theme` coincide con el nombre de la carpeta, que es lo que
GTK usa para resolverlo.

`gsettings` solo manda en GNOME y derivados. En XFCE el ajuste no vive en dconf,
sino en xfconf, y es `xfsettingsd` quien lo publica a las aplicaciones vía
XSettings:

```bash
xfconf-query -c xsettings -p /Net/ThemeName -s TurtleGlasses-GTK
```

## Activar la variante oscura

El tema trae las dos variantes en el mismo paquete (`gtk-3.0/gtk.css` y
`gtk-3.0/gtk-dark.css`). Hay tres caminos, según el escritorio.

**Como tema seleccionable** (el único que funciona en XFCE sin trucos): elige
`TurtleGlasses-GTK-Dark` en el selector de apariencia, o

```bash
xfconf-query -c xsettings -p /Net/ThemeName -s TurtleGlasses-GTK-Dark
```

XFCE 4.20 no tiene ninguna clave de «preferir oscuro» en XSettings, así que el
oscuro tiene que ser un tema aparte. Y no hay que cambiar nada más: la clara y la
oscura comparten los mismos parciales.

**Para una sola aplicación:**

```bash
GTK_THEME=TurtleGlasses-GTK:dark nautilus
```

**Para todas las aplicaciones GTK3**, añade esta línea a
`~/.config/gtk-3.0/settings.ini` (crea el archivo y la carpeta si no existen):

```ini
[Settings]
gtk-application-prefer-dark-theme=1
```

Borra la línea para volver al claro. El flag es de GTK, no del tema: mientras
esté activo, cualquier tema que traiga variante oscura se dibuja en oscuro.
GTK lo lee al arrancar cada aplicación, así que reinícialas para ver el cambio.
En un escritorio que exporte XSettings puede que ese canal tenga la última
palabra; si no surte efecto, usa la variante seleccionable.

## Lo que el tema no cubre

- **Decoraciones de ventana.** Bajo XFCE los bordes y el título los dibuja
  xfwm4, que no es GTK: este tema no los estiliza. Para eso hace falta un tema
  de xfwm4 aparte.
- **Iconos y cursores.** Son canales independientes (`IconTheme` y
  `CursorTheme`); el tema no los cambia.

## Ver el cambio en aplicaciones ya abiertas

Una aplicación GTK3 lee el tema al arrancar. Para que lo noten las que ya están
abiertas, cambia a otro tema y vuelve:

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'Adwaita'
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

En XFCE lo mismo con `xfconf-query` sobre `/Net/ThemeName`. O simplemente
reinicia la aplicación.

## Notas para quien use Niri

Bajo Niri no hace falta xfwm4: las aplicaciones GTK3 dibujan su propia barra de
título. Por eso el estilo de las CSD (barras del lado del cliente) importa tanto
en este tema.

## Recargar mientras editas el tema

Si estás ajustando un parcial, cambia de tema y vuelve con los comandos de
arriba: no hace falta reiniciar la sesión.
