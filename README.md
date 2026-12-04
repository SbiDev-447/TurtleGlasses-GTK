![TurtleGlasses-GTK](./img/portrait.webp)

# TurtleGlasses-GTK

Un tema para GTK3 en dos variantes que comparten estructura y acento navy: una
clara de beige y marfil para el día, y una oscura de azul tinta para las horas
de poca luz. Pensado para mirar la pantalla durante horas sin que la vista se
canse.

**[Instalación](#instalación-rápida)** · **[Documentación](./DOCUMENTATION/README.md)** · **[Licencia](#licencia)**

---

## Qué es

TurtleGlasses-GTK es un tema para aplicaciones GTK3 con una idea sencilla
detrás: si voy a pasar el día entero delante del escritorio, quiero que se
sienta cálido, cómodo y en calma.

Forma parte de la familia **TurtleGlasses**. Comparte el acento navy `#2a3d5c`
con el tema del mismo nombre para VSCodium/VSCode, así que el editor y el
escritorio hablan el mismo idioma visual.

No es una plantilla genérica. Cada color, borde y espaciado está pensado
específicamente para GTK3, y todo se comprueba renderizando de verdad, no sobre
el papel.

## Capturas

![Tema en Light](./img/light-preview.webp)

![Tema en Dark](./img/dark-preview.webp)

## Lo que te vas a encontrar

- **Un claro que descansa la vista.** Fondo beige y superficies marfil con
  texto oscuro: contraste de sobra para leer, sin blancos que deslumbren.
- **Un oscuro con el mismo esqueleto.** Azul tinta `#06080f`, selección navy
  `#263356` y texto `#f3f6f9`: la variante oscura reutiliza los parciales
  estructurales y solo sustituye la capa de color. No hay una segunda copia del
  tema.
- **Common GTK3 widgets styled.** Buttons, text entries, menus, popovers, lists,
  scrollbars, infobars and CSD titlebars. Application-painted surfaces and
  widgets without explicit theme rules are not guaranteed.
- **Sin dependencias ni paso de compilación.** El CSS lo carga GTK
  directamente; no hay nada que construir ni instalar aparte.
- **Un sistema, no un archivo gigante.** Una capa de tokens semánticos y
  parciales por familia de widgets. Para ajustar algo, editas un solo archivo.
- **Verificado por píxeles.** Un harness renderiza galerías fuera de pantalla y
  comprueba parseo, colores exactos, bordes y contraste WCAG.

## Instalación rápida

```bash
cp -r TurtleGlasses-GTK ~/.local/share/themes/
cp -r TurtleGlasses-GTK/TurtleGlasses-GTK-Dark ~/.local/share/themes/
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

La segunda carpeta es opcional: es la variante oscura como tema seleccionable,
para escritorios que no tienen conmutador de modo oscuro. No duplica CSS, se
apoya en la primera.

Reinicia las aplicaciones GTK3 que tengas abiertas y listo. La carpeta tiene que
llamarse `TurtleGlasses-GTK`: GTK resuelve el tema por ese nombre.

### Variante oscura

El tema incluye una variante oscura en el mismo paquete (`gtk-3.0/gtk-dark.css`).
Puedes pedirla solo para una aplicación:

```bash
GTK_THEME=TurtleGlasses-GTK:dark nautilus
```

O activarla para todas las aplicaciones GTK3 añadiendo esta línea a
`~/.config/gtk-3.0/settings.ini`:

```ini
[Settings]
gtk-application-prefer-dark-theme=1
```

En escritorios sin conmutador de modo oscuro (XFCE, LXDE) el camino es elegir
`TurtleGlasses-GTK-Dark` como tema, porque el oscuro depende de una entrada de
ajustes que esos escritorios no tienen:

```bash
xfconf-query -c xsettings -p /Net/ThemeName -s TurtleGlasses-GTK-Dark
```

Quita la línea (o el archivo) para volver al claro. La variante clara no cambia:
`gtk.css` se queda exactamente como está.

¿Prefieres no cerrar nada, o quieres los detalles? Pasa por
[Instalación](./DOCUMENTATION/instalacion.md).

## Alcance

El objetivo es GTK3. Las aplicaciones GTK4/libadwaita ignoran este tema a
propósito: usan otro sistema de estilos y merecen su propio trabajo.

Queda como trabajo futuro el soporte de GTK4/libadwaita.

## Documentación

La explicación completa está en [`DOCUMENTATION/`](./DOCUMENTATION/README.md):

| Documento | Qué encontrarás |
|---|---|
| [Instalación](./DOCUMENTATION/instalacion.md) | Instalación detallada y recarga en caliente. |
| [Arquitectura](./DOCUMENTATION/arquitectura.md) | Cómo se organiza el CSS y el contrato de tokens. |
| [Paleta](./DOCUMENTATION/paleta.md) | Todos los colores, con su uso y su capa semántica. |
| [Rendimiento y nitidez](./DOCUMENTATION/rendimiento.md) | Las reglas que mantienen el tema rápido y limpio. |
| [Notas de plataforma](./DOCUMENTATION/plataforma.md) | Comportamientos de GTK 3.24.49 medidos, no supuestos. |
| [Verificación](./DOCUMENTATION/verificacion.md) | Qué comprueba el harness y cómo ejecutarlo. |

## Licencia

MIT — Copyright (c) 2026 SbiDev. Ver [LICENSE](./LICENSE).
