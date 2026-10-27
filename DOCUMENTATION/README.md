# Documentación — TurtleGlasses-GTK

Aquí vive el detalle del tema. La portada está en el
[README principal](../README.md).

## Índice

- **[Instalación](./instalacion.md)** — cómo instalarlo, recargarlo en caliente
  y las particularidades de cada entorno.
- **[Arquitectura](./arquitectura.md)** — por qué el CSS está partido en
  módulos, cuál es el punto de entrada y qué reglas gobiernan los tokens.
- **[Paleta](./paleta.md)** — la tabla completa de colores, la separación entre
  color de forma y color de texto, y los alias GTK obligatorios.
- **[Rendimiento y nitidez](./rendimiento.md)** — las reglas que evitan
  repintados caros y mantienen los bordes de 1 px nítidos.
- **[Notas de plataforma](./plataforma.md)** — comportamientos de GTK 3.24.49
  medidos a nivel de píxel que condicionan el CSS.
- **[Verificación](./verificacion.md)** — el harness `tools/check-theme.py`,
  qué comprueba exactamente y cómo interpretar la salida.

## La idea, en una frase

Una única fuente de verdad para el color en cada variante (clara y oscura), un
parcial por familia de widgets compartido por ambas, y verificación real en
lugar de suposiciones.
