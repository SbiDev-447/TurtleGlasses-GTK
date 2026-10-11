# Notas de plataforma

Comportamientos medidos a nivel de píxel sobre **GTK 3.24.49**. No son
suposiciones: condicionan el CSS y sustituyen cualquier creencia previa sobre
cómo se pinta cada nodo.

1. **La superficie pintable del scrollbar es el nodo `scrollbar`, no `trough`.**
   Un override opaco sobre `scrollbar trough` solo alcanza unos 18 px (los
   bordes internos); el mismo override sobre `scrollbar` pinta toda la tira. En
   Adwaita, el gris visible de la barra es el fondo del propio nodo `scrollbar`.
   Por eso el track se declara en `scrollbar:hover` y `trough` queda
   transparente de forma explícita.

2. **Los steppers de la barra clásica son nodos `button`.** Sin estilo propio
   heredan la regla genérica de `button` y aparecen como dos cuadrados de
   16x34 px con borde en los extremos, ensanchando la tira de 12 px a 18 px. Se
   anulan por completo y el harness lo verifica exigiendo 0 píxeles de color de
   botón en la tira.

3. **El `trough` de `switch` y `scale` sí pinta.** La excepción a la regla del
   punto 1 es únicamente la barra de desplazamiento; el track de `scale` y
   `switch` colorea con normalidad.

4. **En el render fuera de pantalla, el slider del scrollbar se dibuja a tamaño
   completo** en este build, tanto con Adwaita como con este tema. Es un
   artefacto del orden de asignación, no un defecto. Por eso la verificación de
   la barra se apoya en colores y anchos, nunca en la longitud del slider.

5. **`font-family` en el tema es inerte.** El valor `gtk-font-name` del usuario
   gana incluso a la prioridad THEME, así que el tema no declara ninguna
   familia de fuentes.
