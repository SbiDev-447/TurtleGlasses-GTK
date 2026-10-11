![TurtleGlasses-GTK](./img/portrait.webp)

# TurtleGlasses-GTK

Un tema claro para GTK3: beige, marfil y un navy que pone orden. Pensado para
mirar la pantalla durante horas sin que la vista se canse.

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

![Tema en español](./img/light-spanish.webp)
![Tema en inglés](./img/light-english.webp)

## Lo que te vas a encontrar

- **Un claro que descansa la vista.** Fondo beige y superficies marfil con
  texto oscuro: contraste de sobra para leer, sin blancos que deslumbren.
- **Cobertura completa de widgets.** Botones, campos de texto, menús, popovers,
  listas, barras de desplazamiento, infobars y barras de título (CSD). Si es
  GTK3, tiene estilo.
- **Sin dependencias ni paso de compilación.** El CSS lo carga GTK
  directamente; no hay nada que construir ni instalar aparte.
- **Un sistema, no un archivo gigante.** Una capa de tokens semánticos y
  parciales por familia de widgets. Para ajustar algo, editas un solo archivo.
- **Verificado por píxeles.** Un harness renderiza galerías fuera de pantalla y
  comprueba parseo, colores exactos, bordes y contraste WCAG.

## Instalación rápida

```bash
cp -r TurtleGlasses-GTK ~/.local/share/themes/
gsettings set org.gnome.desktop.interface gtk-theme 'TurtleGlasses-GTK'
```

Reinicia las aplicaciones GTK3 que tengas abiertas y listo. La carpeta tiene que
llamarse `TurtleGlasses-GTK`: GTK resuelve el tema por ese nombre.

¿Prefieres no cerrar nada, o quieres los detalles? Pasa por
[Instalación](./DOCUMENTATION/instalacion.md).

## Alcance

El objetivo es GTK3. Las aplicaciones GTK4/libadwaita ignoran este tema a
propósito: usan otro sistema de estilos y merecen su propio trabajo.

Quedan como trabajo futuro el soporte de GTK4/libadwaita y una variante oscura.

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
