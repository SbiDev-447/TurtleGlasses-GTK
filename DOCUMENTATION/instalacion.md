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
```

Si prefieres mantener el repositorio como fuente y no copiar, un enlace
simbólico hace el mismo trabajo y te deja editar el tema en vivo:

```bash
ln -s "$(pwd)" ~/.local/share/themes/TurtleGlasses-GTK
```

## Activar el tema

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

También puedes seleccionarlo desde tu centro de control habitual. El valor
`GtkTheme` de `index.theme` coincide con el nombre de la carpeta, que es lo que
GTK usa para resolverlo.

## Ver el cambio en aplicaciones ya abiertas

Una aplicación GTK3 lee el tema al arrancar. Para que lo noten las que ya están
abiertas, cambia a otro tema y vuelve:

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'Adwaita'
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

O simplemente reinicia la aplicación.

## Notas para quien use Niri

Bajo Niri no hace falta xfwm4: las aplicaciones GTK3 dibujan su propia barra de
título. Por eso el estilo de las CSD (barras del lado del cliente) importa tanto
en este tema.

## Recargar mientras editas el tema

Si estás ajustando un parcial, cambia de tema y vuelve con los comandos de
arriba: no hace falta reiniciar la sesión.
